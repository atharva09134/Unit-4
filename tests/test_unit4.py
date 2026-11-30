"""Functional, exception and OOP-concept tests for Unit 4.

Run from the unit4 folder:  python -m unittest discover -s tests -t . -v
"""
import tempfile
import unittest
from pathlib import Path

from academic_system import (AcademicSystem, Attendance, DuplicateStudentError, Examination,
                             InvalidAttendanceError, InvalidMarksError, Person,
                             PostgraduateStudent, StudentNotFoundError, Subject,
                             UndergraduateStudent)


class TestOOPConcepts(unittest.TestCase):
    def test_abstraction(self):
        with self.assertRaises(TypeError):
            Person("Someone")                       # abstract class cannot be instantiated

    def test_inheritance(self):
        ug = UndergraduateStudent("CS101", "asha rao", "cse", 3)
        pg = PostgraduateStudent("CS501", "vikram joshi", "cse", 2)
        self.assertIsInstance(ug, Person)
        self.assertEqual((ug.name, ug.department), ("Asha Rao", "CSE"))
        self.assertEqual((ug.PASS_MARK, pg.PASS_MARK), (40, 50))

    def test_polymorphism_grading(self):
        ug = UndergraduateStudent("CS101", "Asha Rao", "CSE", 3)
        pg = PostgraduateStudent("CS501", "Vikram Joshi", "CSE", 2)
        for student in (ug, pg):
            student.set_marks("MA101", 80)
            student.set_marks("PH101", 80)
        self.assertEqual(ug.calculate_grade(), "A")      # 80 is an A for undergraduates
        self.assertEqual(pg.calculate_grade(), "B")      # but only a B for postgraduates
        self.assertIn("[Research track]", pg.describe())

    def test_encapsulation(self):
        s = UndergraduateStudent("CS101", "Asha Rao", "CSE", 3)
        s.set_marks("MA101", 70)
        s.marks["MA101"] = 100                           # modifies a COPY only
        self.assertEqual(s.marks["MA101"], 70)
        with self.assertRaises(AttributeError):
            s.__marks                                    # name-mangled, not directly reachable
        with self.assertRaises(ValueError):
            s.semester = 12
        with self.assertRaises(ValueError):
            s.name = "R2D2"

    def test_equality(self):
        a = UndergraduateStudent("CS101", "Asha Rao", "CSE", 3)
        b = UndergraduateStudent("cs101", "Someone Else", "ECE", 1)
        self.assertEqual(a, b)
        self.assertEqual(len({a, b}), 1)


class TestStudentAndAttendance(unittest.TestCase):
    def test_marks_validation_and_average(self):
        s = UndergraduateStudent("CS101", "Asha Rao", "CSE", 3)
        self.assertEqual(s.calculate_average(), 0.0)
        self.assertFalse(s.has_passed())
        s.set_marks("MA101", 100)
        s.set_marks("PH101", "50")
        self.assertEqual(s.calculate_average(), 75.0)
        for bad in (-1, 101, "abc", None):
            with self.assertRaises(InvalidMarksError):
                s.set_marks("MA101", bad)
        self.assertEqual(s.marks["MA101"], 100)

    def test_pass_fail_boundary(self):
        ug = UndergraduateStudent("CS101", "Asha Rao", "CSE", 3)
        ug.set_marks("MA101", 40)
        self.assertTrue(ug.has_passed())
        ug.set_marks("PH101", 39)
        self.assertFalse(ug.has_passed())

    def test_attendance(self):
        a = Attendance()
        for day, status in (("2026-11-02", "P"), ("2026-11-03", "P"), ("2026-11-04", "A"), ("2026-11-05", "p")):
            a.mark(day, status)
        self.assertEqual((a.total_classes, a.classes_attended, a.percentage), (4, 3, 75.0))
        self.assertTrue(a.is_eligible())
        a.mark("2026-11-04", "P")                        # re-marking replaces, not duplicates
        self.assertEqual(a.total_classes, 4)
        for day, status in (("2026-13-01", "P"), ("11/02/2026", "P"), ("2026-11-06", "X")):
            with self.assertRaises(InvalidAttendanceError):
                a.mark(day, status)
        self.assertEqual(Attendance().percentage, 0.0)


class TestAcademicSystem(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.system = AcademicSystem(root / "data", root / "reports")
        self.system.add_student("cs101", "Asha Rao", "cse", 3, "ug")
        self.system.add_student("cs501", "Vikram Joshi", "cse", 2, "pg")

    def test_add_search_update_delete(self):
        with self.assertRaises(DuplicateStudentError):
            self.system.add_student("CS101", "Other Person", "ECE", 1)
        with self.assertRaises(ValueError):
            self.system.add_student("bad", "Other Person", "ECE", 1)
        with self.assertRaises(ValueError):
            self.system.add_student("EC201", "Other Person", "ECE", 1, "XX")
        with self.assertRaises(StudentNotFoundError):
            self.system.search_student("CS999")
        self.system.update_student("CS101", name="asha k rao", semester="4")
        self.assertEqual(self.system.search_student("CS101").name, "Asha K Rao")
        self.assertEqual(len(self.system.find_by_name("vikram")), 1)
        self.system.delete_student("CS101")
        self.assertEqual(len(self.system.all_students()), 1)

    def test_marks_use_subject_maximum(self):
        self.system.enter_marks("CS101", "ma101", 95)
        with self.assertRaises(InvalidMarksError):
            self.system.enter_marks("CS101", "XX999", 50)        # unknown subject
        with self.assertRaises(InvalidMarksError):
            self.system.enter_marks("CS101", "MA101", 101)       # above maximum

    def test_reports(self):
        self.system.enter_marks("CS101", "MA101", 90)
        self.system.enter_marks("CS501", "MA101", 70)
        self.system.record_attendance("CS101", "2026-11-02", "P")
        report = self.system.display_report("CS101")
        for text in ("REPORT CARD - Undergraduate", "Mathematics", "Grade       : A+", "Eligible"):
            self.assertIn(text, report)
        summary = self.system.class_summary()
        self.assertIn("Class average  : 80.0", summary)
        self.assertIn("Topper         : Asha Rao", summary)
        self.assertTrue(self.system.save_report("CS101").exists())
        self.assertIn("CS501", self.system.attendance_report())

    def test_csv_round_trip(self):
        self.system.enter_marks("CS101", "MA101", 91.5)
        self.system.record_attendance("CS501", "2026-11-02", "A")
        self.system.save()
        fresh = AcademicSystem(self.system.data_dir, self.system.report_dir)
        self.assertEqual(fresh.load(), [])
        self.assertEqual(fresh.search_student("CS101").marks, {"MA101": 91.5})
        self.assertIsInstance(fresh.search_student("CS501"), PostgraduateStudent)
        self.assertEqual(fresh.search_student("CS501").attendance.records, {"2026-11-02": "A"})

    def test_missing_files_and_bad_rows(self):
        empty = AcademicSystem(Path(self.tmp.name) / "nothing_here")
        warnings = empty.load()
        self.assertEqual(len(warnings), 3)
        self.assertEqual(empty.all_students(), [])

        self.system.save()
        marks_file = self.system.data_dir / "marks.csv"
        marks_file.write_text("roll_number,subject_code,marks\nCS101,MA101,abc\nZZ999,MA101,50\nCS101,MA101,88\n",
                              encoding="utf-8")
        fresh = AcademicSystem(self.system.data_dir)
        warnings = fresh.load()
        self.assertEqual(len(warnings), 2)               # two bad rows skipped
        self.assertEqual(fresh.search_student("CS101").marks, {"MA101": 88})


class TestExamination(unittest.TestCase):
    def test_statistics(self):
        exam = Examination("Mid", [Subject("MA101", "mathematics", max_marks=50)])
        a = UndergraduateStudent("CS101", "Asha Rao", "CSE", 3)
        b = UndergraduateStudent("CS102", "Ravi Kumar", "CSE", 3)
        exam.enter_marks(a, "MA101", 50)
        exam.enter_marks(b, "MA101", 30)
        with self.assertRaises(InvalidMarksError):
            exam.enter_marks(b, "MA101", 51)             # above this subject's maximum
        self.assertEqual(exam.subject_average([a, b], "MA101"), 40.0)
        self.assertEqual(exam.topper([a, b]), a)
        self.assertEqual(exam.class_average([]), 0.0)
        self.assertIsNone(exam.topper([]))


if __name__ == "__main__":
    unittest.main()
