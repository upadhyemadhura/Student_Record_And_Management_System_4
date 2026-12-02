# Unit 4 — Student Academic Management System (OOP)

**Student:** Madhura Amit Upadhye  
**PRN:** 2126UDSF1102
**Department:** AI & DS  
**Language:** Python

## Overview
A menu-driven academic management application demonstrating classes and objects, constructors, encapsulation through object state, inheritance (`MeritStudent`), abstraction (`Reportable`), polymorphism (`display_report`), exception handling, and CSV file handling.

## Features
- Add, search, update, and delete student records
- Register marks for subjects and calculate average/grade
- Record attendance and calculate attendance percentage
- Generate individual and list reports
- Persist students, subjects, marks, and attendance in CSV files

## Requirements
Python 3.10 or later. Unit 4 uses only the Python standard library.

## Run
```bash
python codes.py
```
The program creates `students.csv`, `subjects.csv`, and `attendance.csv` in the current folder. Three sample subjects are initialized automatically on first run.

## Grade scale
A+ ≥ 90, A ≥ 80, B ≥ 70, C ≥ 60, D ≥ 50, otherwise F.

## Test checklist
1. Add a student with a unique roll number.
2. Search that roll number and view the report.
3. Enter valid marks; verify average and grade.
4. Try marks above the maximum; verify validation.
5. Record present and absent attendance; verify percentage.
6. Update and delete a student.
7. Restart the program and verify CSV persistence.
8. Search a missing roll number and verify the handled error.

## Files
- `code.py` — executable source
- `documentation.docx` — documentation

## Design notes
The application uses CSV files as simple local storage. For a production deployment, use a database, authentication, audit logging, role-based access, and automated unit tests.
