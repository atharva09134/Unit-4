"""Person (abstract), Student and its subclasses.

OOP concepts demonstrated here
  Abstraction   : Person is an abstract base class with an abstract method
  Encapsulation : private marks dictionary + properties with validation
  Inheritance   : Student -> UndergraduateStudent / PostgraduateStudent
  Polymorphism  : subclasses override calculate_grade(), pass_mark and display_report()
"""
from abc import ABC, abstractmethod

from .attendance import Attendance
from .exceptions import InvalidMarksError


class Person(ABC):
    """Abstract base class: anything that has a name and can describe itself."""

    def __init__(self, name):
        self.name = name                       # uses the property setter below

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        cleaned = " ".join(str(value).split())
        if cleaned == "" or not cleaned.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters and spaces.")
        self._name = cleaned.title()

    @abstractmethod
    def describe(self):
        """Every kind of person must describe itself."""


class Student(Person):
    """A student with marks and attendance."""

    LEVEL = "Student"
    PASS_MARK = 40          # class attributes - overridden by subclasses

    def __init__(self, roll_number, name, department, semester):
        super().__init__(name)
        self.roll_number = str(roll_number).strip().upper()
        self.department = str(department).strip().upper()
        self.semester = semester
        self.__marks = {}                   # private: {subject_code: marks}
        self.attendance = Attendance()      # composition: a Student HAS an Attendance

    # ---------------- encapsulation ----------------
    @property
    def semester(self):
        return self._semester

    @semester.setter
    def semester(self, value):
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValueError("Semester must be a whole number.") from None
        if not 1 <= value <= 8:
            raise ValueError("Semester must be between 1 and 8.")
        self._semester = value

    @property
    def marks(self):
        return dict(self.__marks)           # copy - the original stays protected

    def set_marks(self, subject_code, marks, max_marks=100):
        """Validate and store marks for one subject."""
        try:
            value = float(marks)
        except (TypeError, ValueError):
            raise InvalidMarksError(f"Marks must be a number, got '{marks}'.") from None
        if not 0 <= value <= max_marks:
            raise InvalidMarksError(f"Marks must be between 0 and {max_marks}, got {value:g}.")
        self.__marks[subject_code.upper()] = int(value) if value.is_integer() else round(value, 2)

    # ---------------- calculations ----------------
    def calculate_average(self):
        if not self.__marks:
            return 0.0
        return round(sum(self.__marks.values()) / len(self.__marks), 2)

    def calculate_grade(self):
        avg = self.calculate_average()
        for limit, grade in ((90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")):
            if avg >= limit:
                return grade
        return "F"

    def has_passed(self):
        """Passed when the student has marks and every subject is at least PASS_MARK."""
        return bool(self.__marks) and all(m >= self.PASS_MARK for m in self.__marks.values())

    # ---------------- behaviour ----------------
    def describe(self):
        return f"{self.LEVEL} {self.name} ({self.roll_number}) - {self.department}, Semester {self.semester}"

    def display_report(self, subjects=None):
        """Return a report card string. `subjects` maps code -> Subject for nice names."""
        subjects = subjects or {}
        lines = ["=" * 50, f"  REPORT CARD - {self.LEVEL}", "=" * 50,
                 f"Roll Number : {self.roll_number}",
                 f"Name        : {self.name}",
                 f"Department  : {self.department}   Semester: {self.semester}",
                 "-" * 50]
        if self.__marks:
            for code, mark in sorted(self.__marks.items()):
                label = subjects[code].name if code in subjects else code
                lines.append(f"  {label:<24}{mark:>8}")
            lines += ["-" * 50,
                      f"Average     : {self.calculate_average()}",
                      f"Grade       : {self.calculate_grade()}",
                      f"Result      : {'PASS' if self.has_passed() else 'FAIL'} "
                      f"(minimum {self.PASS_MARK} in each subject)"]
        else:
            lines.append("  No marks entered yet.")
        lines += ["-" * 50,
                  f"Attendance  : {self.attendance} - "
                  f"{'Eligible' if self.attendance.is_eligible() else 'Shortage'}",
                  "=" * 50]
        return "\n".join(lines)

    def __str__(self):
        return self.describe()

    def __repr__(self):
        return f"{type(self).__name__}({self.roll_number!r}, {self.name!r})"

    def __eq__(self, other):
        return isinstance(other, Student) and self.roll_number == other.roll_number

    def __hash__(self):
        return hash(self.roll_number)


class UndergraduateStudent(Student):
    """Bachelor's student - pass mark 40, standard grading scale."""
    LEVEL = "Undergraduate"
    PASS_MARK = 40


class PostgraduateStudent(Student):
    """Master's student - higher pass mark and a stricter grading scale (polymorphism)."""
    LEVEL = "Postgraduate"
    PASS_MARK = 50

    def calculate_grade(self):                      # method overriding
        avg = self.calculate_average()
        for limit, grade in ((95, "A+"), (85, "A"), (75, "B"), (65, "C"), (55, "D")):
            if avg >= limit:
                return grade
        return "F"

    def describe(self):
        return super().describe() + " [Research track]"
