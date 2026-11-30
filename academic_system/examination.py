"""Examination class - enters marks and computes class-level statistics."""
from .exceptions import InvalidMarksError


class Examination:
    """One examination covering a set of subjects."""

    def __init__(self, name, subjects):
        self.name = name
        self.subjects = {subject.code: subject for subject in subjects}

    def enter_marks(self, student, subject_code, marks):
        """Validate against the subject's maximum and store on the student."""
        code = subject_code.strip().upper()
        if code not in self.subjects:
            raise InvalidMarksError(
                f"Unknown subject '{subject_code}'. Valid codes: {', '.join(self.subjects)}")
        student.set_marks(code, marks, self.subjects[code].max_marks)

    def class_average(self, students):
        averages = [s.calculate_average() for s in students if s.marks]
        return round(sum(averages) / len(averages), 2) if averages else 0.0

    def subject_average(self, students, subject_code):
        code = subject_code.upper()
        values = [s.marks[code] for s in students if code in s.marks]
        return round(sum(values) / len(values), 2) if values else 0.0

    def topper(self, students):
        graded = [s for s in students if s.marks]
        return max(graded, key=lambda s: s.calculate_average()) if graded else None
