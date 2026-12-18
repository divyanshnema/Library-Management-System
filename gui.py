"""
GUI Entry Point
Class 12 CBSE Computer Science - Library Management System

Launches the Tkinter desktop application while keeping main.py (terminal CLI) intact.
Run using: python gui.py
"""

import os
import sys

# Ensure Library_Management_System package directory is in sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from gui.app import LibraryApp
from gui.notice_dialog import show_copyright_notice


def main():
    if not show_copyright_notice():
        return
    app = LibraryApp()
    app.mainloop()


if __name__ == "__main__":
    main()
