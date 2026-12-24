"""Student Management System
Install: pip install customtkinter
Run:     python sms.py
Login:   admin / admin123 (until you change it)
"""
import hashlib
import json
import os
from pathlib import Path
from tkinter import messagebox, ttk

import customtkinter as ctk

# ---------------- Data ----------------
students = {}
courses = {}
student_ids = set()
DEPARTMENTS = ["Computer Science", "Information Technology",
               "Software Engineering", "Accounting"]
PASSWORD_FILE = Path(__file__).with_name("password.json")
DATA_FILE = Path(__file__).with_name("students_data.json")
DEPARTMENTS_FILE = Path(__file__).with_name("departments.json")

DEFAULT_COURSES = {
    "PY": ("Python", 3),
    "JAVA": ("Java", 3),
    "WEB": ("Web Development", 3),
    "INFO": ("Informatics", 3),
    "DB": ("Database", 3),
    "NET": ("Networking", 3),
}


# ---------------- Logic ----------------
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(),
                               bytes.fromhex(salt), 100_000).hex()


def save_password(username, password):
    salt = os.urandom(16).hex()
    USERS[username] = (salt, hash_password(password, salt))
    PASSWORD_FILE.write_text(json.dumps(USERS))


def load_users():
    if PASSWORD_FILE.exists():
        USERS.update(json.loads(PASSWORD_FILE.read_text()))
    else:
        save_password("admin", "admin123")


def check_login(username, password):
    username = username.strip().lower()
    if username not in USERS:
        return False
    salt, saved = USERS[username]
    return hash_password(password, salt) == saved


def change_password(username, current, new, confirm):
    if not check_login(username, current):
        raise ValueError("Current password is wrong.")
    if len(new) < 6:
        raise ValueError("New password needs at least 6 characters.")
    if new != confirm:
        raise ValueError("New passwords do not match.")
    save_password(username, new)
    return "Password changed."


def save_departments():
    DEPARTMENTS_FILE.write_text(
        json.dumps({"departments": list(DEPARTMENTS)}, indent=2),
        encoding="utf-8"
    )


def load_departments():
    if DEPARTMENTS_FILE.exists():
        try:
            saved = json.loads(DEPARTMENTS_FILE.read_text(encoding="utf-8"))
            for d in saved.get("departments", []):
                if d not in DEPARTMENTS:
                    DEPARTMENTS.append(d)
        except (OSError, json.JSONDecodeError):
            pass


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
            "phone": str(info.get("phone", "")),
            "courses": dict(info.get("courses", {})),
        }


USERS = {}
load_users()
load_departments()
load_data()


def register_student(sid, name, email, age, department, phone=""):
    sid, name = sid.strip().upper(), name.strip().title()
    email, age, phone = email.strip().lower(), age.strip(), phone.strip()
    if not sid or not name:
        raise ValueError("Enter both student ID and name.")
    if sid in student_ids:
        raise ValueError("This student ID is already registered.")
    if not name.replace(" ", "").isalpha():
        raise ValueError("Name must contain letters only.")
    user, _, domain = email.partition("@")
    if email and (not user or "." not in domain or " " in email
                  or "@" in domain):
        raise ValueError("Enter a valid email, like name@example.com.")
    if not age.isdecimal() or not 15 <= int(age) <= 100:
        raise ValueError("Age must be a whole number from 15 to 100.")
    student_ids.add(sid)
    students[sid] = {
        "name": name,
        "email": email,
        "age": int(age),
        "department": department,
        "phone": phone,
        "courses": {},
    }
    save_data()
    return f"Student {name} registered."


def update_student(sid, name, email, age, department, phone=""):
    sid = sid.strip().upper()
    if sid not in students:
        raise ValueError("Student not found.")

    name = name.strip().title()
    email = email.strip().lower()
    age = age.strip()
    phone = phone.strip()

    if not name:
        raise ValueError("Enter student name.")
    if not name.replace(" ", "").isalpha():
        raise ValueError("Name must contain letters only.")

    user, _, domain = email.partition("@")
    if email and (not user or "." not in domain or " " in email or "@" in domain):
        raise ValueError("Enter a valid email, like name@example.com.")

    if not age.isdecimal() or not 15 <= int(age) <= 100:
        raise ValueError("Age must be a whole number from 15 to 100.")

    students[sid].update({
        "name": name,
        "email": email,
        "age": int(age),
        "department": department,
        "phone": phone,
    })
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


# ---------------- GUI ----------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Student Management System")
        self.geometry("1050x680")
        self.configure(fg_color="#F1F5F9")
        self.selected_sid = None
        self.show_login()

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    # ---------------- LOGIN UI ----------------
    def show_login(self):
        self.clear()
        self.geometry("900x600")
        self.configure(fg_color="#EA580C")

        card = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=22, width=740, height=460)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        left = ctk.CTkFrame(card, fg_color="#EA580C", corner_radius=18, width=300)
        left.pack(side="left", fill="y", padx=(10, 0), pady=10)
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="SMS", font=("Arial", 42, "bold"),
                     text_color="white").pack(pady=(110, 5))
        ctk.CTkLabel(left, text="Student Management\nSystem",
                     font=("Arial", 18, "bold"), text_color="white").pack()
        ctk.CTkLabel(left, text="Manage student profiles,\noptional emails, ages,\nscores & grades.",
                     font=("Arial", 13), text_color="#FFEDD5", justify="center").pack(pady=20)

        right = ctk.CTkFrame(card, fg_color="white")
        right.pack(side="right", fill="both", expand=True, padx=35, pady=25)

        ctk.CTkLabel(right, text="STUDENT MANAGEMENT SYSTEM",
                     font=("Arial", 11, "bold"), text_color="#EA580C").pack(anchor="w", pady=(20, 0))
        ctk.CTkLabel(right, text="Welcome Back!",
                     font=("Arial", 28, "bold"), text_color="#1E293B").pack(anchor="w")
        ctk.CTkLabel(right, text="Please login to continue",
                     font=("Arial", 13), text_color="#64748B").pack(anchor="w", pady=(0, 20))

        ctk.CTkLabel(right, text="USERNAME", font=("Arial", 11, "bold"),
                     text_color="#334155").pack(anchor="w")
        username = ctk.CTkEntry(right, height=38, corner_radius=8,
                                border_color="#CBD5E1", fg_color="#F8FAFC")
        username.pack(fill="x", pady=(4, 14))

        ctk.CTkLabel(right, text="PASSWORD", font=("Arial", 11, "bold"),
                     text_color="#334155").pack(anchor="w")
        pass_row = ctk.CTkFrame(right, fg_color="transparent")
        pass_row.pack(fill="x", pady=(4, 18))
        password = ctk.CTkEntry(pass_row, height=38, corner_radius=8, show="•",
                                border_color="#CBD5E1", fg_color="#F8FAFC")
        password.pack(side="left", fill="x", expand=True)

        def toggle_pass():
            password.configure(show="" if password.cget("show") == "•" else "•")
            show_btn.configure(text="Hide" if password.cget("show") == "" else "Show")

        show_btn = ctk.CTkButton(pass_row, text="Show", width=55, height=34,
                                 fg_color="#F1F5F9", text_color="#1E293B",
                                 hover_color="#E2E8F0", command=toggle_pass)
        show_btn.pack(side="right", padx=(6, 0))

        def login(event=None):
            if check_login(username.get(), password.get()):
                self.user = username.get().strip().lower()
                self.show_main()
            else:
                messagebox.showerror("Login failed", "Wrong username or password.")
                password.delete(0, "end")

        password.bind("<Return>", login)

        ctk.CTkButton(right, text="LOGIN", height=42, corner_radius=8,
                      fg_color="#EA580C", hover_color="#C2410C",
                      font=("Arial", 14, "bold"), command=login).pack(fill="x")

    # ---------------- MAIN DASHBOARD UI ----------------
    def show_main(self):
        self.clear()
        self.geometry("1050x680")
        self.configure(fg_color="#F1F5F9")

        header = ctk.CTkFrame(self, fg_color="#1E3A8A", corner_radius=0, height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="Student Management System",
                     font=("Arial", 20, "bold"), text_color="white").pack(side="left", padx=20)

        ctk.CTkButton(header, text="Log Out", width=90, height=34,
                      fg_color="#DC2626", hover_color="#B91C1C",
                      command=self.logout).pack(side="right", padx=(8, 18))

        ctk.CTkButton(header, text="+ Change Password", width=140, height=34,
                      fg_color="#F59E0B", hover_color="#D97706",
                      command=self.open_change_password).pack(side="right")

        bar_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=12,
                                 border_width=1, border_color="#0F766E")
        bar_frame.pack(fill="x", padx=18, pady=(14, 8))

        ctk.CTkButton(bar_frame, text="+ Register Student", width=130, height=34,
                      fg_color="#0F766E", hover_color="#115E59",
                      command=self.open_register).pack(side="left", padx=10, pady=10)

        ctk.CTkButton(bar_frame, text="Find Student", width=120, height=34,
                      fg_color="#7C3AED", hover_color="#6D28D9",
                      command=self.open_find).pack(side="left", padx=5, pady=10)

        ctk.CTkButton(bar_frame, text="Update Student", width=120, height=34,
                      fg_color="#1D4ED8", hover_color="#1E40AF",
                      command=self.open_update).pack(side="left", padx=5, pady=10)
        ctk.CTkButton(bar_frame, text="Delete Student", width=120, height=34,
                      fg_color="#DC2626", hover_color="#B91C1C",
                      command=self.delete_selected).pack(side="left", padx=5, pady=10)

        self.count_label = ctk.CTkLabel(bar_frame, text="0 Registered Student(s)",
                                        font=("Arial", 13, "bold"), text_color="#1E293B")
        self.count_label.pack(side="right", padx=15)

        ctk.CTkButton(bar_frame, text="Manage Scores", width=120, height=34,
                      fg_color="#1E3A8A", hover_color="#1E40AF",
                      command=self.open_scores_window).pack(side="right", padx=5)

        mid = ctk.CTkFrame(self, fg_color="white", corner_radius=12,
                           border_width=2, border_color="#0F766E")
        mid.pack(fill="both", expand=True, padx=18, pady=8)

        ctk.CTkLabel(mid, text="  STUDENTS  ", fg_color="#0F766E", text_color="white",
                     font=("Arial", 12, "bold"), corner_radius=6).pack(anchor="w", padx=14, pady=(8, 4))

        cols = ("ID", "NAME", "DEPARTMENT", "EMAIL", "PHONE", "AGE")
        self.tree = ttk.Treeview(mid, columns=cols, show="headings", height=8)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center", width=130)
        self.tree.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        self.tree.bind("<<TreeviewSelect>>", self.on_student_select)

        bottom = ctk.CTkFrame(self, fg_color="white", corner_radius=12,
                              border_width=2, border_color="#1E3A8A")
        bottom.pack(fill="both", expand=True, padx=18, pady=(6, 14))

        ctk.CTkLabel(bottom, text="  RESULT & SUBJECT SCORES (Select a student)  ",
                     fg_color="#1E3A8A", text_color="white",
                     font=("Arial", 12, "bold"), corner_radius=6).pack(anchor="w", padx=14, pady=(8, 4))

        self.main_summary = ctk.CTkLabel(
            bottom,
            text="Average: N/A     Average Grade: N/A     Status: N/A",
            font=("Arial", 13, "bold"),
            text_color="#1E3A8A",
        )
        self.main_summary.pack(anchor="w", padx=16, pady=(4, 6))

        rcols = ("SUBJECT", "SCORE", "SUBJECT GRADE")
        self.result_tree = ttk.Treeview(bottom, columns=rcols, show="headings", height=5)
        for c in rcols:
            self.result_tree.heading(c, text=c)
            self.result_tree.column(c, anchor="center", width=200)
        self.result_tree.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        self.refresh_table()

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for sid, info in students.items():
            self.tree.insert("", "end", values=(
                sid, info["name"], info["department"],
                info["email"] or "-", info.get("phone") or "-", info["age"]
            ))
        self.count_label.configure(text=f"{len(students)} Registered Student(s)")

    def on_student_select(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_sid = self.tree.item(sel[0])["values"][0]
        self.refresh_results()

    def refresh_results(self):
        for row in self.result_tree.get_children():
            self.result_tree.delete(row)

        sid = str(self.selected_sid).strip().upper() if self.selected_sid else ""
        if not sid or sid not in students:
            self.main_summary.configure(
                text="Average: N/A     Average Grade: N/A     Status: N/A"
            )
            return

        info = students[sid]
        registered_courses = info.get("courses", {})
        marks = [mark for mark in registered_courses.values() if mark is not None]
        avg = calculate_average(marks)
        avg_text = f"{avg:.1f}" if marks else "N/A"
        avg_grade = get_grade(avg) if marks else "N/A"
        status = get_status(avg) if marks else "N/A"

        # Overall result is displayed once, not repeated on every subject row.
        self.main_summary.configure(
            text=f"Average: {avg_text}     Average Grade: {avg_grade}     Status: {status}"
        )

        for code, mark in registered_courses.items():
            subject_name = courses.get(code, (code, 0))[0]
            score_text = f"{mark:g}" if mark is not None else "N/A"
            subject_grade = get_grade(mark) if mark is not None else "N/A"
            self.result_tree.insert(
                "", "end",
                values=(subject_name, score_text, subject_grade)
            )

    def delete_selected(self):
        selection = self.tree.selection()
        if selection:
            sid = str(self.tree.item(selection[0])["values"][0]).strip().upper()
        else:
            sid = str(self.selected_sid).strip().upper() if self.selected_sid else ""

        if not sid or sid not in students:
            messagebox.showwarning("Select", "Please select a student from the table first.")
            return

        if messagebox.askyesno("Delete", f"Delete student {sid}?"):
            try:
                msg = delete_student(sid)
                self.selected_sid = None
                self.refresh_table()
                self.refresh_results()
                messagebox.showinfo("Deleted", msg)
            except ValueError as e:
                messagebox.showerror("Error", str(e))

    # ---------------- POPUP FORMS ----------------
    def open_register(self):
        win = ctk.CTkToplevel(self)
        win.title("Register Student")
        win.geometry("420x520")
        win.grab_set()

        ctk.CTkLabel(win, text="Register New Student",
                     font=("Arial", 18, "bold")).pack(pady=15)

        e_sid = ctk.CTkEntry(win, placeholder_text="Student ID (e.g. S-1001)", width=300)
        e_sid.pack(pady=6)
        e_name = ctk.CTkEntry(win, placeholder_text="Full Name", width=300)
        e_name.pack(pady=6)
        e_email = ctk.CTkEntry(win, placeholder_text="Email (optional)", width=300)
        e_email.pack(pady=6)
        e_phone = ctk.CTkEntry(win, placeholder_text="Phone (optional)", width=300)
        e_phone.pack(pady=6)
        e_age = ctk.CTkEntry(win, placeholder_text="Age", width=300)
        e_age.pack(pady=6)

        dept_values = list(DEPARTMENTS) + ["+ Add Department"]
        dept = ctk.CTkOptionMenu(win, values=dept_values, width=300)
        dept.pack(pady=10)

        def on_dept_change(choice):
            if choice == "+ Add Department":
                win.grab_release()
                new_dept = ctk.CTkInputDialog(
                    text="Enter new department name:",
                    title="Add Department"
                ).get_input()
                win.grab_set()
                if new_dept and new_dept.strip():
                    new_dept = new_dept.strip().title()
                    if new_dept not in DEPARTMENTS:
                        DEPARTMENTS.append(new_dept)
                        save_departments()
                    dept.configure(values=list(DEPARTMENTS) + ["+ Add Department"])
                    dept.set(new_dept)
                else:
                    dept.set(DEPARTMENTS[0])
            else:
                dept.set(choice)

        dept.configure(command=on_dept_change)

        def submit():
            try:
                msg = register_student(e_sid.get(), e_name.get(), e_email.get(),
                                       e_age.get(), dept.get(), e_phone.get())
                messagebox.showinfo("Saved", msg)
                win.destroy()
                self.refresh_table()
            except ValueError as err:
                messagebox.showerror("Error", str(err))

        ctk.CTkButton(win, text="Save Student", fg_color="#0F766E",
                      command=submit, width=300).pack(pady=15)

    # ---------------- FIND STUDENT ----------------
    def open_find(self):
        win = ctk.CTkToplevel(self)
        win.title("Find Student")
        win.geometry("400x340")
        win.grab_set()

        ctk.CTkLabel(win, text="Find Student",
                     font=("Arial", 18, "bold")).pack(pady=15)

        ctk.CTkLabel(win, text="Enter Student ID:",
                     font=("Arial", 13), text_color="#334155").pack(anchor="w", padx=50, pady=(5, 0))

        e_sid = ctk.CTkEntry(win, placeholder_text="e.g. S-1001", width=300)
        e_sid.pack(pady=6)

        result_frame = ctk.CTkFrame(win, fg_color="#F1F5F9", corner_radius=10, width=320, height=140)
        result_frame.pack(pady=10)
        result_frame.pack_propagate(False)

        result_label = ctk.CTkLabel(result_frame, text="",
                                    font=("Arial", 12), text_color="#1E293B",
                                    justify="left", wraplength=280)
        result_label.pack(padx=15, pady=10, anchor="w")

        def do_search(event=None):
            sid = e_sid.get().strip().upper()
            if not sid:
                messagebox.showwarning("Search", "Please enter a Student ID to search.")
                e_sid.focus_set()
                return

            info = students.get(sid)
            if info is None:
                result_label.configure(
                    text=f"No matching record found for ID '{sid}'.\n"
                         f"Please check the Student ID and try again.",
                    text_color="#DC2626"
                )
                messagebox.showinfo(
                    "Not Found",
                    f"No student with ID '{sid}' was found.\n"
                    f"Please check the ID and try again."
                )
                return

            marks = [m for m in info.get("courses", {}).values() if m is not None]
            avg = calculate_average(marks)
            avg_text = f"{avg:.1f}" if marks else "N/A"
            grade = get_grade(avg) if marks else "N/A"
            status = get_status(avg) if marks else "N/A"

            result_label.configure(
                text=(
                    f"Found Student:\n"
                    f"ID: {sid}\n"
                    f"Name: {info['name']}\n"
                    f"Department: {info['department']}\n"
                    f"Email: {info['email'] or '-'}\n"
                    f"Phone: {info.get('phone') or '-'}\n"
                    f"Age: {info['age']}\n"
                    f"Courses: {len(info.get('courses', {}))}\n"
                    f"Average: {avg_text}   Grade: {grade}   Status: {status}"
                ),
                text_color="#0F766E"
            )

            for row in self.tree.get_children():
                if str(self.tree.item(row)["values"][0]).upper() == sid:
                    self.tree.selection_set(row)
                    self.tree.focus(row)
                    self.tree.see(row)
                    break
            self.selected_sid = sid
            self.refresh_results()

        e_sid.bind("<Return>", do_search)

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(pady=5)

        ctk.CTkButton(btn_frame, text="Search", fg_color="#7C3AED",
                      hover_color="#6D28D9", width=140, height=36,
                      command=do_search).pack(side="left", padx=5)

        ctk.CTkButton(btn_frame, text="Close", fg_color="#64748B",
                      hover_color="#475569", width=110, height=36,
                      command=win.destroy).pack(side="left", padx=5)

        e_sid.focus_set()

    # ---------------- UPDATE STUDENT ----------------
    def open_update(self):
        if not self.selected_sid:
            messagebox.showwarning("Select", "Select a student from the table first.")
            return
        sid_to_update = str(self.selected_sid).strip().upper()
        if sid_to_update not in students:
            messagebox.showerror("Update", "Student not found. Refresh and select again.")
            return
        info = students[sid_to_update]
        win = ctk.CTkToplevel(self)
        win.title(f"Update Student — {sid_to_update}")
        win.geometry("420x500")
        win.grab_set()

        ctk.CTkLabel(win, text=f"Update {sid_to_update}",
                     font=("Arial", 18, "bold")).pack(pady=15)

        e_name = ctk.CTkEntry(win, width=300)
        e_name.insert(0, info["name"])
        e_name.pack(pady=6)

        e_email = ctk.CTkEntry(win, width=300)
        e_email.insert(0, info["email"])
        e_email.pack(pady=6)

        e_phone = ctk.CTkEntry(win, width=300)
        e_phone.insert(0, info.get("phone", ""))
        e_phone.pack(pady=6)

        e_age = ctk.CTkEntry(win, width=300)
        e_age.insert(0, str(info["age"]))
        e_age.pack(pady=6)

        dept_values = list(DEPARTMENTS) + ["+ Add Department"]
        dept = ctk.CTkOptionMenu(win, values=dept_values, width=300)
        dept.set(info["department"])
        dept.pack(pady=10)

        def on_dept_change(choice):
            if choice == "+ Add Department":
                win.grab_release()
                new_dept = ctk.CTkInputDialog(
                    text="Enter new department name:",
                    title="Add Department"
                ).get_input()
                win.grab_set()
                if new_dept and new_dept.strip():
                    new_dept = new_dept.strip().title()
                    if new_dept not in DEPARTMENTS:
                        DEPARTMENTS.append(new_dept)
                        save_departments()
                    dept.configure(values=list(DEPARTMENTS) + ["+ Add Department"])
                    dept.set(new_dept)
                else:
                    dept.set(info["department"])
            else:
                dept.set(choice)

        dept.configure(command=on_dept_change)

        def submit():
            try:
                msg = update_student(sid_to_update, e_name.get(), e_email.get(),
                                     e_age.get(), dept.get(), e_phone.get())
                self.selected_sid = sid_to_update
                win.destroy()
                self.refresh_table()
                # Re-select the updated student in the table.
                for row in self.tree.get_children():
                    values = self.tree.item(row)["values"]
                    if str(values[0]).strip().upper() == sid_to_update:
                        self.tree.selection_set(row)
                        self.tree.focus(row)
                        self.tree.see(row)
                        break
                self.refresh_results()
                messagebox.showinfo("Updated", msg)
            except ValueError as err:
                messagebox.showerror("Error", str(err))

        ctk.CTkButton(win, text="Save Changes", fg_color="#1D4ED8",
                      command=submit, width=300).pack(pady=15)

    def open_change_password(self):
        win = ctk.CTkToplevel(self)
        win.title("Change Password")
        win.geometry("400x340")
        win.grab_set()

        ctk.CTkLabel(win, text="Change Password",
                     font=("Arial", 18, "bold")).pack(pady=15)

        e_cur = ctk.CTkEntry(win, placeholder_text="Current Password", show="*", width=280)
        e_cur.pack(pady=6)
        e_new = ctk.CTkEntry(win, placeholder_text="New Password", show="*", width=280)
        e_new.pack(pady=6)
        e_con = ctk.CTkEntry(win, placeholder_text="Confirm New Password", show="*", width=280)
        e_con.pack(pady=6)

        def submit():
            try:
                msg = change_password(self.user, e_cur.get(), e_new.get(), e_con.get())
                messagebox.showinfo("Success", msg)
                win.destroy()
            except ValueError as err:
                messagebox.showerror("Error", str(err))

        ctk.CTkButton(win, text="Update Password", fg_color="#F59E0B",
                      command=submit, width=280).pack(pady=15)

    # ---------------- SCORE WINDOW ----------------
    def open_scores_window(self):
        if not self.selected_sid:
            messagebox.showwarning("Select", "Select a student from the main table first.")
            return

        win = ctk.CTkToplevel(self)
        win.title(f"Manage Scores — Student ({self.selected_sid})")
        win.geometry("860x580")
        win.configure(fg_color="#F1F5F9")
        win.grab_set()
        score_student_id = str(self.selected_sid).strip().upper()

        banner = ctk.CTkFrame(win, fg_color="#1E3A8A", corner_radius=0, height=80)
        banner.pack(fill="x")
        banner.pack_propagate(False)
        ctk.CTkLabel(banner, text=f"SCORES — Student {self.selected_sid}",
                     font=("Arial", 24, "bold"), text_color="white").pack(anchor="w", padx=25, pady=20)

        body = ctk.CTkFrame(win, fg_color="white", corner_radius=14,
                            border_width=2, border_color="#0F766E")
        body.pack(fill="both", expand=True, padx=20, pady=20)

        top = ctk.CTkFrame(body, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(20, 10))

        ctk.CTkLabel(top, text="Course", font=("Arial", 14, "bold"),
                     text_color="#1E3A8A").pack(side="left", padx=(0, 6))

        course_names = [v[0] for v in courses.values()]
        course_map = {v[0]: k for k, v in courses.items()}

        course_var = ctk.StringVar(value=course_names[0] if course_names else "Python")
        course_menu = ctk.CTkOptionMenu(top, values=course_names, width=170, height=36,
                                        variable=course_var)
        course_menu.pack(side="left", padx=(0, 8))

        def register_selected_course():
            sid = score_student_id
            cname = course_var.get().strip()
            code = course_map.get(cname)
            if sid not in students:
                messagebox.showerror("Student", "This student no longer exists.")
                return
            if not code:
                messagebox.showwarning("Course", "Please select a valid course.")
                return
            try:
                enroll(sid, code)
                refresh_scores()
                self.refresh_results()
                messagebox.showinfo("Course registered", f"{cname} registered for {students[sid]['name']}.")
            except ValueError as err:
                messagebox.showwarning("Course", str(err))

        ctk.CTkButton(top, text="Register Course", width=115, height=36,
                      fg_color="#1D4ED8", hover_color="#1E40AF",
                      command=register_selected_course).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(top, text="Score (0–100)", font=("Arial", 14, "bold"),
                     text_color="#1E3A8A").pack(side="left", padx=(0, 6))
        score_entry = ctk.CTkEntry(top, width=90, height=36)
        score_entry.pack(side="left", padx=(0, 12))

        add_row = ctk.CTkFrame(body, fg_color="#F8FAFC", corner_radius=8)
        add_row.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(add_row, text="New Course:", font=("Arial", 13, "bold"),
                     text_color="#334155").pack(side="left", padx=(12, 6), pady=8)
        new_course_entry = ctk.CTkEntry(add_row, placeholder_text="e.g. Informatics / Physics",
                                        width=220, height=32)
        new_course_entry.pack(side="left", padx=6, pady=8)

        def add_new_course():
            cname = new_course_entry.get().strip()
            if not cname:
                messagebox.showwarning("Course", "Enter a course name.")
                return
            base_code = "".join(ch for ch in cname.upper() if ch.isalnum())[:4] or "CRS"
            code = base_code
            counter = 1
            while code in courses:
                code = f"{base_code}{counter}"
                counter += 1
            courses[code] = (cname.title(), 3)
            save_data()
            new_names = [v[0] for v in courses.values()]
            course_map.clear()
            course_map.update({v[0]: k for k, v in courses.items()})
            course_menu.configure(values=new_names)
            course_var.set(cname.title())
            new_course_entry.delete(0, "end")
            messagebox.showinfo("Added", f"Course '{cname.title()}' added to list.")

        ctk.CTkButton(add_row, text="+ Add Course", width=110, height=32,
                      fg_color="#1D4ED8", hover_color="#1E40AF",
                      command=add_new_course).pack(side="left", padx=6, pady=8)

        summary_bar = ctk.CTkFrame(body, fg_color="#F1F5F9", corner_radius=10, height=50)
        summary_bar.pack(fill="x", padx=20, pady=(0, 14))
        summary_bar.pack_propagate(False)

        lbl_avg = ctk.CTkLabel(summary_bar, text="Average: N/A",
                               font=("Arial", 15, "bold"), text_color="#1E3A8A")
        lbl_avg.pack(side="left", padx=25)

        lbl_grade = ctk.CTkLabel(summary_bar, text="Grade: N/A",
                                 font=("Arial", 15, "bold"), text_color="#0F766E")
        lbl_grade.pack(side="left", padx=70)

        lbl_status = ctk.CTkLabel(summary_bar, text="Status: N/A",
                                  font=("Arial", 15, "bold"), text_color="#EA580C")
        lbl_status.pack(side="left", padx=50)

        scols = ("SUBJECT", "SCORE", "SUBJECT GRADE")
        stree = ttk.Treeview(body, columns=scols, show="headings", height=8)
        for c in scols:
            stree.heading(c, text=c)
            stree.column(c, anchor="center", width=200)
        stree.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        def refresh_scores():
            for r in stree.get_children():
                stree.delete(r)

            sid = score_student_id
            if not sid or sid not in students:
                lbl_avg.configure(text="Average: N/A")
                lbl_grade.configure(text="Grade: N/A")
                lbl_status.configure(text="Status: N/A")
                return

            info = students[sid]
            registered_courses = info.get("courses", {})
            marks = [mark for mark in registered_courses.values() if mark is not None]
            avg = calculate_average(marks)
            avg_text = f"{avg:.1f}" if marks else "N/A"
            avg_grade = get_grade(avg) if marks else "N/A"
            status = get_status(avg) if marks else "N/A"

            for code, mark in registered_courses.items():
                subject_name = courses.get(code, (code, 0))[0]
                score_text = f"{mark:g}" if mark is not None else "N/A"
                subject_grade = get_grade(mark) if mark is not None else "N/A"
                stree.insert("", "end", values=(
                    subject_name, score_text, subject_grade
                ))

            lbl_avg.configure(text=f"Average: {avg_text}")
            lbl_grade.configure(text=f"Grade: {avg_grade}")
            lbl_status.configure(text=f"Status: {status}")

            self.selected_sid = sid
            self.refresh_results()

        def save_score_action():
            sid = score_student_id
            if sid not in students:
                messagebox.showerror("Student", "This student no longer exists. Close and reopen Scores.")
                return

            cname = course_var.get().strip()
            code = course_map.get(cname)
            if not code:
                messagebox.showwarning("Course", "Please select a valid course.")
                return

            mark_text = score_entry.get().strip()
            if not mark_text:
                messagebox.showwarning("Score", "Please enter a score from 0 to 100.")
                score_entry.focus_set()
                return

            try:
                mark = float(mark_text)
            except ValueError:
                messagebox.showerror("Invalid score", "Score must be a number, for example 75 or 82.5.")
                score_entry.focus_set()
                return

            if not 0 <= mark <= 100:
                messagebox.showerror("Invalid score", "Score must be between 0 and 100.")
                score_entry.focus_set()
                return

            try:
                if code not in students[sid]["courses"]:
                    messagebox.showwarning("Course not registered", "Register this course for the student first.")
                    return
                enter_mark(sid, code, mark)

                self.selected_sid = sid
                score_entry.delete(0, "end")
                refresh_scores()
                self.refresh_results()
                messagebox.showinfo(
                    "Score saved",
                    f"{mark:g} saved for {students[sid]['name']} in {cname}."
                )
            except (ValueError, KeyError) as err:
                messagebox.showerror("Could not save score", str(err))

        def remove_score_action():
            cname = course_var.get()
            if not cname or cname not in course_map:
                return
            code = course_map[cname]
            sid = score_student_id
            if not sid or sid not in students:
                return
            info = students[sid]
            if code in info["courses"]:
                del info["courses"][code]
                save_data()
                refresh_scores()
                self.refresh_results()

        ctk.CTkButton(top, text="Save Score", width=110, height=38,
                      fg_color="#0F766E", hover_color="#115E59",
                      command=save_score_action).pack(side="left", padx=(0, 10))
        ctk.CTkButton(top, text="Remove", width=90, height=38,
                      fg_color="#DC2626", hover_color="#B91C1C",
                      command=remove_score_action).pack(side="left")

        refresh_scores()
        self.selected_sid = score_student_id
        self.refresh_results()

    def logout(self):
        if messagebox.askyesno("Log out", "Do you want to log out?"):
            self.show_login()


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    App().mainloop()