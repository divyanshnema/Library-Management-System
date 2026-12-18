"""
Main Desktop Application Shell
Class 12 CBSE Computer Science - Library Management System GUI

Coordinates the primary window, sidebar navigation, view switching,
database connection status, toast notifications, and footer status bar.
"""

from datetime import date
import tkinter as tk
from gui.styles import COLORS, FONTS, enable_dpi_awareness, configure_ttk_styles
from gui.components import Sidebar, ToastNotification, ConfirmDialog
from gui.dashboard import DashboardView
from gui.books_view import BooksView, BookFormDialog
from gui.students_view import StudentsView, StudentFormDialog
from gui.issue_return_view import IssueReturnView
from gui.transactions_view import TransactionsView
from gui.reports_view import ReportsView
from gui import services


class LibraryApp(tk.Tk):
    """Main Tkinter desktop application window."""

    NAV_ITEMS = [
        ("dashboard", "Dashboard", "dashboard"),
        ("books", "Books", "books"),
        ("students", "Students", "students"),
        ("issue_return", "Issue & Return", "issue_return"),
        ("transactions", "Transactions", "transactions"),
        ("reports", "Reports & Statistics", "reports"),
    ]

    def __init__(self):
        enable_dpi_awareness()
        super().__init__()

        self.title("Library Manager — School Library Management System")
        self.configure(bg=COLORS["bg"])
        self.minsize(1120, 680)

        # Responsive initial sizing: ~1400x850 on large screens, fits 1366x768 laptops
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        win_w = min(1400, max(1120, screen_w - 60))
        win_h = min(850, max(680, screen_h - 80))
        pos_x = max(0, (screen_w - win_w) // 2)
        pos_y = max(0, (screen_h - win_h) // 2)
        self.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")

        configure_ttk_styles(self)

        self._active_screen = None
        self._build_layout()
        self.protocol("WM_DELETE_WINDOW", self.exit_application)

        # Initial DB check & show Dashboard
        self.refresh_db_status()
        self.navigate("dashboard")

    def _build_layout(self):
        # Left Fixed Sidebar
        self.sidebar = Sidebar(
            self,
            nav_items=self.NAV_ITEMS,
            on_select=self.navigate,
            on_exit=self.exit_application,
            width=268,
        )
        self.sidebar.pack(side="left", fill="y")

        # Right Main Column (Workspace + Footer)
        right_col = tk.Frame(self, bg=COLORS["bg"])
        right_col.pack(side="left", fill="both", expand=True)

        # Content Workspace
        self.workspace = tk.Frame(right_col, bg=COLORS["bg"], padx=28, pady=22)
        self.workspace.pack(fill="both", expand=True)

        # Floating Toast Notification (initialized before views so startup errors can notify safely)
        self.toast = ToastNotification(self.workspace)

        # Views
        self.views = {
            "dashboard": DashboardView(self.workspace, self),
            "books": BooksView(self.workspace, self),
            "students": StudentsView(self.workspace, self),
            "issue_return": IssueReturnView(self.workspace, self),
            "transactions": TransactionsView(self.workspace, self),
            "reports": ReportsView(self.workspace, self),
        }

        # Footer Status Bar
        tk.Frame(right_col, bg=COLORS["border"], height=1).pack(fill="x")
        footer = tk.Frame(right_col, bg=COLORS["card"], padx=28, pady=8)
        footer.pack(fill="x")

        self.footer_left = tk.Label(
            footer,
            text="School Library Management System · Class 12 CBSE Practical",
            font=FONTS["small"],
            fg=COLORS["text_secondary"],
            bg=COLORS["card"],
        )
        self.footer_left.pack(side="left")

        self.footer_right = tk.Label(
            footer,
            text=f"Today: {date.today().strftime('%d %b %Y')}  ·  Fine Rate: ₹{services.FINE_PER_DAY}/day",
            font=FONTS["small"],
            fg=COLORS["text_secondary"],
            bg=COLORS["card"],
        )
        self.footer_right.pack(side="right")

    def refresh_db_status(self):
        connected, msg = services.check_db_connection()
        self.sidebar.set_db_status(connected, msg)
        if not connected:
            self.notify(f"MySQL Offline: {msg}", "error", duration_ms=6000)
        return connected

    def navigate(self, screen_key, tab=None, student_id=None):
        if screen_key not in self.views:
            return

        self._active_screen = screen_key
        self.sidebar.set_active(screen_key)

        for key, view in self.views.items():
            view.pack_forget()

        target = self.views[screen_key]
        target.pack(fill="both", expand=True)

        # Refresh data cleanly from live MySQL
        if screen_key == "issue_return" and isinstance(target, IssueReturnView):
            target.refresh()
            if tab:
                target.switch_tab(tab)
        elif screen_key == "transactions" and isinstance(target, TransactionsView):
            target.refresh(student_id=student_id)
            if tab:
                target.switch_tab(tab, student_id=student_id)
        else:
            target.refresh()

    def refresh_dashboard_if_needed(self):
        if self._active_screen == "dashboard":
            self.views["dashboard"].refresh()

    def quick_add_book(self):
        def after_save(msg):
            self.notify(msg, "success")
            self.refresh_dashboard_if_needed()

        BookFormDialog(self, book_data=None, on_saved=after_save)

    def quick_register_student(self):
        def after_save(msg):
            self.notify(msg, "success")
            self.refresh_dashboard_if_needed()

        StudentFormDialog(self, student_data=None, on_saved=after_save)

    def notify(self, message, tone="info", duration_ms=4000):
        self.toast.show(message, tone=tone, duration_ms=duration_ms)

    def exit_application(self):
        dlg = ConfirmDialog(
            self,
            title="Exit Library Manager",
            message="Are you sure you want to close the Library Management System?",
            confirm_text="Exit",
            danger=False,
        )
        if dlg.confirmed:
            self.destroy()
