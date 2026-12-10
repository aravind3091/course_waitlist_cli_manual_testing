from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
    ENROLLED = "enrolled"
    WAITLISTED = "waitlisted"
    REJECTED = "rejected"
    ALREADY_ENROLLED = "already_enrolled"
    ALREADY_WAITLISTED = "already_waitlisted"
    NOT_ENROLLED = "not_enrolled"
    DROPPED = "dropped"


@dataclass(frozen=True)
class Learner:
    learner_id: str
    completed_prerequisites: frozenset[str] = frozenset()


@dataclass(frozen=True)
class EnrollmentResult:
    status: Status
    message: str
    position: int | None = None


@dataclass(frozen=True)
class DropResult:
    status: Status
    message: str
    promoted_learner_id: str | None = None
