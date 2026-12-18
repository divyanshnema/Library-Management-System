"""
Book Management View
Class 12 CBSE Computer Science - Library Management System GUI

Provides book inventory table, live search, category filter, and Add/Edit/Delete/Details dialogs.
"""

import tkinter as tk
from tkinter import ttk
from gui.styles import COLORS, FONTS
from gui.components import (
    PageHeader,
    RoundedCard,
    ModernButton,
    SearchBar,
    DataTable,
    FormField,
    BaseDialog,
    ConfirmDialog,
    StatusBadge,
)
from gui import services


class BookFormDialog(BaseDialog):
    """Modal dialog for adding a new book or editing an existing book."""

    def __init__(self, parent, book_data=None, on_saved=None):
        self.book_data = book_data
        self.on_saved = on_saved
        is_edit = book_data is not None
        title = f"Edit Book (ID: {book_data[0]})" if is_edit else "Add New Book"
        super().__init__(parent, title, width=490, height=570 if is_edit else 540)

        self.name_field = FormField(
            self.body, "Book Title", required=True,
            default=book_data[1] if is_edit else "", bg=COLORS["bg"]
        )
        self.name_field.pack(fill="x", pady=(0, 12))

        self.author_field = FormField(
            self.body, "Author Name", required=True,
            default=book_data[2] if is_edit else "", bg=COLORS["bg"]
        )
        self.author_field.pack(fill="x", pady=(0, 12))

        row_meta = tk.Frame(self.body, bg=COLORS["bg"])
        row_meta.pack(fill="x", pady=(0, 12))
        row_meta.columnconfigure(0, weight=1, uniform="meta")
        row_meta.columnconfigure(1, weight=1, uniform="meta")

        self.publisher_field = FormField(
            row_meta, "Publisher", required=False,
            default=book_data[3] if is_edit and book_data[3] else "", bg=COLORS["bg"]
        )
        self.publisher_field.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.category_field = FormField(
            row_meta, "Category", required=False,
            default=book_data[4] if is_edit and book_data[4] else "", bg=COLORS["bg"]
        )
        self.category_field.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        self.copies_field = FormField(
            self.body, "Total Copies (Positive Integer)", required=True,
            default=str(book_data[5]) if is_edit else "1", bg=COLORS["bg"]
        )
        self.copies_field.pack(fill="x", pady=(0, 10))

        if is_edit:
            issued_count = int(book_data[5]) - int(book_data[6])
            info_lbl = tk.Label(
                self.body,
                text=f"Currently Issued: {issued_count} copy/copies  ·  Available: {book_data[6]}",
                font=FONTS["small"],
                fg=COLORS["warning_fg"] if issued_count > 0 else COLORS["text_secondary"],
                bg=COLORS["warning_bg"] if issued_count > 0 else COLORS["table_header"],
                padx=10,
                pady=7,
                anchor="w",
            )
            info_lbl.pack(fill="x", pady=(4, 0))

        ModernButton(
            self.footer, "Cancel", command=self.destroy, variant="secondary", bg=COLORS["card"]
        ).pack(side="right", padx=(8, 0))
        ModernButton(
            self.footer,
            "Save Changes" if is_edit else "Add Book",
            command=self._submit,
            variant="primary",
            width=126,
            bg=COLORS["card"],
        ).pack(side="right")

        self.name_field.entry.focus_set()
        self.bind("<Return>", lambda _e: self._submit())

    def _submit(self):
        self.clear_error()
        name = self.name_field.get()
        author = self.author_field.get()
        publisher = self.publisher_field.get()
        category = self.category_field.get()
        copies_str = self.copies_field.get()

        if not name:
            self.show_error("Book Title is mandatory and cannot be empty.")
            return
        if not author:
            self.show_error("Author Name is mandatory and cannot be empty.")
            return
        try:
            copies = int(copies_str)
            if copies <= 0:
                raise ValueError
        except ValueError:
            self.show_error("Total Copies must be a positive integer greater than zero.")
            return

        if self.book_data is None:
            ok, msg, _new_id = services.add_book(name, author, publisher, category, copies)
        else:
            ok, msg = services.update_book(self.book_data[0], name, author, publisher, category, copies)

        if ok:
            if callable(self.on_saved):
                self.on_saved(msg)
            self.destroy()
        else:
            self.show_error(msg)


class BookDetailsDialog(BaseDialog):
    """Read-only modal card displaying complete metadata for a book."""

    def __init__(self, parent, book_data):
        bid, name, author, publisher, category, total, avail = book_data
        issued = int(total) - int(avail)
        super().__init__(parent, f"Book Details · #{bid}", width=470, height=400)

        card = RoundedCard(self.body, bg=COLORS["bg"], radius=10, padding=(18, 16))
        card.pack(fill="both", expand=True)

        top = tk.Frame(card.body, bg=COLORS["card"])
        top.pack(fill="x", pady=(0, 12))
        tk.Label(
            top, text=name, font=FONTS["section_title"], fg=COLORS["text_dark"], bg=COLORS["card"],
            wraplength=390, justify="left", anchor="w"
        ).pack(anchor="w")
        tk.Label(
            top, text=f"by {author}", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["card"], anchor="w"
        ).pack(anchor="w", pady=(2, 8))

        if int(avail) > 0:
            StatusBadge(top, f"{avail} Available for Issue", tone="success").pack(anchor="w")
        else:
            StatusBadge(top, "All Copies Currently Issued", tone="danger").pack(anchor="w")

        tk.Frame(card.body, bg=COLORS["border"], height=1).pack(fill="x", pady=10)

        details = [
            ("Book ID", str(bid)),
            ("Publisher", publisher or "N/A"),
            ("Category", category or "Uncategorized"),
            ("Total Copies", str(total)),
            ("Available Copies", str(avail)),
            ("Currently Issued", str(issued)),
        ]
        for label, val in details:
            r = tk.Frame(card.body, bg=COLORS["card"])
            r.pack(fill="x", pady=3)
            tk.Label(r, text=label, font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["card"], width=18, anchor="w").pack(side="left")
            tk.Label(r, text=val, font=FONTS["body_bold"], fg=COLORS["text_dark"], bg=COLORS["card"], anchor="w").pack(side="left", fill="x")

        ModernButton(
            self.footer, "Close", command=self.destroy, variant="primary", bg=COLORS["card"]
        ).pack(side="right")


class BooksView(tk.Frame):
    """Book Management Screen."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self._all_books = []
        self._build_ui()

    def _build_ui(self):
        self.header = PageHeader(
            self,
            title="Book Management",
            subtitle="Manage library book catalog, copies, and availability.",
        )
        self.header.pack(fill="x", pady=(0, 16))

        ModernButton(
            self.header.actions, "+ Add Book", command=self.open_add_dialog, variant="primary", width=118, bg=COLORS["bg"]
        ).pack(side="right", padx=(8, 0))
        ModernButton(
            self.header.actions, "Refresh", command=self.refresh, variant="secondary", width=96, bg=COLORS["bg"]
        ).pack(side="right")

        # Main Card
        card = RoundedCard(self, radius=12, padding=(18, 16), auto_height=False)
        card.pack(fill="both", expand=True)

        # Toolbar: Search + Category Filter + Action Buttons
        toolbar = tk.Frame(card.body, bg=COLORS["card"])
        toolbar.pack(fill="x", pady=(0, 14))

        self.search_bar = SearchBar(
            toolbar, placeholder="Search by ID, title, author, or category...", on_search=lambda _t: self._apply_filters(), width=300
        )
        self.search_bar.pack(side="left")

        tk.Label(
            toolbar, text="Category:", font=FONTS["small"], fg=COLORS["text_secondary"], bg=COLORS["card"]
        ).pack(side="left", padx=(16, 6))

        self.category_var = tk.StringVar(value="All Categories")
        self.category_combo = ttk.Combobox(
            toolbar,
            textvariable=self.category_var,
            state="readonly",
            values=["All Categories"],
            style="Library.TCombobox",
            width=18,
            font=FONTS["small"],
        )
        self.category_combo.pack(side="left")
        self.category_combo.bind("<<ComboboxSelected>>", lambda _e: self._apply_filters())

        # Row Action Buttons (Right side of toolbar)
        btn_group = tk.Frame(toolbar, bg=COLORS["card"])
        btn_group.pack(side="right")

        self.details_btn = ModernButton(btn_group, "View Details", command=self.open_details_dialog, variant="secondary", width=108, height=34, bg=COLORS["card"])
        self.details_btn.pack(side="left", padx=(0, 6))
        self.edit_btn = ModernButton(btn_group, "Edit", command=self.open_edit_dialog, variant="secondary", width=78, height=34, bg=COLORS["card"])
        self.edit_btn.pack(side="left", padx=(0, 6))
        self.delete_btn = ModernButton(btn_group, "Delete", command=self.delete_selected_book, variant="danger", width=82, height=34, bg=COLORS["card"])
        self.delete_btn.pack(side="left")

        self._set_selection_buttons(False)

        # Table
        self.table = DataTable(
            card.body,
            columns=[
                ("book_id", "Book ID", 75, "center"),
                ("book_name", "Book Title", 240, "w"),
                ("author", "Author", 170, "w"),
                ("category", "Category", 130, "w"),
                ("total", "Total Copies", 100, "center"),
                ("available", "Available Copies", 115, "center"),
                ("issued", "Issued Copies", 105, "center"),
            ],
            on_select=self._on_row_select,
            on_double_click=lambda _vals: self.open_details_dialog(),
            empty_title="No books in catalog",
            empty_subtitle="Click '+ Add Book' to add your first book to the library.",
            empty_icon="books",
        )
        self.table.pack(fill="both", expand=True)

    def _set_selection_buttons(self, enabled):
        self.details_btn.set_disabled(not enabled)
        self.edit_btn.set_disabled(not enabled)
        self.delete_btn.set_disabled(not enabled)

    def _on_row_select(self, vals):
        self._set_selection_buttons(vals is not None)

    def _get_selected_book(self):
        vals = self.table.get_selected_values()
        if not vals:
            return None
        bid = int(vals[0])
        for b in self._all_books:
            if b[0] == bid:
                return b
        return None

    def refresh(self):
        rows, err = services.list_all_books()
        if err:
            self.app.notify(err, "error")
            self._all_books = []
            self.table.set_rows([])
            self._set_selection_buttons(False)
            return

        self._all_books = rows
        categories = sorted({(b[4] or "Uncategorized").strip() or "Uncategorized" for b in rows})
        current_cat = self.category_var.get()
        combo_vals = ["All Categories"] + categories
        self.category_combo.configure(values=combo_vals)
        if current_cat not in combo_vals:
            self.category_var.set("All Categories")

        self._apply_filters()

    def _apply_filters(self):
        term = self.search_bar.get_text().lower()
        cat_filter = self.category_var.get()

        filtered = []
        for b in self._all_books:
            bid, title, author, publisher, category, total, avail = b
            cat_label = (category or "Uncategorized").strip() or "Uncategorized"

            if cat_filter != "All Categories" and cat_label != cat_filter:
                continue

            if term:
                haystack = f"{bid} {title} {author} {publisher or ''} {cat_label}".lower()
                if term not in haystack:
                    continue

            issued = int(total) - int(avail)
            filtered.append((bid, title, author, cat_label, total, avail, issued))

        def tag_fn(row, idx):
            if int(row[5]) == 0:
                return "warning"
            return "even" if idx % 2 else "odd"

        self.table.set_rows(filtered, tag_fn=tag_fn)
        self._set_selection_buttons(False)

    def open_add_dialog(self):
        def after_save(msg):
            self.app.notify(msg, "success")
            self.refresh()
            self.app.refresh_dashboard_if_needed()

        BookFormDialog(self.winfo_toplevel(), book_data=None, on_saved=after_save)

    def open_edit_dialog(self):
        book = self._get_selected_book()
        if not book:
            self.app.notify("Please select a book from the table first.", "warning")
            return

        def after_save(msg):
            self.app.notify(msg, "success")
            self.refresh()

        BookFormDialog(self.winfo_toplevel(), book_data=book, on_saved=after_save)

    def open_details_dialog(self):
        book = self._get_selected_book()
        if not book:
            self.app.notify("Please select a book to view details.", "warning")
            return
        BookDetailsDialog(self.winfo_toplevel(), book)

    def delete_selected_book(self):
        book = self._get_selected_book()
        if not book:
            self.app.notify("Please select a book to delete.", "warning")
            return

        dlg = ConfirmDialog(
            self.winfo_toplevel(),
            title="Confirm Book Deletion",
            message=f"Are you sure you want to permanently delete '{book[1]}' (Book ID: {book[0]})?\n\nBooks with borrowing transaction history cannot be deleted.",
            confirm_text="Delete Book",
            danger=True,
        )
        if not dlg.confirmed:
            return

        ok, msg = services.delete_book(book[0])
        if ok:
            self.app.notify(msg, "success")
            self.refresh()
        else:
            self.app.notify(msg, "error")
