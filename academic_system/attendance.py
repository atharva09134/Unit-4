"""Attendance class - keeps day-wise attendance of ONE student."""
from datetime import datetime

from .exceptions import InvalidAttendanceError


class Attendance:
    """Stores {date: 'P' | 'A'} and calculates attendance statistics."""

    VALID_STATUS = ("P", "A")
    REQUIRED_PERCENTAGE = 75

    def __init__(self):
        self.__records = {}          # private: only accessible through methods

    def mark(self, date_text, status):
        """Record 'P' (present) or 'A' (absent) for a date written as YYYY-MM-DD."""
        status = str(status).strip().upper()
        if status not in self.VALID_STATUS:
            raise InvalidAttendanceError(f"Status must be 'P' or 'A', got '{status}'.")
        try:
            date = datetime.strptime(str(date_text).strip(), "%Y-%m-%d").date()
        except ValueError:
            raise InvalidAttendanceError(
                f"Invalid date '{date_text}'. Use the format YYYY-MM-DD.") from None
        self.__records[date.isoformat()] = status

    @property
    def records(self):
        """A copy of the records, so callers cannot change them directly."""
        return dict(self.__records)

    @property
    def total_classes(self):
        return len(self.__records)

    @property
    def classes_attended(self):
        return sum(1 for status in self.__records.values() if status == "P")

    @property
    def percentage(self):
        if self.total_classes == 0:
            return 0.0
        return round(self.classes_attended / self.total_classes * 100, 1)

    def is_eligible(self):
        return self.percentage >= self.REQUIRED_PERCENTAGE

    def __str__(self):
        return f"{self.classes_attended}/{self.total_classes} ({self.percentage}%)"
