# Design Specification

## Service boundary
`CourseRegistrationService` manages a single `CourseOffering`. Its operations are `register_learner`, `enroll`, `drop`, and `snapshot`. Typed result objects report status and a readable message, with queue position or promoted learner ID when applicable.

## Data model
- `CourseOffering`: identifier, capacity, prerequisite IDs, ordered enrolled learner IDs, ordered waitlist IDs, and learner records.
- `Learner`: identifier and completed prerequisite IDs.
- `EnrollmentResult` and `DropResult`: operation status and explanatory details.

## Enrollment and drop flow
Enrollment checks that the learner exists, is not already enrolled or queued, and meets prerequisites. If a seat is available, the learner is enrolled; otherwise they are appended to the waitlist. A valid drop removes the enrolled learner and triggers a scan from the head of the queue. The first eligible candidate is promoted.

## Waitlist policy
The queue is FIFO. Eligibility is checked when a learner requests enrollment and checked again at promotion. Candidates who are unknown or no longer eligible are removed and skipped. This policy prevents an ineligible candidate from blocking later eligible learners.

## State invariants
- Enrolled count never exceeds capacity.
- IDs are unique within enrollment and waitlist lists.
- A learner cannot be enrolled and waitlisted simultaneously.
- Service operations do not enroll or promote ineligible learners.
- Duplicate requests do not create additional entries.
- Invalid or repeated drops do not mutate state.

## Concurrency and persistence
Public state-changing operations use a `threading.RLock`, making each operation atomic within this service instance and Python process. This does not coordinate multiple processes and the state is not durable. A production implementation should use database transactions, appropriate locks, uniqueness constraints, and durable queue ordering.

## Tradeoffs
Prerequisites are simple identifiers rather than a complex rules graph. The service models one offering and returns domain-level results rather than HTTP responses. Frontend, catalog, identity, payment, notification, and deployment concerns are outside this implementation.
