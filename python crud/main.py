
import sqlite3
import os
import re
import shutil
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "students.db"


class UI:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    WHITE = "\033[97m"
    MAGENTA = "\033[95m"


if os.name == "nt":
    os.system("")


def color(text, shade):
    if os.getenv("NO_COLOR"):
        return str(text)
    return f"{shade}{text}{UI.RESET}"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def line():
    width = shutil.get_terminal_size((90, 20)).columns
    print(color("─" * min(width, 100), UI.BLUE))


def pause():
    input(color("\nPress ENTER to continue...", UI.DIM))


def connect_database():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(color(f"Database connection failed: {e}", UI.RED))
        return None


def create_tables(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            roll_no INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER NOT NULL CHECK(age BETWEEN 1 AND 120),
            branch TEXT NOT NULL,
            email TEXT NOT NULL COLLATE NOCASE UNIQUE
        );

        CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            details TEXT NOT NULL,
            timestamp TEXT NOT NULL
        );
    """)
    conn.commit()


def log_activity(conn, action, details):
    timestamp = datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")

    conn.execute("""
        INSERT INTO activity_log (action, details, timestamp)
        VALUES (?, ?, ?)
    """, (action, details, timestamp))


def get_number(message, minimum=1, maximum=None):
    while True:
        try:
            value = int(input(message))

            if value < minimum:
                print(color(f"Enter a number greater than or equal to {minimum}.", UI.RED))
                continue

            if maximum is not None and value > maximum:
                print(color(f"Enter a number no greater than {maximum}.", UI.RED))
                continue

            return value

        except ValueError:
            print(color("Invalid input. Please enter a whole number.", UI.RED))


def get_text(message):
    while True:
        value = input(message).strip()

        if value:
            return value

        print(color("This field cannot be empty.", UI.RED))


def get_name(message):
    while True:
        name = get_text(message)

        if len(name) < 2 or len(name) > 60:
            print(color("Name must contain 2 to 60 characters.", UI.RED))
        elif not re.fullmatch(r"[A-Za-z][A-Za-z .'-]*", name):
            print(color("Enter a valid name using letters and basic punctuation.", UI.RED))
        else:
            return name


def get_email(message):
    while True:
        email = input(message).strip().lower()

        if re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email):
            return email

        print(color("Please enter a valid email address.", UI.RED))


def get_branch(message):
    while True:
        branch = get_text(message)

        if len(branch) <= 50:
            return branch

        print(color("Branch name must be within 50 characters.", UI.RED))


def header(title):
    clear_screen()
    print(color("\n╔" + "═" * 68 + "╗", UI.BLUE))
    print(color("║" + title.center(68) + "║", UI.BLUE + UI.BOLD))
    print(color("╚" + "═" * 68 + "╝", UI.BLUE))
    print()


def print_message(message, shade=UI.GREEN):
    print(f"\n{color('◆ ' + message, shade)}")


def record_activity(conn, action, details):
    try:
        log_activity(conn, action, details)
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(color(f"Activity logging failed: {e}", UI.RED))


def dashboard(conn):
    header("CAMPUS RECORDS | DASHBOARD")

    try:
        cursor = conn.cursor()

        total = cursor.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        branches = cursor.execute(
            "SELECT COUNT(DISTINCT branch) FROM students"
        ).fetchone()[0]

        average_age = cursor.execute(
            "SELECT ROUND(AVG(age), 1) FROM students"
        ).fetchone()[0]

        latest = cursor.execute("""
            SELECT action, details, timestamp
            FROM activity_log
            ORDER BY id DESC
            LIMIT 5
        """).fetchall()

        branch_data = cursor.execute("""
            SELECT branch, COUNT(*) AS total
            FROM students
            GROUP BY branch
            ORDER BY total DESC, branch
            LIMIT 5
        """).fetchall()

        print(color("  OVERVIEW", UI.CYAN + UI.BOLD))
        line()

        print(f"  Total Students       : {color(total, UI.GREEN + UI.BOLD)}")
        print(f"  Registered Branches  : {color(branches, UI.CYAN + UI.BOLD)}")
        print(f"  Average Student Age  : {average_age if average_age is not None else 'N/A'}")

        print("\n" + color("  BRANCH DISTRIBUTION", UI.CYAN + UI.BOLD))
        line()

        if branch_data:
            for item in branch_data:
                print(f"  {item['branch']:<25} {item['total']} students")
        else:
            print("  No student data available.")

        print("\n" + color("  RECENT ACTIVITY", UI.CYAN + UI.BOLD))
        line()

        if latest:
            for item in latest:
                print(f"  [{item['timestamp']}]")
                print(f"  {color(item['action'], UI.GREEN)} - {item['details']}")
        else:
            print("  No recent activity.")

        line()

        print(f"\n  Database: {color('CONNECTED', UI.GREEN)}")
        print(f"  Storage : {DB_PATH.name}")

    except sqlite3.Error as e:
        print_message(f"Dashboard error: {e}", UI.RED)


def add_student(conn):
    header("REGISTER NEW STUDENT")

    roll_no = get_number("  Roll Number : ")
    name = get_name("  Full Name   : ")
    age = get_number("  Age         : ", 1, 120)
    branch = get_branch("  Branch      : ")
    email = get_email("  Email       : ")

    try:
        conn.execute("""
            INSERT INTO students (roll_no, name, age, branch, email)
            VALUES (?, ?, ?, ?, ?)
        """, (roll_no, name, age, branch, email))

        log_activity(
            conn,
            "STUDENT ADDED",
            f"{name} (Roll No: {roll_no})"
        )

        conn.commit()
        print_message("Student registered successfully!")

    except sqlite3.IntegrityError as e:
        conn.rollback()

        if "roll_no" in str(e).lower():
            print_message("This roll number already exists.", UI.RED)
        elif "email" in str(e).lower():
            print_message("This email is already registered.", UI.RED)
        else:
            print_message(f"Record could not be saved: {e}", UI.RED)

    except sqlite3.Error as e:
        conn.rollback()
        print_message(f"Database error: {e}", UI.RED)


def display_records(records):
    if not records:
        print_message("No student records found.", UI.YELLOW)
        return

    print()
    print(color(
        f"{'ROLL':<8} {'NAME':<21} {'AGE':<6} {'BRANCH':<17} {'EMAIL':<30}",
        UI.CYAN + UI.BOLD
    ))
    line()

    for student in records:
        print(
            f"{student['roll_no']:<8} "
            f"{student['name'][:20]:<21} "
            f"{student['age']:<6} "
            f"{student['branch'][:16]:<17} "
            f"{student['email'][:29]:<30}"
        )

    line()
    print(f"  Total records: {len(records)}")


def view_students(conn):
    header("STUDENT DIRECTORY")

    try:
        records = conn.execute("""
            SELECT * FROM students
            ORDER BY roll_no
        """).fetchall()

        display_records(records)

    except sqlite3.Error as e:
        print_message(f"Unable to retrieve records: {e}", UI.RED)


def search_student(conn):
    header("SMART STUDENT SEARCH")

    print("  Search using:")
    print("  1. Roll Number")
    print("  2. Student Name")
    print("  3. Branch")
    print("  4. Email")
    print("  5. Back to Menu")

    choice = input("\n  Select search type: ").strip()

    if choice == "5":
        return

    queries = {
        "2": ("name", "Enter student name: "),
        "3": ("branch", "Enter branch name: "),
        "4": ("email", "Enter email: ")
    }

    try:
        if choice == "1":
            roll = get_number("  Enter Roll Number: ")

            records = conn.execute(
                "SELECT * FROM students WHERE roll_no = ?",
                (roll,)
            ).fetchall()

        elif choice in queries:
            column, prompt = queries[choice]
            keyword = get_text(prompt)

            records = conn.execute(
                f"SELECT * FROM students WHERE {column} LIKE ? ORDER BY roll_no",
                (f"%{keyword}%",)
            ).fetchall()

        else:
            print_message("Invalid search option.", UI.RED)
            return

        display_records(records)

    except sqlite3.Error as e:
        print_message(f"Search failed: {e}", UI.RED)


def edit_student(conn):
    header("UPDATE STUDENT RECORD")

    roll_no = get_number("  Enter Roll Number: ")

    try:
        student = conn.execute(
            "SELECT * FROM students WHERE roll_no = ?",
            (roll_no,)
        ).fetchone()

        if not student:
            print_message("Student record not found.", UI.YELLOW)
            return

        print("\n  Current Details:")
        print(f"  Name   : {student['name']}")
        print(f"  Age    : {student['age']}")
        print(f"  Branch : {student['branch']}")
        print(f"  Email  : {student['email']}")

        print(color("\n  Press ENTER to retain the existing value.", UI.DIM))

        name_input = input(f"  New Name [{student['name']}]: ").strip()
        age_input = input(f"  New Age [{student['age']}]: ").strip()
        branch_input = input(f"  New Branch [{student['branch']}]: ").strip()
        email_input = input(f"  New Email [{student['email']}]: ").strip()

        name = student['name']
        age = student['age']
        branch = student['branch']
        email = student['email']

        if name_input:
            if len(name_input) < 2 or len(name_input) > 60 or not re.fullmatch(r"[A-Za-z][A-Za-z .'-]*", name_input):
                print_message("Invalid name. Update cancelled.", UI.RED)
                return
            name = name_input

        if age_input:
            if not age_input.isdigit() or not 1 <= int(age_input) <= 120:
                print_message("Invalid age. Update cancelled.", UI.RED)
                return
            age = int(age_input)

        if branch_input:
            if len(branch_input) > 50:
                print_message("Invalid branch. Update cancelled.", UI.RED)
                return
            branch = branch_input

        if email_input:
            if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email_input):
                print_message("Invalid email. Update cancelled.", UI.RED)
                return
            email = email_input.lower()

        conn.execute("""
            UPDATE students
            SET name = ?, age = ?, branch = ?, email = ?
            WHERE roll_no = ?
        """, (name, age, branch, email, roll_no))

        log_activity(
            conn,
            "STUDENT UPDATED",
            f"{name} (Roll No: {roll_no})"
        )

        conn.commit()
        print_message("Student details updated successfully!")

    except sqlite3.IntegrityError:
        conn.rollback()
        print_message("This email is already assigned to another student.", UI.RED)

    except sqlite3.Error as e:
        conn.rollback()
        print_message(f"Update failed: {e}", UI.RED)


def delete_student(conn):
    header("DELETE STUDENT RECORD")

    roll_no = get_number("  Enter Roll Number: ")

    try:
        student = conn.execute(
            "SELECT * FROM students WHERE roll_no = ?",
            (roll_no,)
        ).fetchone()

        if not student:
            print_message("Student record not found.", UI.YELLOW)
            return

        print("\n  Student selected for deletion:")
        print(f"  Roll Number : {student['roll_no']}")
        print(f"  Name        : {student['name']}")
        print(f"  Branch      : {student['branch']}")

        confirm = input(
            color("\n  Permanently delete this record? (y/n): ", UI.YELLOW)
        ).strip().lower()

        if confirm == "y":
            conn.execute(
                "DELETE FROM students WHERE roll_no = ?",
                (roll_no,)
            )

            log_activity(
                conn,
                "STUDENT DELETED",
                f"{student['name']} (Roll No: {roll_no})"
            )

            conn.commit()
            print_message("Student record deleted successfully!")

        else:
            print_message("Deletion cancelled.", UI.YELLOW)

    except sqlite3.Error as e:
        conn.rollback()
        print_message(f"Deletion failed: {e}", UI.RED)


def activity_history(conn):
    header("ACTIVITY HISTORY")

    try:
        records = conn.execute("""
            SELECT * FROM activity_log
            ORDER BY id DESC
            LIMIT 30
        """).fetchall()

        if not records:
            print_message("No activity has been recorded yet.", UI.YELLOW)
            return

        print(color(
            f"{'ID':<6} {'ACTION':<20} {'DETAILS':<35} {'TIMESTAMP':<25}",
            UI.CYAN + UI.BOLD
        ))
        line()

        for item in records:
            print(
                f"{item['id']:<6} "
                f"{item['action']:<20} "
                f"{item['details'][:34]:<35} "
                f"{item['timestamp']:<25}"
            )

        line()
        print("  Showing the latest 30 activities.")

    except sqlite3.Error as e:
        print_message(f"Unable to retrieve activity: {e}", UI.RED)


def display_menu():
    print(color("\n╔" + "═" * 68 + "╗", UI.BLUE))
    print(color("║" + " CAMPUS RECORDS | MANAGEMENT CONSOLE ".center(68) + "║", UI.BLUE + UI.BOLD))
    print(color("╚" + "═" * 68 + "╝", UI.BLUE))

    options = [
        ("01", "Dashboard", UI.CYAN),
        ("02", "Register New Student", UI.GREEN),
        ("03", "View All Students", UI.WHITE),
        ("04", "Search Student", UI.CYAN),
        ("05", "Update Student", UI.YELLOW),
        ("06", "Delete Student", UI.RED),
        ("07", "Activity History", UI.MAGENTA),
        ("08", "Exit Application", UI.WHITE)
    ]

    for number, title, shade in options:
        print(f"  {color(number, shade + UI.BOLD)}  {color(title, shade)}")

    print(color("\n" + "─" * 70, UI.BLUE))


def main():
    conn = connect_database()

    if conn is None:
        return

    try:
        create_tables(conn)

        while True:
            display_menu()

            choice = input(color("\n  Enter your choice (01-08): ", UI.CYAN)).strip()

            actions = {
                "1": dashboard,
                "01": dashboard,
                "2": add_student,
                "02": add_student,
                "3": view_students,
                "03": view_students,
                "4": search_student,
                "04": search_student,
                "5": edit_student,
                "05": edit_student,
                "6": delete_student,
                "06": delete_student,
                "7": activity_history,
                "07": activity_history
            }

            if choice in actions:
                actions[choice](conn)
                pause()

            elif choice in ("8", "08"):
                header("CAMPUS RECORDS | EXIT")
                print_message("Thank you for using Campus Records!")
                print(color("\n  Your student database has been preserved.", UI.CYAN))
                break

            else:
                print_message("Invalid choice. Please select 01-08.", UI.RED)
                pause()

    except sqlite3.Error as e:
        print_message(f"Database error: {e}", UI.RED)

    except (KeyboardInterrupt, EOFError):
        print(color("\n\nApplication interrupted.", UI.YELLOW))

    finally:
        conn.close()
        print(color("Database connection closed.", UI.DIM))


if __name__ == "__main__":
    main()
