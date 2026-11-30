"""
Student Academic Management System - Object-Oriented Version
Unit 4: Object-Oriented Software Development

Run:  python main.py
"""
from academic_system import AcademicError, AcademicSystem

MENU = """
============ MAIN MENU ============
 1. Add student
 2. Search student
 3. Update student
 4. Delete student
 5. Enter marks
 6. Record attendance
 7. Display all students
 8. Generate report card
 9. Class summary
10. Attendance report
 0. Save and exit
"""


def ask(prompt):
    return input(prompt).strip()


def handle(choice, system):
    if choice == "1":
        student = system.add_student(ask("Roll number: "), ask("Name: "), ask("Department: "),
                                     ask("Semester (1-8): "), ask("Level (UG/PG): "))
        system.log("ADD", student.roll_number)
        print(f"Added: {student}")
    elif choice == "2":
        query = ask("Roll number or part of a name: ")
        try:
            matches = [system.search_student(query)]
        except (AcademicError, ValueError):
            matches = system.find_by_name(query)
        print("\n".join(str(s) for s in matches) if matches else "No matching student found.")
    elif choice == "3":
        roll = ask("Roll number: ")
        system.search_student(roll)
        system.update_student(roll, ask("New name (Enter to skip): "),
                              ask("New department (Enter to skip): "),
                              ask("New semester (Enter to skip): "))
        system.log("UPDATE", roll.upper())
        print("Record updated.")
    elif choice == "4":
        roll = ask("Roll number: ")
        student = system.search_student(roll)
        if ask(f"Delete {student.name}? (yes/no): ").lower() == "yes":
            system.delete_student(roll)
            system.log("DELETE", student.roll_number)
            print("Record deleted.")
    elif choice == "5":
        roll = ask("Roll number: ")
        system.search_student(roll)
        for code, subject in system.subjects.items():
            print(f"  {code}: {subject.name}")
        code = ask("Subject code: ")
        system.enter_marks(roll, code, ask("Marks: "))
        system.log("MARKS", f"{roll.upper()} {code.upper()}")
        print("Marks saved.")
    elif choice == "6":
        roll = ask("Roll number: ")
        system.record_attendance(roll, ask("Date (YYYY-MM-DD): "), ask("Status (P/A): "))
        system.log("ATTENDANCE", roll.upper())
        print("Attendance recorded.")
    elif choice == "7":
        students = system.all_students()
        print("\n".join(s.describe() for s in students) if students else "No records available.")
    elif choice == "8":
        roll = ask("Roll number: ")
        print(system.display_report(roll))
        print(f"Saved to {system.save_report(roll)}")
    elif choice == "9":
        print(system.class_summary())
    elif choice == "10":
        print(system.attendance_report())
    else:
        print("Invalid choice. Please enter a number from the menu.")


def main():
    system = AcademicSystem()
    for warning in system.load():
        print(f"[warning] {warning}")
    print("=" * 56)
    print("  STUDENT ACADEMIC MANAGEMENT SYSTEM  (OOP v4.0)")
    print(f"  {len(system.all_students())} student(s) loaded")
    print("=" * 56)

    while True:
        print(MENU)
        try:
            choice = ask("Enter choice: ")
            if choice == "0":
                break
            handle(choice, system)
            if choice in {"1", "3", "4", "5", "6"}:
                system.save()
        except AcademicError as error:
            print(f"[error] {error}")
        except ValueError as error:
            print(f"[invalid input] {error}")
        except OSError as error:
            print(f"[file error] {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed. Saving and exiting.")
            break
    try:
        system.save()
        print("Data saved. Goodbye!")
    except OSError as error:
        print(f"[file error] Could not save data: {error}")


if __name__ == "__main__":
    main()
