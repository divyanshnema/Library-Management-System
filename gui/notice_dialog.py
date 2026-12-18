"""
Copyright & Software Usage Notice Startup Popup
Class 12 CBSE Computer Science - Library Management System GUI

Displayed on every application launch before the main LibraryApp window opens.
"""

import tkinter as tk
import webbrowser
import config
from gui.styles import COLORS, FONTS, enable_dpi_awareness, draw_vector_icon
from gui.components import ModernButton, StatusBadge, draw_rounded_rect


GITHUB_HANDLE = "@divyanshnema"
DEFAULT_REPO_URL = "https://github.com/divyanshnema/Library-Management-System"
SOURCE_ATTRIBUTION_TEXT = (
    "This software was downloaded from the official GitHub repository of @divyanshnema. "
    "Visit the repository for the original source code, documentation and updates."
)


USAGE_PERMISSIONS = [
    "The receiving school/library is permitted to use this software free of charge for internal, non-commercial library operations.",
    "Selling, sublicensing, or redistributing this software or modified versions requires prior written permission from the authors.",
    "The original authorship and copyright notice must be retained.",
    "Third-party libraries and components remain subject to their respective licenses.",
]


class CopyrightNoticeWindow(tk.Tk):
    """Startup modal notice window using the existing warm minimal SaaS design system."""

    def __init__(self):
        enable_dpi_awareness()
        super().__init__()

        self.accepted = False
        self._submitted = False

        self.title("Copyright & Software Usage Notice — Library Management System")
        self.configure(bg=COLORS["bg"])
        self.resizable(False, False)

        self._build_ui()
        self._fit_and_center()

        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.bind("<Escape>", lambda _e: self._on_cancel())
        self.bind("<Return>", lambda _e: self._on_accept())
        self.lift()
        self.focus_force()

    def _build_ui(self):
        # ---------------------------------------------------------------------
        # Top Header Bar
        # ---------------------------------------------------------------------
        self.header = tk.Frame(self, bg=COLORS["card"], padx=24, pady=12)
        self.header.pack(side="top", fill="x")

        logo_wrap = tk.Canvas(self.header, width=40, height=40, bg=COLORS["card"], highlightthickness=0)
        logo_wrap.pack(side="left")
        draw_rounded_rect(logo_wrap, 1, 1, 39, 39, radius=10, fill=COLORS["primary"], outline=COLORS["primary"])
        logo_icon = tk.Canvas(logo_wrap, width=22, height=22, bg=COLORS["primary"], highlightthickness=0)
        logo_wrap.create_window(20, 20, window=logo_icon)
        draw_vector_icon(logo_icon, "logo", size=22, color="#FFFFFF")

        self.title_lbl = tk.Label(
            self.header,
            text="LIBRARY MANAGEMENT SYSTEM",
            font=FONTS["app_title"],
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            anchor="w",
        )
        self.title_lbl.pack(side="left", padx=(12, 16))

        self.badge = StatusBadge(self.header, "Free educational use", tone="warning")
        self.badge.pack(side="right")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(side="top", fill="x")

        # ---------------------------------------------------------------------
        # Footer Action Bar (packed side="bottom" before body so never clipped)
        # ---------------------------------------------------------------------
        self.footer = tk.Frame(self, bg=COLORS["card"], padx=24, pady=10)
        self.footer.pack(side="bottom", fill="x")
        tk.Frame(self, bg=COLORS["border"], height=1).pack(side="bottom", fill="x")

        self.continue_btn = ModernButton(
            self.footer,
            text="I UNDERSTAND & CONTINUE",
            command=self._on_accept,
            variant="primary",
            width=235,
            height=38,
            bg=COLORS["card"],
        )
        self.continue_btn.pack(side="right")

        # ---------------------------------------------------------------------
        # Body Content
        # ---------------------------------------------------------------------
        self.body = tk.Frame(self, bg=COLORS["bg"], padx=24, pady=10)
        self.body.pack(side="top", fill="both", expand=True)

        self.notice_heading_lbl = tk.Label(
            self.body,
            text="COPYRIGHT & SOFTWARE USAGE NOTICE",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["primary"],
            bg=COLORS["bg"],
            anchor="w",
        )
        self.notice_heading_lbl.pack(fill="x", pady=(0, 6))

        self.card = tk.Frame(
            self.body,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=18,
            pady=10,
        )
        self.card.pack(fill="both", expand=True)

        self.copyright_lbl = tk.Label(
            self.card,
            text="Copyright © 2026 Divyansh Nema, Harshit Vishwakarma and Sagar Loveanshi. All rights reserved.",
            font=FONTS["body_bold"],
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            wraplength=590,
            justify="left",
            anchor="w",
        )
        self.copyright_lbl.pack(fill="x", pady=(0, 2))

        self.project_lbl = tk.Label(
            self.card,
            text="This software was developed as a Class XII Computer Science project.",
            font=FONTS["body"],
            fg=COLORS["text_secondary"],
            bg=COLORS["card"],
            wraplength=590,
            justify="left",
            anchor="w",
        )
        self.project_lbl.pack(fill="x", pady=(0, 8))

        tk.Frame(self.card, bg=COLORS["border"], height=1).pack(fill="x", pady=(0, 6))

        for item_text in USAGE_PERMISSIONS:
            row = tk.Frame(self.card, bg=COLORS["card"])
            row.pack(fill="x", pady=2)
            tk.Label(
                row,
                text="•",
                font=FONTS["body_bold"],
                fg=COLORS["primary"],
                bg=COLORS["card"],
                width=2,
                anchor="nw",
            ).pack(side="left", anchor="n")
            tk.Label(
                row,
                text=item_text,
                font=FONTS["body"],
                fg=COLORS["text_dark"],
                bg=COLORS["card"],
                wraplength=565,
                justify="left",
                anchor="w",
            ).pack(side="left", fill="x", expand=True)

        tk.Frame(self.card, bg=COLORS["border"], height=1).pack(fill="x", pady=(6, 6))

        # Original Source Code Attribution Box
        self.source_box = tk.Frame(
            self.card,
            bg=COLORS["bg"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=12,
            pady=8,
        )
        self.source_box.pack(fill="x")

        self.source_heading_lbl = tk.Label(
            self.source_box,
            text="ORIGINAL SOURCE CODE",
            font=("Segoe UI", 9, "bold"),
            fg=COLORS["primary"],
            bg=COLORS["bg"],
            anchor="w",
        )
        self.source_heading_lbl.pack(fill="x", pady=(0, 3))

        gh_row = tk.Frame(self.source_box, bg=COLORS["bg"])
        gh_row.pack(fill="x", pady=(0, 1))
        tk.Label(
            gh_row,
            text="GitHub:",
            font=FONTS["small"],
            fg=COLORS["text_secondary"],
            bg=COLORS["bg"],
            width=11,
            anchor="w",
        ).pack(side="left")
        self.github_user_lbl = tk.Label(
            gh_row,
            text=GITHUB_HANDLE,
            font=FONTS["btn_sm"],
            fg=COLORS["text_dark"],
            bg=COLORS["bg"],
            anchor="w",
        )
        self.github_user_lbl.pack(side="left")

        repo_url = getattr(config, "SOURCE_REPO_URL", DEFAULT_REPO_URL) or DEFAULT_REPO_URL
        self._repo_url = repo_url

        repo_row = tk.Frame(self.source_box, bg=COLORS["bg"])
        repo_row.pack(fill="x", pady=(0, 4))
        tk.Label(
            repo_row,
            text="Repository:",
            font=FONTS["small"],
            fg=COLORS["text_secondary"],
            bg=COLORS["bg"],
            width=11,
            anchor="w",
        ).pack(side="left")
        self.repo_lbl = tk.Label(
            repo_row,
            text=repo_url,
            font=("Segoe UI", 9, "bold", "underline"),
            fg=COLORS["primary"],
            bg=COLORS["bg"],
            cursor="hand2",
            anchor="w",
        )
        self.repo_lbl.pack(side="left", fill="x", expand=True)
        self.repo_lbl.bind("<Button-1>", lambda _e: self._open_repo())
        self.repo_lbl.bind("<Enter>", lambda _e: self.repo_lbl.configure(fg=COLORS["primary_hover"]))
        self.repo_lbl.bind("<Leave>", lambda _e: self.repo_lbl.configure(fg=COLORS["primary"]))

        self.source_statement_lbl = tk.Label(
            self.source_box,
            text=SOURCE_ATTRIBUTION_TEXT,
            font=FONTS["small"],
            fg=COLORS["text_secondary"],
            bg=COLORS["bg"],
            wraplength=560,
            justify="left",
            anchor="w",
        )
        self.source_statement_lbl.pack(fill="x")

    def _open_repo(self):
        webbrowser.open_new_tab(self._repo_url)

    def _fit_and_center(self):
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        w = min(max(620, self.winfo_reqwidth()), max(480, screen_w - 60))
        h = min(max(430, self.winfo_reqheight()), max(360, screen_h - 80))

        x = max(10, (screen_w - w) // 2)
        y = max(10, (screen_h - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _on_accept(self):
        if self._submitted:
            return
        self._submitted = True
        self.continue_btn.set_disabled(True)
        self.accepted = True
        self.destroy()

    def _on_cancel(self):
        if self._submitted:
            return
        self.accepted = False
        self.destroy()


def show_copyright_notice():
    """
    Displays the startup Copyright & Software Usage Notice popup.

    Returns:
        bool: True if the user clicked 'I UNDERSTAND & CONTINUE', False otherwise.
    """
    win = CopyrightNoticeWindow()
    win.mainloop()
    return bool(win.accepted)
