"""JSON persistence for students and courses."""
import json

from config import DATA_FILE, DEFAULT_COURSES, DEPARTMENTS

students = {}     # {student_id: {"name", "email", "age", "department", "courses": {code: mark}}}
courses = {}      # {course_code: (course_name, credit_hours)}
student_ids = set()


def save_data():
    payload = {
        "students": students,
        "courses": {code: list(info) for code, info in courses.items()},
    }
    DATA_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_data():
    courses.clear()
    courses.update(DEFAULT_COURSES)
    students.clear()
    student_ids.clear()

    if not DATA_FILE.exists():
        return

    try:
        payload = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return

    saved_courses = payload.get("courses", {})
    for code, info in saved_courses.items():
        if isinstance(info, (list, tuple)) and len(info) == 2:
            courses[str(code).upper()] = (str(info[0]), int(info[1]))

    saved_students = payload.get("students", {})
    for sid, info in saved_students.items():
        sid_upper = str(sid).strip().upper()
        student_ids.add(sid_upper)
        students[sid_upper] = {
            "name": str(info.get("name", "")),
            "email": str(info.get("email", "")),
            "age": int(info.get("age", 0)),
            "department": str(info.get("department", DEPARTMENTS[0])),
            "courses": dict(info.get("courses", {})),
        }


load_data()
