"""
Dashboard View
Class 12 CBSE Computer Science - Library Management System GUI

Displays live library KPIs, quick actions, recent transactions, and overdue alerts.
"""

import tkinter as tk
from gui.styles import COLORS, FONTS, draw_vector_icon
from gui.components import (
    PageHeader,
    StatCard,
    RoundedCard,
    ModernButton,
    DataTable,
    StatusBadge,
    EmptyState,
    draw_rounded_rect,
)
from gui import services


class DashboardView(tk.Frame):
    """Main Overview Dashboard screen."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self._build_ui()

    def _build_ui(self):
        # Top Header
        self.header = PageHeader(
            self,
            title="Good day!",
            subtitle="Here's an overview of your library.",
        )
        self.header.pack(fill="x", pady=(0, 18))

        ModernButton(
            self.header.actions,
            text="Refresh",
            command=self.refresh,
            variant="secondary",
            width=98,
            bg=COLORS["bg"],
        ).pack(side="right")

        # ---------------------------------------------------------------------
        # 6 Statistic Cards (Responsive 3x2 grid)
        # ---------------------------------------------------------------------
        cards_grid = tk.Frame(self, bg=COLORS["bg"])
        cards_grid.pack(fill="x", pady=(0, 18))
        for col in range(3):
            cards_grid.columnconfigure(col, weight=1, uniform="stat_col")

        self.stat_cards = {
            "titles": StatCard(cards_grid, "Total Book Titles", "—", icon_name="books", tone="primary"),
            "physical": StatCard(cards_grid, "Total Physical Copies", "—", icon_name="copy", tone="info"),
            "available": StatCard(cards_grid, "Available Copies", "—", icon_name="check", tone="success"),
            "issued": StatCard(cards_grid, "Currently Issued", "—", icon_name="issue_return", tone="warning"),
            "students": StatCard(cards_grid, "Registered Students", "—", icon_name="students", tone="primary"),
            "overdue": StatCard(cards_grid, "Overdue Books", "—", icon_name="alert", tone="danger"),
        }

        order = ["titles", "physical", "available", "issued", "students", "overdue"]
        for idx, key in enumerate(order):
            r, c = divmod(idx, 3)
            padx = (0, 12) if c < 2 else (0, 0)
            pady = (0, 12) if r == 0 else (0, 0)
            self.stat_cards[key].grid(row=r, column=c, sticky="nsew", padx=padx, pady=pady)

        # ---------------------------------------------------------------------
        # Quick Actions Bar
        # ---------------------------------------------------------------------
        quick_card = RoundedCard(self, radius=12, padding=(18, 14), auto_height=True)
        quick_card.pack(fill="x", pady=(0, 18))

        q_row = tk.Frame(quick_card.body, bg=COLORS["card"])
        q_row.pack(fill="x")

        q_left = tk.Frame(q_row, bg=COLORS["card"])
        q_left.pack(side="left")
        tk.Label(
            q_left, text="Quick Actions", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]
        ).pack(anchor="w")
        tk.Label(
            q_left, text="Jump directly to daily library tasks", font=FONTS["small"], fg=COLORS["text_secondary"], bg=COLORS["card"]
        ).pack(anchor="w")

        q_btns = tk.Frame(q_row, bg=COLORS["card"])
        q_btns.pack(side="right")

        ModernButton(
            q_btns, "+ Add Book", command=lambda: self.app.quick_add_book(), variant="primary", width=118, bg=COLORS["card"]
        ).pack(side="left", padx=(0, 8))
        ModernButton(
            q_btns, "+ Register Student", command=lambda: self.app.quick_register_student(), variant="secondary", width=148, bg=COLORS["card"]
        ).pack(side="left", padx=(0, 8))
        ModernButton(
            q_btns, "Issue Book", command=lambda: self.app.navigate("issue_return", tab="issue"), variant="secondary", width=112, bg=COLORS["card"]
        ).pack(side="left", padx=(0, 8))
        ModernButton(
            q_btns, "Return Book", command=lambda: self.app.navigate("issue_return", tab="return"), variant="secondary", width=116, bg=COLORS["card"]
        ).pack(side="left")

        # ---------------------------------------------------------------------
        # Lower Section: Recent Transactions (Left) + Overdue Books (Right)
        # ---------------------------------------------------------------------
        bottom_split = tk.Frame(self, bg=COLORS["bg"])
        bottom_split.pack(fill="both", expand=True)
        bottom_split.columnconfigure(0, weight=3, uniform="dash_split")
        bottom_split.columnconfigure(1, weight=2, uniform="dash_split")
        bottom_split.rowconfigure(0, weight=1)

        # Recent Transactions Card
        recent_card = RoundedCard(bottom_split, radius=12, padding=(18, 16), auto_height=False)
        recent_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        rec_head = tk.Frame(recent_card.body, bg=COLORS["card"])
        rec_head.pack(fill="x", pady=(0, 12))
        tk.Label(
            rec_head, text="Recent Transactions", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]
        ).pack(side="left")
        view_all_tx = tk.Label(
            rec_head, text="View all →", font=FONTS["btn_sm"], fg=COLORS["primary"], bg=COLORS["card"], cursor="hand2"
        )
        view_all_tx.pack(side="right")
        view_all_tx.bind("<Button-1>", lambda _e: self.app.navigate("transactions"))

        self.recent_table = DataTable(
            recent_card.body,
            columns=[
                ("student", "Student", 150, "w"),
                ("book", "Book", 190, "w"),
                ("issue_date", "Issue Date", 95, "center"),
                ("due_date", "Due Date", 95, "center"),
                ("status", "Status", 90, "center"),
            ],
            empty_title="No borrowing transactions yet",
            empty_subtitle="Issued and returned book records will appear here.",
            empty_icon="transactions",
        )
        self.recent_table.pack(fill="both", expand=True)

        # Overdue Books Warning Card
        overdue_card = RoundedCard(bottom_split, radius=12, padding=(18, 16), auto_height=False)
        overdue_card.grid(row=0, column=1, sticky="nsew")

        ov_head = tk.Frame(overdue_card.body, bg=COLORS["card"])
        ov_head.pack(fill="x", pady=(0, 12))
        tk.Label(
            ov_head, text="Overdue Books", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]
        ).pack(side="left")
        self.overdue_badge = StatusBadge(ov_head, "0 Overdue", tone="neutral")
        self.overdue_badge.pack(side="right")

        self.overdue_list_wrap = tk.Frame(overdue_card.body, bg=COLORS["card"])
        self.overdue_list_wrap.pack(fill="both", expand=True)

    def refresh(self):
        """Loads live summary metrics, recent transactions, and overdue books from MySQL."""
        summary, err = services.get_library_summary_report()
        if summary is None:
            for card in self.stat_cards.values():
                card.set_value("—")
            self.recent_table.set_rows([])
            self._render_overdue([], offline_msg=err)
            return

        self.stat_cards["titles"].set_value(summary["total_registered_books"])
        self.stat_cards["physical"].set_value(summary["total_physical_copies"])
        self.stat_cards["available"].set_value(summary["total_available_copies"])
        self.stat_cards["issued"].set_value(summary["currently_active_issues"])
        self.stat_cards["students"].set_value(summary["total_registered_students"])
        self.stat_cards["overdue"].set_value(summary["number_of_overdue_issues"])

        # Recent Transactions
        recent_rows, _ = services.get_recent_transactions(limit=8)
        formatted = []
        for r in recent_rows:
            # r = (issue_id, student_name, book_name, issue_date, due_date, return_date, status)
            formatted.append((r[1], r[2], str(r[3]), str(r[4]), r[6]))

        def tag_fn(row, idx):
            status = row[4]
            if status == "OVERDUE":
                return "danger"
            if status == "RETURNED":
                return "success"
            return "even" if idx % 2 else "odd"

        self.recent_table.set_rows(formatted, tag_fn=tag_fn)

        # Overdue list
        overdue_items, _ = services.list_overdue_books()
        self._render_overdue(overdue_items)

    def _render_overdue(self, overdue_items, offline_msg=None):
        for w in self.overdue_list_wrap.winfo_children():
            w.destroy()

        if offline_msg:
            self.overdue_badge.set_status("Offline", tone="danger")
            EmptyState(
                self.overdue_list_wrap,
                title="Database Unavailable",
                subtitle=offline_msg,
                icon_name="alert",
            ).pack(fill="both", expand=True)
            return

        count = len(overdue_items)
        if count == 0:
            self.overdue_badge.set_status("All Clear", tone="success")
            EmptyState(
                self.overdue_list_wrap,
                title="No Overdue Books",
                subtitle="All currently issued books are within their 14-day due date.",
                icon_name="check",
            ).pack(fill="both", expand=True)
            return

        self.overdue_badge.set_status(f"{count} Overdue", tone="danger")

        # Scrollable/capped list of top overdue records
        for item in overdue_items[:5]:
            row = tk.Frame(
                self.overdue_list_wrap,
                bg=COLORS["danger_bg"],
                highlightbackground="#F2C8C8",
                highlightthickness=1,
                padx=12,
                pady=10,
            )
            row.pack(fill="x", pady=(0, 8))

            top = tk.Frame(row, bg=COLORS["danger_bg"])
            top.pack(fill="x")
            tk.Label(
                top,
                text=item["book_name"],
                font=FONTS["body_bold"],
                fg=COLORS["text_dark"],
                bg=COLORS["danger_bg"],
                anchor="w",
            ).pack(side="left", fill="x", expand=True)
            tk.Label(
                top,
                text=f"₹{item['pending_fine']:.2f}",
                font=FONTS["body_bold"],
                fg=COLORS["danger_fg"],
                bg=COLORS["danger_bg"],
            ).pack(side="right")

            sub = tk.Frame(row, bg=COLORS["danger_bg"])
            sub.pack(fill="x", pady=(3, 0))
            tk.Label(
                sub,
                text=f"{item['student_name']} · Issue #{item['issue_id']}",
                font=FONTS["small"],
                fg=COLORS["text_secondary"],
                bg=COLORS["danger_bg"],
                anchor="w",
            ).pack(side="left")
            tk.Label(
                sub,
                text=f"{item['days_late']} day(s) late",
                font=FONTS["badge"],
                fg=COLORS["danger_fg"],
                bg=COLORS["danger_bg"],
            ).pack(side="right")

        if count > 5:
            more = tk.Label(
                self.overdue_list_wrap,
                text=f"View all {count} overdue books →",
                font=FONTS["btn_sm"],
                fg=COLORS["primary"],
                bg=COLORS["card"],
                cursor="hand2",
            )
            more.pack(anchor="e", pady=(4, 0))
            more.bind("<Button-1>", lambda _e: self.app.navigate("transactions", tab="overdue"))
