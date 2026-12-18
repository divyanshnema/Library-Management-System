"""
Reports & Statistics View
Class 12 CBSE Computer Science - Library Management System GUI

Presents all 7 existing Stage 4 reports with summary cards, tables,
and clean native Canvas bar visualizations without altering backend calculations.
"""

import tkinter as tk
from gui.styles import COLORS, FONTS
from gui.components import (
    PageHeader,
    RoundedCard,
    StatCard,
    ModernButton,
    DataTable,
    StatusBadge,
    EmptyState,
    draw_rounded_rect,
)
from gui import services


class HorizontalBarChart(tk.Canvas):
    """Lightweight, responsive horizontal bar chart rendered on a Tkinter Canvas."""

    def __init__(self, parent, height=220, bg=None):
        super().__init__(parent, height=height, bg=bg or COLORS["card"], highlightthickness=0, bd=0)
        self._items = []
        self.bind("<Configure>", lambda _e: self._redraw())

    def set_data(self, items):
        """
        Args:
            items (list): List of tuples (label, value, color)
        """
        self._items = items or []
        self._redraw()

    def _redraw(self):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 60 or h < 40:
            return

        if not self._items:
            self.create_text(
                w / 2, h / 2,
                text="No chart data available yet",
                font=FONTS["body"],
                fill=COLORS["text_muted"],
            )
            return

        max_val = max((v for _, v, _ in self._items), default=1)
        if max_val <= 0:
            max_val = 1

        n = len(self._items)
        pad_top = 12
        pad_bottom = 12
        label_w = min(210, int(w * 0.34))
        val_w = 56
        bar_area_w = max(60, w - label_w - val_w - 24)
        row_h = min(40, (h - pad_top - pad_bottom) / max(1, n))

        for idx, (label, val, color) in enumerate(self._items):
            cy = pad_top + idx * row_h + row_h / 2
            short_lbl = label if len(label) <= 26 else label[:23] + "..."
            self.create_text(
                8, cy, text=short_lbl, anchor="w", font=FONTS["small"], fill=COLORS["text_dark"]
            )

            bar_x1 = label_w + 8
            bar_x2 = bar_x1 + bar_area_w
            bar_h = min(18, row_h * 0.56)
            by1 = cy - bar_h / 2
            by2 = cy + bar_h / 2

            # Track background
            draw_rounded_rect(
                self, bar_x1, by1, bar_x2, by2,
                radius=6, fill=COLORS["table_header"], outline=COLORS["table_header"]
            )

            # Value fill
            fill_w = (val / max_val) * bar_area_w
            if val > 0:
                fill_w = max(12, fill_w)
                draw_rounded_rect(
                    self, bar_x1, by1, bar_x1 + fill_w, by2,
                    radius=6, fill=color, outline=color
                )

            self.create_text(
                bar_x2 + 12, cy, text=str(val), anchor="w", font=FONTS["body_bold"], fill=COLORS["text_dark"]
            )


class ReportsView(tk.Frame):
    """Reports & Statistics Screen hosting all 7 backend reports."""

    REPORT_TABS = [
        ("summary", "Library Summary", 132),
        ("inventory", "Book Inventory", 128),
        ("available", "Available Books", 132),
        ("issued", "Currently Issued", 134),
        ("overdue", "Overdue Books", 128),
        ("students", "Student Borrowing", 142),
        ("popular", "Most Borrowed", 130),
    ]

    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self._active_report = "summary"
        self._build_ui()

    def _build_ui(self):
        self.header = PageHeader(
            self,
            title="Reports & Statistics",
            subtitle="Live library analytics calculated directly from MySQL records.",
        )
        self.header.pack(fill="x", pady=(0, 14))

        ModernButton(
            self.header.actions, "Refresh", command=self.refresh, variant="secondary", width=96, bg=COLORS["bg"]
        ).pack(side="right")

        # Report Navigation Pills
        tab_strip = tk.Frame(self, bg=COLORS["bg"])
        tab_strip.pack(fill="x", pady=(0, 14))

        self.tab_buttons = {}
        for key, label, width in self.REPORT_TABS:
            btn = ModernButton(
                tab_strip,
                label,
                command=lambda k=key: self.switch_report(k),
                variant="primary" if key == "summary" else "secondary",
                width=width,
                height=34,
                font=FONTS["btn_sm"],
                bg=COLORS["bg"],
            )
            btn.pack(side="left", padx=(0, 6))
            self.tab_buttons[key] = btn

        # Container for active report pane
        self.stage = tk.Frame(self, bg=COLORS["bg"])
        self.stage.pack(fill="both", expand=True)

        self.panes = {
            "summary": self._build_summary_pane(self.stage),
            "inventory": self._build_inventory_pane(self.stage),
            "available": self._build_available_pane(self.stage),
            "issued": self._build_issued_pane(self.stage),
            "overdue": self._build_overdue_pane(self.stage),
            "students": self._build_students_pane(self.stage),
            "popular": self._build_popular_pane(self.stage),
        }

        self.switch_report("summary")

    # -------------------------------------------------------------------------
    # PANE BUILDERS
    # -------------------------------------------------------------------------
    def _build_summary_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])

        # Top KPI Grid (3x3)
        kpi_grid = tk.Frame(pane, bg=COLORS["bg"])
        kpi_grid.pack(fill="x", pady=(0, 16))
        for c in range(3):
            kpi_grid.columnconfigure(c, weight=1, uniform="rep_kpi")

        self.sum_cards = {
            "titles": StatCard(kpi_grid, "Distinct Book Titles", "—", icon_name="books", tone="primary"),
            "physical": StatCard(kpi_grid, "Total Physical Copies", "—", icon_name="copy", tone="info"),
            "available": StatCard(kpi_grid, "Available Copies", "—", icon_name="check", tone="success"),
            "issued_copies": StatCard(kpi_grid, "Currently Issued Copies", "—", icon_name="issue_return", tone="warning"),
            "students": StatCard(kpi_grid, "Registered Students", "—", icon_name="students", tone="primary"),
            "total_tx": StatCard(kpi_grid, "Total Transactions", "—", icon_name="transactions", tone="info"),
            "active_tx": StatCard(kpi_grid, "Active Issues", "—", icon_name="issue_return", tone="warning"),
            "returned_tx": StatCard(kpi_grid, "Returned Transactions", "—", icon_name="check", tone="success"),
            "overdue_tx": StatCard(kpi_grid, "Overdue Issues", "—", icon_name="alert", tone="danger"),
        }
        keys = list(self.sum_cards.keys())
        for idx, k in enumerate(keys):
            r, c = divmod(idx, 3)
            self.sum_cards[k].grid(
                row=r, column=c, sticky="nsew",
                padx=(0, 12) if c < 2 else (0, 0),
                pady=(0, 12) if r < 2 else (0, 0),
            )

        # Visual Breakdown Chart Card
        chart_card = RoundedCard(pane, radius=12, padding=(18, 16), auto_height=False)
        chart_card.pack(fill="both", expand=True)
        tk.Label(
            chart_card.body,
            text="Library Stock & Circulation Overview",
            font=FONTS["section_title"],
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            anchor="w",
        ).pack(fill="x", pady=(0, 8))

        self.summary_chart = HorizontalBarChart(chart_card.body, height=190)
        self.summary_chart.pack(fill="both", expand=True)
        return pane

    def _build_inventory_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])

        top_bar = tk.Frame(pane, bg=COLORS["bg"])
        top_bar.pack(fill="x", pady=(0, 12))
        for c in range(4):
            top_bar.columnconfigure(c, weight=1, uniform="inv_c")

        self.inv_cards = {
            "titles": StatCard(top_bar, "Distinct Titles", "—", icon_name="books", tone="primary"),
            "physical": StatCard(top_bar, "Physical Copies", "—", icon_name="copy", tone="info"),
            "avail": StatCard(top_bar, "Available Copies", "—", icon_name="check", tone="success"),
            "issued": StatCard(top_bar, "Issued Copies", "—", icon_name="issue_return", tone="warning"),
        }
        for i, k in enumerate(["titles", "physical", "avail", "issued"]):
            self.inv_cards[k].grid(row=0, column=i, sticky="nsew", padx=(0, 12) if i < 3 else (0, 0))

        card = RoundedCard(pane, radius=12, padding=(18, 16), auto_height=False)
        card.pack(fill="both", expand=True)
        self.inv_table = DataTable(
            card.body,
            columns=[
                ("id", "Book ID", 75, "center"),
                ("name", "Book Name", 230, "w"),
                ("author", "Author", 170, "w"),
                ("category", "Category", 130, "w"),
                ("total", "Total Copies", 100, "center"),
                ("avail", "Available", 95, "center"),
                ("issued", "Issued", 90, "center"),
            ],
            empty_title="No books in inventory",
            empty_subtitle="Add books to generate the complete inventory report.",
            empty_icon="books",
        )
        self.inv_table.pack(fill="both", expand=True)
        return pane

    def _build_available_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])
        card = RoundedCard(pane, radius=12, padding=(18, 16), auto_height=False)
        card.pack(fill="both", expand=True)

        head = tk.Frame(card.body, bg=COLORS["card"])
        head.pack(fill="x", pady=(0, 12))
        tk.Label(head, text="Available Books Report", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]).pack(side="left")
        self.avail_badge = StatusBadge(head, "0 Titles", tone="success")
        self.avail_badge.pack(side="right")

        self.avail_table = DataTable(
            card.body,
            columns=[
                ("id", "Book ID", 80, "center"),
                ("name", "Book Name", 280, "w"),
                ("author", "Author", 210, "w"),
                ("category", "Category", 150, "w"),
                ("avail", "Available Copies", 130, "center"),
            ],
            empty_title="No books currently available",
            empty_subtitle="All cataloged copies are currently issued or inventory is empty.",
            empty_icon="books",
        )
        self.avail_table.pack(fill="both", expand=True)
        return pane

    def _build_issued_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])
        card = RoundedCard(pane, radius=12, padding=(18, 16), auto_height=False)
        card.pack(fill="both", expand=True)

        head = tk.Frame(card.body, bg=COLORS["card"])
        head.pack(fill="x", pady=(0, 12))
        tk.Label(head, text="Currently Issued Books Report", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]).pack(side="left")
        self.cur_issued_badge = StatusBadge(head, "0 Issued", tone="warning")
        self.cur_issued_badge.pack(side="right")

        self.cur_issued_table = DataTable(
            card.body,
            columns=[
                ("issue_id", "Issue ID", 85, "center"),
                ("student", "Student Name", 210, "w"),
                ("book", "Book Name", 260, "w"),
                ("issue_date", "Issue Date", 115, "center"),
                ("due_date", "Due Date", 115, "center"),
            ],
            empty_title="No books currently issued",
            empty_subtitle="There are no active loans in the library.",
            empty_icon="check",
        )
        self.cur_issued_table.pack(fill="both", expand=True)
        return pane

    def _build_overdue_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])
        card = RoundedCard(pane, radius=12, padding=(18, 16), auto_height=False)
        card.pack(fill="both", expand=True)

        head = tk.Frame(card.body, bg=COLORS["card"])
        head.pack(fill="x", pady=(0, 12))
        tk.Label(head, text="Overdue Books Report (Dynamic Pending Fine)", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]).pack(side="left")
        self.rep_overdue_badge = StatusBadge(head, "₹0.00 Pending", tone="neutral")
        self.rep_overdue_badge.pack(side="right")

        self.rep_overdue_table = DataTable(
            card.body,
            columns=[
                ("issue_id", "Issue ID", 80, "center"),
                ("student", "Student Name", 190, "w"),
                ("book", "Book Name", 230, "w"),
                ("due_date", "Due Date", 105, "center"),
                ("days", "Overdue Days", 105, "center"),
                ("fine", "Pending Fine", 110, "center"),
            ],
            empty_title="No overdue books",
            empty_subtitle="All active loans are within their due dates.",
            empty_icon="check",
        )
        self.rep_overdue_table.pack(fill="both", expand=True)
        return pane

    def _build_students_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])
        card = RoundedCard(pane, radius=12, padding=(18, 16), auto_height=False)
        card.pack(fill="both", expand=True)

        head = tk.Frame(card.body, bg=COLORS["card"])
        head.pack(fill="x", pady=(0, 12))
        tk.Label(head, text="Student-wise Borrowing Report", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]).pack(side="left")
        self.rep_stud_badge = StatusBadge(head, "0 Students", tone="info")
        self.rep_stud_badge.pack(side="right")

        self.rep_stud_table = DataTable(
            card.body,
            columns=[
                ("id", "Student ID", 85, "center"),
                ("name", "Student Name", 220, "w"),
                ("class", "Class", 85, "center"),
                ("sec", "Section", 80, "center"),
                ("total", "Total Transactions", 130, "center"),
                ("active", "Currently Issued", 120, "center"),
                ("returned", "Returned Books", 115, "center"),
            ],
            empty_title="No registered students",
            empty_subtitle="Register students to view borrowing statistics.",
            empty_icon="students",
        )
        self.rep_stud_table.pack(fill="both", expand=True)
        return pane

    def _build_popular_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])
        pane.columnconfigure(0, weight=3, uniform="pop_c")
        pane.columnconfigure(1, weight=2, uniform="pop_c")
        pane.rowconfigure(0, weight=1)

        table_card = RoundedCard(pane, radius=12, padding=(18, 16), auto_height=False)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(
            table_card.body, text="Most Borrowed Books Ranking", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"], anchor="w"
        ).pack(fill="x", pady=(0, 12))

        self.popular_table = DataTable(
            table_card.body,
            columns=[
                ("rank", "Rank", 60, "center"),
                ("id", "Book ID", 70, "center"),
                ("name", "Book Name", 210, "w"),
                ("author", "Author", 150, "w"),
                ("count", "Times Issued", 105, "center"),
            ],
            empty_title="No borrowing transactions yet",
            empty_subtitle="Books will be ranked automatically once issued.",
            empty_icon="reports",
        )
        self.popular_table.pack(fill="both", expand=True)

        chart_card = RoundedCard(pane, radius=12, padding=(18, 16), auto_height=False)
        chart_card.grid(row=0, column=1, sticky="nsew")
        tk.Label(
            chart_card.body, text="Top Borrowed Titles", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"], anchor="w"
        ).pack(fill="x", pady=(0, 10))
        self.popular_chart = HorizontalBarChart(chart_card.body, height=280)
        self.popular_chart.pack(fill="both", expand=True)
        return pane

    # -------------------------------------------------------------------------
    # SWITCH & REFRESH
    # -------------------------------------------------------------------------
    def switch_report(self, key):
        self._active_report = key
        for k, btn in self.tab_buttons.items():
            is_curr = (k == key)
            btn.variant = "primary" if is_curr else "secondary"
            btn._palette = ModernButton.VARIANTS[btn.variant]
            btn._draw()

        for p in self.panes.values():
            p.pack_forget()
        self.panes[key].pack(fill="both", expand=True)
        self.refresh()

    def refresh(self):
        k = self._active_report

        if k == "summary":
            data, err = services.get_library_summary_report()
            if data is None:
                for c in self.sum_cards.values():
                    c.set_value("—")
                self.summary_chart.set_data([])
                if err:
                    self.app.notify(err, "error")
                return

            self.sum_cards["titles"].set_value(data["total_registered_books"])
            self.sum_cards["physical"].set_value(data["total_physical_copies"])
            self.sum_cards["available"].set_value(data["total_available_copies"])
            self.sum_cards["issued_copies"].set_value(data["total_issued_copies"])
            self.sum_cards["students"].set_value(data["total_registered_students"])
            self.sum_cards["total_tx"].set_value(data["total_borrowing_transactions"])
            self.sum_cards["active_tx"].set_value(data["currently_active_issues"])
            self.sum_cards["returned_tx"].set_value(data["total_returned_transactions"])
            self.sum_cards["overdue_tx"].set_value(data["number_of_overdue_issues"])

            self.summary_chart.set_data([
                ("Total Physical Copies", data["total_physical_copies"], COLORS["info_fg"]),
                ("Available Copies", data["total_available_copies"], "#2E9D5B"),
                ("Currently Issued Copies", data["total_issued_copies"], COLORS["primary"]),
                ("Returned Transactions", data["total_returned_transactions"], "#5C8E6D"),
                ("Overdue Issues", data["number_of_overdue_issues"], COLORS["danger_fg"]),
            ])

        elif k == "inventory":
            inv, err = services.get_book_inventory_report()
            if inv is None:
                for c in self.inv_cards.values():
                    c.set_value("—")
                self.inv_table.set_rows([])
                if err:
                    self.app.notify(err, "error")
                return

            self.inv_cards["titles"].set_value(inv["total_titles"])
            self.inv_cards["physical"].set_value(inv["total_physical_copies"])
            self.inv_cards["avail"].set_value(inv["total_available_copies"])
            self.inv_cards["issued"].set_value(inv["total_issued_copies"])

            rows = [
                (r[0], r[1], r[2], r[3] or "N/A", r[4], r[5], r[6])
                for r in inv["books"]
            ]
            self.inv_table.set_rows(rows)

        elif k == "available":
            rows, _ = services.get_available_books_report()
            total_avail = sum(r[4] for r in rows) if rows else 0
            self.avail_badge.set_status(f"{len(rows)} Titles · {total_avail} Copies", "success" if rows else "neutral")
            formatted = [(r[0], r[1], r[2], r[3] or "N/A", r[4]) for r in rows]
            self.avail_table.set_rows(formatted)

        elif k == "issued":
            rows, _ = services.get_currently_issued_report()
            self.cur_issued_badge.set_status(f"{len(rows)} Active", "warning" if rows else "neutral")
            formatted = [(r[0], r[1], r[2], str(r[3]), str(r[4])) for r in rows]
            self.cur_issued_table.set_rows(formatted)

        elif k == "overdue":
            items, _ = services.get_overdue_report()
            total_fine = sum(i["pending_fine"] for i in items) if items else 0.0
            self.rep_overdue_badge.set_status(
                f"{len(items)} Overdue · ₹{total_fine:.2f}" if items else "All Clear · ₹0.00",
                "danger" if items else "success",
            )
            rows = [
                (i["issue_id"], i["student_name"], i["book_name"], str(i["due_date"]), i["days_late"], f"₹{i['pending_fine']:.2f}")
                for i in items
            ]
            self.rep_overdue_table.set_rows(rows, tag_fn=lambda _r, _i: "danger")

        elif k == "students":
            rows, _ = services.get_student_borrowing_report()
            self.rep_stud_badge.set_status(f"{len(rows)} Students", "info" if rows else "neutral")
            formatted = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in rows]
            self.rep_stud_table.set_rows(formatted)

        elif k == "popular":
            rows, _ = services.get_most_borrowed_books_report()
            formatted = [(idx, r[0], r[1], r[2], r[4]) for idx, r in enumerate(rows, start=1)]
            self.popular_table.set_rows(formatted)
            chart_items = [(r[1], r[4], COLORS["primary"]) for r in rows[:7]]
            self.popular_chart.set_data(chart_items)
