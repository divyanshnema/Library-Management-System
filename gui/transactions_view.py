"""
Transactions View
Class 12 CBSE Computer Science - Library Management System GUI

Provides tabbed views for:
- Currently Issued
- Returned Books
- Overdue Books
- Student Borrowing History
- Transaction Details inspection panel/dialog
"""

from datetime import date
import tkinter as tk
from tkinter import ttk
from gui.styles import COLORS, FONTS
from gui.components import (
    PageHeader,
    RoundedCard,
    ModernButton,
    SearchBar,
    DataTable,
    StatusBadge,
    BaseDialog,
)
from gui import services


class TransactionDetailDialog(BaseDialog):
    """Modal card displaying complete details of a single borrowing transaction."""

    def __init__(self, parent, details):
        iid = details["issue_id"]
        super().__init__(parent, f"Transaction Details · Issue #{iid}", width=490, height=490)

        card = RoundedCard(self.body, bg=COLORS["bg"], radius=10, padding=(18, 16))
        card.pack(fill="both", expand=True)

        top = tk.Frame(card.body, bg=COLORS["card"])
        top.pack(fill="x", pady=(0, 10))
        tk.Label(
            top, text=details["book_name"], font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"], anchor="w"
        ).pack(side="left", fill="x", expand=True)

        status = details["status"]
        if status == "RETURNED":
            StatusBadge(top, "RETURNED", tone="success").pack(side="right")
        else:
            today = date.today()
            if today > details["due_date"]:
                StatusBadge(top, "OVERDUE", tone="danger").pack(side="right")
            else:
                StatusBadge(top, "ISSUED", tone="warning").pack(side="right")

        tk.Label(
            card.body, text=f"Author: {details['author']}  ·  Book ID: {details['book_id']}", font=FONTS["small"], fg=COLORS["text_secondary"], bg=COLORS["card"], anchor="w"
        ).pack(fill="x", pady=(0, 10))

        tk.Frame(card.body, bg=COLORS["border"], height=1).pack(fill="x", pady=(0, 12))

        rows = [
            ("Issue ID", f"#{iid}"),
            ("Student Name", f"{details['student_name']} (ID: {details['student_id']})"),
            ("Class & Section", f"{details['student_class']} - {details['student_section']} (Roll: {details['student_roll']})"),
            ("Issue Date", str(details["issue_date"])),
            ("Due Date", str(details["due_date"])),
        ]

        if details["return_date"]:
            rows.append(("Return Date", str(details["return_date"])))
            rows.append(("Recorded Fine", f"₹{details['fine']:.2f}"))
        else:
            rows.append(("Return Date", "Not Returned (Active Loan)"))
            today = date.today()
            if today > details["due_date"]:
                late = (today - details["due_date"]).days
                pending = late * services.FINE_PER_DAY
                rows.append(("Overdue Duration", f"{late} day(s)"))
                rows.append(("Pending Fine", f"₹{pending:.2f} (Dynamic)"))
            else:
                rem = (details["due_date"] - today).days
                rows.append(("Time Remaining", f"{rem} day(s) left"))

        for label, val in rows:
            r = tk.Frame(card.body, bg=COLORS["card"])
            r.pack(fill="x", pady=4)
            tk.Label(r, text=label, font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["card"], width=18, anchor="w").pack(side="left")
            tk.Label(r, text=val, font=FONTS["body_bold"], fg=COLORS["text_dark"], bg=COLORS["card"], anchor="w").pack(side="left", fill="x")

        ModernButton(self.footer, "Close", command=self.destroy, variant="primary", bg=COLORS["card"]).pack(side="right")


class TransactionsView(tk.Frame):
    """Transaction Management Screen."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self._active_tab = "issued"
        self._students = []
        self._student_map = {}

        self._issued_rows = []
        self._returned_rows = []
        self._overdue_rows = []
        self._history_rows = []

        self._build_ui()

    def _build_ui(self):
        self.header = PageHeader(
            self,
            title="Transactions",
            subtitle="Inspect active loans, returned books, overdue alerts, and student history.",
        )
        self.header.pack(fill="x", pady=(0, 14))

        ModernButton(
            self.header.actions, "Refresh", command=self.refresh, variant="secondary", width=96, bg=COLORS["bg"]
        ).pack(side="right")

        # Tab Strip + Lookup by Issue ID
        top_controls = tk.Frame(self, bg=COLORS["bg"])
        top_controls.pack(fill="x", pady=(0, 14))

        self.tab_buttons = {}
        tabs = [
            ("issued", "Currently Issued", 142),
            ("returned", "Returned Books", 136),
            ("overdue", "Overdue Books", 134),
            ("history", "Student History", 136),
        ]
        for key, text, width in tabs:
            btn = ModernButton(
                top_controls,
                text,
                command=lambda k=key: self.switch_tab(k),
                variant="primary" if key == "issued" else "secondary",
                width=width,
                height=36,
                bg=COLORS["bg"],
            )
            btn.pack(side="left", padx=(0, 8))
            self.tab_buttons[key] = btn

        # Right side: Quick Issue ID lookup
        lookup_wrap = tk.Frame(top_controls, bg=COLORS["bg"])
        lookup_wrap.pack(side="right")
        self.issue_id_search = SearchBar(
            lookup_wrap, placeholder="Lookup Issue ID...", on_search=None, width=165
        )
        self.issue_id_search.pack(side="left", padx=(0, 6))
        ModernButton(
            lookup_wrap, "View Details", command=self._lookup_issue_id, variant="secondary", width=112, height=34, bg=COLORS["bg"]
        ).pack(side="left")

        # Main Card Container
        self.card = RoundedCard(self, radius=12, padding=(18, 16), auto_height=False)
        self.card.pack(fill="both", expand=True)

        # Toolbar inside card
        self.toolbar = tk.Frame(self.card.body, bg=COLORS["card"])
        self.toolbar.pack(fill="x", pady=(0, 12))

        self.filter_search = SearchBar(
            self.toolbar, placeholder="Filter records...", on_search=lambda _t: self._render_current_tab(), width=260
        )
        self.filter_search.pack(side="left")

        # Student selector (only visible on 'history' tab)
        self.student_picker_wrap = tk.Frame(self.toolbar, bg=COLORS["card"])
        tk.Label(
            self.student_picker_wrap, text="Student:", font=FONTS["small"], fg=COLORS["text_secondary"], bg=COLORS["card"]
        ).pack(side="left", padx=(14, 6))
        self.student_var = tk.StringVar()
        self.student_combo = ttk.Combobox(
            self.student_picker_wrap,
            textvariable=self.student_var,
            state="readonly",
            style="Library.TCombobox",
            width=30,
            font=FONTS["small"],
        )
        self.student_combo.pack(side="left")
        self.student_combo.bind("<<ComboboxSelected>>", lambda _e: self._load_student_history())

        self.view_detail_btn = ModernButton(
            self.toolbar, "Inspect Transaction", command=self._inspect_selected, variant="secondary", width=152, height=34, bg=COLORS["card"]
        )
        self.view_detail_btn.pack(side="right")
        self.view_detail_btn.set_disabled(True)

        # Stack of tables (one per tab)
        self.table_stack = tk.Frame(self.card.body, bg=COLORS["card"])
        self.table_stack.pack(fill="both", expand=True)

        self.tables = {
            "issued": DataTable(
                self.table_stack,
                columns=[
                    ("issue_id", "Issue ID", 75, "center"),
                    ("book", "Book Name", 240, "w"),
                    ("student", "Student Name", 190, "w"),
                    ("issue_date", "Issue Date", 105, "center"),
                    ("due_date", "Due Date", 105, "center"),
                    ("status", "Status", 95, "center"),
                ],
                on_select=lambda v: self.view_detail_btn.set_disabled(v is None),
                on_double_click=lambda v: self._open_detail_by_id(v[0]),
                empty_title="No currently issued books",
                empty_subtitle="There are no active book borrowings right now.",
                empty_icon="check",
            ),
            "returned": DataTable(
                self.table_stack,
                columns=[
                    ("issue_id", "Issue ID", 75, "center"),
                    ("student", "Student Name", 180, "w"),
                    ("book", "Book Name", 220, "w"),
                    ("issue_date", "Issue Date", 100, "center"),
                    ("due_date", "Due Date", 100, "center"),
                    ("return_date", "Return Date", 100, "center"),
                    ("fine", "Fine", 85, "center"),
                ],
                on_select=lambda v: self.view_detail_btn.set_disabled(v is None),
                on_double_click=lambda v: self._open_detail_by_id(v[0]),
                empty_title="No returned books yet",
                empty_subtitle="Completed returns and recorded fines will appear here.",
                empty_icon="transactions",
            ),
            "overdue": DataTable(
                self.table_stack,
                columns=[
                    ("issue_id", "Issue ID", 75, "center"),
                    ("book", "Book Name", 230, "w"),
                    ("student", "Student Name", 180, "w"),
                    ("due_date", "Due Date", 105, "center"),
                    ("days_late", "Days Late", 95, "center"),
                    ("pending_fine", "Pending Fine", 110, "center"),
                ],
                on_select=lambda v: self.view_detail_btn.set_disabled(v is None),
                on_double_click=lambda v: self._open_detail_by_id(v[0]),
                empty_title="No overdue books",
                empty_subtitle="Every active loan is within its 14-day return window.",
                empty_icon="check",
            ),
            "history": DataTable(
                self.table_stack,
                columns=[
                    ("issue_id", "Issue ID", 75, "center"),
                    ("book", "Book Name", 240, "w"),
                    ("issue_date", "Issue Date", 105, "center"),
                    ("due_date", "Due Date", 105, "center"),
                    ("return_date", "Return Date", 115, "center"),
                    ("fine", "Fine", 85, "center"),
                    ("status", "Status", 95, "center"),
                ],
                on_select=lambda v: self.view_detail_btn.set_disabled(v is None),
                on_double_click=lambda v: self._open_detail_by_id(v[0]),
                empty_title="No borrowing history",
                empty_subtitle="Select a registered student to inspect their borrowing records.",
                empty_icon="students",
            ),
        }

        self.switch_tab("issued")

    def switch_tab(self, tab_key, student_id=None):
        self._active_tab = tab_key
        for k, btn in self.tab_buttons.items():
            is_curr = (k == tab_key)
            btn.variant = "primary" if is_curr else "secondary"
            btn._palette = ModernButton.VARIANTS[btn.variant]
            btn._draw()

        for k, tbl in self.tables.items():
            tbl.pack_forget()
        self.tables[tab_key].pack(fill="both", expand=True)

        if tab_key == "history":
            self.student_picker_wrap.pack(side="left")
            if student_id is not None:
                self._select_student_in_combo(student_id)
                self._load_student_history()
        else:
            self.student_picker_wrap.pack_forget()

        self.view_detail_btn.set_disabled(True)
        self._render_current_tab()

    def _select_student_in_combo(self, student_id):
        for label, sid in self._student_map.items():
            if sid == student_id:
                self.student_var.set(label)
                return

    def refresh(self, student_id=None):
        issued, _ = services.list_issued_books()
        self._issued_rows = issued

        returned, _ = services.get_returned_books()
        self._returned_rows = returned

        overdue, _ = services.list_overdue_books()
        self._overdue_rows = overdue

        studs, _ = services.list_all_students()
        self._students = studs
        self._student_map = {
            f"{s[1]} (ID: {s[0]} · {s[2]}-{s[3]})": s[0] for s in studs
        }
        combo_labels = list(self._student_map.keys())
        self.student_combo.configure(values=combo_labels)
        if student_id is not None:
            self._select_student_in_combo(student_id)
        elif combo_labels and self.student_var.get() not in combo_labels:
            self.student_var.set(combo_labels[0])
        elif not combo_labels:
            self.student_var.set("")

        self._load_student_history()
        self._render_current_tab()

    def _load_student_history(self):
        label = self.student_var.get()
        sid = self._student_map.get(label)
        if sid is None:
            self._history_rows = []
        else:
            rows, _ = services.get_student_history(sid)
            self._history_rows = rows
        if self._active_tab == "history":
            self._render_current_tab()

    def _render_current_tab(self):
        term = self.filter_search.get_text().lower()
        today = date.today()

        if self._active_tab == "issued":
            rows = []
            for r in self._issued_rows:
                iid, bname, sname, idate, ddate, status = r
                disp_status = "OVERDUE" if today > ddate else status
                if term and term not in f"{iid} {bname} {sname} {disp_status}".lower():
                    continue
                rows.append((iid, bname, sname, str(idate), str(ddate), disp_status))

            def tag_fn(row, idx):
                return "danger" if row[5] == "OVERDUE" else ("even" if idx % 2 else "odd")

            self.tables["issued"].set_rows(rows, tag_fn=tag_fn)

        elif self._active_tab == "returned":
            rows = []
            for r in self._returned_rows:
                iid, sname, bname, idate, ddate, rdate, fine = r
                if term and term not in f"{iid} {sname} {bname}".lower():
                    continue
                rows.append((iid, sname, bname, str(idate), str(ddate), str(rdate), f"₹{float(fine):.2f}"))
            self.tables["returned"].set_rows(rows)

        elif self._active_tab == "overdue":
            rows = []
            for item in self._overdue_rows:
                if term and term not in f"{item['issue_id']} {item['book_name']} {item['student_name']}".lower():
                    continue
                rows.append((
                    item["issue_id"],
                    item["book_name"],
                    item["student_name"],
                    str(item["due_date"]),
                    f"{item['days_late']} day(s)",
                    f"₹{item['pending_fine']:.2f}",
                ))
            self.tables["overdue"].set_rows(rows, tag_fn=lambda _r, _i: "danger")

        elif self._active_tab == "history":
            rows = []
            for h in self._history_rows:
                iid, bname, idate, ddate, rdate, fine, status = h
                if term and term not in f"{iid} {bname} {status}".lower():
                    continue
                rows.append((
                    iid,
                    bname,
                    str(idate),
                    str(ddate),
                    str(rdate) if rdate else "Not Returned",
                    f"₹{float(fine):.2f}",
                    status,
                ))

            def hist_tag(row, idx):
                if row[6] == "RETURNED":
                    return "success"
                return "even" if idx % 2 else "odd"

            self.tables["history"].set_rows(rows, tag_fn=hist_tag)

    def _inspect_selected(self):
        vals = self.tables[self._active_tab].get_selected_values()
        if not vals:
            return
        self._open_detail_by_id(vals[0])

    def _lookup_issue_id(self):
        txt = self.issue_id_search.get_text()
        if not txt:
            self.app.notify("Enter an Issue ID to inspect.", "warning")
            return
        try:
            iid = int(txt)
        except ValueError:
            self.app.notify("Issue ID must be a numeric integer.", "error")
            return
        self._open_detail_by_id(iid)

    def _open_detail_by_id(self, issue_id):
        details, err = services.get_transaction_details(int(issue_id))
        if err or not details:
            self.app.notify(err or "Transaction not found.", "error")
            return
        TransactionDetailDialog(self.winfo_toplevel(), details)
