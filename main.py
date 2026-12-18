"""
Main Application Entry Point
Class 12 CBSE Computer Science - Library Management System

Stage 5: Integrated Console Application
Connects all modules (database, books, students, transactions, reports)
into a clean, menu-driven console interface for the school librarian.
"""

import os
import sys

# Ensure local imports work regardless of current working directory
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import database
import books
import students
import transactions
import reports


def print_banner():
    """Displays the application welcome header."""
    print("\n" + "=" * 70)
    print(f"{'SCHOOL LIBRARY MANAGEMENT SYSTEM':^70}")
    print(f"{'Class 12 CBSE Computer Science Practical Project':^70}")
    print("=" * 70)


def pause():
    """Waits for the user to press Enter before returning to the menu."""
    try:
        input("\nPress [Enter] to continue...")
    except (EOFError, KeyboardInterrupt):
        print()


def confirm_action(prompt):
    """
    Prompts the user for a yes/no confirmation.
    Returns True for 'y'/'yes', False otherwise (including EOF/Interrupt).
    """
    while True:
        try:
            answer = input(prompt).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return False

        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("[ERROR] Please enter 'yes' or 'no'.")


def verify_startup_connection():
    """
    Checks MySQL database availability when the application starts.
    Returns True if connected, False otherwise.
    """
    print("\nInitializing database connection...")
    connection = database.get_connection()
    if connection is not None and connection.is_connected():
        database.close_connection(connection)
        print("[SUCCESS] Database connection verified.")
        return True

    print("[ERROR] Could not connect to the MySQL database at startup.")
    print("        Please check config.py credentials, ensure MySQL Server is running,")
    print("        and verify database/library.sql has been executed.")
    return False


def run_menu(title, menu_items, is_main_menu=False, pause_after_action=True):
    """
    Generic reusable menu loop.

    Args:
        title (str): Menu heading text.
        menu_items (list): List of tuples (key, label, handler_callable).
        is_main_menu (bool): When True, option '0' exits with confirmation.
        pause_after_action (bool): When True, pauses after each action completes.
    """
    handlers = {key: handler for key, _, handler in menu_items}
    exit_label = "Exit Application" if is_main_menu else "Back to Main Menu"

    while True:
        print("\n" + "=" * 60)
        print(f"{title:^60}")
        print("=" * 60)
        for key, label, _ in menu_items:
            print(f"  {key}. {label}")
        print(f"  0. {exit_label}")
        print("=" * 60)

        try:
            choice = input("Enter your choice: ").strip()
        except EOFError:
            print("\n[INFO] Input stream closed. Exiting menu.")
            break
        except KeyboardInterrupt:
            print("\n[INFO] Operation interrupted by user.")
            if is_main_menu:
                if confirm_action("Are you sure you want to exit? (yes/no): "):
                    print("\nThank you for using the Library Management System. Goodbye!")
                    break
                continue
            break

        if choice == "0":
            if is_main_menu:
                if confirm_action("Are you sure you want to exit the application? (yes/no): "):
                    print("\nThank you for using the Library Management System. Goodbye!")
                    break
            else:
                break
        elif choice in handlers:
            try:
                handlers[choice]()
            except EOFError:
                print("\n[INFO] Input stream closed. Returning...")
                break
            except KeyboardInterrupt:
                print("\n[INFO] Current operation cancelled.")
            except Exception as err:
                print(f"\n[ERROR] An unexpected error occurred: {err}")
            if pause_after_action:
                pause()
        else:
            print(f"\n[ERROR] Invalid choice '{choice}'. Please select a valid option.")


def book_management_menu():
    """Submenu for managing library book inventory."""
    items = [
        ("1", "Add New Book", books.add_book),
        ("2", "Display All Books", books.display_all_books),
        ("3", "Search Books", books.search_books),
        ("4", "Update Book Details", books.update_book),
        ("5", "Delete Book", books.delete_book),
        ("6", "Display Available Books", books.display_available_books),
    ]
    run_menu("BOOK MANAGEMENT MENU", items)


def student_management_menu():
    """Submenu for managing registered students."""
    items = [
        ("1", "Register New Student", students.register_student),
        ("2", "Display All Students", students.display_all_students),
        ("3", "Search Student", students.search_students),
        ("4", "Update Student Details", students.update_student),
        ("5", "Delete Student", students.delete_student),
    ]
    run_menu("STUDENT MANAGEMENT MENU", items)


def book_issue_menu():
    """Submenu for issuing books to students."""
    items = [
        ("1", "Issue a Book", transactions.issue_book),
        ("2", "View Available Books", books.display_available_books),
        ("3", "Search Student", students.search_students),
    ]
    run_menu("BOOK ISSUE MENU", items)


def book_return_menu():
    """Submenu for returning issued books and viewing active/overdue loans."""
    items = [
        ("1", "Return a Book", transactions.return_book),
        ("2", "View Currently Issued Books", transactions.display_issued_books),
        ("3", "View Overdue Books", transactions.display_overdue_books),
    ]
    run_menu("BOOK RETURN MENU", items)


def transaction_management_menu():
    """Submenu for viewing and managing borrowing transactions."""
    items = [
        ("1", "Display Currently Issued Books", transactions.display_issued_books),
        ("2", "Display Overdue Books", transactions.display_overdue_books),
        ("3", "Student Borrowing History", transactions.student_borrowing_history),
        ("4", "View Transaction Details by Issue ID", transactions.display_transaction_details),
    ]
    run_menu("TRANSACTION MANAGEMENT MENU", items)


def reports_menu():
    """Submenu for library reports and statistics."""
    items = [
        ("1", "Complete Book Inventory Report", reports.book_inventory_report),
        ("2", "Available Books Report", reports.available_books_report),
        ("3", "Currently Issued Books Report", reports.currently_issued_report),
        ("4", "Overdue Books Report", reports.overdue_report),
        ("5", "Student-wise Borrowing Report", reports.student_borrowing_report),
        ("6", "Most Borrowed Books Report", reports.most_borrowed_books_report),
        ("7", "Library Summary Report", reports.library_summary_report),
    ]
    run_menu("REPORTS & STATISTICS MENU", items)


def run_database_test():
    """Runs the database connectivity test and pauses for review."""
    database.test_connection()
    pause()


def main():
    """Main entry point for the Library Management System console application."""
    print_banner()

    while not verify_startup_connection():
        if not confirm_action("Would you like to retry the database connection? (yes/no): "):
            print("\nExiting Library Management System cleanly. Goodbye!")
            return

    main_items = [
        ("1", "Book Management", book_management_menu),
        ("2", "Student Management", student_management_menu),
        ("3", "Book Issue", book_issue_menu),
        ("4", "Book Return", book_return_menu),
        ("5", "Transaction Management", transaction_management_menu),
        ("6", "Reports & Statistics", reports_menu),
        ("7", "Test Database Connection", run_database_test),
    ]
    run_menu("MAIN MENU", main_items, is_main_menu=True, pause_after_action=False)


if __name__ == "__main__":
    main()
