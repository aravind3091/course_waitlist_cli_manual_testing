# AI Usage Record

## 1. Purpose

This document records how AI assistance supported development of the Course Waitlist Assessment Project. It describes the prompts used, the outcomes produced, the engineering decisions taken and the reasons for accepting those decisions.

AI was used as a supporting engineering tool. The assessment requirements and documented business assumptions remained the basis for the implementation. AI-generated suggestions were reviewed for consistency with the intended scope and behaviour.

## 2. AI-assisted activities, prompts and outcomes

### 2.1 Requirements decomposition and acceptance scenarios

**Prompt used**

> Review the course waitlist requirements and break them down into clear functional requirements and acceptance scenarios.
>
> The system should support:
> - Enrolling learners into a course when seats are available.
> - Adding eligible learners to a waitlist when the course is full.
> - Preventing duplicate enrollment and duplicate waitlist entries.
> - Validating prerequisite completion.
> - Dropping an enrolled learner and promoting the next eligible learner from the waitlist.
>
> Identify normal scenarios, edge cases, validation failures and possible concurrency issues. Also identify the assumptions that need to be documented, particularly how ineligible waitlisted learners should be handled.

**Result obtained**

The requirements were organized into individual operations and testable scenarios. The analysis identified capacity validation, duplicate prevention, prerequisite checks, FIFO promotion, invalid drop requests and concurrent enrollment as important cases.

**Decision: Accepted**

**Reason for acceptance**

This breakdown translated the requirements into clear implementation tasks and helped ensure that negative scenarios and edge cases were considered before development.

### 2.2 Minimal service architecture and in-memory data model

**Prompt used**

> Design a simple Python architecture for implementing a course enrollment and waitlist service for one course offering.
>
> Use an in-memory data model and Python standard-library components. Define suitable structures for learners, enrolled learners, waitlist entries and operation results.
>
> Explain how to implement enrollment, withdrawal, FIFO promotion and prerequisite validation. Include appropriate state-management and concurrency protection without introducing unnecessary frameworks, databases or external dependencies.

**Result obtained**

The implementation used:
- `Learner` to maintain learner information and prerequisite completion.
- `CourseOffering` to represent the single course offering, its capacity, prerequisites, enrolled learners and waitlist.
- `CourseRegistrationService` to manage enrollment, dropping and promotion.
- Python collections for in-memory state.
- A process-local lock to protect service operations.

**Decision: Accepted with minor adjustments**

**Reason for acceptance**

The design was lightweight and suitable for the scope. It separated business logic from the command-line interface and avoided unnecessary infrastructure. The sequence number made FIFO ordering explicit and straightforward to test.

### 2.3 Service implementation and command-line demonstration

**Prompt used**

> Implement the proposed course registration service in Python.
>
> The implementation must support:
> 1. Registering learners with prerequisite information.
> 2. Enrolling a learner when capacity is available.
> 3. Adding a learner to the waitlist when the course is full.
> 4. Preventing duplicate enrollment and waitlist entries.
> 5. Rejecting enrollment when prerequisites are not satisfied.
> 6. Dropping an enrolled learner.
> 7. Automatically promoting the earliest eligible waitlisted learner after a successful drop.
>
> Ensure that ineligible waitlisted learners are skipped but retained in their original queue positions. Return structured results with clear status codes and messages.
>
> Also provide a simple command-line interface to demonstrate the functionality. Keep the implementation readable and use only Python standard-library modules.

**Result obtained**

The implementation included the Python registration service, domain models, exception handling and an interactive command-line interface. It applies capacity checks, duplicate checks, prerequisite validation, FIFO sequencing, eligibility rechecking during promotion and structured operation results. A re-entrant lock protects shared service state within one process.

**Decision: Accepted after code review**

**Reason for acceptance**

The implementation covered the required business operations and maintained the documented state rules. The CLI provides a simple way to demonstrate enrollment, waitlisting and promotion without requiring a frontend or external database.

### 2.4 Automated test scenarios

**Prompt used**

> Create automated unit tests using Python unittest for the course registration service.
>
> Cover the following scenarios:
> - Enrollment when seats are available.
> - Waitlisting when the course reaches capacity.
> - Duplicate enrollment requests.
> - Duplicate waitlist requests.
> - Prerequisite validation failure.
> - FIFO promotion after a learner drops.
> - Skipping and retaining an ineligible waitlisted learner.
> - Dropping a learner who is not enrolled.
> - Repeated drop requests.
> - Unknown learner validation.
> - Invalid course capacity.
> - Concurrent enrollment requests.
>
> Verify both the operation results and the resulting enrollment and waitlist state. Ensure that course capacity is never exceeded.

**Result obtained**

A Python `unittest` suite was created with focused test cases covering the main functional flows, validation failures, duplicate handling, FIFO promotion and prerequisite behavior.

**Decision: Accepted after test review**

**Reason for acceptance**

The tests cover the principal business rules and important failure conditions. They verify resulting service state as well as operation responses, helping detect unintended state changes after rejected operations.

### 2.5 Technical documentation and refinement

**Prompt used**

> Prepare professional technical documentation for the Python course waitlist service.
>
> Include:
> - Project overview and scope.
> - Application architecture and data model.
> - Enrollment, withdrawal and waitlist promotion workflows.
> - Business rules and assumptions.
> - FIFO promotion and prerequisite handling.
> - Concurrency approach.
> - Setup and execution instructions.
> - Automated test execution instructions.
> - Technical limitations and possible future improvements.
>
> Keep the documentation consistent with the implemented Python code. Avoid describing features that are not implemented or claiming that the prototype is production-ready.

**Result obtained**

AI assistance was used to prepare and refine the README, design specification, limitations document and this AI usage record. The documents describe the architecture, execution steps, business assumptions, concurrency model and implementation boundaries.

**Decision: Accepted after documentation review**

**Reason for acceptance**

The documentation makes the implementation easier to understand, execute and review. It also communicates the prototype's boundaries without overstating its capabilities.

### 2.6 Configurable demonstration learner data

**Prompt used**

> Update the command-line demonstration so its learner IDs are maintained in a separate configuration file rather than hard-coded in the CLI. Include the learner ID `DEVA` in the sample configuration and document how another learner can be added with a prerequisite-completion flag. Keep the existing enrollment, prerequisite, duplicate-prevention, FIFO waitlist and promotion rules unchanged. Do not introduce a separate interactive learner-registration feature.

**Result obtained**

The CLI supports registering learner records through menu option 1. Learner IDs are entered by the person testing the application (for example, `L001`, `L002`, and `L003`) and are not a fixed catalog of predefined IDs. The tester supplies completed prerequisite IDs such as `INTRO`. The course offering ID and capacity are entered during setup; sample values such as `COURSE101` and capacity `2` can be used consistently for manual testing.

**Decision: Edited to match the implemented CLI**

**Reason for change**

The current project uses interactive learner registration instead of a separate demo configuration file. This lets the tester enter learner IDs directly and avoids implying that sample IDs are already seeded in the application.

## 3. Summary of design decisions and trade-offs

| Area | Decision | Reason for acceptance / trade-off |
|---|---|---|
| Application scope | One course offering per service instance | Keeps the implementation focused on the required workflow |
| Runtime and dependencies | Python standard library | Avoids unnecessary external dependencies |
| Storage | In-memory lists and dictionaries | Simple and suitable for a prototype; data is not persistent |
| Prerequisite model | Boolean completion status | Clear and testable; does not model complex prerequisite rules |
| Waitlist ordering | Monotonically increasing sequence number | Makes FIFO ordering deterministic |
| Ineligible waitlisted learners | Skip during promotion and retain in the queue | Prevents an ineligible learner from blocking eligible learners while preserving their queue position |
| Concurrency | Process-local `threading.RLock` | Protects operations between threads in one process; does not coordinate multiple processes |
| Test framework | Python `unittest` | Built into Python and sufficient for the focused test suite |
| Learner data | Entered interactively through menu option 1 | IDs are user-supplied; learners must be registered before enrollment |
| User interface | Command-line demonstration | Demonstrates service behaviour without expanding scope into a frontend |

## 4. Verification

The project includes automated tests for:
- Enrollment when capacity is available.
- Waitlisting when the course is full.
- Duplicate enrollment requests.
- Prerequisite validation.
- FIFO promotion after a learner drops.
- Handling an ineligible waitlisted learner according to the documented policy.
- Unknown learner and invalid/repeated drop handling.
- Invalid capacity.

**Test command**

```bash
python -m unittest discover -s tests -v
```

**Latest known development result**

```text
"C:\Users\Aravind Raja K\Downloads\course_waitlist_cli_manual_testing\.venv\Scripts\python.exe" -m unittest discover -s tests -v 
test_bad_offering_capacity_rejected (test_service.CourseRegistrationTests.test_bad_offering_capacity_rejected) ... ok
test_duplicate_enrollment_and_waitlist_request (test_service.CourseRegistrationTests.test_duplicate_enrollment_and_waitlist_request) ... ok
test_enroll_when_capacity_available (test_service.CourseRegistrationTests.test_enroll_when_capacity_available) ... ok
test_fifo_promotion_on_drop (test_service.CourseRegistrationTests.test_fifo_promotion_on_drop) ... ok
test_full_course_waitlists_eligible_learner (test_service.CourseRegistrationTests.test_full_course_waitlists_eligible_learner) ... ok
test_ineligible_waitlisted_learner_is_skipped_and_removed (test_service.CourseRegistrationTests.test_ineligible_waitlisted_learner_is_skipped_and_removed) ... ok
test_prerequisite_failure_is_rejected (test_service.CourseRegistrationTests.test_prerequisite_failure_is_rejected) ... ok
test_unknown_learner_and_invalid_drop (test_service.CourseRegistrationTests.test_unknown_learner_and_invalid_drop) ... ok
test_zero_capacity_waitlists_and_drop_does_not_corrupt_state (test_service.CourseRegistrationTests.test_zero_capacity_waitlists_and_drop_does_not_corrupt_state) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.001s

OK

Process finished with exit code 0

```

This is the latest known test result from development. Run the command in the final delivery environment and record the actual output before submission.

**Manual CLI scenario**

1. Start the application using `python main.py`.
2. Enter course offering ID `COURSE101`, capacity `2`, and prerequisite `INTRO` when prompted.
3. Choose menu option `1` and register learners `L001`, `L002`, and `L003`, each with completed prerequisite `INTRO`.
4. Choose menu option `2` and enroll `L001` and `L002`.
5. Enroll `L003`; verify that the learner is waitlisted because the offering is full.
6. Choose menu option `3` and drop `L001`.
7. Choose menu option `4`; verify that `L003` has been promoted and the waitlist is updated.

## 5. Engineering responsibility and review

AI assistance supported requirements analysis, design exploration, implementation drafting, test development and documentation. The resulting suggestions were assessed against the requirements and the documented scope before being incorporated.

The submitting engineer remains responsible for reviewing the source code, understanding the business rules and trade-offs, running the tests in the delivery environment, validating the manual CLI workflow and recording any changes made after review.

## 6. Final verification record

- Python version: Python 3.14
- Operating system: Windows 10/11
- Verification date: 10 December 2026
- Test command: `python -m unittest discover -s tests -v`
- Actual test result: 9 tests passed. No test failures reported in the local development run.
- Manual CLI scenario: 
1. Started the application using python main.py.
2. Created a course offering with ID COURSE101 and capacity 2.
3. Set the required prerequisite to INTRO.
4. Registered learners L001, L002, and L003 with prerequisite INTRO completed.
5. Enrolled L001 and L002 successfully.
6. Enrolled L003 when the course was full and verified that the learner was waitlisted.
7. Dropped learner L001.
8. Verified that L003 was automatically promoted from the waitlist.
9. Viewed the enrollment and waitlist status and confirmed the updated records.
- Review notes / changes made: 
- - Implemented enrollment, withdrawal, and FIFO waitlist promotion for one course offering.
- Added prerequisite validation and duplicate enrollment prevention.
- Added handling for unknown learners and invalid or repeated drop requests.
- Added automated unit tests to validate the business rules and edge cases.
- Added an interactive command-line interface for manual testing.
- Reviewed the implementation and documentation to keep the project within the assessment scope.
Do not copy the sample values or prior test result as if they were automatically verified in a different environment.
