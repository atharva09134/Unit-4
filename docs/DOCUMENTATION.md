# Unit 4 – Object-Oriented Software Development

**Project:** Student Academic Management System (OOP)
**Run:** `python main.py` · **Tests:** `python -m unittest discover -s tests -t . -v`

---

## 1. Problem Analysis
The procedural versions (Units 1–3) keep data and the functions that use it apart, so every new feature touches many places. OOP groups data and behaviour into **classes** so the system is reusable, maintainable and scalable. The system must manage student records, marks, attendance and academic reports, and store them in text and CSV files.

## 2. Class Identification and Design

| Class | Responsibility | Key attributes | Key methods |
|-------|----------------|----------------|-------------|
| `Person` (abstract) | Base for anything with a name | `name` | `describe()` *(abstract)* |
| `Student(Person)` | A student | `roll_number`, `department`, `semester`, private `__marks`, `attendance` | `set_marks()`, `calculate_average()`, `calculate_grade()`, `has_passed()`, `display_report()` |
| `UndergraduateStudent` | Pass mark 40, standard grading | – | inherits |
| `PostgraduateStudent` | Pass mark 50, stricter grading | – | overrides `calculate_grade()`, `describe()` |
| `Subject` | A subject | `code`, `name`, `max_marks`, `credits` | `__str__` |
| `Attendance` | Day-wise attendance of one student | private `__records` | `mark()`, `percentage`, `is_eligible()` |
| `Examination` | Enter marks and compute class statistics | `name`, `subjects` | `enter_marks()`, `class_average()`, `subject_average()`, `topper()` |
| `AcademicSystem` | Controller / facade | students, subjects, examination | `add_student()`, `search_student()`, `update_student()`, `delete_student()`, `enter_marks()`, `record_attendance()`, `display_report()`, `class_summary()`, `save()`, `load()` |

## 3. UML Design

### 3.1 Class diagram
```mermaid
classDiagram
    class Person {
        <<abstract>>
        +name
        +describe()* str
    }
    class Student {
        +roll_number
        +department
        +semester
        -__marks
        +attendance
        +set_marks(code, marks, max_marks)
        +calculate_average() float
        +calculate_grade() str
        +has_passed() bool
        +display_report(subjects) str
    }
    class UndergraduateStudent {
        PASS_MARK = 40
    }
    class PostgraduateStudent {
        PASS_MARK = 50
        +calculate_grade() str
        +describe() str
    }
    class Attendance {
        -__records
        +mark(date, status)
        +percentage float
        +is_eligible() bool
    }
    class Subject {
        +code
        +name
        +max_marks
        +credits
    }
    class Examination {
        +name
        +subjects
        +enter_marks(student, code, marks)
        +class_average(students) float
        +subject_average(students, code) float
        +topper(students) Student
    }
    class AcademicSystem {
        +subjects
        +examination
        +add_student()
        +search_student()
        +update_student()
        +delete_student()
        +enter_marks()
        +record_attendance()
        +display_report()
        +class_summary()
        +save()
        +load()
    }
    Person <|-- Student
    Student <|-- UndergraduateStudent
    Student <|-- PostgraduateStudent
    Student "1" *-- "1" Attendance : has
    AcademicSystem "1" o-- "*" Student : manages
    AcademicSystem "1" o-- "*" Subject : offers
    AcademicSystem "1" *-- "1" Examination : conducts
    Examination "1" o-- "*" Subject : covers
```

### 3.2 Object relationships
* **Inheritance (is-a):** `UndergraduateStudent` and `PostgraduateStudent` are a `Student`, which is a `Person`.
* **Composition (has-a, same lifetime):** a `Student` owns exactly one `Attendance`; `AcademicSystem` owns its `Examination`.
* **Aggregation (uses):** `AcademicSystem` keeps many `Student` and `Subject` objects; `Examination` refers to `Subject` objects.

## 4. OOP Concepts – where to find them
| Concept | Implementation |
|---------|----------------|
| Classes / objects / constructors | `__init__` of every class |
| Encapsulation | `Student.__marks` and `Attendance.__records` are private; `marks`/`records` return **copies**; property setters validate `name` and `semester` |
| Inheritance | `Person → Student → UndergraduateStudent / PostgraduateStudent`; `super().__init__()` and `super().describe()` |
| Polymorphism | `class_summary()` calls `calculate_grade()` on a mixed list: 80 % is **A** for UG but **B** for PG |
| Abstraction | `Person` is an `ABC`; it cannot be instantiated and forces subclasses to implement `describe()` |
| Special methods | `__str__`, `__repr__`, `__eq__`, `__hash__` |

## 5. Flowcharts

### 5.1 Add student
```mermaid
flowchart TD
    A([Start]) --> B[/"Read roll, name, dept, semester, level"/]
    B --> C{"Roll format valid?"}
    C -- No --> E1["ValueError"]
    C -- Yes --> D{"Roll exists?"}
    D -- Yes --> E2["DuplicateStudentError"]
    D -- No --> F{"Level UG or PG?"}
    F -- No --> E1
    F -- Yes --> G["Create UG or PG object, property setters validate"]
    G --> H["Store in system, save CSV, log"] --> Z([End])
    E1 --> M["main prints message"] --> Z
    E2 --> M
```

### 5.2 Search student
```mermaid
flowchart TD
    A([Start]) --> B[/"Read roll or name"/]
    B --> C{"Roll exists?"}
    C -- Yes --> D["Show student"] --> Z([End])
    C -- No --> E["find_by_name"]
    E --> F{"Matches?"}
    F -- Yes --> D
    F -- No --> G["No matching student"] --> Z
```

### 5.3 Calculate grades
```mermaid
flowchart TD
    A([Start]) --> B["Get student object"]
    B --> C["average = mean of marks"]
    C --> D{"Is PostgraduateStudent?"}
    D -- Yes --> E["Use PG scale 95 85 75 65 55"]
    D -- No --> F["Use UG scale 90 80 70 60 50"]
    E --> G["Return grade"]
    F --> G
    G --> Z([End])
```

### 5.4 Attendance tracking
```mermaid
flowchart TD
    A([Start]) --> B[/"Read roll, date, status"/]
    B --> C{"Student exists?"}
    C -- No --> E1["StudentNotFoundError"] --> Z([End])
    C -- Yes --> D{"Status is P or A?"}
    D -- No --> E2["InvalidAttendanceError"] --> Z
    D -- Yes --> F{"Date valid YYYY-MM-DD?"}
    F -- No --> E2
    F -- Yes --> G["Store date and status"]
    G --> H["percentage = present / total x 100"]
    H --> I{"percentage >= 75?"}
    I -- Yes --> J["Eligible"] --> Z
    I -- No --> K["Shortage"] --> Z
```

## 6. Pseudocode
```text
CLASS Person (ABSTRACT)
  name ← validated letters only, Title Case
  ABSTRACT describe()

CLASS Student EXTENDS Person
  CONSTRUCTOR(roll, name, dept, semester) : marks ← {} (private) ; attendance ← NEW Attendance
  set_marks(code, value, max)  : IF value not number or outside 0..max THEN RAISE InvalidMarksError ; marks[code] ← value
  calculate_average()          : IF marks empty RETURN 0 ; RETURN SUM(values)/COUNT
  calculate_grade()            : first limit in (90,80,70,60,50) that average reaches, else F
  has_passed()                 : marks not empty AND every mark ≥ PASS_MARK

CLASS PostgraduateStudent EXTENDS Student
  PASS_MARK ← 50 ; OVERRIDE calculate_grade() USING limits (95,85,75,65,55)

CLASS Attendance
  mark(date, status) : validate status ∈ {P,A} and date format ; records[date] ← status
  percentage         : attended / total × 100   (0 when no classes)

CLASS AcademicSystem
  add_student(...)   : validate roll ; IF exists RAISE Duplicate ; create UG or PG ; store
  save()             : WRITE students.csv, marks.csv, attendance.csv
  load()             : FOR EACH file : IF missing → warning ; FOR EACH row : TRY add/enter/mark EXCEPT → warning, skip row
```

## 7. File Handling
| File | Type | Content |
|------|------|---------|
| `data/students.csv` | CSV | roll_number, name, department, semester, level |
| `data/marks.csv` | CSV | roll_number, subject_code, marks |
| `data/attendance.csv` | CSV | roll_number, date, status |
| `data/activity_log.txt` | Text (append) | timestamped actions |
| `reports/<ROLL>_report.txt` | Text | report card |

## 8. Exception Handling Report
| Error | Class / method | Exception |
|-------|----------------|-----------|
| Marks invalid, above subject maximum, unknown subject | `Student.set_marks`, `Examination.enter_marks` | `InvalidMarksError` |
| Missing record | `AcademicSystem.search_student` | `StudentNotFoundError` |
| Duplicate roll | `AcademicSystem.add_student` | `DuplicateStudentError` |
| Bad date / status | `Attendance.mark` | `InvalidAttendanceError` |
| Bad name / semester / roll / level | property setters, `add_student` | `ValueError` |
| Missing CSV file | `AcademicSystem.load` | handled → warning, start empty |
| Bad CSV row | `AcademicSystem.load` | handled → row skipped, warning listed |
| Disk error | `main` | `OSError` → message, program continues |

## 9. Testing Report (`tests/test_unit4.py` – 14 tests)
* **Functional:** add/search/update/delete, marks, attendance, report cards, class summary, topper.
* **Exception:** every custom exception, invalid levels, unknown subject, invalid dates (`2026-02-30`, `2026-13-01`).
* **OOP:** abstract class cannot be instantiated; private marks cannot be modified through the returned copy; polymorphic grading differs for UG/PG; equality by roll number.
* **File:** CSV round trip incl. PG type and decimals; missing files give 3 warnings; bad rows skipped.
* **User testing:** see [`sample_output.txt`](sample_output.txt) for a recorded menu session with invalid input.

## 10. Technical Documentation
* Python 3.9+, standard library only (`csv`, `abc`, `datetime`, `pathlib`).
* Add a new student type by subclassing `Student` and registering it in `STUDENT_TYPES`.
* Add a subject by appending a `Subject` to `DEFAULT_SUBJECTS`.

## 11. Screenshots
Add screenshots to [`../screenshots/`](../screenshots/).
