import os
import sys

# Add the project root (the folder containing course_waitlist/) to Python's import path.
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Ensure the project root is importable when this test file is run directly.
import os
import sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import unittest

from course_waitlist import CourseOffering, CourseRegistrationService, Learner, Status


PREREQ = frozenset({"INTRO"})


def learner(name, eligible=True):
    return Learner(name, frozenset({"INTRO"}) if eligible else frozenset())


class CourseRegistrationTests(unittest.TestCase):
    def setUp(self):
        offering = CourseOffering("CS101-A", 2, PREREQ)
        self.service = CourseRegistrationService(offering)
        for name in ("A", "B", "C", "D", "E"):
            self.service.register_learner(learner(name))
        self.service.register_learner(learner("NO-PREREQ", False))

    def test_enroll_when_capacity_available(self):
        result = self.service.enroll("A")
        self.assertEqual(result.status, Status.ENROLLED)
        self.assertEqual(self.service.snapshot()["enrolled"], ["A"])

    def test_full_course_waitlists_eligible_learner(self):
        self.service.enroll("A")
        self.service.enroll("B")
        result = self.service.enroll("C")
        self.assertEqual(result.status, Status.WAITLISTED)
        self.assertEqual(result.position, 1)
        self.assertEqual(self.service.snapshot()["waitlist"], ["C"])

    def test_duplicate_enrollment_and_waitlist_request(self):
        self.service.enroll("A")
        self.assertEqual(self.service.enroll("A").status, Status.ALREADY_ENROLLED)
        self.service.enroll("B")
        self.service.enroll("C")
        self.assertEqual(self.service.enroll("C").status, Status.ALREADY_WAITLISTED)
        self.assertEqual(self.service.snapshot()["waitlist"], ["C"])

    def test_fifo_promotion_on_drop(self):
        self.service.enroll("A")
        self.service.enroll("B")
        self.service.enroll("C")
        self.service.enroll("D")
        result = self.service.drop("A")
        self.assertEqual(result.promoted_learner_id, "C")
        state = self.service.snapshot()
        self.assertEqual(state["enrolled"], ["B", "C"])
        self.assertEqual(state["waitlist"], ["D"])

    def test_prerequisite_failure_is_rejected(self):
        result = self.service.enroll("NO-PREREQ")
        self.assertEqual(result.status, Status.REJECTED)
        self.assertEqual(self.service.snapshot()["enrolled"], [])
        self.assertEqual(self.service.snapshot()["waitlist"], [])

    def test_ineligible_waitlisted_learner_is_skipped_and_removed(self):
        self.service.offering.learners["NO-PREREQ"] = learner("NO-PREREQ", True)
        self.service.enroll("A")
        self.service.enroll("B")
        # Enroll as eligible, then prerequisites change before promotion.
        self.service.enroll("NO-PREREQ")
        self.service.offering.learners["NO-PREREQ"] = learner("NO-PREREQ", False)
        self.service.enroll("C")
        result = self.service.drop("A")
        self.assertEqual(result.promoted_learner_id, "C")
        self.assertNotIn("NO-PREREQ", self.service.snapshot()["enrolled"])
        self.assertNotIn("NO-PREREQ", self.service.snapshot()["waitlist"])

    def test_unknown_learner_and_invalid_drop(self):
        self.assertEqual(self.service.enroll("MISSING").status, Status.REJECTED)
        self.assertEqual(self.service.drop("MISSING").status, Status.NOT_ENROLLED)
        self.service.enroll("A")
        before = self.service.snapshot()
        self.assertEqual(self.service.drop("A").status, Status.DROPPED)
        after = self.service.snapshot()
        self.assertEqual(after["enrolled"], [])
        self.assertEqual(self.service.drop("A").status, Status.NOT_ENROLLED)

    def test_zero_capacity_waitlists_and_drop_does_not_corrupt_state(self):
        offering = CourseOffering("CS0", 0, PREREQ)
        service = CourseRegistrationService(offering)
        service.register_learner(learner("Z"))
        self.assertEqual(service.enroll("Z").status, Status.WAITLISTED)
        self.assertEqual(service.drop("Z").status, Status.NOT_ENROLLED)
        self.assertEqual(service.snapshot()["waitlist"], ["Z"])

    def test_bad_offering_capacity_rejected(self):
        with self.assertRaises(ValueError):
            CourseOffering("CS", -1)


if __name__ == "__main__":
    unittest.main()
