"""
Transaction Management Module (Book Issues & Returns)
Class 12 CBSE Computer Science - Library Management System

This module implements:
1. Issue a Book (atomic transaction, concurrency lock, 14-day due date)
2. Return a Book (atomic transaction, fine calculation at ₹2/day)
3. Display Currently Issued Books
4. Display Overdue Books (with dynamically calculated pending fine)
5. Display Student Borrowing History (active and returned)
6. Display Transaction Details (by issue ID)
"""

import sys
import os
import datetime
from datetime import date, timedelta
import mysql.connector
from mysql.connector import errorcode

# Ensure local imports work regardless of execution directory
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from database import get_connection, close_connection

# Constants (Class 12 CBSE policy)
FINE_PER_DAY = 2          # Overdue fine rate: ₹2 per day late
DEFAULT_LOAN_DAYS = 14     # Standard loan duration: 14 days


def _parse_date(d):
    """Helper to convert date or string 'YYYY-MM-DD' to datetime.date object."""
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
# A. ISSUE A BOOK
# =============================================================================

def issue_book(student_id=None, book_id=None, issue_date=None):
    """
    Issues a book to a student with atomic transaction safety.

    Requirements:
    1. Verify student exists.
    2. Verify book exists.
    3. Check available_copies > 0 (verified with row lock).
    4. Prevent the same student from having an active issue of the same book.
    5. Set issue_date to current date (or provided date).
    6. Set due_date to 14 days after issue date.
    7. Set return_date = NULL, fine = 0.
    8. Insert record into issued_books.
    9. Decrease books.available_copies by 1.
    10. Commit transaction or rollback on failure.

    Returns:
        int: Generated issue_id if successful, None otherwise.
    """
    # Interactive input if arguments omitted
    if student_id is None:
        print("\n--- ISSUE A BOOK ---")
        sid_input = input("Enter Student ID: ").strip()
        try:
            student_id = int(sid_input)
        except ValueError:
            print("[ERROR] Student ID must be a valid integer.")
            return None

    if book_id is None:
        bid_input = input("Enter Book ID: ").strip()
        try:
            book_id = int(bid_input)
        except ValueError:
            print("[ERROR] Book ID must be a valid integer.")
            return None

    try:
        student_id = int(student_id)
        book_id = int(book_id)
    except (ValueError, TypeError):
        print("[ERROR] Student ID and Book ID must be numeric integers.")
        return None

    # Determine dates
    try:
        issue_d = _parse_date(issue_date)
    except ValueError as e:
        print(f"[ERROR] Invalid issue date: {e}")
        return None

    due_d = issue_d + timedelta(days=DEFAULT_LOAN_DAYS)

    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        # Disable autocommit to manage explicit atomic transaction
        connection.autocommit = False
        cursor = connection.cursor()

        # Step 1: Verify student exists
        cursor.execute("SELECT student_name, class, section, roll_number FROM students WHERE student_id = %s;", (student_id,))
        student_row = cursor.fetchone()
        if not student_row:
            print(f"[ERROR] Student with ID {student_id} does not exist.")
            connection.rollback()
            return None
        student_name = student_row[0]

        # Step 2: Verify book exists and check available copies with row lock (FOR UPDATE)
        cursor.execute("""
            SELECT book_name, total_copies, available_copies
            FROM books
            WHERE book_id = %s
            FOR UPDATE;
        """, (book_id,))
        book_row = cursor.fetchone()
        if not book_row:
            print(f"[ERROR] Book with ID {book_id} does not exist.")
            connection.rollback()
            return None

        book_name, total_copies, available_copies = book_row

        # Step 3: Check availability
        if available_copies <= 0:
            print(f"[ERROR] Book '{book_name}' (ID: {book_id}) has no copies available for borrowing.")
            print(f"        Total Copies: {total_copies} | Available Copies: {available_copies}")
            connection.rollback()
            return None

        # Step 4: Check if student already has an active issue of this book
        cursor.execute("""
            SELECT issue_id, issue_date, due_date
            FROM issued_books
            WHERE student_id = %s AND book_id = %s AND return_date IS NULL;
        """, (student_id, book_id))
        active_issue = cursor.fetchone()
        if active_issue:
            print(f"[ERROR] Active issue already exists: Student '{student_name}' (ID: {student_id})")
            print(f"        already borrowed '{book_name}' on {active_issue[1]} (Issue ID: {active_issue[0]}).")
            print("        A student cannot borrow multiple copies of the same book simultaneously.")
            connection.rollback()
            return None

        # Step 5: Insert transaction record into issued_books
        insert_query = """
            INSERT INTO issued_books (book_id, student_id, issue_date, due_date, return_date, fine)
            VALUES (%s, %s, %s, %s, NULL, 0.00);
        """
        cursor.execute(insert_query, (book_id, student_id, issue_d, due_d))
        new_issue_id = cursor.lastrowid

        # Step 6: Decrease available_copies in books
        update_query = """
            UPDATE books
            SET available_copies = available_copies - 1
            WHERE book_id = %s;
        """
        cursor.execute(update_query, (book_id,))

        # Step 7: Commit entire transaction atomically
        connection.commit()

        # Display success receipt
        print("\n" + "=" * 65)
        print("          BOOK ISSUED SUCCESSFULLY - RECEIPT")
        print("=" * 65)
        print(f" Issue ID       : {new_issue_id}")
        print(f" Book Title     : {book_name} (ID: {book_id})")
        print(f" Student Name   : {student_name} (ID: {student_id})")
        print(f" Issue Date     : {issue_d.strftime('%Y-%m-%d')}")
        print(f" Due Date       : {due_d.strftime('%Y-%m-%d')} ({DEFAULT_LOAN_DAYS} days)")
        print(f" Remaining Stock: {available_copies - 1} available copy/copies")
        print("=" * 65 + "\n")

        return new_issue_id

    except mysql.connector.Error as err:
        if connection:
            connection.rollback()
        print(f"[ERROR] Database error during book issue: {err}")
        return None
    except Exception as e:
        if connection:
            connection.rollback()
        print(f"[ERROR] Unexpected error during book issue: {e}")
        return None
    finally:
        if connection:
            connection.autocommit = True
        close_connection(connection, cursor)


# =============================================================================
# B. RETURN A BOOK
# =============================================================================

def return_book(issue_id=None, return_date=None):
    """
    Returns an issued book and calculates any overdue fine with atomic safety.

    Fine policy:
        Overdue Days = max(0, Return Date - Due Date)
        Fine = Overdue Days * FINE_PER_DAY (₹2)

    Returns:
        dict: Return receipt dictionary if successful, None otherwise.
    """
    if issue_id is None:
        print("\n--- RETURN A BOOK ---")
        iid_input = input("Enter Issue ID: ").strip()
        try:
            issue_id = int(iid_input)
        except ValueError:
            print("[ERROR] Issue ID must be a valid integer.")
            return None

    try:
        issue_id = int(issue_id)
    except (ValueError, TypeError):
        print("[ERROR] Issue ID must be a numeric integer.")
        return None

    try:
        return_d = _parse_date(return_date)
    except ValueError as e:
        print(f"[ERROR] Invalid return date: {e}")
        return None

    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        connection.autocommit = False
        cursor = connection.cursor()

        # Step 1 & 2: Fetch issue record with row lock to prevent race conditions
        cursor.execute("""
            SELECT i.issue_id, i.book_id, i.student_id, i.issue_date, i.due_date,
                   i.return_date, i.fine, b.book_name, s.student_name
            FROM issued_books i
            JOIN books b ON i.book_id = b.book_id
            JOIN students s ON i.student_id = s.student_id
            WHERE i.issue_id = %s
            FOR UPDATE;
        """, (issue_id,))
        record = cursor.fetchone()

        if not record:
            print(f"[ERROR] Issue record with ID {issue_id} not found.")
            connection.rollback()
            return None

        (curr_issue_id, book_id, student_id, issue_d, due_d,
         existing_return_date, existing_fine, book_name, student_name) = record

        # Step 3: Check if already returned
        if existing_return_date is not None:
            print(f"[ERROR] Book already returned: Issue ID {issue_id} was returned on {existing_return_date}.")
            print(f"        Recorded Fine: ₹{existing_fine:.2f}")
            connection.rollback()
            return None

        # Ensure return_date is not prior to issue_date
        if return_d < issue_d:
            print(f"[ERROR] Return date ({return_d}) cannot be earlier than issue date ({issue_d}).")
            connection.rollback()
            return None

        # Step 4 & 5: Calculate overdue days
        overdue_days = max(0, (return_d - due_d).days)

        # Step 6: Calculate fine
        fine_amount = float(overdue_days * FINE_PER_DAY)

        # Step 7: Update issued_books
        update_issue_query = """
            UPDATE issued_books
            SET return_date = %s, fine = %s
            WHERE issue_id = %s;
        """
        cursor.execute(update_issue_query, (return_d, fine_amount, issue_id))

        # Step 8: Increase available_copies in books table
        update_book_query = """
            UPDATE books
            SET available_copies = available_copies + 1
            WHERE book_id = %s;
        """
        cursor.execute(update_book_query, (book_id,))

        # Step 9: Commit atomically
        connection.commit()

        receipt = {
            "issue_id": issue_id,
            "student_id": student_id,
            "student_name": student_name,
            "book_id": book_id,
            "book_name": book_name,
            "issue_date": issue_d,
            "due_date": due_d,
            "return_date": return_d,
            "overdue_days": overdue_days,
            "fine": fine_amount
        }

        # Display formatted return receipt
        print("\n" + "=" * 65)
        print("          BOOK RETURNED SUCCESSFULLY - RECEIPT")
        print("=" * 65)
        print(f" Issue ID       : {issue_id}")
        print(f" Student        : {student_name} (ID: {student_id})")
        print(f" Book           : {book_name} (ID: {book_id})")
        print(f" Issue Date     : {issue_d.strftime('%Y-%m-%d')}")
        print(f" Due Date       : {due_d.strftime('%Y-%m-%d')}")
        print(f" Return Date    : {return_d.strftime('%Y-%m-%d')}")
        print(f" Overdue Days   : {overdue_days}")
        if overdue_days > 0:
            print(f" Fine Rate      : ₹{FINE_PER_DAY} per day")
            print(f" Overdue Fine   : ₹{fine_amount:.2f}")
        else:
            print(" Overdue Fine   : ₹0.00 (Returned on or before due date)")
        print("=" * 65 + "\n")

        return receipt

    except mysql.connector.Error as err:
        if connection:
            connection.rollback()
        print(f"[ERROR] Database error during book return: {err}")
        return None
    except Exception as e:
        if connection:
            connection.rollback()
        print(f"[ERROR] Unexpected error during book return: {e}")
        return None
    finally:
        if connection:
            connection.autocommit = True
        close_connection(connection, cursor)


# =============================================================================
# C. DISPLAY CURRENTLY ISSUED BOOKS
# =============================================================================

def display_issued_books():
    """
    Displays all active borrowing records where return_date IS NULL.

    Returns:
        list: List of active issue tuples.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT i.issue_id, b.book_name, s.student_name, i.issue_date, i.due_date, 'ISSUED' AS status
            FROM issued_books i
            JOIN books b ON i.book_id = b.book_id
            JOIN students s ON i.student_id = s.student_id
            WHERE i.return_date IS NULL
            ORDER BY i.due_date ASC, i.issue_id ASC;
        """
        cursor.execute(query)
        records = cursor.fetchall()

        if not records:
            print("\n" + "-" * 75)
            print("No books are currently issued.")
            print("-" * 75)
            return []

        print("\n" + "=" * 95)
        print(f"{'CURRENTLY ISSUED BOOKS (ACTIVE BORROWINGS)':^95}")
        print("=" * 95)
        header = f"{'Issue ID':<10} | {'Book Name':<30} | {'Student Name':<22} | {'Issue Date':<12} | {'Due Date':<12}"
        print(header)
        print("-" * 95)
        for r in records:
            iid = str(r[0])
            bname = (r[1][:27] + "...") if len(r[1]) > 30 else r[1]
            sname = (r[2][:19] + "...") if len(r[2]) > 22 else r[2]
            idate = str(r[3])
            ddate = str(r[4])
            print(f"{iid:<10} | {bname:<30} | {sname:<22} | {idate:<12} | {ddate:<12}")
        print("=" * 95)
        print(f"Total Active Issues: {len(records)}\n")
        return records

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to retrieve issued books: {err}")
        return []
    finally:
        close_connection(connection, cursor)


# =============================================================================
# D. DISPLAY OVERDUE BOOKS
# =============================================================================

def display_overdue_books(current_date=None):
    """
    Displays active issues where due_date < current_date.
    Calculates pending fine dynamically without modifying database.

    Pending Fine = Overdue Days * FINE_PER_DAY (₹2)

    Returns:
        list: List of overdue dictionaries/tuples.
    """
    try:
        curr_d = _parse_date(current_date)
    except ValueError as e:
        print(f"[ERROR] Invalid current date: {e}")
        return []

    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT i.issue_id, b.book_name, s.student_name, i.issue_date, i.due_date
            FROM issued_books i
            JOIN books b ON i.book_id = b.book_id
            JOIN students s ON i.student_id = s.student_id
            WHERE i.return_date IS NULL AND i.due_date < %s
            ORDER BY i.due_date ASC;
        """
        cursor.execute(query, (curr_d,))
        records = cursor.fetchall()

        if not records:
            print("\n" + "-" * 75)
            print(f"No overdue books as of {curr_d.strftime('%Y-%m-%d')}.")
            print("-" * 75)
            return []

        overdue_list = []
        print("\n" + "=" * 105)
        title = f"OVERDUE BOOKS REPORT (As of {curr_d.strftime('%Y-%m-%d')})"
        print(f"{title:^105}")
        print("=" * 105)
        header = f"{'Issue ID':<10} | {'Book Name':<28} | {'Student Name':<20} | {'Due Date':<12} | {'Days Late':<10} | {'Pending Fine':<12}"
        print(header)
        print("-" * 105)

        for r in records:
            iid = r[0]
            bname = (r[1][:25] + "...") if len(r[1]) > 28 else r[1]
            sname = (r[2][:17] + "...") if len(r[2]) > 20 else r[2]
            due_d = r[4]
            days_late = (curr_d - due_d).days
            pending_fine = days_late * FINE_PER_DAY

            overdue_item = {
                "issue_id": iid,
                "book_name": r[1],
                "student_name": r[2],
                "due_date": due_d,
                "days_late": days_late,
                "pending_fine": pending_fine
            }
            overdue_list.append(overdue_item)

            fine_str = f"₹{pending_fine:.2f}"
            print(f"{str(iid):<10} | {bname:<28} | {sname:<20} | {str(due_d):<12} | {str(days_late):<10} | {fine_str:<12}")

        print("=" * 105)
        print(f"Total Overdue Issues: {len(overdue_list)}\n")
        return overdue_list

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to retrieve overdue books: {err}")
        return []
    finally:
        close_connection(connection, cursor)


# =============================================================================
# E. DISPLAY STUDENT BORROWING HISTORY
# =============================================================================

def student_borrowing_history(student_id=None):
    """
    Displays all borrowing records for a student, including both returned and active issues.

    Returns:
        list: List of borrowing history records.
    """
    if student_id is None:
        print("\n--- STUDENT BORROWING HISTORY ---")
        sid_input = input("Enter Student ID: ").strip()
        try:
            student_id = int(sid_input)
        except ValueError:
            print("[ERROR] Student ID must be a valid integer.")
            return []

    try:
        student_id = int(student_id)
    except (ValueError, TypeError):
        print("[ERROR] Student ID must be a numeric integer.")
        return []

    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()

        # Step 1: Verify student existence
        cursor.execute("SELECT student_name, class, section, roll_number FROM students WHERE student_id = %s;", (student_id,))
        student_info = cursor.fetchone()
        if not student_info:
            print(f"[ERROR] Student with ID {student_id} does not exist.")
            return []

        s_name, s_class, s_sec, s_roll = student_info

        # Step 2: Fetch history
        query = """
            SELECT i.issue_id, b.book_name, i.issue_date, i.due_date, i.return_date, i.fine,
                   CASE WHEN i.return_date IS NULL THEN 'ISSUED' ELSE 'RETURNED' END AS status
            FROM issued_books i
            JOIN books b ON i.book_id = b.book_id
            WHERE i.student_id = %s
            ORDER BY i.issue_date DESC, i.issue_id DESC;
        """
        cursor.execute(query, (student_id,))
        history = cursor.fetchall()

        print("\n" + "=" * 100)
        title = f"BORROWING HISTORY: {s_name} (ID: {student_id} | Class: {s_class}-{s_sec} | Roll: {s_roll})"
        print(f"{title:^100}")
        print("=" * 100)

        if not history:
            print(f"No borrowing history found for Student ID {student_id} ({s_name}).")
            print("=" * 100 + "\n")
            return []

        header = f"{'Issue ID':<9} | {'Book Name':<28} | {'Issue Date':<11} | {'Due Date':<11} | {'Return Date':<12} | {'Fine':<8} | {'Status':<9}"
        print(header)
        print("-" * 100)
        for h in history:
            iid = str(h[0])
            bname = (h[1][:25] + "...") if len(h[1]) > 28 else h[1]
            idate = str(h[2])
            ddate = str(h[3])
            rdate = str(h[4]) if h[4] else "Not Returned"
            fine = f"₹{h[5]:.2f}"
            status = str(h[6])
            print(f"{iid:<9} | {bname:<28} | {idate:<11} | {ddate:<11} | {rdate:<12} | {fine:<8} | {status:<9}")
        print("=" * 100)
        print(f"Total Transactions: {len(history)}\n")
        return history

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to retrieve borrowing history: {err}")
        return []
    finally:
        close_connection(connection, cursor)


# =============================================================================
# F. DISPLAY TRANSACTION DETAILS
# =============================================================================

def display_transaction_details(issue_id=None):
    """
    Displays full details of a particular transaction using its issue ID.

    Returns:
        dict: Transaction details if found, None otherwise.
    """
    if issue_id is None:
        print("\n--- VIEW TRANSACTION DETAILS ---")
        iid_input = input("Enter Issue ID: ").strip()
        try:
            issue_id = int(iid_input)
        except ValueError:
            print("[ERROR] Issue ID must be a valid integer.")
            return None

    try:
        issue_id = int(issue_id)
    except (ValueError, TypeError):
        print("[ERROR] Issue ID must be a numeric integer.")
        return None

    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT i.issue_id, i.book_id, b.book_name, b.author,
                   i.student_id, s.student_name, s.class, s.section, s.roll_number,
                   i.issue_date, i.due_date, i.return_date, i.fine,
                   CASE WHEN i.return_date IS NULL THEN 'ISSUED' ELSE 'RETURNED' END AS status
            FROM issued_books i
            JOIN books b ON i.book_id = b.book_id
            JOIN students s ON i.student_id = s.student_id
            WHERE i.issue_id = %s;
        """
        cursor.execute(query, (issue_id,))
        record = cursor.fetchone()

        if not record:
            print(f"[ERROR] Transaction record with Issue ID {issue_id} not found.")
            return None

        (iid, bid, bname, author, sid, sname, sclass, ssec, sroll,
         idate, ddate, rdate, fine, status) = record

        details = {
            "issue_id": iid,
            "book_id": bid,
            "book_name": bname,
            "author": author,
            "student_id": sid,
            "student_name": sname,
            "student_class": sclass,
            "student_section": ssec,
            "student_roll": sroll,
            "issue_date": idate,
            "due_date": ddate,
            "return_date": rdate,
            "fine": fine,
            "status": status
        }

        print("\n" + "=" * 65)
        print("              TRANSACTION RECORD DETAILS")
        print("=" * 65)
        print(f" Transaction Status: {status}")
        print(f" Issue ID          : {iid}")
        print("-" * 65)
        print(f" Book ID           : {bid}")
        print(f" Book Title        : {bname}")
        print(f" Author            : {author}")
        print("-" * 65)
        print(f" Student ID        : {sid}")
        print(f" Student Name      : {sname}")
        print(f" Class & Section   : {sclass} - {ssec}")
        print(f" Roll Number       : {sroll}")
        print("-" * 65)
        print(f" Issue Date        : {idate.strftime('%Y-%m-%d') if hasattr(idate, 'strftime') else idate}")
        print(f" Due Date          : {ddate.strftime('%Y-%m-%d') if hasattr(ddate, 'strftime') else ddate}")
        if rdate:
            print(f" Return Date       : {rdate.strftime('%Y-%m-%d') if hasattr(rdate, 'strftime') else rdate}")
            print(f" Recorded Fine     : ₹{fine:.2f}")
        else:
            print(f" Return Date       : Not Returned (Active Borrowing)")
            # Calculate live pending fine if overdue
            today = date.today()
            if today > ddate:
                pending_days = (today - ddate).days
                pending_fine = pending_days * FINE_PER_DAY
                print(f" Current Status    : OVERDUE by {pending_days} day(s)")
                print(f" Pending Fine      : ₹{pending_fine:.2f} (Calculated as of today)")
            else:
                print(f" Current Status    : On Time (Due in {(ddate - today).days} day(s))")
        print("=" * 65 + "\n")

        return details

    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to fetch transaction details: {err}")
        return None
    finally:
        close_connection(connection, cursor)


if __name__ == "__main__":
    print("Testing Transaction Management Module directly...")
    display_issued_books()
