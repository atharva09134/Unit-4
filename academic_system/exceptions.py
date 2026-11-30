"""Custom exception hierarchy."""


class AcademicError(Exception):
    """Base class for all application errors."""


class InvalidMarksError(AcademicError):
    """Marks outside the allowed range or not a number."""


class InvalidAttendanceError(AcademicError):
    """Bad attendance date or status."""


class StudentNotFoundError(AcademicError):
    """No student with the given roll number."""


class DuplicateStudentError(AcademicError):
    """Roll number already registered."""
