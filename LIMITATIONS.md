# Limitations and Follow-up Risks

- State is in memory and is lost when the process exits.
- The lock coordinates only threads using this service instance; it does not protect multiple processes or replicas.
- There is no durable transaction log, persistence, or recovery mechanism.
- There is no authentication, authorization, API layer, audit trail, notification, or user interface.
- Prerequisites are simple identifiers and do not represent equivalencies or complex rules.
- Waitlist cancellation, expiry, reservation windows, and notifications are not modeled.
- Eligibility changes are checked when promotion occurs, not proactively tracked.
- A production system should add durable storage, database constraints, transaction/concurrency tests, and operational monitoring.
