"""Interactive CLI demo for the course waitlist service."""
from course_waitlist import CourseOffering, CourseRegistrationService, Learner


def parse_csv_set(raw: str) -> frozenset[str]:
    return frozenset(item.strip() for item in raw.split(",") if item.strip())


def main() -> None:
    print("=== Course Enrollment & FIFO Waitlist Demo ===")
    offering_id = input("Course offering ID [CS101-A]: ").strip() or "CS101-A"

    while True:
        try:
            capacity = int(input("Course capacity [2]: ").strip() or "2")
            if capacity < 0:
                print("Capacity must be zero or greater.")
                continue
            break
        except ValueError:
            print("Please enter a whole number.")

    prerequisites = parse_csv_set(
        input("Required prerequisites, comma-separated [INTRO]: ").strip() or "INTRO"
    )
    offering = CourseOffering(offering_id, capacity, prerequisites)
    service = CourseRegistrationService(offering)

    print("\nRegister learner records first. Completed prerequisite IDs are comma-separated.")
    print("Example learner ID: alice | Completed prerequisites: INTRO")
    print("You can add learners later using menu option 1.")

    while True:
        print("\n--- Menu ---")
        print("1. Add / update learner")
        print("2. Enroll learner")
        print("3. Drop enrolled learner")
        print("4. View enrollment and waitlist")
        print("5. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            learner_id = input("Learner ID: ").strip()
            if not learner_id:
                print("Learner ID cannot be blank.")
                continue
            completed = parse_csv_set(input("Completed prerequisites (comma-separated): "))
            try:
                service.register_learner(Learner(learner_id, completed))
                print(f"Learner '{learner_id}' saved.")
            except ValueError as exc:
                print(f"Invalid learner: {exc}")

        elif choice == "2":
            learner_id = input("Learner ID to enroll: ").strip()
            result = service.enroll(learner_id)
            print(f"Result: {result.status.value} — {result.message}")
            if result.position is not None:
                print(f"Waitlist position: {result.position}")

        elif choice == "3":
            learner_id = input("Learner ID to drop: ").strip()
            result = service.drop(learner_id)
            print(f"Result: {result.status.value} — {result.message}")
            if result.promoted_learner_id:
                print(f"Promoted learner: {result.promoted_learner_id}")

        elif choice == "4":
            state = service.snapshot()
            print(f"Offering: {state['offering_id']}")
            print(f"Capacity: {state['capacity']}")
            print(f"Enrolled ({len(state['enrolled'])}): {state['enrolled']}")
            print(f"Waitlist ({len(state['waitlist'])}): {state['waitlist']}")

        elif choice == "5":
            print("Exiting demo. In-memory state will not be saved.")
            break

        else:
            print("Invalid choice. Select 1 through 5.")


if __name__ == "__main__":
    main()
