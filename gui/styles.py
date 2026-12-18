"""
Design System: Colour Palette, Typography, TTK Styling & Vector Icons
Class 12 CBSE Computer Science - Library Management System GUI
"""

import ctypes
from tkinter import ttk


# =============================================================================
# COLOUR PALETTE (Warm Minimal SaaS Theme)
# =============================================================================
COLORS = {
    "bg": "#FBFAF8",
    "sidebar": "#FFF4E5",
    "sidebar_hover": "#FDE8CC",
    "primary": "#E88935",
    "primary_hover": "#D87929",
    "primary_soft": "#FDF0E2",
    "text_dark": "#292929",
    "text_secondary": "#777777",
    "text_muted": "#9E978E",
    "card": "#FFFFFF",
    "border": "#EEE8DF",
    "border_strong": "#DFD6C9",
    "success_bg": "#DDF3E4",
    "success_fg": "#1E6B3A",
    "warning_bg": "#FFF0D5",
    "warning_fg": "#9A5B13",
    "danger_bg": "#FCE4E4",
    "danger_fg": "#A62626",
    "info_bg": "#EAF2FB",
    "info_fg": "#1E5693",
    "table_header": "#F7F4EE",
    "table_row_alt": "#FCFBF9",
    "table_select": "#FDEBD5",
}


# =============================================================================
# TYPOGRAPHY
# =============================================================================
FONT_FAMILY = "Segoe UI"

FONTS = {
    "app_title": (FONT_FAMILY, 13, "bold"),
    "app_subtitle": (FONT_FAMILY, 9),
    "page_title": (FONT_FAMILY, 20, "bold"),
    "page_subtitle": (FONT_FAMILY, 10),
    "section_title": (FONT_FAMILY, 12, "bold"),
    "card_value": (FONT_FAMILY, 22, "bold"),
    "card_label": (FONT_FAMILY, 10),
    "nav_item": (FONT_FAMILY, 10, "bold"),
    "nav_item_normal": (FONT_FAMILY, 10),
    "btn": (FONT_FAMILY, 10, "bold"),
    "btn_sm": (FONT_FAMILY, 9, "bold"),
    "body": (FONT_FAMILY, 10),
    "body_bold": (FONT_FAMILY, 10, "bold"),
    "small": (FONT_FAMILY, 9),
    "badge": (FONT_FAMILY, 8, "bold"),
    "table_header": (FONT_FAMILY, 9, "bold"),
    "table_cell": (FONT_FAMILY, 10),
}


def enable_dpi_awareness():
    """Enables crisp High-DPI rendering on Windows 10/11 displays."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def configure_ttk_styles(root):
    """Configures modern flat ttk widget styles matching the design palette."""
    style = ttk.Style(root)
    style.theme_use("clam")

    # Treeview (Data Tables)
    style.configure(
        "Library.Treeview",
        background=COLORS["card"],
        foreground=COLORS["text_dark"],
        fieldbackground=COLORS["card"],
        borderwidth=0,
        relief="flat",
        rowheight=36,
        font=FONTS["table_cell"],
    )
    style.map(
        "Library.Treeview",
        background=[("selected", COLORS["table_select"])],
        foreground=[("selected", COLORS["text_dark"])],
    )
    style.configure(
        "Library.Treeview.Heading",
        background=COLORS["table_header"],
        foreground=COLORS["text_secondary"],
        borderwidth=0,
        relief="flat",
        padding=(10, 8),
        font=FONTS["table_header"],
    )
    style.map(
        "Library.Treeview.Heading",
        background=[("active", COLORS["border"])],
        foreground=[("active", COLORS["text_dark"])],
    )

    # Scrollbar
    style.configure(
        "Library.Vertical.TScrollbar",
        background=COLORS["border"],
        troughcolor=COLORS["card"],
        bordercolor=COLORS["card"],
        arrowcolor=COLORS["text_secondary"],
        relief="flat",
        borderwidth=0,
        width=10,
    )
    style.configure(
        "Library.Horizontal.TScrollbar",
        background=COLORS["border"],
        troughcolor=COLORS["card"],
        bordercolor=COLORS["card"],
        arrowcolor=COLORS["text_secondary"],
        relief="flat",
        borderwidth=0,
        width=10,
    )

    # Combobox
    style.configure(
        "Library.TCombobox",
        fieldbackground=COLORS["card"],
        background=COLORS["card"],
        foreground=COLORS["text_dark"],
        bordercolor=COLORS["border_strong"],
        lightcolor=COLORS["card"],
        darkcolor=COLORS["card"],
        arrowcolor=COLORS["text_secondary"],
        padding=(8, 6),
    )
    style.map(
        "Library.TCombobox",
        bordercolor=[("focus", COLORS["primary"])],
        fieldbackground=[("readonly", COLORS["card"])],
    )

    return style


def draw_vector_icon(canvas, name, size=20, color="#292929"):
    """
    Draws clean geometric vector icons onto a Tkinter Canvas.
    Avoids inconsistent OS emoji rendering and keeps UI crisp.
    """
    canvas.delete("all")
    s = size
    w = max(1.5, s * 0.085)

    if name == "logo":
        # Open book emblem
        canvas.create_rectangle(s * 0.14, s * 0.20, s * 0.49, s * 0.80, outline=color, width=w)
        canvas.create_rectangle(s * 0.51, s * 0.20, s * 0.86, s * 0.80, outline=color, width=w)
        canvas.create_line(s * 0.22, s * 0.36, s * 0.41, s * 0.36, fill=color, width=w)
        canvas.create_line(s * 0.22, s * 0.50, s * 0.41, s * 0.50, fill=color, width=w)
        canvas.create_line(s * 0.59, s * 0.36, s * 0.78, s * 0.36, fill=color, width=w)
        canvas.create_line(s * 0.59, s * 0.50, s * 0.78, s * 0.50, fill=color, width=w)

    elif name == "dashboard":
        # 2x2 grid
        pad = s * 0.15
        gap = s * 0.10
        box = (s - 2 * pad - gap) / 2
        for r in range(2):
            for c in range(2):
                x1 = pad + c * (box + gap)
                y1 = pad + r * (box + gap)
                canvas.create_rectangle(x1, y1, x1 + box, y1 + box, outline=color, width=w)

    elif name == "books":
        # Vertical + tilted book spines
        canvas.create_rectangle(s * 0.16, s * 0.20, s * 0.36, s * 0.82, outline=color, width=w)
        canvas.create_rectangle(s * 0.40, s * 0.16, s * 0.60, s * 0.82, outline=color, width=w)
        canvas.create_line(s * 0.66, s * 0.24, s * 0.84, s * 0.80, fill=color, width=w)
        canvas.create_line(s * 0.40, s * 0.32, s * 0.60, s * 0.32, fill=color, width=w)

    elif name == "students":
        # User head & shoulders
        canvas.create_oval(s * 0.33, s * 0.16, s * 0.67, s * 0.50, outline=color, width=w)
        canvas.create_arc(
            s * 0.16, s * 0.54, s * 0.84, s * 1.05,
            start=0, extent=180, style="arc", outline=color, width=w
        )

    elif name == "issue_return":
        # Bidirectional horizontal arrows
        canvas.create_line(s * 0.16, s * 0.36, s * 0.82, s * 0.36, fill=color, width=w)
        canvas.create_line(s * 0.66, s * 0.22, s * 0.82, s * 0.36, fill=color, width=w)
        canvas.create_line(s * 0.66, s * 0.50, s * 0.82, s * 0.36, fill=color, width=w)

        canvas.create_line(s * 0.84, s * 0.66, s * 0.18, s * 0.66, fill=color, width=w)
        canvas.create_line(s * 0.34, s * 0.52, s * 0.18, s * 0.66, fill=color, width=w)
        canvas.create_line(s * 0.34, s * 0.80, s * 0.18, s * 0.66, fill=color, width=w)

    elif name == "transactions":
        # List / ledger lines
        canvas.create_rectangle(s * 0.18, s * 0.15, s * 0.82, s * 0.85, outline=color, width=w)
        canvas.create_line(s * 0.30, s * 0.34, s * 0.70, s * 0.34, fill=color, width=w)
        canvas.create_line(s * 0.30, s * 0.50, s * 0.70, s * 0.50, fill=color, width=w)
        canvas.create_line(s * 0.30, s * 0.66, s * 0.56, s * 0.66, fill=color, width=w)

    elif name == "reports":
        # Bar chart
        canvas.create_line(s * 0.16, s * 0.82, s * 0.86, s * 0.82, fill=color, width=w)
        canvas.create_rectangle(s * 0.22, s * 0.52, s * 0.36, s * 0.82, outline=color, width=w)
        canvas.create_rectangle(s * 0.44, s * 0.24, s * 0.58, s * 0.82, outline=color, width=w)
        canvas.create_rectangle(s * 0.66, s * 0.40, s * 0.80, s * 0.82, outline=color, width=w)

    elif name == "alert":
        # Triangle exclamation
        canvas.create_polygon(
            s * 0.50, s * 0.16, s * 0.86, s * 0.82, s * 0.14, s * 0.82,
            outline=color, fill="", width=w
        )
        canvas.create_line(s * 0.50, s * 0.40, s * 0.50, s * 0.60, fill=color, width=w)
        canvas.create_oval(s * 0.47, s * 0.68, s * 0.53, s * 0.74, fill=color, outline=color)

    elif name == "check":
        # Checkmark circle
        canvas.create_oval(s * 0.16, s * 0.16, s * 0.84, s * 0.84, outline=color, width=w)
        canvas.create_line(s * 0.32, s * 0.52, s * 0.46, s * 0.66, fill=color, width=w)
        canvas.create_line(s * 0.46, s * 0.66, s * 0.70, s * 0.36, fill=color, width=w)

    elif name == "copy":
        # Stacked copies
        canvas.create_rectangle(s * 0.18, s * 0.28, s * 0.68, s * 0.82, outline=color, width=w)
        canvas.create_line(s * 0.32, s * 0.28, s * 0.32, s * 0.18, fill=color, width=w)
        canvas.create_line(s * 0.32, s * 0.18, s * 0.80, s * 0.18, fill=color, width=w)
        canvas.create_line(s * 0.80, s * 0.18, s * 0.80, s * 0.70, fill=color, width=w)
        canvas.create_line(s * 0.68, s * 0.70, s * 0.80, s * 0.70, fill=color, width=w)

    elif name == "search":
        # Magnifying glass
        canvas.create_oval(s * 0.18, s * 0.18, s * 0.66, s * 0.66, outline=color, width=w)
        canvas.create_line(s * 0.60, s * 0.60, s * 0.84, s * 0.84, fill=color, width=w)

    elif name == "exit":
        # Door / arrow out
        canvas.create_line(s * 0.46, s * 0.18, s * 0.20, s * 0.18, fill=color, width=w)
        canvas.create_line(s * 0.20, s * 0.18, s * 0.20, s * 0.82, fill=color, width=w)
        canvas.create_line(s * 0.20, s * 0.82, s * 0.46, s * 0.82, fill=color, width=w)
        canvas.create_line(s * 0.42, s * 0.50, s * 0.84, s * 0.50, fill=color, width=w)
        canvas.create_line(s * 0.68, s * 0.34, s * 0.84, s * 0.50, fill=color, width=w)
        canvas.create_line(s * 0.68, s * 0.66, s * 0.84, s * 0.50, fill=color, width=w)
