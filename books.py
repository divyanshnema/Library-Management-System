"""
Book Management Module
Class 12 CBSE Computer Science - Library Management System

This module implements:
1. Add New Book (with validation and auto-generated ID)
2. Display All Books (tabular format)
3. Search Books (by ID, Name, Author, Category with partial matching)
4. Update Book Details (with strict quantity logic for issued copies)
5. Delete Book (with transaction history verification and confirmation)
6. Display Available Books (copies > 0)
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


def print_books_table(books, title="BOOKS LIST"):
    """
    Displays a list of book records in a clean tabular format.
    Each record: (book_id, book_name, author, publisher, category, total_copies, available_copies)
    """
    if not books:
        print("\n" + "-" * 75)
        print("No books found matching the criteria.")
        print("-" * 75)
        return

    print("\n" + "=" * 110)
    print(f"{title:^110}")
    print("=" * 110)
    header = f"{'ID':<6} | {'Book Name':<32} | {'Author':<22} | {'Publisher':<16} | {'Category':<14} | {'Total':<6} | {'Available':<9}"
    print(header)
    print("-" * 110)
    for b in books:
        b_id = str(b[0])
        b_name = (b[1][:29] + "...") if b[1] and len(b[1]) > 32 else (b[1] or "")
        author = (b[2][:19] + "...") if b[2] and len(b[2]) > 22 else (b[2] or "")
        publisher = (b[3][:13] + "...") if b[3] and len(b[3]) > 16 else (b[3] or "")
        category = (b[4][:11] + "...") if b[4] and len(b[4]) > 14 else (b[4] or "")
        total = str(b[5])
        avail = str(b[6])
        row = f"{b_id:<6} | {b_name:<32} | {author:<22} | {publisher:<16} | {category:<14} | {total:<6} | {avail:<9}"
        print(row)
    print("=" * 110)
    print(f"Total Records: {len(books)}\n")


def add_book(book_name=None, author=None, publisher=None, category=None, total_copies=None):
    """
    Adds a new book to the library inventory.
    Can be used interactively (prompts librarian) or programmatically with arguments.

    Returns:
        int: Generated book_id if successful, None otherwise.
    """
    # Interactive input if parameters are omitted
    if book_name is None:
        print("\n--- ADD NEW BOOK ---")
        book_name = input("Enter Book Name (mandatory): ").strip()
        author = input("Enter Author Name (mandatory): ").strip()
        publisher = input("Enter Publisher (optional): ").strip()
        category = input("Enter Category (optional): ").strip()
        copies_input = input("Enter Total Copies (positive integer): ").strip()
        try:
            total_copies = int(copies_input)
        except ValueError:
            print("[ERROR] Total copies must be a valid integer.")
            return None

    # Clean and validate inputs
    if not book_name:
        print("[ERROR] Book name is mandatory and cannot be empty.")
        return None

    if not author:
        print("[ERROR] Author name is mandatory and cannot be empty.")
        return None

    if not isinstance(total_copies, int) or total_copies <= 0:
        print("[ERROR] Total copies must be a positive integer greater than zero.")
        return None

    # Available copies initially equals total copies
    available_copies = total_copies

    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            INSERT INTO books (book_name, author, publisher, category, total_copies, available_copies)
            VALUES (%s, %s, %s, %s, %s, %s);
        """
        params = (book_name, author, publisher, category, total_copies, available_copies)
        cursor.execute(query, params)
        connection.commit()
        new_id = cursor.lastrowid
        print(f"[SUCCESS] Book '{book_name}' added successfully! Assigned Book ID: {new_id}")
        return new_id
    except mysql.connector.Error as err:
        connection.rollback()
        print(f"[ERROR] Failed to add book to database: {err}")
        return None
    finally:
        close_connection(connection, cursor)


def display_all_books():
    """
    Retrieves and displays all books in the library inventory.

    Returns:
        list: List of book records, or empty list if none exist or error occurs.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT book_id, book_name, author, publisher, category, total_copies, available_copies
            FROM books
            ORDER BY book_id ASC;
        """
        cursor.execute(query)
        books = cursor.fetchall()
        print_books_table(books, title="ALL BOOKS IN LIBRARY INVENTORY")
        return books
    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to retrieve books: {err}")
        return []
    finally:
        close_connection(connection, cursor)


def search_books(search_type=None, search_term=None):
    """
    Searches books by:
    1: Book ID (exact match)
    2: Book Name (partial match)
    3: Author (partial match)
    4: Category (partial match)

    Returns:
        list: List of matching book records.
    """
    if search_type is None:
        print("\n--- SEARCH BOOKS ---")
        print("1. Search by Book ID")
        print("2. Search by Book Name")
        print("3. Search by Author")
        print("4. Search by Category")
        choice = input("Enter your choice (1-4): ").strip()
        try:
            search_type = int(choice)
        except ValueError:
            print("[ERROR] Invalid choice. Please enter a number between 1 and 4.")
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
                book_id = int(search_str)
            except ValueError:
                print("[ERROR] Book ID must be a numeric integer.")
                return []
            query = """
                SELECT book_id, book_name, author, publisher, category, total_copies, available_copies
                FROM books
                WHERE book_id = %s
                ORDER BY book_id ASC;
            """
            params = (book_id,)
            title = f"SEARCH RESULTS: Book ID = {book_id}"
        elif search_type == 2:
            query = """
                SELECT book_id, book_name, author, publisher, category, total_copies, available_copies
                FROM books
                WHERE book_name LIKE %s
                ORDER BY book_id ASC;
            """
            params = (f"%{search_str}%",)
            title = f"SEARCH RESULTS: Book Name contains '{search_str}'"
        elif search_type == 3:
            query = """
                SELECT book_id, book_name, author, publisher, category, total_copies, available_copies
                FROM books
                WHERE author LIKE %s
                ORDER BY book_id ASC;
            """
            params = (f"%{search_str}%",)
            title = f"SEARCH RESULTS: Author contains '{search_str}'"
        elif search_type == 4:
            query = """
                SELECT book_id, book_name, author, publisher, category, total_copies, available_copies
                FROM books
                WHERE category LIKE %s
                ORDER BY book_id ASC;
            """
            params = (f"%{search_str}%",)
            title = f"SEARCH RESULTS: Category contains '{search_str}'"
        else:
            print("[ERROR] Invalid search option. Please select 1, 2, 3, or 4.")
            return []

        cursor.execute(query, params)
        results = cursor.fetchall()
        print_books_table(results, title=title)
        return results
    except mysql.connector.Error as err:
        print(f"[ERROR] Search query failed: {err}")
        return []
    finally:
        close_connection(connection, cursor)


def update_book(book_id=None, book_name=None, author=None, publisher=None, category=None, total_copies=None):
    """
    Updates details of an existing book.
    Enforces quantity logic:
        Currently Issued = Total Copies - Available Copies
        New Available Copies = New Total Copies - Currently Issued
        Rejects update if New Total Copies < Currently Issued.

    Returns:
        bool: True if updated successfully, False otherwise.
    """
    if book_id is None:
        print("\n--- UPDATE BOOK DETAILS ---")
        id_input = input("Enter Book ID to update: ").strip()
        try:
            book_id = int(id_input)
        except ValueError:
            print("[ERROR] Book ID must be a valid integer.")
            return False

    connection = get_connection()
    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()
        # Step 1: Fetch existing book details
        cursor.execute("""
            SELECT book_id, book_name, author, publisher, category, total_copies, available_copies
            FROM books
            WHERE book_id = %s;
        """, (book_id,))
        record = cursor.fetchone()

        if not record:
            print(f"[ERROR] Book with ID {book_id} does not exist.")
            return False

        curr_id, curr_name, curr_author, curr_publisher, curr_category, curr_total, curr_avail = record
        currently_issued = curr_total - curr_avail

        # Check if interactive update is needed
        is_interactive = (book_name is None and author is None and publisher is None
                          and category is None and total_copies is None)

        if is_interactive:
            print(f"\nEditing Book: '{curr_name}' (ID: {curr_id})")
            print(f"Current Stock: Total = {curr_total}, Available = {curr_avail}, Currently Issued = {currently_issued}")
            print("Press [Enter] to keep the existing value unchanged.\n")

            new_name = input(f"Book Name [{curr_name}]: ").strip()
            new_author = input(f"Author [{curr_author}]: ").strip()
            new_publisher = input(f"Publisher [{curr_publisher or ''}]: ").strip()
            new_category = input(f"Category [{curr_category or ''}]: ").strip()
            copies_str = input(f"Total Copies [{curr_total}]: ").strip()

            book_name = new_name if new_name else curr_name
            author = new_author if new_author else curr_author
            publisher = new_publisher if new_publisher else curr_publisher
            category = new_category if new_category else curr_category

            if copies_str:
                try:
                    total_copies = int(copies_str)
                except ValueError:
                    print("[ERROR] Total copies must be a valid integer.")
                    return False
            else:
                total_copies = curr_total
        else:
            # Programmatic update: fallback to current values if None passed
            book_name = curr_name if book_name is None else book_name
            author = curr_author if author is None else author
            publisher = curr_publisher if publisher is None else publisher
            category = curr_category if category is None else category
            total_copies = curr_total if total_copies is None else total_copies

        # Validate mandatory fields
        if not book_name:
            print("[ERROR] Book name cannot be empty.")
            return False
        if not author:
            print("[ERROR] Author cannot be empty.")
            return False

        # Validate total copies
        if not isinstance(total_copies, int) or total_copies <= 0:
            print("[ERROR] Total copies must be a positive integer greater than zero.")
            return False

        # Apply Quantity Logic
        if total_copies < currently_issued:
            print(f"[ERROR] Update rejected: Cannot reduce total copies to {total_copies}.")
            print(f"        Currently, {currently_issued} copies are issued to students.")
            print(f"        Minimum total copies allowed is {currently_issued}.")
            return False

        new_available = total_copies - currently_issued

        # Step 2: Execute Update Query
        update_query = """
            UPDATE books
            SET book_name = %s, author = %s, publisher = %s, category = %s,
                total_copies = %s, available_copies = %s
            WHERE book_id = %s;
        """
        cursor.execute(update_query, (book_name, author, publisher, category, total_copies, new_available, book_id))
        connection.commit()
        print(f"[SUCCESS] Book ID {book_id} ('{book_name}') updated successfully!")
        print(f"          Total Copies: {total_copies} | Available Copies: {new_available} | Issued: {currently_issued}")
        return True
    except mysql.connector.Error as err:
        connection.rollback()
        print(f"[ERROR] Database error during book update: {err}")
        return False
    finally:
        close_connection(connection, cursor)


def delete_book(book_id=None, confirm=None):
    """
    Deletes a book using its Book ID.
    Requirements:
    - Verifies book exists.
    - Prevents deletion if book has any borrowing transaction history.
    - Prompts for confirmation before deletion.

    Returns:
        bool: True if deleted, False otherwise.
    """
    if book_id is None:
        print("\n--- DELETE BOOK ---")
        id_input = input("Enter Book ID to delete: ").strip()
        try:
            book_id = int(id_input)
        except ValueError:
            print("[ERROR] Book ID must be a valid integer.")
            return False

    connection = get_connection()
    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()

        # Step 1: Check if the book exists
        cursor.execute("SELECT book_name, total_copies FROM books WHERE book_id = %s;", (book_id,))
        record = cursor.fetchone()
        if not record:
            print(f"[ERROR] Book with ID {book_id} does not exist.")
            return False

        book_name = record[0]

        # Step 2: Check for borrowing history in issued_books
        cursor.execute("SELECT COUNT(*) FROM issued_books WHERE book_id = %s;", (book_id,))
        tx_count = cursor.fetchone()[0]

        if tx_count > 0:
            print(f"[ERROR] Deletion rejected: Cannot delete Book ID {book_id} ('{book_name}').")
            print(f"        This book has {tx_count} record(s) in borrowing history.")
            print("        Deletion is blocked to protect transaction and auditing history.")
            return False

        # Step 3: Confirmation
        if confirm is None:
            prompt_msg = f"Are you sure you want to permanently delete Book '{book_name}' (ID: {book_id})? (yes/no): "
            ans = input(prompt_msg).strip().lower()
            if ans not in ["y", "yes"]:
                print("[INFO] Deletion cancelled by user.")
                return False
        elif not confirm:
            print("[INFO] Deletion cancelled.")
            return False

        # Step 4: Delete the record
        cursor.execute("DELETE FROM books WHERE book_id = %s;", (book_id,))
        connection.commit()
        print(f"[SUCCESS] Book '{book_name}' (ID: {book_id}) has been permanently deleted.")
        return True
    except mysql.connector.Error as err:
        connection.rollback()
        if err.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            print(f"[ERROR] Database foreign key constraint blocked deletion: Book is referenced in other records.")
        else:
            print(f"[ERROR] Database error during deletion: {err}")
        return False
    finally:
        close_connection(connection, cursor)


def display_available_books():
    """
    Displays only books that currently have available_copies > 0.

    Returns:
        list: List of available book records.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        query = """
            SELECT book_id, book_name, author, publisher, category, total_copies, available_copies
            FROM books
            WHERE available_copies > 0
            ORDER BY book_id ASC;
        """
        cursor.execute(query)
        books = cursor.fetchall()
        print_books_table(books, title="AVAILABLE BOOKS IN STOCK (FOR BORROWING)")
        return books
    except mysql.connector.Error as err:
        print(f"[ERROR] Failed to retrieve available books: {err}")
        return []
    finally:
        close_connection(connection, cursor)


if __name__ == "__main__":
    print("Testing Book Management Module directly...")
    display_all_books()
