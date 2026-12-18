"""
Issue & Return View
Class 12 CBSE Computer Science - Library Management System GUI

Provides a clean two-tab workflow:
1. Issue Book (select student + select book + live availability + issue confirmation)
2. Return Book (select active issue + live overdue & fine calculation + return confirmation)
"""

from datetime import date, timedelta
import tkinter as tk
from gui.styles import COLORS, FONTS
from gui.components import (
    PageHeader,
    RoundedCard,
    ModernButton,
    SearchBar,
    DataTable,
    StatusBadge,
    ConfirmDialog,
)
from gui import services


class IssueReturnView(tk.Frame):
    """Issue & Return workspace with two clean tabs."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self._active_tab = "issue"

        self._students = []
        self._books = []
        self._active_issues = []

        self._selected_student = None
        self._selected_book = None
        self._selected_issue = None
        self._is_issuing = False

        self._build_ui()

    def _build_ui(self):
        self.header = PageHeader(
            self,
            title="Issue & Return Books",
            subtitle=f"Standard loan period: {services.DEFAULT_LOAN_DAYS} days  ·  Overdue fine: ₹{services.FINE_PER_DAY}/day",
        )
        self.header.pack(fill="x", pady=(0, 14))

        ModernButton(
            self.header.actions, "Refresh", command=self.refresh, variant="secondary", width=96, bg=COLORS["bg"]
        ).pack(side="right")

        # Tab Switcher
        tab_bar = tk.Frame(self, bg=COLORS["bg"])
        tab_bar.pack(fill="x", pady=(0, 14))

        self.issue_tab_btn = ModernButton(
            tab_bar, "Issue a Book", command=lambda: self.switch_tab("issue"), variant="primary", width=136, height=38, bg=COLORS["bg"]
        )
        self.issue_tab_btn.pack(side="left", padx=(0, 8))

        self.return_tab_btn = ModernButton(
            tab_bar, "Return a Book", command=lambda: self.switch_tab("return"), variant="secondary", width=142, height=38, bg=COLORS["bg"]
        )
        self.return_tab_btn.pack(side="left")

        # Content Stack
        self.stack = tk.Frame(self, bg=COLORS["bg"])
        self.stack.pack(fill="both", expand=True)

        self.issue_pane = self._build_issue_pane(self.stack)
        self.return_pane = self._build_return_pane(self.stack)

        self.switch_tab("issue")

    # -------------------------------------------------------------------------
    # ISSUE TAB
    # -------------------------------------------------------------------------
    def _build_issue_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])
        pane.columnconfigure(0, weight=1, uniform="ir_col")
        pane.columnconfigure(1, weight=1, uniform="ir_col")
        pane.rowconfigure(0, weight=1)
        pane.rowconfigure(1, weight=0)

        # Left: Select Student
        student_card = RoundedCard(pane, radius=12, padding=(16, 14), auto_height=False)
        student_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 14))

        s_head = tk.Frame(student_card.body, bg=COLORS["card"])
        s_head.pack(fill="x", pady=(0, 10))
        tk.Label(s_head, text="1. Select Student", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]).pack(side="left")
        self.student_search = SearchBar(
            s_head, placeholder="Search student...", on_search=lambda _t: self._filter_students(), width=190
        )
        self.student_search.pack(side="right")

        self.student_table = DataTable(
            student_card.body,
            columns=[
                ("id", "ID", 55, "center"),
                ("name", "Student Name", 170, "w"),
                ("class", "Class", 80, "center"),
                ("roll", "Roll No", 80, "center"),
            ],
            on_select=self._on_student_select,
            empty_title="No students available",
            empty_subtitle="Register students first under Student Management.",
            empty_icon="students",
        )
        self.student_table.pack(fill="both", expand=True)

        # Right: Select Book
        book_card = RoundedCard(pane, radius=12, padding=(16, 14), auto_height=False)
        book_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=(0, 14))

        b_head = tk.Frame(book_card.body, bg=COLORS["card"])
        b_head.pack(fill="x", pady=(0, 10))
        tk.Label(b_head, text="2. Select Book", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]).pack(side="left")
        self.book_search = SearchBar(
            b_head, placeholder="Search book title/author...", on_search=lambda _t: self._filter_books(), width=195
        )
        self.book_search.pack(side="right")

        self.book_table = DataTable(
            book_card.body,
            columns=[
                ("id", "ID", 55, "center"),
                ("title", "Book Title", 190, "w"),
                ("author", "Author", 125, "w"),
                ("avail", "Available", 78, "center"),
            ],
            on_select=self._on_book_select,
            empty_title="No books in catalog",
            empty_subtitle="Add books first under Book Management.",
            empty_icon="books",
        )
        self.book_table.pack(fill="both", expand=True)

        # Bottom Confirmation Summary Bar
        confirm_card = RoundedCard(pane, radius=12, padding=(18, 14), auto_height=True)
        confirm_card.grid(row=1, column=0, columnspan=2, sticky="ew")

        bar = tk.Frame(confirm_card.body, bg=COLORS["card"])
        bar.pack(fill="x")

        info_col = tk.Frame(bar, bg=COLORS["card"])
        info_col.pack(side="left", fill="x", expand=True)

        self.issue_sel_student_lbl = tk.Label(
            info_col, text="Student: Not selected", font=FONTS["body_bold"], fg=COLORS["text_dark"], bg=COLORS["card"], anchor="w"
        )
        self.issue_sel_student_lbl.pack(anchor="w")

        book_row = tk.Frame(info_col, bg=COLORS["card"])
        book_row.pack(anchor="w", pady=(3, 0))
        self.issue_sel_book_lbl = tk.Label(
            book_row, text="Book: Not selected", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["card"], anchor="w"
        )
        self.issue_sel_book_lbl.pack(side="left", padx=(0, 10))
        self.avail_qty_badge = StatusBadge(book_row, "Select a book", tone="neutral")
        self.avail_qty_badge.pack(side="left")

        right_act = tk.Frame(bar, bg=COLORS["card"])
        right_act.pack(side="right")

        today = date.today()
        due = today + timedelta(days=services.DEFAULT_LOAN_DAYS)
        tk.Label(
            right_act,
            text=f"Issue Date: {today}   ·   Due Date: {due}",
            font=FONTS["small"],
            fg=COLORS["text_secondary"],
            bg=COLORS["card"],
        ).pack(side="left", padx=(0, 16))

        self.issue_confirm_btn = ModernButton(
            right_act,
            "Issue Book",
            command=self._execute_issue,
            variant="primary",
            width=128,
            height=38,
            bg=COLORS["card"],
        )
        self.issue_confirm_btn.pack(side="left")
        self.issue_confirm_btn.set_disabled(True)

        return pane

    # -------------------------------------------------------------------------
    # RETURN TAB
    # -------------------------------------------------------------------------
    def _build_return_pane(self, parent):
        pane = tk.Frame(parent, bg=COLORS["bg"])
        pane.columnconfigure(0, weight=3, uniform="ret_col")
        pane.columnconfigure(1, weight=2, uniform="ret_col")
        pane.rowconfigure(0, weight=1)

        # Left: Active Issues Table
        list_card = RoundedCard(pane, radius=12, padding=(16, 14), auto_height=False)
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        l_head = tk.Frame(list_card.body, bg=COLORS["card"])
        l_head.pack(fill="x", pady=(0, 10))
        tk.Label(l_head, text="Select Active Issue to Return", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"]).pack(side="left")
        self.issue_search = SearchBar(
            l_head, placeholder="Search issue ID, student, or book...", on_search=lambda _t: self._filter_active_issues(), width=230
        )
        self.issue_search.pack(side="right")

        self.active_issues_table = DataTable(
            list_card.body,
            columns=[
                ("issue_id", "Issue ID", 75, "center"),
                ("book", "Book Name", 190, "w"),
                ("student", "Student Name", 155, "w"),
                ("issue_date", "Issue Date", 95, "center"),
                ("due_date", "Due Date", 95, "center"),
            ],
            on_select=self._on_issue_select,
            empty_title="No active book issues",
            empty_subtitle="All issued books have already been returned.",
            empty_icon="check",
        )
        self.active_issues_table.pack(fill="both", expand=True)

        # Right: Return Summary & Fine Receipt Preview
        summary_card = RoundedCard(pane, radius=12, padding=(20, 18), auto_height=False)
        summary_card.grid(row=0, column=1, sticky="nsew")

        tk.Label(
            summary_card.body, text="Return & Fine Summary", font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"], anchor="w"
        ).pack(fill="x", pady=(0, 4))
        tk.Label(
            summary_card.body, text="Select an active borrowing record to preview fine details.", font=FONTS["small"], fg=COLORS["text_secondary"], bg=COLORS["card"], anchor="w"
        ).pack(fill="x", pady=(0, 14))

        tk.Frame(summary_card.body, bg=COLORS["border"], height=1).pack(fill="x", pady=(0, 14))

        self.ret_fields = {}
        field_specs = [
            ("issue_id", "Issue ID"),
            ("student", "Student"),
            ("book", "Book"),
            ("issue_date", "Issue Date"),
            ("due_date", "Due Date"),
            ("return_date", "Return Date (Today)"),
            ("overdue_days", "Overdue Days"),
        ]
        for key, label in field_specs:
            r = tk.Frame(summary_card.body, bg=COLORS["card"])
            r.pack(fill="x", pady=5)
            tk.Label(r, text=label, font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["card"], width=18, anchor="w").pack(side="left")
            val_lbl = tk.Label(r, text="—", font=FONTS["body_bold"], fg=COLORS["text_dark"], bg=COLORS["card"], anchor="w")
            val_lbl.pack(side="left", fill="x", expand=True)
            self.ret_fields[key] = val_lbl

        # Fine Highlight Box
        self.fine_box = tk.Frame(
            summary_card.body,
            bg=COLORS["table_header"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        self.fine_box.pack(fill="x", pady=(16, 18))

        self.fine_title_lbl = tk.Label(
            self.fine_box, text="Calculated Overdue Fine", font=FONTS["small"], fg=COLORS["text_secondary"], bg=COLORS["table_header"], anchor="w"
        )
        self.fine_title_lbl.pack(fill="x")
        self.fine_amount_lbl = tk.Label(
            self.fine_box, text="₹0.00", font=FONTS["card_value"], fg=COLORS["text_dark"], bg=COLORS["table_header"], anchor="w"
        )
        self.fine_amount_lbl.pack(fill="x", pady=(2, 0))
        self.fine_note_lbl = tk.Label(
            self.fine_box, text="No record selected", font=FONTS["small"], fg=COLORS["text_secondary"], bg=COLORS["table_header"], anchor="w"
        )
        self.fine_note_lbl.pack(fill="x", pady=(2, 0))

        self.return_confirm_btn = ModernButton(
            summary_card.body,
            "Confirm Return Book",
            command=self._execute_return,
            variant="primary",
            width=180,
            height=40,
            bg=COLORS["card"],
        )
        self.return_confirm_btn.pack(anchor="e")
        self.return_confirm_btn.set_disabled(True)

        return pane

    # -------------------------------------------------------------------------
    # TAB SWITCHING & DATA LOADING
    # -------------------------------------------------------------------------
    def switch_tab(self, tab_name):
        self._active_tab = tab_name
        if tab_name == "issue":
            self.return_pane.pack_forget()
            self.issue_pane.pack(fill="both", expand=True)
            self.issue_tab_btn.variant = "primary"
            self.issue_tab_btn._palette = ModernButton.VARIANTS["primary"]
            self.return_tab_btn.variant = "secondary"
            self.return_tab_btn._palette = ModernButton.VARIANTS["secondary"]
        else:
            self.issue_pane.pack_forget()
            self.return_pane.pack(fill="both", expand=True)
            self.return_tab_btn.variant = "primary"
            self.return_tab_btn._palette = ModernButton.VARIANTS["primary"]
            self.issue_tab_btn.variant = "secondary"
            self.issue_tab_btn._palette = ModernButton.VARIANTS["secondary"]
        self.issue_tab_btn._draw()
        self.return_tab_btn._draw()

    def refresh(self):
        # Load students
        s_rows, s_err = services.list_all_students()
        self._students = s_rows if not s_err else []
        self._filter_students()

        # Load books (all books so librarian sees out-of-stock status clearly too)
        b_rows, b_err = services.list_all_books()
        self._books = b_rows if not b_err else []
        self._filter_books()

        # Load active issues
        i_rows, i_err = services.list_issued_books()
        self._active_issues = i_rows if not i_err else []
        self._filter_active_issues()

        self._reset_issue_selection()
        self._reset_return_selection()

    def _filter_students(self):
        term = self.student_search.get_text().lower()
        rows = []
        for s in self._students:
            sid, name, s_class, sec, roll, _phone = s
            if term and term not in f"{sid} {name} {s_class} {sec} {roll}".lower():
                continue
            rows.append((sid, name, f"{s_class}-{sec}", roll))
        self.student_table.set_rows(rows)

    def _filter_books(self):
        term = self.book_search.get_text().lower()
        rows = []
        for b in self._books:
            bid, title, author, _pub, cat, _tot, avail = b
            if term and term not in f"{bid} {title} {author} {cat or ''}".lower():
                continue
            rows.append((bid, title, author, avail))

        def tag_fn(row, idx):
            if int(row[3]) == 0:
                return "danger"
            return "even" if idx % 2 else "odd"

        self.book_table.set_rows(rows, tag_fn=tag_fn)

    def _filter_active_issues(self):
        term = self.issue_search.get_text().lower()
        today = date.today()
        rows = []
        for r in self._active_issues:
            # r = (issue_id, book_name, student_name, issue_date, due_date, 'ISSUED')
            iid, bname, sname, idate, ddate, _status = r
            if term and term not in f"{iid} {bname} {sname}".lower():
                continue
            rows.append((iid, bname, sname, str(idate), str(ddate)))

        def tag_fn(row, idx):
            ddate_val = date.fromisoformat(row[4])
            if today > ddate_val:
                return "danger"
            return "even" if idx % 2 else "odd"

        self.active_issues_table.set_rows(rows, tag_fn=tag_fn)

    def _on_student_select(self, vals):
        if not vals:
            self._selected_student = None
            self.issue_sel_student_lbl.configure(text="Student: Not selected")
        else:
            sid = int(vals[0])
            self._selected_student = next((s for s in self._students if s[0] == sid), None)
            if self._selected_student:
                self.issue_sel_student_lbl.configure(
                    text=f"Student: {self._selected_student[1]} (ID: {sid} · Class {self._selected_student[2]}-{self._selected_student[3]})"
                )
        self._update_issue_button_state()

    def _on_book_select(self, vals):
        if not vals:
            self._selected_book = None
            self.issue_sel_book_lbl.configure(text="Book: Not selected")
            self.avail_qty_badge.set_status("Select a book", "neutral")
        else:
            bid = int(vals[0])
            self._selected_book = next((b for b in self._books if b[0] == bid), None)
            if self._selected_book:
                avail = int(self._selected_book[6])
                self.issue_sel_book_lbl.configure(text=f"Book: {self._selected_book[1]} (ID: {bid})")
                if avail > 0:
                    self.avail_qty_badge.set_status(f"{avail} Available", "success")
                else:
                    self.avail_qty_badge.set_status("0 Available (Out of Stock)", "danger")
        self._update_issue_button_state()

    def _update_issue_button_state(self):
        can_issue = (
            self._selected_student is not None
            and self._selected_book is not None
            and int(self._selected_book[6]) > 0
        )
        self.issue_confirm_btn.set_disabled(not can_issue)

    def _reset_issue_selection(self):
        self._selected_student = None
        self._selected_book = None
        self.issue_sel_student_lbl.configure(text="Student: Not selected")
        self.issue_sel_book_lbl.configure(text="Book: Not selected")
        self.avail_qty_badge.set_status("Select a book", "neutral")
        self.issue_confirm_btn.set_disabled(True)

    def _execute_issue(self):
        if self._is_issuing or not self._selected_student or not self._selected_book:
            return

        self._is_issuing = True
        self.issue_confirm_btn.set_disabled(True)
        try:
            sid = self._selected_student[0]
            sname = self._selected_student[1]
            bid = self._selected_book[0]
            bname = self._selected_book[1]

            today = date.today()
            due = today + timedelta(days=services.DEFAULT_LOAN_DAYS)

            dlg = ConfirmDialog(
                self.winfo_toplevel(),
                title="Confirm Book Issue",
                message=f"Issue '{bname}' (Book ID: {bid}) to '{sname}' (Student ID: {sid})?\n\nIssue Date: {today}\nDue Date: {due} ({services.DEFAULT_LOAN_DAYS} days)",
                confirm_text="Confirm Issue",
                danger=False,
            )
            if not dlg.confirmed:
                return

            ok, msg, _new_issue_id = services.issue_book(sid, bid)
            if ok:
                self.app.notify(msg, "success")
                self.refresh()
            else:
                self.app.notify(msg, "error")
        finally:
            self._is_issuing = False
            self._update_issue_button_state()

    def _on_issue_select(self, vals):
        if not vals:
            self._reset_return_selection()
            return

        iid = int(vals[0])
        self._selected_issue = iid

        # Fetch full details via backend
        details, err = services.get_transaction_details(iid)
        if err or not details:
            self._reset_return_selection()
            return

        today = date.today()
        due_d = details["due_date"]
        overdue_days = max(0, (today - due_d).days)
        fine = float(overdue_days * services.FINE_PER_DAY)

        self.ret_fields["issue_id"].configure(text=f"#{details['issue_id']}")
        self.ret_fields["student"].configure(
            text=f"{details['student_name']} (ID: {details['student_id']} · {details['student_class']}-{details['student_section']})"
        )
        self.ret_fields["book"].configure(text=f"{details['book_name']} (ID: {details['book_id']})")
        self.ret_fields["issue_date"].configure(text=str(details["issue_date"]))
        self.ret_fields["due_date"].configure(text=str(due_d))
        self.ret_fields["return_date"].configure(text=str(today))
        self.ret_fields["overdue_days"].configure(text=f"{overdue_days} day(s)")

        if overdue_days > 0:
            bg, fg, brd = COLORS["danger_bg"], COLORS["danger_fg"], "#F2C8C8"
            note = f"{overdue_days} day(s) overdue × ₹{services.FINE_PER_DAY}/day"
        else:
            bg, fg, brd = COLORS["success_bg"], COLORS["success_fg"], "#B5DFC2"
            note = "Returned on or before due date — No fine"

        self._apply_fine_box_style(bg, fg, brd, f"₹{fine:.2f}", note, fg)
        self.return_confirm_btn.set_disabled(False)

    def _apply_fine_box_style(self, bg, fg, border, amount_text, note_text, note_fg):
        """Updates the fine highlight box and its labels cleanly with explicit widget references."""
        self.fine_box.configure(bg=bg, highlightbackground=border)
        self.fine_title_lbl.configure(bg=bg)
        self.fine_amount_lbl.configure(bg=bg, text=amount_text, fg=fg)
        self.fine_note_lbl.configure(bg=bg, text=note_text, fg=note_fg)

    def _reset_return_selection(self):
        self._selected_issue = None
        for lbl in self.ret_fields.values():
            lbl.configure(text="—")
        self._apply_fine_box_style(
            COLORS["table_header"],
            COLORS["text_dark"],
            COLORS["border"],
            "₹0.00",
            "No record selected",
            COLORS["text_secondary"],
        )
        self.return_confirm_btn.set_disabled(True)

    def _execute_return(self):
        if self._selected_issue is None:
            return

        iid = self._selected_issue
        fine_text = self.fine_amount_lbl.cget("text")
        dlg = ConfirmDialog(
            self.winfo_toplevel(),
            title="Confirm Book Return",
            message=f"Mark Issue #{iid} as returned today?\n\nCalculated Fine: {fine_text}",
            confirm_text="Confirm Return",
            danger=False,
        )
        if not dlg.confirmed:
            return

        ok, msg, _receipt = services.return_book(iid)
        if ok:
            self.app.notify(msg, "success")
            self.refresh()
        else:
            self.app.notify(msg, "error")
