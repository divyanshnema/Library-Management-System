"""
Student Management Module
Class 12 CBSE Computer Science - Library Management System

This module implements:
1. Register New Student (validates inputs, catches duplicate class/section/roll)
2. Display All Students (tabular format)
3. Search Student (by ID, Name, Roll Number)
4. Update Student Details (prevents duplicates during update)
5. Delete Student (with transaction history check and confirmation)
"""

import sys
import os
import mysql.connector
from mysql.connector import errorcode

# Ensure local imports work regardless of execution directory
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from database import get_connection, close_connection


def validate_phone_number(phone):
    """
    Validates the phone number format.
    Phone is optional; if provided, it must be between 10 and 15 digits (optional leading '+').

    Returns:
        tuple: (bool is_valid, str cleaned_phone)
    """
    if phone is None:
        return True, ""
    cleaned = str(phone).strip()
    if not cleaned:
        return True, ""

    test_str = cleaned[1:] if cleaned.startswith("+") else cleaned
    if test_str.isdigit() and (10 <= len(test_str) <= 15):
        return True, cleaned
    return False, cleaned


def print_students_table(students, title="REGISTERED STUDENTS"):
    """
    Displays student records in a formatted table.
    Each record: (student_id, student_name, class, section, roll_number, phone_number)
    """
    if not students:
        print("\n" + "-" * 75)
        print("No student records found.")
        print("-" * 75)
        return

    print("\n" + "=" * 90)
    print(f"{title:^90}")
    print("=" * 90)
    header = f"{'ID':<6} | {'Student Name':<28} | {'Class':<10} | {'Section':<8} | {'Roll No':<10} | {'Phone':<15}"
    print(header)
    print("-" * 90)
    for s in students:
        s_id = str(s[0])
        s_name = (s[1][:25] + "...") if s[1] and len(s[1]) > 28 else (s[1] or "")
        s_class = str(s[2] or "")
        s_sec = str(s[3] or "")
        s_roll = str(s[4] or "")
        s_phone = str(s[5] or "N/A")
        row = f"{s_id:<6} | {s_name:<28} | {s_class:<10} | {s_sec:<8} | {s_roll:<10} | {s_phone:<15}"
        print(row)
    print("=" * 90)
    print(f"Total Records: {len(students)}\n")


def register_student(student_name=None, student_class=None, section=None, roll_number=None, phone_number=None):
    """
    Registers a new student in the system.
    Can be used interactively (prompts librarian) or programmatically with arguments.

    Returns:
        int: Generated student_id if successful, None otherwise.
    """
    if student_name is None:
        print("\n--- REGISTER NEW STUDENT ---")
        student_name = input("Enter Student Name (mandatory): ").strip()
        student_class = input("Enter Class (e.g. 11, 12) (mandatory): ").strip()
        section = input("Enter Section (e.g. A, B) (mandatory): ").strip().upper()
        roll_number = input("Enter Roll Number (mandatory): ").strip()
        phone_number = input("Enter Phone Number (optional, 10-15 digits): ").strip()

    # Clean inputs
    student_name = str(student_name).strip() if student_name is not None else ""
    student_class = str(student_class).strip() if student_class is not None else ""
    section = str(section).strip().upper() if section is not None else ""
    roll_number = str(roll_number).strip() if roll_number is not None else ""

    # Validate mandatory fields
    if not student_name:
        print("[ERROR] Student name is mandatory and cannot be empty.")
        return None
    if not student_class:
        print("[ERROR] Class is mandatory and cannot be empty.")
        return None
    if not section:
        print("[ERROR] Section is mandatory and cannot be empty.")
        return None
    if not roll_number:
        print("[ERROR] Roll number is mandatory and cannot be empty.")
        return None

    # Validate phone number
    is_valid_phone, cleaned_phone = validate_phone_number(phone_number)
    if not is_valid_phone:
        print(f"[ERROR] Invalid phone number '{phone_number}'. Must contain 10-15 digits.")
        return None

    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            INSERT INTO students (student_name, class, section, roll_number, phone_number)
            VALUES (%s, %s, %s, %s, %s);
        """
        params = (student_name, student_class, section, roll_number, cleaned_phone if cleaned_phone else None)
        cursor.execute(query, params)
        connection.commit()
        new_id = cursor.lastrowid
        print(f"[SUCCESS] Student '{student_name}' registered successfully! Assigned Student ID: {new_id}")
        return new_id
    except mysql.connector.Error as err:
        connection.rollback()
        if err.errno == errorcode.ER_DUP_ENTRY:
            print(f"[ERROR] Duplicate registration: A student with Class '{student_class}', Section '{section}', and Roll Number '{roll_number}' already exists.")
        else:
            print(f"[ERROR] Database error during student registration: {err}")
        return None
    finally:
        close_connection(connection, cursor)


def display_all_students():
    """
    Retrieves and displays all registered students in a formatted table.

    Returns:
        list: List of student records.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT student_id, student_name, class, section, roll_number, phone_number
            FROM students
            ORDER BY class ASC, section ASC, roll_number ASC;
        """
        cursor.execute(query)
        students = cursor.fetchall()
        print_students_table(students, title="ALL REGISTERED STUDENTS")
        return students
    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to retrieve students: {err}")
        return []
    finally:
        close_connection(connection, cursor)


def search_students(search_type=None, search_term=None):
    """
    Searches students by:
    1: Student ID (exact match)
    2: Student Name (partial match)
    3: Roll Number (exact/partial match)

    Returns:
        list: List of matching student records.
    """
    if search_type is None:
        print("\n--- SEARCH STUDENTS ---")
        print("1. Search by Student ID")
        print("2. Search by Student Name")
        print("3. Search by Roll Number")
        choice = input("Enter your choice (1-3): ").strip()
        try:
            search_type = int(choice)
        except ValueError:
            print("[ERROR] Invalid choice. Please enter 1, 2, or 3.")
            return []

    if search_term is None:
        search_term = input("Enter search keyword/value: ").strip()

    if not str(search_term).strip():
        print("[ERROR] Search term cannot be empty.")
        return []

    search_str = str(search_term).strip()

    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        if search_type == 1:
            try:
                student_id = int(search_str)
            except ValueError:
                print("[ERROR] Student ID must be a numeric integer.")
                return []
            query = """
                SELECT student_id, student_name, class, section, roll_number, phone_number
                FROM students
                WHERE student_id = %s
                ORDER BY student_id ASC;
            """
            params = (student_id,)
            title = f"SEARCH RESULTS: Student ID = {student_id}"
        elif search_type == 2:
            query = """
                SELECT student_id, student_name, class, section, roll_number, phone_number
                FROM students
                WHERE student_name LIKE %s
                ORDER BY class ASC, section ASC, roll_number ASC;
            """
            params = (f"%{search_str}%",)
            title = f"SEARCH RESULTS: Name contains '{search_str}'"
        elif search_type == 3:
            query = """
                SELECT student_id, student_name, class, section, roll_number, phone_number
                FROM students
                WHERE roll_number LIKE %s
                ORDER BY class ASC, section ASC, roll_number ASC;
            """
            params = (f"%{search_str}%",)
            title = f"SEARCH RESULTS: Roll Number matching '{search_str}'"
        else:
            print("[ERROR] Invalid search option. Please select 1, 2, or 3.")
            return []

        cursor.execute(query, params)
        results = cursor.fetchall()
        print_students_table(results, title=title)
        return results
    except mysql.connector.Error as err:
        print(f"[ERROR] Search query failed: {err}")
        return []
    finally:
        close_connection(connection, cursor)


def update_student(student_id=None, student_name=None, student_class=None, section=None, roll_number=None, phone_number=None):
    """
    Updates details of an existing student.
    Catches unique constraint violation if new class, section, roll_number combination already exists.

    Returns:
        bool: True if updated successfully, False otherwise.
    """
    if student_id is None:
        print("\n--- UPDATE STUDENT DETAILS ---")
        id_input = input("Enter Student ID to update: ").strip()
        try:
            student_id = int(id_input)
        except ValueError:
            print("[ERROR] Student ID must be a valid integer.")
            return False

    connection = get_connection()
    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()
        # Step 1: Fetch existing student record
        cursor.execute("""
            SELECT student_id, student_name, class, section, roll_number, phone_number
            FROM students
            WHERE student_id = %s;
        """, (student_id,))
        record = cursor.fetchone()

        if not record:
            print(f"[ERROR] Student with ID {student_id} does not exist.")
            return False

        curr_id, curr_name, curr_class, curr_sec, curr_roll, curr_phone = record

        # Check if interactive
        is_interactive = (student_name is None and student_class is None and section is None
                          and roll_number is None and phone_number is None)

        if is_interactive:
            print(f"\nEditing Student: '{curr_name}' (ID: {curr_id})")
            print("Press [Enter] to keep the existing value unchanged.\n")

            new_name = input(f"Student Name [{curr_name}]: ").strip()
            new_class = input(f"Class [{curr_class}]: ").strip()
            new_sec = input(f"Section [{curr_sec}]: ").strip().upper()
            new_roll = input(f"Roll Number [{curr_roll}]: ").strip()
            new_phone = input(f"Phone Number [{curr_phone or 'N/A'}]: ").strip()

            student_name = new_name if new_name else curr_name
            student_class = new_class if new_class else curr_class
            section = new_sec if new_sec else curr_sec
            roll_number = new_roll if new_roll else curr_roll
            phone_val = new_phone if new_phone else (curr_phone or "")
        else:
            student_name = curr_name if student_name is None else str(student_name).strip()
            student_class = curr_class if student_class is None else str(student_class).strip()
            section = curr_sec if section is None else str(section).strip().upper()
            roll_number = curr_roll if roll_number is None else str(roll_number).strip()
            phone_val = curr_phone if phone_number is None else str(phone_number).strip()

        # Validate mandatory fields
        if not student_name:
            print("[ERROR] Student name cannot be empty.")
            return False
        if not student_class:
            print("[ERROR] Class cannot be empty.")
            return False
        if not section:
            print("[ERROR] Section cannot be empty.")
            return False
        if not roll_number:
            print("[ERROR] Roll number cannot be empty.")
            return False

        # Validate phone number
        is_valid_phone, cleaned_phone = validate_phone_number(phone_val)
        if not is_valid_phone:
            print(f"[ERROR] Invalid phone number '{phone_val}'. Must contain 10-15 digits.")
            return False

        # Step 2: Execute Update Query
        update_query = """
            UPDATE students
            SET student_name = %s, class = %s, section = %s, roll_number = %s, phone_number = %s
            WHERE student_id = %s;
        """
        cursor.execute(update_query, (
            student_name, student_class, section, roll_number,
            cleaned_phone if cleaned_phone else None, student_id
        ))
        connection.commit()
        print(f"[SUCCESS] Student ID {student_id} updated successfully!")
        return True
    except mysql.connector.Error as err:
        connection.rollback()
        if err.errno == errorcode.ER_DUP_ENTRY:
            print(f"[ERROR] Update rejected: A student with Class '{student_class}', Section '{section}', and Roll Number '{roll_number}' already exists.")
        else:
            print(f"[ERROR] Database error during student update: {err}")
        return False
    finally:
        close_connection(connection, cursor)


def delete_student(student_id=None, confirm=None):
    """
    Deletes a student using their Student ID.
    Requirements:
    - Verifies student exists.
    - Prevents deletion if student has borrowing transaction history in issued_books.
    - Prompts for confirmation before deletion.

    Returns:
        bool: True if deleted, False otherwise.
    """
    if student_id is None:
        print("\n--- DELETE STUDENT ---")
        id_input = input("Enter Student ID to delete: ").strip()
        try:
            student_id = int(id_input)
        except ValueError:
            print("[ERROR] Student ID must be a valid integer.")
            return False

    connection = get_connection()
    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()

        # Step 1: Check if student exists
        cursor.execute("SELECT student_name, class, section, roll_number FROM students WHERE student_id = %s;", (student_id,))
        record = cursor.fetchone()
        if not record:
            print(f"[ERROR] Student with ID {student_id} does not exist.")
            return False

        s_name, s_class, s_sec, s_roll = record

        # Step 2: Check for borrowing history in issued_books
        cursor.execute("SELECT COUNT(*) FROM issued_books WHERE student_id = %s;", (student_id,))
        tx_count = cursor.fetchone()[0]

        if tx_count > 0:
            print(f"[ERROR] Deletion rejected: Cannot delete Student ID {student_id} ('{s_name}').")
            print(f"        This student has {tx_count} record(s) in borrowing transaction history.")
            print("        Deletion is blocked to maintain transaction and auditing history.")
            return False

        # Step 3: Confirmation
        if confirm is None:
            prompt_msg = f"Are you sure you want to permanently delete Student '{s_name}' (ID: {student_id})? (yes/no): "
            ans = input(prompt_msg).strip().lower()
            if ans not in ["y", "yes"]:
                print("[INFO] Deletion cancelled by user.")
                return False
        elif not confirm:
            print("[INFO] Deletion cancelled.")
            return False

        # Step 4: Delete the record
        cursor.execute("DELETE FROM students WHERE student_id = %s;", (student_id,))
        connection.commit()
        print(f"[SUCCESS] Student '{s_name}' (ID: {student_id}) has been permanently deleted.")
        return True
    except mysql.connector.Error as err:
        connection.rollback()
        if err.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            print(f"[ERROR] Database foreign key constraint blocked deletion: Student is referenced in transaction records.")
        else:
            print(f"[ERROR] Database error during student deletion: {err}")
        return False
    finally:
        close_connection(connection, cursor)


if __name__ == "__main__":
    print("Testing Student Management Module directly...")
    display_all_students()
