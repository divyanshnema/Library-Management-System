========================================================================
LIBRARY MANAGEMENT SYSTEM — CLASS 12 CBSE COMPUTER SCIENCE PRACTICAL
========================================================================

1. PROJECT INTRODUCTION
-----------------------
The Library Management System is a standalone, locally running Python and
MySQL desktop application built for school librarians as a Class 12 CBSE
Computer Science Practical project.

It provides two interfaces backed by the same MySQL database and business
logic:
- A modern Tkinter Desktop GUI (`gui.py`) with a warm minimal layout,
  live dashboard KPIs, modal forms, searchable tables, and visual reports.
- A menu-driven Terminal Console Interface (`main.py`) for standard CLI
  operations.


2. KEY FEATURES
---------------
- Dashboard Overview
  * Live statistic cards (book titles, physical copies, available copies,
    currently issued books, registered students, and overdue books).
  * Recent transactions feed, overdue alerts, and quick-action shortcuts.
- Book Management
  * Add, view, search (by ID, title, author, category), update, and delete
    books with stock validation so total copies cannot drop below the
    number of copies currently issued.
- Student Management
  * Register, view, search (by ID, name, roll number), update, and delete
    students with phone validation and unique Class/Section/Roll Number
    enforcement.
- Issuing & Returning Books
  * Atomic MySQL transactions with row-level locking (`FOR UPDATE`).
  * Automatic 14-day loan period (`due_date = issue_date + 14 days`).
  * Prevents issuing unavailable books or duplicate active loans of the
    same book to the same student.
  * Automatic overdue calculation and fine computation at ₹2 per day.
- Transaction Management
  * View currently issued books, returned books, overdue loans with
    live pending fines, individual student borrowing history, and full
    transaction details by Issue ID.
- Reports & Statistics
  * Seven live database reports: Library Summary, Book Inventory,
    Available Books, Currently Issued Books, Overdue Books, Student-wise
    Borrowing, and Most Borrowed Books.
- Startup Copyright & Usage Notice
  * Displays educational usage notice and developer credits before opening
    the main GUI.


3. SOFTWARE REQUIREMENTS
------------------------
- Operating System : Windows 10/11 (recommended for GUI), Linux, or macOS
- Python           : Python 3.8 or higher (Python 3.13 supported)
- Database         : MySQL Community Server 8.0 or higher
- Python Packages  : mysql-connector-python, python-dotenv (see
                     requirements.txt)


4. INSTALLING PYTHON DEPENDENCIES
---------------------------------
Ensure Python and pip are installed and available on your system PATH.
Open a terminal inside the project root directory and run:

   pip install -r requirements.txt

This installs `mysql-connector-python` and `python-dotenv`.


5. SETTING UP THE MYSQL DATABASE
--------------------------------
The database schema (`library_management`) and tables (`books`,
`students`, `issued_books`) are defined in:

   database/library.sql

You can initialize the database using either method below:

Method A: MySQL Command-Line Client
-----------------------------------
1. Open Command Prompt or MySQL 8.0 Command Line Client.
2. Log in to MySQL:
      mysql -u root -p
3. Enter your MySQL password when prompted.
4. Run the initialization script:
      source database/library.sql;
   (Use the full path to `database/library.sql` if running from outside
   the project root directory.)

Method B: MySQL Workbench
-------------------------
1. Open MySQL Workbench and connect to your local MySQL server.
2. Select File -> Open SQL Script... and choose `database/library.sql`.
3. Execute the script (lightning bolt icon).
4. Refresh Schemas to confirm `library_management` and its tables exist.


6. CONFIGURING DATABASE CREDENTIALS (.env)
------------------------------------------
Database credentials are loaded automatically from a local `.env` file
via `python-dotenv` in `config.py`.

1. Copy `.env.example` to create your own `.env` file in the project root
   (the same folder containing `config.py`):

   Windows Command Prompt (CMD):
      copy .env.example .env

   Windows PowerShell / macOS / Linux:
      cp .env.example .env

2. Open `.env` and update the values for your local MySQL installation:

      DB_HOST=localhost
      DB_PORT=3306
      DB_USER=root
      DB_PASSWORD=your_mysql_password
      DB_NAME=library_management

   Replace `your_mysql_password` with your actual local MySQL password.

IMPORTANT SECURITY RULES:
- Enter your MySQL password ONLY in `.env`, NEVER inside `config.py`.
- Never commit `.env` to Git or share it publicly (`.env` is already
  excluded in `.gitignore`).


7. TESTING PYTHON–MYSQL CONNECTIVITY
------------------------------------
Before launching the application, you can verify your connection by
running `database.py` from the project root directory:

   python database.py

Expected output on success:
   [SUCCESS] Connected successfully to MySQL Server!
   MySQL Version   : 8.0.x
   Active Database : library_management


8. RUNNING THE APPLICATION
--------------------------
Run either command from the project root directory:

Desktop GUI Application (Recommended):
   python gui.py
   (Displays the Copyright & Software Usage Notice; click
   "I UNDERSTAND & CONTINUE" to open the main Library Manager window.)

Terminal Console Application:
   python main.py
   (Opens the interactive text-based menu system.)


9. TROUBLESHOOTING
------------------
- Error 1045 (Access Denied):
  Verify `DB_USER` and `DB_PASSWORD` in your `.env` file (not `config.py`).
  Confirm `.env` exists in the same directory as `config.py`.
- Error 1049 (Unknown Database 'library_management'):
  Run `database/library.sql` in MySQL to create the database and tables.
- Error 2003 (Can't connect to MySQL server):
  Ensure your local MySQL Server service (e.g., `MySQL80` on Windows)
  is running and `DB_HOST` / `DB_PORT` in `.env` are accurate.
- ModuleNotFoundError (mysql.connector or dotenv):
  Run `pip install -r requirements.txt` in your active Python environment.
- TclError / Tkinter missing on Linux:
  Install your distribution's Tk package (e.g., `sudo apt install python3-tk`).


10. PROJECT DIRECTORY STRUCTURE
-------------------------------
Library_Management_System_GitHub/
│
├── gui.py                   # Tkinter Desktop GUI entry point
├── main.py                  # Terminal console application entry point
├── config.py                # Loads DB settings from .env & repo URL config
├── database.py              # MySQL connection, closure & connectivity test
├── books.py                 # Book inventory CRUD & search logic
├── students.py              # Student registration, update, search & delete
├── transactions.py          # Book issue, return, overdue & fine logic
├── reports.py               # Seven library reports & summary statistics
├── requirements.txt         # Python dependencies (mysql-connector-python, python-dotenv)
├── .env.example             # Template for local MySQL credentials
├── .gitignore               # Excludes .env, caches & temporary files
├── .gitattributes           # Git line-ending / file attributes configuration
├── README.md               # Project documentation & setup guide
│
├── database/
│   └── library.sql          # MySQL schema, tables, constraints & indexes
│
└── gui/                     # Modular Tkinter GUI package
    ├── __init__.py          # Package initializer
    ├── app.py               # Main window shell, navigation, footer & toast alerts
    ├── styles.py            # Colour palette, typography, ttk theme & vector icons
    ├── components.py        # Sidebar, cards, buttons, tables, dialogs & badges
    ├── notice_dialog.py     # Startup Copyright & Software Usage Notice popup
    ├── services.py          # Integration layer connecting GUI to backend modules
    ├── dashboard.py         # Dashboard KPIs, quick actions, recent & overdue views
    ├── books_view.py        # Book Management screen & Add/Edit/Details dialogs
    ├── students_view.py     # Student Management screen & Register/Edit dialogs
    ├── issue_return_view.py # Two-tab Issue & Return workflow with fine preview
    ├── transactions_view.py # Active, returned, overdue, history & detail views
    └── reports_view.py      # All 7 reports with summary cards & bar charts
========================================================================
