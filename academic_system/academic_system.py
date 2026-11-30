"""AcademicSystem - the controller class that manages students, marks, attendance and files."""
import csv
import re
from datetime import datetime
from pathlib import Path

from .examination import Examination
from .exceptions import AcademicError, DuplicateStudentError, StudentNotFoundError
from .student import PostgraduateStudent, UndergraduateStudent
from .subject import Subject

BASE_DIR = Path(__file__).resolve().parent.parent
ROLL_PATTERN = re.compile(r"^[A-Z]{2,4}\d{2,4}$")
STUDENT_TYPES = {"UG": UndergraduateStudent, "PG": PostgraduateStudent}

DEFAULT_SUBJECTS = [
    Subject("MA101", "Mathematics"), Subject("PH101", "Physics"),
    Subject("CS101", "Programming"), Subject("EN101", "English"),
    Subject("CS102", "Data Structures"),
]


class AcademicSystem:
    """Facade over Student, Subject, Attendance and Examination objects."""

    def __init__(self, data_dir=None, report_dir=None):
        self.data_dir = Path(data_dir) if data_dir else BASE_DIR / "data"
        self.report_dir = Path(report_dir) if report_dir else BASE_DIR / "reports"
        self.subjects = {s.code: s for s in DEFAULT_SUBJECTS}
        self.examination = Examination("Semester Examination", DEFAULT_SUBJECTS)
        self._students = {}
        self.load_warnings = []

    # ============================================================
    # Student management
    # ============================================================
    @staticmethod
    def _clean_roll(roll_number):
        roll = str(roll_number).strip().upper()
        if not ROLL_PATTERN.match(roll):
            raise ValueError(f"Invalid roll number '{roll_number}'. Example: CS101")
        return roll

    def add_student(self, roll_number, name, department, semester, level="UG"):
        roll = self._clean_roll(roll_number)
        if roll in self._students:
            raise DuplicateStudentError(f"Roll number {roll} already exists.")
        level = str(level).strip().upper()
        if level not in STUDENT_TYPES:
            raise ValueError("Level must be 'UG' or 'PG'.")
        student = STUDENT_TYPES[level](roll, name, department, semester)
        self._students[roll] = student
        return student

    def search_student(self, roll_number):
        roll = self._clean_roll(roll_number)
        try:
            return self._students[roll]
        except KeyError:
            raise StudentNotFoundError(f"No student found with roll number {roll}.") from None

    def find_by_name(self, text):
        text = text.strip().lower()
        return [s for s in self._students.values() if text and text in s.name.lower()]

    def update_student(self, roll_number, name=None, department=None, semester=None):
        student = self.search_student(roll_number)
        if name:
            student.name = name                      # property setters validate
        if department:
            student.department = department.strip().upper()
        if semester:
            student.semester = semester
        return student

    def delete_student(self, roll_number):
        student = self.search_student(roll_number)
        return self._students.pop(student.roll_number)

    def all_students(self):
        return [self._students[r] for r in sorted(self._students)]

    # ============================================================
    # Marks and attendance
    # ============================================================
    def enter_marks(self, roll_number, subject_code, marks):
        student = self.search_student(roll_number)
        self.examination.enter_marks(student, subject_code, marks)
        return student

    def record_attendance(self, roll_number, date_text, status):
        student = self.search_student(roll_number)
        student.attendance.mark(date_text, status)
        return student

    # ============================================================
    # Reports
    # ============================================================
    def display_report(self, roll_number):
        return self.search_student(roll_number).display_report(self.subjects)

    def save_report(self, roll_number):
        student = self.search_student(roll_number)
        self.report_dir.mkdir(parents=True, exist_ok=True)
        path = self.report_dir / f"{student.roll_number}_report.txt"
        path.write_text(student.display_report(self.subjects) + "\n", encoding="utf-8")
        return path

    def class_summary(self):
        students = self.all_students()
        if not students:
            return "No students available."
        topper = self.examination.topper(students)
        lines = ["CLASS SUMMARY", "=" * 56,
                 f"Total students : {len(students)}",
                 f"Class average  : {self.examination.class_average(students)}",
                 f"Topper         : {topper.name if topper else 'n/a'}",
                 "", "Subject averages:"]
        for code, subject in self.subjects.items():
            lines.append(f"  {subject.name:<18}: {self.examination.subject_average(students, code)}")
        lines += ["", "Students (polymorphic grading):"]
        for s in students:               # same call, different behaviour per subclass
            lines.append(f"  {s.roll_number:<7}{s.LEVEL:<14}{s.name:<18}"
                         f"{s.calculate_average():>6}  {s.calculate_grade()}")
        return "\n".join(lines)

    def attendance_report(self):
        students = self.all_students()
        if not students:
            return "No students available."
        lines = ["ATTENDANCE REPORT", "=" * 56]
        for s in students:
            status = "Eligible" if s.attendance.is_eligible() else "Shortage"
            lines.append(f"  {s.roll_number:<7}{s.name:<18}{str(s.attendance):<18}{status}")
        return "\n".join(lines)

    # ============================================================
    # File handling (CSV + text)
    # ============================================================
    @property
    def _files(self):
        return {"students": self.data_dir / "students.csv",
                "marks": self.data_dir / "marks.csv",
                "attendance": self.data_dir / "attendance.csv"}

    def log(self, action, details=""):
        """Append one line to the text activity log."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.data_dir / "activity_log.txt", "a", encoding="utf-8") as f:
            f.write(f"{stamp} | {action:<14} | {details}\n")

    def save(self):
        """Write students, marks and attendance to three CSV files."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        files = self._files
        students = self.all_students()
        with open(files["students"], "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["roll_number", "name", "department", "semester", "level"])
            for s in students:
                level = "PG" if isinstance(s, PostgraduateStudent) else "UG"
                writer.writerow([s.roll_number, s.name, s.department, s.semester, level])
        with open(files["marks"], "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["roll_number", "subject_code", "marks"])
            for s in students:
                for code, mark in sorted(s.marks.items()):
                    writer.writerow([s.roll_number, code, mark])
        with open(files["attendance"], "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["roll_number", "date", "status"])
            for s in students:
                for date, status in sorted(s.attendance.records.items()):
                    writer.writerow([s.roll_number, date, status])

    def load(self):
        """Read the CSV files. Missing files are fine; bad rows are skipped with a warning."""
        self._students = {}
        self.load_warnings = []
        files = self._files

        def read_rows(path):
            try:
                with open(path, newline="", encoding="utf-8") as f:
                    yield from enumerate(csv.DictReader(f), start=2)
            except FileNotFoundError:
                self.load_warnings.append(f"{path.name} not found - starting empty.")

        for line, row in read_rows(files["students"]):
            try:
                self.add_student(row["roll_number"], row["name"], row["department"],
                                 row["semester"], row["level"])
            except (KeyError, ValueError, AcademicError) as error:
                self.load_warnings.append(f"students.csv line {line}: {error}")
        for line, row in read_rows(files["marks"]):
            try:
                self.enter_marks(row["roll_number"], row["subject_code"], row["marks"])
            except (KeyError, ValueError, AcademicError) as error:
                self.load_warnings.append(f"marks.csv line {line}: {error}")
        for line, row in read_rows(files["attendance"]):
            try:
                self.record_attendance(row["roll_number"], row["date"], row["status"])
            except (KeyError, ValueError, AcademicError) as error:
                self.load_warnings.append(f"attendance.csv line {line}: {error}")
        return self.load_warnings
