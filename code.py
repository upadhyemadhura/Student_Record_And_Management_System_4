"""
Student Academic Management System - Unit 4
OOP-based implementation with CSV persistence.

Run: python student_academic_oop_unit4.py
The program creates students.csv, subjects.csv and attendance.csv
in the current working directory.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
import csv

DATA_DIR = Path(".")
STUDENT_FILE = DATA_DIR / "students.csv"
SUBJECT_FILE = DATA_DIR / "subjects.csv"
ATTENDANCE_FILE = DATA_DIR / "attendance.csv"

class AcademicError(Exception):
    """Base class for application-specific errors."""

class InvalidMarksError(AcademicError):
    pass

class RecordNotFoundError(AcademicError):
    pass

class Reportable(ABC):
    @abstractmethod
    def display_report(self) -> str:
        """Return a formatted report."""

@dataclass
class Subject:
    subject_code: str
    subject_name: str
    max_marks: float = 100.0

@dataclass
class Examination:
    subject_code: str
    marks: float
    max_marks: float = 100.0

    def __post_init__(self):
        if self.max_marks <= 0 or not 0 <= self.marks <= self.max_marks:
            raise InvalidMarksError(
                f"Marks must be between 0 and {self.max_marks}."
            )

@dataclass
class Attendance:
    roll_number: str
    present: int = 0
    total: int = 0

    def record(self, present: bool) -> None:
        self.total += 1
        if present:
            self.present += 1

    @property
    def percentage(self) -> float:
        return (self.present / self.total * 100) if self.total else 0.0

@dataclass
class Student(Reportable):
    roll_number: str
    name: str
    department: str
    examinations: list[Examination] = field(default_factory=list)
    attendance: Attendance | None = None

    def add_marks(self, subject_code: str, marks: float, max_marks: float = 100) -> None:
        self.examinations.append(Examination(subject_code, marks, max_marks))

    def calculate_average(self) -> float:
        if not self.examinations:
            return 0.0
        return sum(e.marks / e.max_marks * 100 for e in self.examinations) / len(self.examinations)

    def grade(self) -> str:
        avg = self.calculate_average()
        if avg >= 90: return "A+"
        if avg >= 80: return "A"
        if avg >= 70: return "B"
        if avg >= 60: return "C"
        if avg >= 50: return "D"
        return "F"

    def display_report(self) -> str:
        attendance = self.attendance.percentage if self.attendance else 0.0
        marks = ", ".join(f"{e.subject_code}:{e.marks:g}/{e.max_marks:g}" for e in self.examinations) or "Not entered"
        return (
            f"Roll No: {self.roll_number}\nName: {self.name}\n"
            f"Department: {self.department}\nMarks: {marks}\n"
            f"Average: {self.calculate_average():.2f}% | Grade: {self.grade()}\n"
            f"Attendance: {attendance:.2f}%"
        )

class MeritStudent(Student):
    """Specialized student; polymorphically adds a merit classification."""
    def display_report(self) -> str:
        base = super().display_report()
        distinction = "Distinction" if self.calculate_average() >= 75 else "Regular"
        return f"{base}\nCategory: {distinction}"

class AcademicSystem:
    def __init__(self):
        self.students: dict[str, Student] = {}
        self.subjects: dict[str, Subject] = {}
        self.load_data()

    def add_subject(self, subject: Subject) -> None:
        self.subjects[subject.subject_code] = subject
        self.save_subjects()

    def add_student(self, student: Student) -> None:
        if not student.roll_number.strip() or not student.name.strip():
            raise ValueError("Roll number and name are required.")
        if student.roll_number in self.students:
            raise ValueError("A student with this roll number already exists.")
        self.students[student.roll_number] = student
        self.save_students()

    def search_student(self, roll_number: str) -> Student:
        try:
            return self.students[roll_number]
        except KeyError as exc:
            raise RecordNotFoundError(f"No student found: {roll_number}") from exc

    def update_student(self, roll_number: str, name: str, department: str) -> None:
        s = self.search_student(roll_number)
        if not name.strip() or not department.strip():
            raise ValueError("Name and department cannot be blank.")
        s.name, s.department = name.strip(), department.strip()
        self.save_students()

    def delete_student(self, roll_number: str) -> None:
        self.search_student(roll_number)
        del self.students[roll_number]
        self.save_students()
        self.save_attendance()

    def enter_marks(self, roll_number: str, subject_code: str, marks: float) -> None:
        s = self.search_student(roll_number)
        if subject_code not in self.subjects:
            raise RecordNotFoundError(f"Subject not found: {subject_code}")
        s.add_marks(subject_code, marks, self.subjects[subject_code].max_marks)
        self.save_students()

    def record_attendance(self, roll_number: str, present: bool) -> None:
        s = self.search_student(roll_number)
        if s.attendance is None:
            s.attendance = Attendance(roll_number)
        s.attendance.record(present)
        self.save_attendance()

    def save_students(self) -> None:
        with STUDENT_FILE.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["roll_number", "name", "department", "subject_code", "marks", "max_marks"])
            for s in self.students.values():
                if s.examinations:
                    for e in s.examinations:
                        w.writerow([s.roll_number, s.name, s.department, e.subject_code, e.marks, e.max_marks])
                else:
                    w.writerow([s.roll_number, s.name, s.department, "", "", ""])

    def save_subjects(self) -> None:
        with SUBJECT_FILE.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["subject_code", "subject_name", "max_marks"])
            for x in self.subjects.values():
                w.writerow([x.subject_code, x.subject_name, x.max_marks])

    def save_attendance(self) -> None:
        with ATTENDANCE_FILE.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["roll_number", "present", "total"])
            for s in self.students.values():
                if s.attendance:
                    w.writerow([s.roll_number, s.attendance.present, s.attendance.total])

    def load_data(self) -> None:
        try:
            if SUBJECT_FILE.exists():
                with SUBJECT_FILE.open(newline="", encoding="utf-8") as f:
                    for row in csv.DictReader(f):
                        self.subjects[row["subject_code"]] = Subject(
                            row["subject_code"], row["subject_name"], float(row["max_marks"])
                        )
            if STUDENT_FILE.exists():
                with STUDENT_FILE.open(newline="", encoding="utf-8") as f:
                    for row in csv.DictReader(f):
                        roll = row["roll_number"]
                        if roll not in self.students:
                            self.students[roll] = Student(roll, row["name"], row["department"])
                        if row["subject_code"]:
                            self.students[roll].add_marks(
                                row["subject_code"], float(row["marks"]), float(row["max_marks"])
                            )
            if ATTENDANCE_FILE.exists():
                with ATTENDANCE_FILE.open(newline="", encoding="utf-8") as f:
                    for row in csv.DictReader(f):
                        roll = row["roll_number"]
                        if roll in self.students:
                            self.students[roll].attendance = Attendance(
                                roll, int(row["present"]), int(row["total"])
                            )
        except (OSError, ValueError, KeyError, csv.Error) as exc:
            raise AcademicError(f"Could not load data files: {exc}") from exc

    def list_students(self) -> list[Student]:
        return sorted(self.students.values(), key=lambda s: s.roll_number)

def seed_subjects(system: AcademicSystem) -> None:
    if not system.subjects:
        for subject in [
            Subject("PY101", "Python Programming"),
            Subject("DB102", "Database Systems"),
            Subject("MA103", "Mathematics"),
        ]:
            system.add_subject(subject)

def main() -> None:
    try:
        system = AcademicSystem()
        seed_subjects(system)
        while True:
            print("\nSTUDENT ACADEMIC MANAGEMENT SYSTEM")
            print("1 Add student  2 Search/report  3 Update  4 Delete")
            print("5 Enter marks  6 Record attendance  7 List all  0 Exit")
            choice = input("Choose: ").strip()
            try:
                if choice == "1":
                    roll = input("Roll number: ").strip()
                    name = input("Name: ").strip()
                    dept = input("Department: ").strip()
                    kind = input("Merit student? (y/n): ").strip().lower()
                    cls = MeritStudent if kind == "y" else Student
                    system.add_student(cls(roll, name, dept))
                    print("Student added.")
                elif choice == "2":
                    print(system.search_student(input("Roll number: ").strip()).display_report())
                elif choice == "3":
                    roll = input("Roll number: ").strip()
                    system.update_student(roll, input("New name: "), input("New department: "))
                    print("Record updated.")
                elif choice == "4":
                    system.delete_student(input("Roll number: ").strip())
                    print("Record deleted.")
                elif choice == "5":
                    roll = input("Roll number: ").strip()
                    code = input("Subject code (PY101/DB102/MA103): ").strip().upper()
                    marks = float(input("Marks: "))
                    system.enter_marks(roll, code, marks)
                    print("Marks saved.")
                elif choice == "6":
                    roll = input("Roll number: ").strip()
                    present = input("Present? (y/n): ").strip().lower() == "y"
                    system.record_attendance(roll, present)
                    print("Attendance saved.")
                elif choice == "7":
                    for s in system.list_students():
                        print("-" * 35); print(s.display_report())
                elif choice == "0":
                    print("Goodbye."); break
                else:
                    print("Invalid menu option.")
            except (AcademicError, ValueError) as exc:
                print("Error:", exc)
    except (AcademicError, OSError) as exc:
        print("Application could not start:", exc)

if __name__ == "__main__":
    main()
