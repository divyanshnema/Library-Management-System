"""
Student Management View
Class 12 CBSE Computer Science - Library Management System GUI

Provides student directory table, search, and Register/Edit/Delete dialogs.
"""

import tkinter as tk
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
)
from gui import services


class StudentFormDialog(BaseDialog):
    """Modal dialog for registering a new student or editing student details."""

    def __init__(self, parent, student_data=None, on_saved=None):
        self.student_data = student_data
        self.on_saved = on_saved
        is_edit = student_data is not None
        title = f"Edit Student (ID: {student_data[0]})" if is_edit else "Register New Student"
        super().__init__(parent, title, width=480, height=535)

        self.name_field = FormField(
            self.body, "Student Name", required=True,
            default=student_data[1] if is_edit else "", bg=COLORS["bg"]
        )
        self.name_field.pack(fill="x", pady=(0, 12))

        row_cls = tk.Frame(self.body, bg=COLORS["bg"])
        row_cls.pack(fill="x", pady=(0, 12))
        row_cls.columnconfigure(0, weight=1, uniform="cls")
        row_cls.columnconfigure(1, weight=1, uniform="cls")
        row_cls.columnconfigure(2, weight=1, uniform="cls")

        self.class_field = FormField(
            row_cls, "Class", required=True,
            default=student_data[2] if is_edit else "", bg=COLORS["bg"]
        )
        self.class_field.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.section_field = FormField(
            row_cls, "Section", required=True,
            default=student_data[3] if is_edit else "", bg=COLORS["bg"]
        )
        self.section_field.grid(row=0, column=1, sticky="ew", padx=4)

        self.roll_field = FormField(
            row_cls, "Roll Number", required=True,
            default=student_data[4] if is_edit else "", bg=COLORS["bg"]
        )
        self.roll_field.grid(row=0, column=2, sticky="ew", padx=(8, 0))

        self.phone_field = FormField(
            self.body, "Phone Number (10-15 digits, optional)", required=False,
            default=student_data[5] if is_edit and student_data[5] else "", bg=COLORS["bg"]
        )
        self.phone_field.pack(fill="x", pady=(0, 10))

        tk.Label(
            self.body,
            text="Note: Class + Section + Roll Number must be unique per student.",
            font=FONTS["small"],
            fg=COLORS["text_secondary"],
            bg=COLORS["bg"],
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        ModernButton(
            self.footer, "Cancel", command=self.destroy, variant="secondary", bg=COLORS["card"]
        ).pack(side="right", padx=(8, 0))
        ModernButton(
            self.footer,
            "Save Changes" if is_edit else "Register Student",
            command=self._submit,
            variant="primary",
            width=142,
            bg=COLORS["card"],
        ).pack(side="right")

        self.name_field.entry.focus_set()
        self.bind("<Return>", lambda _e: self._submit())

    def _submit(self):
        self.clear_error()
        name = self.name_field.get()
        s_class = self.class_field.get()
        section = self.section_field.get().upper()
        roll = self.roll_field.get()
        phone = self.phone_field.get()

        if not name:
            self.show_error("Student Name is mandatory and cannot be empty.")
            return
        if not s_class:
            self.show_error("Class is mandatory and cannot be empty.")
            return
        if not section:
            self.show_error("Section is mandatory and cannot be empty.")
            return
        if not roll:
            self.show_error("Roll Number is mandatory and cannot be empty.")
            return

        if self.student_data is None:
            ok, msg, _new_id = services.register_student(name, s_class, section, roll, phone)
        else:
            ok, msg = services.update_student(self.student_data[0], name, s_class, section, roll, phone)

        if ok:
            if callable(self.on_saved):
                self.on_saved(msg)
            self.destroy()
        else:
            self.show_error(msg)


class StudentsView(tk.Frame):
    """Student Management Screen."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self._all_students = []
        self._build_ui()

    def _build_ui(self):
        self.header = PageHeader(
            self,
            title="Student Management",
            subtitle="Register students, update class records, and verify membership.",
        )
        self.header.pack(fill="x", pady=(0, 16))

        ModernButton(
            self.header.actions, "+ Register Student", command=self.open_add_dialog, variant="primary", width=152, bg=COLORS["bg"]
        ).pack(side="right", padx=(8, 0))
        ModernButton(
            self.header.actions, "Refresh", command=self.refresh, variant="secondary", width=96, bg=COLORS["bg"]
        ).pack(side="right")

        card = RoundedCard(self, radius=12, padding=(18, 16), auto_height=False)
        card.pack(fill="both", expand=True)

        # Toolbar
        toolbar = tk.Frame(card.body, bg=COLORS["card"])
        toolbar.pack(fill="x", pady=(0, 14))

        self.search_bar = SearchBar(
            toolbar, placeholder="Search by ID, name, class, or roll number...", on_search=lambda _t: self._apply_filters(), width=320
        )
        self.search_bar.pack(side="left")

        btn_group = tk.Frame(toolbar, bg=COLORS["card"])
        btn_group.pack(side="right")

        self.history_btn = ModernButton(btn_group, "Borrowing History", command=self.open_student_history, variant="secondary", width=142, height=34, bg=COLORS["card"])
        self.history_btn.pack(side="left", padx=(0, 6))
        self.edit_btn = ModernButton(btn_group, "Edit", command=self.open_edit_dialog, variant="secondary", width=78, height=34, bg=COLORS["card"])
        self.edit_btn.pack(side="left", padx=(0, 6))
        self.delete_btn = ModernButton(btn_group, "Delete", command=self.delete_selected_student, variant="danger", width=82, height=34, bg=COLORS["card"])
        self.delete_btn.pack(side="left")

        self._set_selection_buttons(False)

        # Table
        self.table = DataTable(
            card.body,
            columns=[
                ("student_id", "Student ID", 90, "center"),
                ("student_name", "Student Name", 240, "w"),
                ("class", "Class", 100, "center"),
                ("section", "Section", 90, "center"),
                ("roll_number", "Roll Number", 115, "center"),
                ("phone_number", "Phone Number", 150, "center"),
            ],
            on_select=self._on_row_select,
            on_double_click=lambda _vals: self.open_edit_dialog(),
            empty_title="No students registered",
            empty_subtitle="Click '+ Register Student' to add student members.",
            empty_icon="students",
        )
        self.table.pack(fill="both", expand=True)

    def _set_selection_buttons(self, enabled):
        self.history_btn.set_disabled(not enabled)
        self.edit_btn.set_disabled(not enabled)
        self.delete_btn.set_disabled(not enabled)

    def _on_row_select(self, vals):
        self._set_selection_buttons(vals is not None)

    def _get_selected_student(self):
        vals = self.table.get_selected_values()
        if not vals:
            return None
        sid = int(vals[0])
        for s in self._all_students:
            if s[0] == sid:
                return s
        return None

    def refresh(self):
        rows, err = services.list_all_students()
        if err:
            self.app.notify(err, "error")
            self._all_students = []
            self.table.set_rows([])
            self._set_selection_buttons(False)
            return

        self._all_students = rows
        self._apply_filters()

    def _apply_filters(self):
        term = self.search_bar.get_text().lower()
        filtered = []
        for s in self._all_students:
            sid, name, s_class, sec, roll, phone = s
            if term:
                haystack = f"{sid} {name} {s_class} {sec} {roll} {phone or ''}".lower()
                if term not in haystack:
                    continue
            filtered.append((sid, name, s_class, sec, roll, phone or "N/A"))

        self.table.set_rows(filtered)
        self._set_selection_buttons(False)

    def open_add_dialog(self):
        def after_save(msg):
            self.app.notify(msg, "success")
            self.refresh()
            self.app.refresh_dashboard_if_needed()

        StudentFormDialog(self.winfo_toplevel(), student_data=None, on_saved=after_save)

    def open_edit_dialog(self):
        student = self._get_selected_student()
        if not student:
            self.app.notify("Please select a student first.", "warning")
            return

        def after_save(msg):
            self.app.notify(msg, "success")
            self.refresh()

        StudentFormDialog(self.winfo_toplevel(), student_data=student, on_saved=after_save)

    def open_student_history(self):
        student = self._get_selected_student()
        if not student:
            self.app.notify("Please select a student first.", "warning")
            return
        self.app.navigate("transactions", tab="history", student_id=student[0])

    def delete_selected_student(self):
        student = self._get_selected_student()
        if not student:
            self.app.notify("Please select a student to delete.", "warning")
            return

        dlg = ConfirmDialog(
            self.winfo_toplevel(),
            title="Confirm Student Deletion",
            message=f"Are you sure you want to permanently delete '{student[1]}' (Class {student[2]}-{student[3]}, Roll {student[4]})?\n\nStudents with borrowing history cannot be deleted.",
            confirm_text="Delete Student",
            danger=True,
        )
        if not dlg.confirmed:
            return

        ok, msg = services.delete_student(student[0])
        if ok:
            self.app.notify(msg, "success")
            self.refresh()
        else:
            self.app.notify(msg, "error")
