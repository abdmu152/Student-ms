"""Core business logic for students, courses, scores, and grading."""
from data_store import courses, save_data, student_ids, students


def register_student(sid, name, email, age, department):
    sid, name = sid.strip().upper(), name.strip().title()
    email, age = email.strip().lower(), age.strip()
    if not sid or not name:
        raise ValueError("Enter both student ID and name.")
    if sid in student_ids:
        raise ValueError("This student ID is already registered.")
    if not name.replace(" ", "").isalpha():
        raise ValueError("Name must contain letters only.")
    user, _, domain = email.partition("@")
    if email and (not user or "." not in domain or " " in email or "@" in domain):
        raise ValueError("Enter a valid email, like name@example.com.")
    if not age.isdecimal() or not 15 <= int(age) <= 100:
        raise ValueError("Age must be a whole number from 15 to 100.")
    student_ids.add(sid)
    students[sid] = {
        "name": name,
        "email": email,
        "age": int(age),
        "department": department,
        "courses": {},
    }
    save_data()
    return f"Student {name} registered."


def update_student(sid, name, email, age, department):
    sid = sid.strip().upper()
    if sid not in students:
        raise ValueError("Student not found.")
    if not name.strip():
        raise ValueError("Enter student name.")
    students[sid]["name"] = name.strip().title()
    students[sid]["email"] = email.strip().lower()
    students[sid]["age"] = int(age) if age.strip().isdecimal() else students[sid]["age"]
    students[sid]["department"] = department
    save_data()
    return f"Student {sid} updated."


def delete_student(sid):
    sid = sid.strip().upper()
    if sid not in students:
        raise ValueError("Student not found.")
    del students[sid]
    student_ids.discard(sid)
    save_data()
    return f"Student {sid} deleted."


def add_course(code, name, credit):
    code, name = code.strip().upper(), name.strip().title()
    if not code or not name:
        raise ValueError("Enter both course code and name.")
    if code in courses:
        raise ValueError("This course code already exists.")
    if not credit.strip().isdigit() or int(credit) == 0:
        raise ValueError("Credit hours must be a whole number above 0.")
    courses[code] = (name, int(credit))
    save_data()
    return f"Course {name} added."


def find_student(sid):
    sid = sid.strip().upper()
    if sid not in students:
        raise ValueError("Student not found. Register the student first.")
    return students[sid]


def enroll(sid, code):
    student, code = find_student(sid), code.strip().upper()
    if code not in courses:
        raise ValueError("Course not found. Add the course first.")
    if code in student["courses"]:
        raise ValueError("Student is already registered for this course.")
    student["courses"][code] = None
    save_data()
    return f"{student['name']} registered for {code}."


def enter_mark(sid, code, mark):
    student, code = find_student(sid), code.strip().upper()
    if code not in student["courses"]:
        student["courses"][code] = None
    try:
        value = float(mark)
    except ValueError:
        raise ValueError("Mark must be a number.")
    if not 0 <= value <= 100:
        raise ValueError("Mark must be between 0 and 100.")
    student["courses"][code] = value
    save_data()
    return f"Mark {value:g} saved for {student['name']} in {code}."


def calculate_average(marks):
    return sum(marks) / len(marks) if marks else 0


def get_grade(average):
    for limit, grade in [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")]:
        if average >= limit:
            return grade
    return "F"


def get_status(average):
    return "PASS" if average >= 50 else "FAIL"
