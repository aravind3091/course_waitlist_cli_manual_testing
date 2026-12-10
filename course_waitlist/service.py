from dataclasses import dataclass, field
from threading import RLock

from .models import Learner, EnrollmentResult, DropResult, Status


@dataclass
class CourseOffering:
    offering_id: str
    capacity: int
    required_prerequisites: frozenset[str] = frozenset()
    enrolled: list[str] = field(default_factory=list)
    waitlist: list[str] = field(default_factory=list)
    learners: dict[str, Learner] = field(default_factory=dict)

    def __post_init__(self):
        if not self.offering_id.strip():
            raise ValueError("offering_id must not be blank")
        if not isinstance(self.capacity, int) or self.capacity < 0:
            raise ValueError("capacity must be a non-negative integer")
        if len(self.enrolled) > self.capacity:
            raise ValueError("initial enrollment exceeds capacity")
        if len(set(self.enrolled)) != len(self.enrolled):
            raise ValueError("duplicate learner in initial enrollment")
        if len(set(self.waitlist)) != len(self.waitlist):
            raise ValueError("duplicate learner in initial waitlist")
        if set(self.enrolled) & set(self.waitlist):
            raise ValueError("learner cannot be enrolled and waitlisted")
        if not set(self.enrolled + self.waitlist).issubset(self.learners):
            raise ValueError("initial enrolled/waitlisted learners need learner records")


class CourseRegistrationService:
    """Thread-safe service for one offering, backed by in-memory collections.

    Eligibility is checked at request time and again during promotion.
    Ineligible waitlisted learners are skipped and removed from the queue.
    """

    def __init__(self, offering: CourseOffering):
        self.offering = offering
        self._lock = RLock()
        self._assert_invariants()

    def register_learner(self, learner: Learner) -> None:
        if not learner.learner_id.strip():
            raise ValueError("learner_id must not be blank")
        with self._lock:
            self.offering.learners[learner.learner_id] = learner

    def _eligible(self, learner: Learner) -> bool:
        return self.offering.required_prerequisites.issubset(
            learner.completed_prerequisites
        )

    def enroll(self, learner_id: str) -> EnrollmentResult:
        with self._lock:
            learner = self.offering.learners.get(learner_id)
            if learner is None:
                return EnrollmentResult(Status.REJECTED, "Unknown learner.")
            if learner_id in self.offering.enrolled:
                return EnrollmentResult(Status.ALREADY_ENROLLED, "Learner is already enrolled.")
            if learner_id in self.offering.waitlist:
                return EnrollmentResult(
                    Status.ALREADY_WAITLISTED, "Learner is already on the waitlist.",
                    self.offering.waitlist.index(learner_id) + 1
                )
            if not self._eligible(learner):
                return EnrollmentResult(Status.REJECTED, "Prerequisites are not satisfied.")
            if len(self.offering.enrolled) < self.offering.capacity:
                self.offering.enrolled.append(learner_id)
                self._assert_invariants()
                return EnrollmentResult(Status.ENROLLED, "Enrollment successful.")
            self.offering.waitlist.append(learner_id)
            self._assert_invariants()
            return EnrollmentResult(
                Status.WAITLISTED, "Course is full; learner added to waitlist.",
                len(self.offering.waitlist)
            )

    def drop(self, learner_id: str) -> DropResult:
        with self._lock:
            if learner_id not in self.offering.enrolled:
                return DropResult(Status.NOT_ENROLLED, "Learner is not currently enrolled.")
            self.offering.enrolled.remove(learner_id)
            promoted = self._promote_next_eligible()
            self._assert_invariants()
            if promoted:
                return DropResult(Status.DROPPED, "Drop successful; waitlisted learner promoted.", promoted)
            return DropResult(Status.DROPPED, "Drop successful; no eligible waitlisted learner to promote.")

    def _promote_next_eligible(self) -> str | None:
        while self.offering.waitlist:
            candidate_id = self.offering.waitlist.pop(0)
            candidate = self.offering.learners.get(candidate_id)
            if candidate is not None and self._eligible(candidate):
                self.offering.enrolled.append(candidate_id)
                return candidate_id
            # Policy: discard unknown/ineligible queue entries; continue to next.
        return None

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "offering_id": self.offering.offering_id,
                "capacity": self.offering.capacity,
                "enrolled": list(self.offering.enrolled),
                "waitlist": list(self.offering.waitlist),
            }

    def _assert_invariants(self) -> None:
        enrolled = self.offering.enrolled
        waitlist = self.offering.waitlist
        assert len(enrolled) <= self.offering.capacity, "capacity exceeded"
        assert len(enrolled) == len(set(enrolled)), "duplicate enrollment"
        assert len(waitlist) == len(set(waitlist)), "duplicate waitlist entry"
        assert not (set(enrolled) & set(waitlist)), "learner in both lists"
