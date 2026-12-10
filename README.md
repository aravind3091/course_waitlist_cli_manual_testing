# Course Enrollment and Waitlist Service

A compact Python service for one course offering. It supports enrollment, dropping a course, prerequisite checks, duplicate prevention, and FIFO waitlist promotion. State is held in memory; no third-party packages are required.

## Behavior and assumptions
- Each offering has a fixed, non-negative integer capacity.
- A learner must satisfy every prerequisite specified for the offering.
- A learner can be enrolled or waitlisted only once.
- Learners enroll immediately when seats are available; otherwise eligible learners join the queue.
- The queue is first-in, first-out. Eligibility is checked both when joining and when promotion is attempted.
- An ineligible learner encountered during promotion is removed and skipped so the next eligible learner can be considered.
- Unknown learners are rejected. Dropping a learner who is not enrolled returns a clear result without changing state.

## Files
- `course_waitlist/models.py` — learner and operation result types
- `course_waitlist/service.py` — offering state and service operations
- `tests/test_service.py` — focused automated tests
- `DESIGN_SPEC.md` — service boundary, state invariants, and implementation choices
- `AI_USAGE_RECORD.md` — development prompt, AI contribution summary, review, and test evidence
- `LIMITATIONS.md` — current constraints and possible future improvements

## Run tests
From this directory, run:

```bash
python -m unittest discover -s tests -v
```

## Example

```python
from course_waitlist import CourseOffering, CourseRegistrationService, Learner

offering = CourseOffering(
    "CS101-A", capacity=2, required_prerequisites=frozenset({"INTRO"})
)
service = CourseRegistrationService(offering)
service.register_learner(Learner("student-1", frozenset({"INTRO"})))
print(service.enroll("student-1"))
print(service.snapshot())
```

## Verification
Run the test command above and review the implementation. Tests exercise available capacity, full capacity, duplicate requests, FIFO promotion, prerequisite failures, eligibility changes while waitlisted, unknown learner requests, invalid/repeated drops, and zero capacity.

## Troubleshooting imports

Run commands from the project root (the folder containing `course_waitlist/`):

```bash
python -m unittest discover -s tests -v
```

You can also run the test file directly:

```bash
python tests/test_service.py
```

If your IDE still reports `ModuleNotFoundError`, set its working directory to the project root, or install the project locally from that root:

```bash
python -m pip install -e .
```

## PyCharm on Windows

1. Extract this ZIP.
2. In PyCharm, choose **File → Open** and select the extracted project folder
   `course_waitlist_standalone_fixed` (the folder containing both `course_waitlist`
   and `tests`).
3. Set the working directory in **Run → Edit Configurations** to that project root.
4. Run `tests/test_service.py`, or from the terminal at the project root run:

   ```powershell
   python -m unittest discover -s tests -v
   ```

The test file inserts the project root into `sys.path` before importing the package,
so it can also be run directly by an IDE. Do not open only the `tests` subfolder as
the project root.

## Interactive manual testing (CLI)

To enter your own course and learner data, run from the project root:

```powershell
python main.py
```

The CLI lets you set the course offering ID, capacity, and prerequisite IDs, then add learners and try enrollment, drop, and waitlist promotion. Example:
- Set capacity to `2` and prerequisite to `INTRO`.
- Add learners `alice`, `bob`, `carol`, `dave`, each with completed prerequisite `INTRO`.
- Enroll alice and bob (they take the two seats).
- Enroll carol and dave (they join the waitlist).
- Drop alice; carol should be promoted first, and dave remains waiting.
- Add a learner without `INTRO` and try to enroll them; enrollment should be rejected.

The CLI is a manual demonstration tool. State is held in memory and is cleared when you exit.
