"""Student Academic Management System - Object-Oriented version (Unit 4)."""
from .academic_system import AcademicSystem
from .attendance import Attendance
from .examination import Examination
from .exceptions import (AcademicError, DuplicateStudentError, InvalidAttendanceError,
                         InvalidMarksError, StudentNotFoundError)
from .student import Person, PostgraduateStudent, Student, UndergraduateStudent
from .subject import Subject

__all__ = ["AcademicSystem", "Attendance", "Examination", "Person", "Student",
           "UndergraduateStudent", "PostgraduateStudent", "Subject", "AcademicError",
           "DuplicateStudentError", "InvalidAttendanceError", "InvalidMarksError",
           "StudentNotFoundError"]
