"""
Reports & Library Statistics Module
Class 12 CBSE Computer Science - Library Management System

This module implements:
1. Complete Book Inventory Report (distinct titles, total & available copies, issued copies)
2. Available Books Report (available_copies > 0)
3. Currently Issued Books Report (active issues with student & due date)
4. Overdue Books Report (with dynamic pending fine calculated using transactions.FINE_PER_DAY)
5. Student-wise Borrowing Report (borrowing history & active borrowings per student)
6. Most Borrowed Books Report (ranking books by issue frequency)
7. Library Summary Dashboard (comprehensive KPI overview)
"""

import sys
import os
import datetime
from datetime import date
import mysql.connector

# Ensure local imports work regardless of execution directory
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from database import get_connection, close_connection
from transactions import FINE_PER_DAY


def _parse_date(d):
    """Helper to convert date or 'YYYY-MM-DD' string to datetime.date object."""
    if d is None:
        return date.today()
    if isinstance(d, date):
        return d
    if isinstance(d, datetime.datetime):
        return d.date()
    if isinstance(d, str):
        return datetime.datetime.strptime(d.strip(), "%Y-%m-%d").date()
    raise ValueError(f"Unsupported date format: {d}")


# =============================================================================
# A. COMPLETE BOOK INVENTORY REPORT
# =============================================================================

def book_inventory_report():
    """
    Displays complete inventory of books, including total, available, and issued copies.

    Calculation:
        Currently Issued = Total Copies - Available Copies

    Returns:
        dict: Inventory summary and list of book records.
    """
    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT book_id, book_name, author, category, total_copies, available_copies,
                   (total_copies - available_copies) AS issued_copies
            FROM books
            ORDER BY book_id ASC;
        """
        cursor.execute(query)
        records = cursor.fetchall()

        total_titles = len(records)
        total_physical = sum(r[4] for r in records) if records else 0
        total_avail = sum(r[5] for r in records) if records else 0
        total_issued = sum(r[6] for r in records) if records else 0

        print("\n" + "=" * 115)
        print(f"{'COMPLETE BOOK INVENTORY REPORT':^115}")
        print("=" * 115)

        if not records:
            print(f"{'No books found in the library inventory.':^115}")
            print("=" * 115 + "\n")
            return {
                "books": [],
                "total_titles": 0,
                "total_physical_copies": 0,
                "total_available_copies": 0,
                "total_issued_copies": 0
            }

        header = f"{'ID':<6} | {'Book Name':<32} | {'Author':<22} | {'Category':<16} | {'Total':<7} | {'Avail':<7} | {'Issued':<7}"
        print(header)
        print("-" * 115)
        for r in records:
            bid = str(r[0])
            bname = (r[1][:29] + "...") if len(r[1]) > 32 else r[1]
            author = (r[2][:19] + "...") if len(r[2]) > 22 else r[2]
            cat = (r[3][:13] + "...") if r[3] and len(r[3]) > 16 else (r[3] or "N/A")
            tot = str(r[4])
            avail = str(r[5])
            iss = str(r[6])
            print(f"{bid:<6} | {bname:<32} | {author:<22} | {cat:<16} | {tot:<7} | {avail:<7} | {iss:<7}")

        print("=" * 115)
        summary_line = (f"Summary: Distinct Titles: {total_titles} | "
                        f"Physical Copies: {total_physical} | "
                        f"Available: {total_avail} | "
                        f"Currently Issued: {total_issued}")
        print(f"{summary_line:^115}")
        print("=" * 115 + "\n")

        return {
            "books": records,
            "total_titles": total_titles,
            "total_physical_copies": total_physical,
            "total_available_copies": total_avail,
            "total_issued_copies": total_issued
        }

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to generate inventory report: {err}")
        return None
    finally:
        close_connection(connection, cursor)


# =============================================================================
# B. AVAILABLE BOOKS REPORT
# =============================================================================

def available_books_report():
    """
    Displays all books with available_copies > 0.

    Returns:
        list: Available books records.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT book_id, book_name, author, category, available_copies
            FROM books
            WHERE available_copies > 0
            ORDER BY book_name ASC;
        """
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n" + "=" * 95)
        print(f"{'AVAILABLE BOOKS REPORT (IN STOCK)':^95}")
        print("=" * 95)

        if not records:
            print(f"{'No books currently available for borrowing in stock.':^95}")
            print("=" * 95 + "\n")
            return []

        header = f"{'ID':<6} | {'Book Name':<36} | {'Author':<24} | {'Category':<14} | {'Available':<9}"
        print(header)
        print("-" * 95)
        for r in records:
            bid = str(r[0])
            bname = (r[1][:33] + "...") if len(r[1]) > 36 else r[1]
            author = (r[2][:21] + "...") if len(r[2]) > 24 else r[2]
            cat = (r[3][:11] + "...") if r[3] and len(r[3]) > 14 else (r[3] or "N/A")
            avail = str(r[4])
            print(f"{bid:<6} | {bname:<36} | {author:<24} | {cat:<14} | {avail:<9}")

        print("=" * 95)
        print(f"Total Available Titles: {len(records)} | Total Available Copies: {sum(r[4] for r in records)}\n")
        return records

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to generate available books report: {err}")
        return []
    finally:
        close_connection(connection, cursor)


# =============================================================================
# C. CURRENTLY ISSUED BOOKS REPORT
# =============================================================================

def currently_issued_report():
    """
    Displays all currently active borrowing transactions (return_date IS NULL).

    Returns:
        list: Active borrowing records.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT i.issue_id, s.student_name, b.book_name, i.issue_date, i.due_date
            FROM issued_books i
            JOIN students s ON i.student_id = s.student_id
            JOIN books b ON i.book_id = b.book_id
            WHERE i.return_date IS NULL
            ORDER BY i.due_date ASC, i.issue_id ASC;
        """
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n" + "=" * 95)
        print(f"{'CURRENTLY ISSUED BOOKS REPORT':^95}")
        print("=" * 95)

        if not records:
            print(f"{'No books are currently issued.':^95}")
            print("=" * 95 + "\n")
            return []

        header = f"{'Issue ID':<10} | {'Student Name':<24} | {'Book Name':<32} | {'Issue Date':<12} | {'Due Date':<12}"
        print(header)
        print("-" * 95)
        for r in records:
            iid = str(r[0])
            sname = (r[1][:21] + "...") if len(r[1]) > 24 else r[1]
            bname = (r[2][:29] + "...") if len(r[2]) > 32 else r[2]
            idate = str(r[3])
            ddate = str(r[4])
            print(f"{iid:<10} | {sname:<24} | {bname:<32} | {idate:<12} | {ddate:<12}")

        print("=" * 95)
        print(f"Total Currently Issued: {len(records)}\n")
        return records

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to generate currently issued report: {err}")
        return []
    finally:
        close_connection(connection, cursor)


# =============================================================================
# D. OVERDUE BOOKS REPORT
# =============================================================================

def overdue_report(current_date=None):
    """
    Displays active issues where due_date < current_date.
    Uses FINE_PER_DAY imported from transactions module.
    Pending fine is calculated dynamically without modifying the database.

    Returns:
        list: List of overdue dictionaries.
    """
    try:
        curr_d = _parse_date(current_date)
    except ValueError as e:
        print(f"[ERROR] Invalid date provided: {e}")
        return []

    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT i.issue_id, s.student_name, b.book_name, i.due_date
            FROM issued_books i
            JOIN students s ON i.student_id = s.student_id
            JOIN books b ON i.book_id = b.book_id
            WHERE i.return_date IS NULL AND i.due_date < %s
            ORDER BY i.due_date ASC;
        """
        cursor.execute(query, (curr_d,))
        records = cursor.fetchall()

        print("\n" + "=" * 105)
        title = f"OVERDUE BOOKS REPORT (Calculated as of {curr_d.strftime('%Y-%m-%d')})"
        print(f"{title:^105}")
        print("=" * 105)

        if not records:
            print(f"{'No overdue books found as of this date.':^105}")
            print("=" * 105 + "\n")
            return []

        header = f"{'Issue ID':<10} | {'Student Name':<22} | {'Book Name':<30} | {'Due Date':<12} | {'Days Late':<10} | {'Pending Fine':<12}"
        print(header)
        print("-" * 105)

        overdue_items = []
        for r in records:
            iid = r[0]
            sname = (r[1][:19] + "...") if len(r[1]) > 22 else r[1]
            bname = (r[2][:27] + "...") if len(r[2]) > 30 else r[2]
            due_d = r[3]
            days_late = max(0, (curr_d - due_d).days)
            pending_fine = float(days_late * FINE_PER_DAY)

            overdue_items.append({
                "issue_id": iid,
                "student_name": r[1],
                "book_name": r[2],
                "due_date": due_d,
                "days_late": days_late,
                "pending_fine": pending_fine
            })

            fine_str = f"₹{pending_fine:.2f}"
            print(f"{str(iid):<10} | {sname:<22} | {bname:<30} | {str(due_d):<12} | {str(days_late):<10} | {fine_str:<12}")

        total_pending = sum(item["pending_fine"] for item in overdue_items)
        print("=" * 105)
        print(f"Total Overdue: {len(overdue_items)} book(s) | Total Pending Fine: ₹{total_pending:.2f}\n")
        return overdue_items

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to generate overdue report: {err}")
        return []
    finally:
        close_connection(connection, cursor)


# =============================================================================
# E. STUDENT-WISE BORROWING REPORT
# =============================================================================

def student_borrowing_report():
    """
    Displays all registered students along with their borrowing statistics:
    Total Transactions, Currently Issued Books, and Returned Books.
    Students with 0 transactions are included.

    Returns:
        list: List of student borrowing summary records.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT s.student_id, s.student_name, s.class, s.section,
                   COUNT(i.issue_id) AS total_borrowed,
                   SUM(CASE WHEN i.return_date IS NULL AND i.issue_id IS NOT NULL THEN 1 ELSE 0 END) AS currently_issued,
                   SUM(CASE WHEN i.return_date IS NOT NULL THEN 1 ELSE 0 END) AS returned_books
            FROM students s
            LEFT JOIN issued_books i ON s.student_id = i.student_id
            GROUP BY s.student_id, s.student_name, s.class, s.section
            ORDER BY s.class ASC, s.section ASC, s.student_id ASC;
        """
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n" + "=" * 95)
        print(f"{'STUDENT-WISE BORROWING REPORT':^95}")
        print("=" * 95)

        if not records:
            print(f"{'No students registered in the system.':^95}")
            print("=" * 95 + "\n")
            return []

        header = f"{'ID':<6} | {'Student Name':<26} | {'Class':<8} | {'Sec':<5} | {'Total Issues':<13} | {'Active':<8} | {'Returned':<8}"
        print(header)
        print("-" * 95)
        for r in records:
            sid = str(r[0])
            sname = (r[1][:23] + "...") if len(r[1]) > 26 else r[1]
            sclass = str(r[2])
            ssec = str(r[3])
            tot = str(r[4])
            act = str(r[5])
            ret = str(r[6])
            print(f"{sid:<6} | {sname:<26} | {sclass:<8} | {ssec:<5} | {tot:<13} | {act:<8} | {ret:<8}")

        print("=" * 95)
        print(f"Total Registered Students: {len(records)}\n")
        return records

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to generate student borrowing report: {err}")
        return []
    finally:
        close_connection(connection, cursor)


# =============================================================================
# F. MOST BORROWED BOOKS REPORT
# =============================================================================

def most_borrowed_books_report():
    """
    Displays books ranked by borrowing frequency based on transaction history.
    Sorted by highest issue count first.

    Returns:
        list: Ranked list of most borrowed books.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT b.book_id, b.book_name, b.author, b.category, COUNT(i.issue_id) AS times_issued
            FROM books b
            JOIN issued_books i ON b.book_id = i.book_id
            GROUP BY b.book_id, b.book_name, b.author, b.category
            ORDER BY times_issued DESC, b.book_name ASC;
        """
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n" + "=" * 95)
        print(f"{'MOST BORROWED BOOKS REPORT (POPULARITY RANKING)':^95}")
        print("=" * 95)

        if not records:
            print(f"{'No borrowing transactions recorded in the library yet.':^95}")
            print("=" * 95 + "\n")
            return []

        header = f"{'Rank':<6} | {'ID':<6} | {'Book Name':<34} | {'Author':<22} | {'Times Issued':<12}"
        print(header)
        print("-" * 95)
        for rank, r in enumerate(records, start=1):
            bid = str(r[0])
            bname = (r[1][:31] + "...") if len(r[1]) > 34 else r[1]
            author = (r[2][:19] + "...") if len(r[2]) > 22 else r[2]
            times = str(r[4])
            print(f"{rank:<6} | {bid:<6} | {bname:<34} | {author:<22} | {times:<12}")

        print("=" * 95)
        print(f"Total Unique Titles Borrowed: {len(records)}\n")
        return records

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to generate most borrowed books report: {err}")
        return []
    finally:
        close_connection(connection, cursor)


# =============================================================================
# G. LIBRARY SUMMARY REPORT
# =============================================================================

def library_summary_report(current_date=None):
    """
    Displays an overall library summary KPI dashboard:
    - Total registered books (titles)
    - Total physical copies
    - Total available copies
    - Total currently issued copies
    - Total registered students
    - Total borrowing transactions
    - Currently active issues
    - Total returned transactions
    - Number of overdue issues

    Returns:
        dict: Summary statistics dictionary.
    """
    try:
        curr_d = _parse_date(current_date)
    except ValueError as e:
        print(f"[ERROR] Invalid date provided: {e}")
        return None

    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor()

        # 1. Book stats
        cursor.execute("""
            SELECT COUNT(*),
                   COALESCE(SUM(total_copies), 0),
                   COALESCE(SUM(available_copies), 0)
            FROM books;
        """)
        distinct_books, total_physical, total_available = cursor.fetchone()
        distinct_books = int(distinct_books)
        total_physical = int(total_physical)
        total_available = int(total_available)
        issued_copies = total_physical - total_available

        # 2. Student stats
        cursor.execute("SELECT COUNT(*) FROM students;")
        total_students = int(cursor.fetchone()[0])

        # 3. Transaction stats
        cursor.execute("""
            SELECT COUNT(*),
                   COALESCE(SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END), 0),
                   COALESCE(SUM(CASE WHEN return_date IS NOT NULL THEN 1 ELSE 0 END), 0),
                   COALESCE(SUM(CASE WHEN return_date IS NULL AND due_date < %s THEN 1 ELSE 0 END), 0)
            FROM issued_books;
        """, (curr_d,))
        total_tx, active_issues, returned_tx, overdue_count = cursor.fetchone()
        total_tx = int(total_tx)
        active_issues = int(active_issues)
        returned_tx = int(returned_tx)
        overdue_count = int(overdue_count)

        summary_data = {
            "total_registered_books": distinct_books,
            "total_physical_copies": total_physical,
            "total_available_copies": total_available,
            "total_issued_copies": issued_copies,
            "total_registered_students": total_students,
            "total_borrowing_transactions": total_tx,
            "currently_active_issues": active_issues,
            "total_returned_transactions": returned_tx,
            "number_of_overdue_issues": overdue_count,
            "report_date": curr_d
        }

        print("\n" + "=" * 65)
        print(f"{'LIBRARY MANAGEMENT SYSTEM - SUMMARY DASHBOARD':^65}")
        print(f"{'(As of ' + curr_d.strftime('%Y-%m-%d') + ')':^65}")
        print("=" * 65)
        print(" [BOOK INVENTORY]")
        print(f"  * Distinct Book Titles       : {distinct_books}")
        print(f"  * Total Physical Book Copies : {total_physical}")
        print(f"  * Total Available Copies     : {total_available}")
        print(f"  * Currently Issued Copies    : {issued_copies}")
        print("-" * 65)
        print(" [MEMBERSHIP]")
        print(f"  * Total Registered Students  : {total_students}")
        print("-" * 65)
        print(" [CIRCULATION & TRANSACTIONS]")
        print(f"  * Total Borrowing Records    : {total_tx}")
        print(f"  * Currently Active Issues    : {active_issues}")
        print(f"  * Total Returned Books       : {returned_tx}")
        print(f"  * Currently Overdue Books    : {overdue_count}")
        print("=" * 65 + "\n")

        return summary_data

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to generate library summary report: {err}")
        return None
    finally:
        close_connection(connection, cursor)


if __name__ == "__main__":
    print("Testing Reports Module directly...")
    library_summary_report()
