"""Subject class."""


class Subject:
    """A subject taught in the course (code, name, maximum marks, credits)."""

    def __init__(self, code, name, max_marks=100, credits=3):
        self.code = code.strip().upper()
        self.name = name.strip().title()
        self.max_marks = max_marks
        self.credits = credits

    def __str__(self):
        return f"{self.code} - {self.name} (max {self.max_marks}, {self.credits} credits)"

    def __repr__(self):
        return f"Subject({self.code!r}, {self.name!r})"
