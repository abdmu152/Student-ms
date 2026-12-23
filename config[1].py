"""Configuration constants and file paths for the Student Management System."""
from pathlib import Path

DEPARTMENTS = (
    "Computer Science",
    "Information Technology",
    "Software Engineering",
    "Accounting",
)

PASSWORD_FILE = Path(__file__).with_name("password.json")
DATA_FILE = Path(__file__).with_name("students_data.json")

# Default courses (Informatics included + others)
DEFAULT_COURSES = {
    "PY": ("Python", 3),
    "JAVA": ("Java", 3),
    "WEB": ("Web Development", 3),
    "INFO": ("Informatics", 3),
    "DB": ("Database", 3),
    "NET": ("Networking", 3),
}
