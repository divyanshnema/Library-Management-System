"""
Service Integration Layer for Tkinter GUI
Class 12 CBSE Computer Science - Library Management System

Connects GUI views to the existing Stage 1-4 backend modules without
modifying backend business logic, duplicating rules, or triggering CLI input().
"""

import contextlib
import io
import os
import sys

# Ensure parent Library_Management_System directory is importable
PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(PACKAGE_DIR)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

import mysql.connector
import database
import books
import students
import transactions
import reports

FINE_PER_DAY = transactions.FINE_PER_DAY
DEFAULT_LOAN_DAYS = transactions.DEFAULT_LOAN_DAYS


def _run_silent(func, *args, **kwargs):
    """
    Executes an existing backend function while capturing its console output.
    Returns:
        tuple: (return_value, captured_stdout)
    """
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        result = func(*args, **kwargs)
    return result, buf.getvalue()


def _extract_status_message(output_text, default_msg):
    """Extracts the primary [ERROR] or [SUCCESS] message from backend stdout."""
    lines = [line.strip() for line in output_text.splitlines() if line.strip()]
    error_lines = []
    for i, line in enumerate(lines):
        if line.startswith("[ERROR]"):
            msg = line.replace("[ERROR]", "", 1).strip()
            # Include immediate indented/explanatory follow-up line if present
            if i + 1 < len(lines) and not lines[i + 1].startswith("["):
                msg = f"{msg} {lines[i + 1]}"
            error_lines.append(msg)
    if error_lines:
        return error_lines[0]

    for line in lines:
        if line.startswith("[SUCCESS]"):
            return line.replace("[SUCCESS]", "", 1).strip()

    return default_msg


# =============================================================================
# DATABASE STATUS
# =============================================================================

def check_db_connection():
    """
    Verifies live MySQL connectivity via database.get_connection().
    Returns:
        tuple: (is_connected: bool, message: str)
    """
    conn, output = _run_silent(database.get_connection)
    if conn is not None and conn.is_connected():
        try:
            cur = conn.cursor()
            cur.execute("SELECT VERSION(), DATABASE();")
            ver, db_name = cur.fetchone()
            database.close_connection(conn, cur)
            return True, f"MySQL Connected ({db_name} · v{ver})"
        except mysql.connector.Error as err:
            database.close_connection(conn)
            return False, f"Database error: {err}"
    msg = _extract_status_message(output, "Unable to connect to MySQL Server.")
    return False, msg


# =============================================================================
# BOOK OPERATIONS (Delegates to books.py)
# =============================================================================

def list_all_books():
    rows, output = _run_silent(books.display_all_books)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load books.")
    return rows or [], None


def list_available_books():
    rows, output = _run_silent(books.display_available_books)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load available books.")
    return rows or [], None


def search_books(search_type, search_term):
    rows, output = _run_silent(books.search_books, search_type, search_term)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Search failed.")
    return rows or [], None


def add_book(book_name, author, publisher, category, total_copies):
    try:
        copies_int = int(total_copies)
    except (ValueError, TypeError):
        return False, "Total copies must be a positive integer.", None

    new_id, output = _run_silent(
        books.add_book,
        book_name=book_name.strip(),
        author=author.strip(),
        publisher=publisher.strip(),
        category=category.strip(),
        total_copies=copies_int,
    )
    if new_id is not None:
        return True, _extract_status_message(output, f"Book added with ID {new_id}."), new_id
    return False, _extract_status_message(output, "Could not add book."), None


def update_book(book_id, book_name, author, publisher, category, total_copies):
    try:
        bid = int(book_id)
        copies_int = int(total_copies)
    except (ValueError, TypeError):
        return False, "Book ID and Total copies must be valid integers."

    ok, output = _run_silent(
        books.update_book,
        book_id=bid,
        book_name=book_name.strip(),
        author=author.strip(),
        publisher=publisher.strip(),
        category=category.strip(),
        total_copies=copies_int,
    )
    if ok:
        return True, _extract_status_message(output, f"Book ID {bid} updated successfully.")
    return False, _extract_status_message(output, "Could not update book.")


def delete_book(book_id):
    try:
        bid = int(book_id)
    except (ValueError, TypeError):
        return False, "Invalid Book ID."

    ok, output = _run_silent(books.delete_book, book_id=bid, confirm=True)
    if ok:
        return True, _extract_status_message(output, f"Book ID {bid} deleted.")
    return False, _extract_status_message(output, "Could not delete book.")


# =============================================================================
# STUDENT OPERATIONS (Delegates to students.py)
# =============================================================================

def list_all_students():
    rows, output = _run_silent(students.display_all_students)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load students.")
    return rows or [], None


def search_students(search_type, search_term):
    rows, output = _run_silent(students.search_students, search_type, search_term)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Student search failed.")
    return rows or [], None


def register_student(student_name, student_class, section, roll_number, phone_number):
    new_id, output = _run_silent(
        students.register_student,
        student_name=student_name.strip(),
        student_class=student_class.strip(),
        section=section.strip(),
        roll_number=roll_number.strip(),
        phone_number=phone_number.strip(),
    )
    if new_id is not None:
        return True, _extract_status_message(output, f"Student registered with ID {new_id}."), new_id
    return False, _extract_status_message(output, "Could not register student."), None


def update_student(student_id, student_name, student_class, section, roll_number, phone_number):
    try:
        sid = int(student_id)
    except (ValueError, TypeError):
        return False, "Invalid Student ID."

    ok, output = _run_silent(
        students.update_student,
        student_id=sid,
        student_name=student_name.strip(),
        student_class=student_class.strip(),
        section=section.strip(),
        roll_number=roll_number.strip(),
        phone_number=phone_number.strip(),
    )
    if ok:
        return True, _extract_status_message(output, f"Student ID {sid} updated successfully.")
    return False, _extract_status_message(output, "Could not update student.")


def delete_student(student_id):
    try:
        sid = int(student_id)
    except (ValueError, TypeError):
        return False, "Invalid Student ID."

    ok, output = _run_silent(students.delete_student, student_id=sid, confirm=True)
    if ok:
        return True, _extract_status_message(output, f"Student ID {sid} deleted.")
    return False, _extract_status_message(output, "Could not delete student.")


# =============================================================================
# TRANSACTION OPERATIONS (Delegates to transactions.py + read-only ledger views)
# =============================================================================

def issue_book(student_id, book_id):
    new_issue_id, output = _run_silent(transactions.issue_book, student_id=student_id, book_id=book_id)
    if new_issue_id is not None:
        return True, f"Book issued successfully (Issue ID: {new_issue_id}).", new_issue_id
    return False, _extract_status_message(output, "Failed to issue book."), None


def return_book(issue_id):
    receipt, output = _run_silent(transactions.return_book, issue_id=issue_id)
    if receipt is not None:
        fine = receipt.get("fine", 0.0)
        msg = f"Book returned successfully (Issue ID: {issue_id}). Fine: ₹{fine:.2f}"
        return True, msg, receipt
    return False, _extract_status_message(output, "Failed to return book."), None


def list_issued_books():
    rows, output = _run_silent(transactions.display_issued_books)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load active issues.")
    return rows or [], None


def list_overdue_books():
    rows, output = _run_silent(transactions.display_overdue_books)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load overdue books.")
    return rows or [], None


def get_student_history(student_id):
    rows, output = _run_silent(transactions.student_borrowing_history, student_id=student_id)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load student history.")
    return rows or [], None


def get_transaction_details(issue_id):
    details, output = _run_silent(transactions.display_transaction_details, issue_id=issue_id)
    if details is None:
        return None, _extract_status_message(output, "Transaction not found.")
    return details, None


def get_recent_transactions(limit=10):
    """
    Read-only query for Dashboard Recent Transactions table (active & returned).
    Returns list of tuples: (issue_id, student_name, book_name, issue_date, due_date, return_date, status)
    """
    conn = database.get_connection()
    if conn is None:
        return [], "Unable to connect to MySQL database."
    cursor = None
    try:
        cursor = conn.cursor()
        query = """
            SELECT i.issue_id, s.student_name, b.book_name, i.issue_date, i.due_date, i.return_date,
                   CASE
                       WHEN i.return_date IS NOT NULL THEN 'RETURNED'
                       WHEN i.due_date < CURDATE() THEN 'OVERDUE'
                       ELSE 'ISSUED'
                   END AS status
            FROM issued_books i
            JOIN students s ON i.student_id = s.student_id
            JOIN books b ON i.book_id = b.book_id
            ORDER BY i.issue_id DESC
            LIMIT %s;
        """
        cursor.execute(query, (int(limit),))
        return cursor.fetchall(), None
    except mysql.connector.Error as err:
        return [], f"Database error: {err}"
    finally:
        database.close_connection(conn, cursor)


def get_returned_books():
    """
    Read-only query for the Returned Books tab in Transactions screen.
    Returns list of tuples: (issue_id, student_name, book_name, issue_date, due_date, return_date, fine)
    """
    conn = database.get_connection()
    if conn is None:
        return [], "Unable to connect to MySQL database."
    cursor = None
    try:
        cursor = conn.cursor()
        query = """
            SELECT i.issue_id, s.student_name, b.book_name, i.issue_date, i.due_date, i.return_date, i.fine
            FROM issued_books i
            JOIN students s ON i.student_id = s.student_id
            JOIN books b ON i.book_id = b.book_id
            WHERE i.return_date IS NOT NULL
            ORDER BY i.return_date DESC, i.issue_id DESC;
        """
        cursor.execute(query)
        return cursor.fetchall(), None
    except mysql.connector.Error as err:
        return [], f"Database error: {err}"
    finally:
        database.close_connection(conn, cursor)


# =============================================================================
# REPORT OPERATIONS (Delegates to reports.py)
# =============================================================================

def get_library_summary_report():
    data, output = _run_silent(reports.library_summary_report)
    if data is None:
        return None, _extract_status_message(output, "Failed to load library summary.")
    return data, None


def get_book_inventory_report():
    data, output = _run_silent(reports.book_inventory_report)
    if data is None:
        return None, _extract_status_message(output, "Failed to load inventory report.")
    return data, None


def get_available_books_report():
    rows, output = _run_silent(reports.available_books_report)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load available books report.")
    return rows or [], None


def get_currently_issued_report():
    rows, output = _run_silent(reports.currently_issued_report)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load currently issued report.")
    return rows or [], None


def get_overdue_report():
    rows, output = _run_silent(reports.overdue_report)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load overdue report.")
    return rows or [], None


def get_student_borrowing_report():
    rows, output = _run_silent(reports.student_borrowing_report)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load student borrowing report.")
    return rows or [], None


def get_most_borrowed_books_report():
    rows, output = _run_silent(reports.most_borrowed_books_report)
    if not rows and "[ERROR]" in output:
        return [], _extract_status_message(output, "Failed to load most borrowed report.")
    return rows or [], None
