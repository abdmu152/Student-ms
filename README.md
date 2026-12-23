 College of Computing and Informatics
**Department of Software Engineering**
*Python Project*

## Group Members (Name & ID)
1. Abdulrehman Mustefa    - 0039/18
2. Amir Ayele             - 0185/10
3. Abdulsemed Mohamed     - 0022/17
4. Heyredin Abrar         - 0879/10
5. Abdulselam Kemal       - 0040/18

---

# Student Management System (SMS)

A simple desktop app built with Python to manage students, courses, scores, and grades. All your data is saved automatically so you don't lose anything when you close the app.

## The Interface Includes

* Login Screen
* Main Dashboard
* Register New Student
* Find Student
* Update Student
* Change Password
* Manage Scores

## What's Inside (The 5 Main Files)

The project is split into 5 small files so it is easy to read and organize:

1. **`config.py` (Settings & Defaults)**
   Keeps the basic starting info in one place: the list of departments, the default courses, and the names of the files where data gets saved.

2. **`auth.py` (Login & Security)**
   Handles logging in and changing passwords. It scrambles (hashes) passwords so they aren't saved as plain text,

    and automatically sets up `admin` / `admin123` the first time you open the app.

4. **`data_store.py` (Saving & Loading)**
   Saves all your students, courses, and scores into a file (`students_data.json`) and loads them back automatically when you reopen the program.

5. **`logic.py` (The Rules & Math)**
   Does the actual work behind the scenes—checking for mistakes (like invalid ages or emails),

   adding/updating/deleting students, enrolling them in courses, saving scores, and calculating averages, grades, and pass/fail status.

7. **`sms.py` (The Screens & Buttons)**
   Builds everything you see and click—the login screen, the main dashboard, the student tables, and

   the pop-up windows for registering students, finding students, updating students, changing passwords, and

   managing scores. Run this file to start the app.

## Extra Files

* **`full code`** — The entire program combined into one single file.
* **`requirements.txt`** — Lists `customtkinter` so anyone can install what the app needs with one command.
* **`.gitignore`** — Tells GitHub to skip temporary files and your private saved data (`password.json`, `students_data.json`).

## How to Install & Run

```bash
pip install -r requirements.txt
python sms.py
```

## Default Login

* **Username:** `admin`
* **Password:** `admin123` *(change it after logging in via **+ Change Password**)*
