"""
Reusable UI Component Library
Class 12 CBSE Computer Science - Library Management System GUI

Provides modular, cohesive components following the Warm Minimal SaaS design system:
- RoundedCard / CardFrame
- ModernButton
- StatusBadge
- StatCard
- Sidebar
- PageHeader
- SearchBar
- DataTable
- EmptyState
- FormField
- BaseDialog / ConfirmDialog
- ToastNotification
"""

import tkinter as tk
from tkinter import ttk
import webbrowser
import config
from gui.styles import COLORS, FONTS, draw_vector_icon


def _rounded_rect_points(x1, y1, x2, y2, r):
    """Returns polygon coordinates for a smooth rounded rectangle."""
    r = max(2, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    return [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]


def draw_rounded_rect(canvas, x1, y1, x2, y2, radius=12, fill="#FFFFFF", outline="#EEE8DF", width=1, tags=()):
    """Draws a smooth rounded rectangle on a Tkinter Canvas."""
    pts = _rounded_rect_points(x1, y1, x2, y2, radius)
    return canvas.create_polygon(
        pts,
        smooth=True,
        splinesteps=24,
        fill=fill,
        outline=outline,
        width=width,
        tags=tags,
    )


# =============================================================================
# ROUNDED CARD & CONTAINER FRAME
# =============================================================================

class RoundedCard(tk.Canvas):
    """
    Rounded white surface card with subtle 1px border (#EEE8DF).
    Hosts child widgets inside `card.body`.
    """

    def __init__(
        self,
        parent,
        bg=None,
        card_bg=None,
        border_color=None,
        radius=12,
        padding=(18, 16),
        auto_height=True,
        **kwargs,
    ):
        parent_bg = bg or parent.cget("bg")
        super().__init__(parent, bg=parent_bg, highlightthickness=0, bd=0, **kwargs)
        self.card_bg = card_bg or COLORS["card"]
        self.border_color = border_color or COLORS["border"]
        self.radius = radius
        self.pad_x, self.pad_y = padding
        self.auto_height = auto_height
        self._last_size = (0, 0)

        self.body = tk.Frame(self, bg=self.card_bg)
        self._win_id = self.create_window(self.pad_x, self.pad_y, window=self.body, anchor="nw")

        self.bind("<Configure>", self._on_canvas_configure)
        if self.auto_height:
            self.body.bind("<Configure>", self._on_body_configure)

    def _on_body_configure(self, event):
        req_h = event.height + (self.pad_y * 2)
        if abs(self.winfo_reqheight() - req_h) > 1:
            self.configure(height=req_h)

    def _on_canvas_configure(self, event):
        w, h = event.width, event.height
        if w < 10 or h < 10:
            return
        inner_w = max(10, w - (self.pad_x * 2))
        inner_h = max(10, h - (self.pad_y * 2))
        if self.auto_height:
            self.itemconfigure(self._win_id, width=inner_w)
        else:
            self.itemconfigure(self._win_id, width=inner_w, height=inner_h)

        if (w, h) != self._last_size:
            self._last_size = (w, h)
            self.delete("card_bg")
            draw_rounded_rect(
                self,
                1, 1, w - 2, h - 2,
                radius=self.radius,
                fill=self.card_bg,
                outline=self.border_color,
                width=1,
                tags=("card_bg",),
            )
            self.tag_lower("card_bg")


# =============================================================================
# MODERN BUTTON
# =============================================================================

class ModernButton(tk.Canvas):
    """
    Rounded pill/button widget with crisp hover states.
    Variants: 'primary', 'secondary', 'danger', 'ghost', 'success'
    """

    VARIANTS = {
        "primary": {
            "bg": COLORS["primary"],
            "hover": COLORS["primary_hover"],
            "fg": "#FFFFFF",
            "border": COLORS["primary"],
        },
        "secondary": {
            "bg": COLORS["card"],
            "hover": COLORS["table_header"],
            "fg": COLORS["text_dark"],
            "border": COLORS["border_strong"],
        },
        "danger": {
            "bg": COLORS["danger_bg"],
            "hover": "#F8CECE",
            "fg": COLORS["danger_fg"],
            "border": "#F2BDBD",
        },
        "success": {
            "bg": COLORS["success_bg"],
            "hover": "#C7EAD2",
            "fg": COLORS["success_fg"],
            "border": "#B5DFC2",
        },
        "ghost": {
            "bg": COLORS["bg"],
            "hover": COLORS["border"],
            "fg": COLORS["text_secondary"],
            "border": COLORS["bg"],
        },
    }

    def __init__(
        self,
        parent,
        text,
        command=None,
        variant="primary",
        width=None,
        height=36,
        radius=8,
        font=None,
        bg=None,
    ):
        self.text = text
        self.command = command
        self.variant = variant
        self.height_px = height
        self.radius = radius
        self.font = font or FONTS["btn"]
        self.disabled = False
        self._hovered = False

        palette = self.VARIANTS.get(variant, self.VARIANTS["primary"])
        self._palette = palette

        if width is None:
            width = max(92, len(text) * 8 + 30)
        self.width_px = width

        parent_bg = bg or parent.cget("bg")
        super().__init__(
            parent,
            width=self.width_px,
            height=self.height_px,
            bg=parent_bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self):
        self.delete("all")
        if self.disabled:
            fill = COLORS["border"]
            outline = COLORS["border"]
            fg = COLORS["text_muted"]
        else:
            fill = self._palette["hover"] if self._hovered else self._palette["bg"]
            outline = self._palette["border"]
            fg = self._palette["fg"]

        draw_rounded_rect(
            self, 1, 1, self.width_px - 2, self.height_px - 2,
            radius=self.radius, fill=fill, outline=outline, width=1
        )
        self.create_text(
            self.width_px / 2,
            self.height_px / 2,
            text=self.text,
            fill=fg,
            font=self.font,
        )

    def set_disabled(self, disabled):
        self.disabled = bool(disabled)
        self.configure(cursor="arrow" if self.disabled else "hand2")
        self._draw()

    def set_text(self, text):
        self.text = text
        self._draw()

    def _on_enter(self, _event):
        if not self.disabled:
            self._hovered = True
            self._draw()

    def _on_leave(self, _event):
        if self._hovered:
            self._hovered = False
            self._draw()

    def _on_click(self, _event):
        if not self.disabled and callable(self.command):
            self.command()


# =============================================================================
# STATUS BADGE
# =============================================================================

class StatusBadge(tk.Label):
    """Compact pill badge for status labels (Success, Warning, Danger, Info)."""

    STYLES = {
        "success": (COLORS["success_bg"], COLORS["success_fg"]),
        "warning": (COLORS["warning_bg"], COLORS["warning_fg"]),
        "danger": (COLORS["danger_bg"], COLORS["danger_fg"]),
        "info": (COLORS["info_bg"], COLORS["info_fg"]),
        "neutral": (COLORS["table_header"], COLORS["text_secondary"]),
    }

    def __init__(self, parent, text, tone="neutral"):
        bg_c, fg_c = self.STYLES.get(tone, self.STYLES["neutral"])
        super().__init__(
            parent,
            text=f" {text} ",
            bg=bg_c,
            fg=fg_c,
            font=FONTS["badge"],
            padx=8,
            pady=3,
        )

    def set_status(self, text, tone="neutral"):
        bg_c, fg_c = self.STYLES.get(tone, self.STYLES["neutral"])
        self.configure(text=f" {text} ", bg=bg_c, fg=fg_c)


# =============================================================================
# STATISTIC CARD (Dashboard & Reports)
# =============================================================================

class StatCard(RoundedCard):
    """Metric card displaying an icon badge, large numeric figure, and caption."""

    def __init__(self, parent, label, value="—", icon_name="books", tone="primary", **kwargs):
        super().__init__(parent, radius=12, padding=(18, 16), auto_height=True, **kwargs)

        tone_map = {
            "primary": (COLORS["primary_soft"], COLORS["primary"]),
            "success": (COLORS["success_bg"], COLORS["success_fg"]),
            "warning": (COLORS["warning_bg"], COLORS["warning_fg"]),
            "danger": (COLORS["danger_bg"], COLORS["danger_fg"]),
            "info": (COLORS["info_bg"], COLORS["info_fg"]),
        }
        badge_bg, icon_fg = tone_map.get(tone, tone_map["primary"])

        top_row = tk.Frame(self.body, bg=self.card_bg)
        top_row.pack(fill="x", anchor="n")

        self.icon_box = tk.Canvas(
            top_row, width=38, height=38, bg=self.card_bg, highlightthickness=0, bd=0
        )
        self.icon_box.pack(side="left")
        draw_rounded_rect(self.icon_box, 1, 1, 37, 37, radius=10, fill=badge_bg, outline=badge_bg)
        icon_inner = tk.Canvas(
            self.icon_box, width=20, height=20, bg=badge_bg, highlightthickness=0, bd=0
        )
        self.icon_box.create_window(19, 19, window=icon_inner)
        draw_vector_icon(icon_inner, icon_name, size=20, color=icon_fg)

        self.value_label = tk.Label(
            self.body,
            text=str(value),
            font=FONTS["card_value"],
            fg=COLORS["text_dark"],
            bg=self.card_bg,
            anchor="w",
        )
        self.value_label.pack(fill="x", pady=(12, 2))

        self.title_label = tk.Label(
            self.body,
            text=label,
            font=FONTS["card_label"],
            fg=COLORS["text_secondary"],
            bg=self.card_bg,
            anchor="w",
        )
        self.title_label.pack(fill="x")

    def set_value(self, value, label=None):
        self.value_label.configure(text=str(value))
        if label is not None:
            self.title_label.configure(text=label)


# =============================================================================
# SIDEBAR NAVIGATION
# =============================================================================

class Sidebar(tk.Frame):
    """Fixed-width left navigation panel with active orange highlight & DB status."""

    def __init__(self, parent, nav_items, on_select, on_exit, width=268):
        super().__init__(parent, bg=COLORS["sidebar"], width=width)
        self.pack_propagate(False)
        self.on_select = on_select
        self.on_exit = on_exit
        self._active_key = None
        self._nav_widgets = {}

        # Right border divider
        border = tk.Frame(self, bg=COLORS["border"], width=1)
        border.pack(side="right", fill="y")

        # Brand Header
        brand_frame = tk.Frame(self, bg=COLORS["sidebar"], padx=14)
        brand_frame.pack(fill="x", pady=(14, 8))

        logo_wrap = tk.Canvas(brand_frame, width=40, height=40, bg=COLORS["sidebar"], highlightthickness=0)
        logo_wrap.pack(side="left")
        draw_rounded_rect(logo_wrap, 1, 1, 39, 39, radius=10, fill=COLORS["primary"], outline=COLORS["primary"])
        logo_icon = tk.Canvas(logo_wrap, width=22, height=22, bg=COLORS["primary"], highlightthickness=0)
        logo_wrap.create_window(20, 20, window=logo_icon)
        draw_vector_icon(logo_icon, "logo", size=22, color="#FFFFFF")

        title_box = tk.Frame(brand_frame, bg=COLORS["sidebar"])
        title_box.pack(side="left", fill="x", expand=True, padx=(10, 0))
        self.brand_title_lbl = tk.Label(
            title_box,
            text="Library Manager",
            font=FONTS["app_title"],
            fg=COLORS["text_dark"],
            bg=COLORS["sidebar"],
            anchor="w",
        )
        self.brand_title_lbl.pack(fill="x", anchor="w")
        self.brand_subtitle_lbl = tk.Label(
            title_box,
            text="School Edition",
            font=FONTS["app_subtitle"],
            fg=COLORS["text_secondary"],
            bg=COLORS["sidebar"],
            anchor="w",
        )
        self.brand_subtitle_lbl.pack(fill="x", anchor="w")

        # Top-Left System Title + Developed By Card
        self.developed_by_card = tk.Frame(
            self,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=12,
            pady=7,
        )
        self.developed_by_card.pack(fill="x", padx=14, pady=(0, 8))

        self.system_title_lbl = tk.Label(
            self.developed_by_card,
            text="LIBRARY MANAGEMENT SYSTEM",
            font=("Segoe UI", 8, "bold"),
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            anchor="w",
        )
        self.system_title_lbl.pack(fill="x", anchor="w")

        tk.Frame(self.developed_by_card, bg=COLORS["border"], height=1).pack(fill="x", pady=(5, 5))

        tk.Label(
            self.developed_by_card,
            text="DEVELOPED BY",
            font=("Segoe UI", 8, "bold"),
            fg=COLORS["primary"],
            bg=COLORS["card"],
            anchor="w",
        ).pack(fill="x", anchor="w")

        self.dev_primary_lbl = tk.Label(
            self.developed_by_card,
            text="Divyansh Nema",
            font=("Segoe UI", 11, "bold"),
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            anchor="w",
        )
        self.dev_primary_lbl.pack(fill="x", anchor="w", pady=(2, 1))

        self.dev_second_lbl = tk.Label(
            self.developed_by_card,
            text="Harshit Vishwakarma",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            anchor="w",
        )
        self.dev_second_lbl.pack(fill="x", anchor="w")

        self.dev_third_lbl = tk.Label(
            self.developed_by_card,
            text="Sagar Loveanshi",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            anchor="w",
        )
        self.dev_third_lbl.pack(fill="x", anchor="w")

        # Divider
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x", padx=16, pady=(0, 6))

        # Bottom Section: DB status + Exit (packed side="bottom" BEFORE nav_container so it never clips)
        bottom_frame = tk.Frame(self, bg=COLORS["sidebar"], padx=14, pady=10)
        bottom_frame.pack(side="bottom", fill="x")
        tk.Frame(bottom_frame, bg=COLORS["border"], height=1).pack(fill="x", pady=(0, 8))

        self.db_status_card = tk.Frame(
            bottom_frame,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=10,
            pady=7,
        )
        self.db_status_card.pack(fill="x", pady=(0, 8))

        status_row = tk.Frame(self.db_status_card, bg=COLORS["card"])
        status_row.pack(fill="x")
        self.db_dot = tk.Canvas(status_row, width=10, height=10, bg=COLORS["card"], highlightthickness=0)
        self.db_dot.pack(side="left", padx=(0, 8))
        self.db_dot_oval = self.db_dot.create_oval(1, 1, 9, 9, fill=COLORS["warning_fg"], outline="")

        self.db_title_lbl = tk.Label(
            status_row,
            text="Checking MySQL...",
            font=FONTS["btn_sm"],
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            anchor="w",
        )
        self.db_title_lbl.pack(side="left", fill="x")

        self.db_detail_lbl = tk.Label(
            self.db_status_card,
            text="library_management",
            font=FONTS["small"],
            fg=COLORS["text_secondary"],
            bg=COLORS["card"],
            anchor="w",
        )
        self.db_detail_lbl.pack(fill="x", pady=(2, 0))

        # Exit Button
        self.exit_btn = tk.Frame(bottom_frame, bg=COLORS["sidebar"], padx=10, pady=6, cursor="hand2")
        self.exit_btn.pack(fill="x")
        exit_icon = tk.Canvas(self.exit_btn, width=18, height=18, bg=COLORS["sidebar"], highlightthickness=0)
        exit_icon.pack(side="left", padx=(2, 10))
        draw_vector_icon(exit_icon, "exit", size=18, color=COLORS["danger_fg"])
        exit_lbl = tk.Label(
            self.exit_btn,
            text="Exit Application",
            font=FONTS["nav_item_normal"],
            fg=COLORS["danger_fg"],
            bg=COLORS["sidebar"],
            anchor="w",
        )
        exit_lbl.pack(side="left", fill="x")

        for w in (self.exit_btn, exit_icon, exit_lbl):
            w.bind("<Button-1>", lambda _e: self.on_exit())
            w.bind("<Enter>", lambda _e: self._style_exit(True, exit_icon, exit_lbl))
            w.bind("<Leave>", lambda _e: self._style_exit(False, exit_icon, exit_lbl))

        # Subtle clickable GitHub source attribution footer
        self.source_footer_lbl = tk.Label(
            bottom_frame,
            text="Source: github.com/divyanshnema",
            font=("Segoe UI", 8),
            fg=COLORS["text_secondary"],
            bg=COLORS["sidebar"],
            cursor="hand2",
            anchor="w",
            padx=10,
        )
        self.source_footer_lbl.pack(fill="x", pady=(6, 0))
        self.source_footer_lbl.bind("<Button-1>", lambda _e: self._open_source_repo())
        self.source_footer_lbl.bind(
            "<Enter>",
            lambda _e: self.source_footer_lbl.configure(fg=COLORS["primary"], font=("Segoe UI", 8, "underline")),
        )
        self.source_footer_lbl.bind(
            "<Leave>",
            lambda _e: self.source_footer_lbl.configure(fg=COLORS["text_secondary"], font=("Segoe UI", 8)),
        )

        # Nav List
        nav_container = tk.Frame(self, bg=COLORS["sidebar"], padx=12)
        nav_container.pack(fill="both", expand=True)

        for key, label, icon_name in nav_items:
            self._create_nav_item(nav_container, key, label, icon_name)

    def _open_source_repo(self):
        repo_url = getattr(config, "SOURCE_REPO_URL", "https://github.com/divyanshnema/Library-Management-System")
        webbrowser.open_new_tab(repo_url)

    def _style_exit(self, hovered, icon_c, lbl):
        bg = COLORS["danger_bg"] if hovered else COLORS["sidebar"]
        self.exit_btn.configure(bg=bg)
        icon_c.configure(bg=bg)
        lbl.configure(bg=bg)

    def _create_nav_item(self, parent, key, label, icon_name):
        row = tk.Canvas(parent, height=38, bg=COLORS["sidebar"], highlightthickness=0, cursor="hand2")
        row.pack(fill="x", pady=2)

        icon_c = tk.Canvas(row, width=18, height=18, bg=COLORS["sidebar"], highlightthickness=0)
        lbl = tk.Label(
            row,
            text=label,
            font=FONTS["nav_item_normal"],
            fg=COLORS["text_dark"],
            bg=COLORS["sidebar"],
            anchor="w",
        )

        row.create_window(14, 19, window=icon_c, anchor="w")
        row.create_window(42, 19, window=lbl, anchor="w")

        self._nav_widgets[key] = {
            "row": row,
            "icon": icon_c,
            "icon_name": icon_name,
            "label": lbl,
            "hovered": False,
        }

        row.bind("<Configure>", lambda _e, k=key: self._paint_nav_item(k))
        for widget in (row, icon_c, lbl):
            widget.bind("<Button-1>", lambda _e, k=key: self.on_select(k))
            widget.bind("<Enter>", lambda _e, k=key: self._set_hover(k, True))
            widget.bind("<Leave>", lambda _e, k=key: self._set_hover(k, False))

    def _set_hover(self, key, hovered):
        self._nav_widgets[key]["hovered"] = hovered
        self._paint_nav_item(key)

    def _paint_nav_item(self, key):
        info = self._nav_widgets[key]
        row = info["row"]
        w = row.winfo_width()
        h = row.winfo_height()
        if w < 10:
            return
        is_active = (key == self._active_key)
        is_hover = info["hovered"]

        row.delete("pill")
        if is_active:
            fill = COLORS["primary"]
            fg = "#FFFFFF"
            font = FONTS["nav_item"]
        elif is_hover:
            fill = COLORS["sidebar_hover"]
            fg = COLORS["text_dark"]
            font = FONTS["nav_item_normal"]
        else:
            fill = COLORS["sidebar"]
            fg = COLORS["text_dark"]
            font = FONTS["nav_item_normal"]

        if is_active or is_hover:
            draw_rounded_rect(row, 0, 1, w - 1, h - 2, radius=10, fill=fill, outline=fill, tags=("pill",))
            row.tag_lower("pill")

        info["icon"].configure(bg=fill)
        draw_vector_icon(info["icon"], info["icon_name"], size=18, color=fg)
        info["label"].configure(bg=fill, fg=fg, font=font)

    def set_active(self, key):
        self._active_key = key
        for k in self._nav_widgets:
            self._paint_nav_item(k)

    def set_db_status(self, connected, detail_text):
        if connected:
            self.db_dot.itemconfigure(self.db_dot_oval, fill="#2E9D5B")
            self.db_title_lbl.configure(text="Database Connected", fg=COLORS["success_fg"])
        else:
            self.db_dot.itemconfigure(self.db_dot_oval, fill=COLORS["danger_fg"])
            self.db_title_lbl.configure(text="Connection Offline", fg=COLORS["danger_fg"])
        short_detail = detail_text if len(detail_text) <= 28 else detail_text[:25] + "..."
        self.db_detail_lbl.configure(text=short_detail)


# =============================================================================
# PAGE HEADER
# =============================================================================

class PageHeader(tk.Frame):
    """Consistent top page header with title, subtitle, and right-aligned actions."""

    def __init__(self, parent, title, subtitle=""):
        super().__init__(parent, bg=COLORS["bg"])
        self.left = tk.Frame(self, bg=COLORS["bg"])
        self.left.pack(side="left", fill="x", expand=True)

        self.title_lbl = tk.Label(
            self.left,
            text=title,
            font=FONTS["page_title"],
            fg=COLORS["text_dark"],
            bg=COLORS["bg"],
            anchor="w",
        )
        self.title_lbl.pack(anchor="w")

        if subtitle:
            self.subtitle_lbl = tk.Label(
                self.left,
                text=subtitle,
                font=FONTS["page_subtitle"],
                fg=COLORS["text_secondary"],
                bg=COLORS["bg"],
                anchor="w",
            )
            self.subtitle_lbl.pack(anchor="w", pady=(2, 0))

        self.actions = tk.Frame(self, bg=COLORS["bg"])
        self.actions.pack(side="right", anchor="center")


# =============================================================================
# SEARCH BAR
# =============================================================================

class SearchBar(tk.Frame):
    """Clean white bordered search input with search icon and live/enter callback."""

    def __init__(self, parent, placeholder="Search...", on_search=None, width=280):
        super().__init__(
            parent,
            bg=COLORS["card"],
            highlightbackground=COLORS["border_strong"],
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        self.placeholder = placeholder
        self.on_search = on_search
        self._has_placeholder = True

        icon = tk.Canvas(self, width=16, height=16, bg=COLORS["card"], highlightthickness=0)
        icon.pack(side="left", padx=(0, 8))
        draw_vector_icon(icon, "search", size=16, color=COLORS["text_secondary"])

        self.var = tk.StringVar()
        self.entry = tk.Entry(
            self,
            textvariable=self.var,
            font=FONTS["body"],
            fg=COLORS["text_muted"],
            bg=COLORS["card"],
            relief="flat",
            bd=0,
            width=max(16, int(width / 9)),
            insertbackground=COLORS["text_dark"],
        )
        self.entry.insert(0, self.placeholder)
        self.entry.pack(side="left", fill="x", expand=True)

        self.clear_btn = tk.Label(
            self,
            text="✕",
            font=FONTS["small"],
            fg=COLORS["text_muted"],
            bg=COLORS["card"],
            cursor="hand2",
            padx=4,
        )
        self.clear_btn.bind("<Button-1>", lambda _e: self.clear())

        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        self.entry.bind("<KeyRelease>", self._on_key_release)
        self.entry.bind("<Return>", lambda _e: self._trigger())

    def _on_focus_in(self, _e):
        self.configure(highlightbackground=COLORS["primary"])
        if self._has_placeholder:
            self.entry.delete(0, "end")
            self.entry.configure(fg=COLORS["text_dark"])
            self._has_placeholder = False

    def _on_focus_out(self, _e):
        self.configure(highlightbackground=COLORS["border_strong"])
        if not self.entry.get().strip():
            self._has_placeholder = True
            self.entry.insert(0, self.placeholder)
            self.entry.configure(fg=COLORS["text_muted"])
            self.clear_btn.pack_forget()

    def _on_key_release(self, _e):
        text = self.get_text()
        if text:
            self.clear_btn.pack(side="right")
        else:
            self.clear_btn.pack_forget()
        self._trigger()

    def _trigger(self):
        if callable(self.on_search):
            self.on_search(self.get_text())

    def get_text(self):
        if self._has_placeholder:
            return ""
        return self.entry.get().strip()

    def clear(self):
        self._has_placeholder = False
        self.entry.delete(0, "end")
        self.entry.configure(fg=COLORS["text_dark"])
        self.clear_btn.pack_forget()
        self._trigger()


# =============================================================================
# EMPTY STATE
# =============================================================================

class EmptyState(tk.Frame):
    """Centered empty state placeholder with icon, message, and optional CTA."""

    def __init__(self, parent, title, subtitle="", icon_name="books", action_text=None, on_action=None):
        super().__init__(parent, bg=COLORS["card"], padx=24, pady=36)

        icon_bg = tk.Canvas(self, width=54, height=54, bg=COLORS["card"], highlightthickness=0)
        icon_bg.pack(pady=(0, 12))
        draw_rounded_rect(icon_bg, 1, 1, 53, 53, radius=14, fill=COLORS["primary_soft"], outline=COLORS["border"])
        inner = tk.Canvas(icon_bg, width=26, height=26, bg=COLORS["primary_soft"], highlightthickness=0)
        icon_bg.create_window(27, 27, window=inner)
        draw_vector_icon(inner, icon_name, size=26, color=COLORS["primary"])

        tk.Label(
            self,
            text=title,
            font=FONTS["section_title"],
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
        ).pack()

        if subtitle:
            tk.Label(
                self,
                text=subtitle,
                font=FONTS["body"],
                fg=COLORS["text_secondary"],
                bg=COLORS["card"],
                wraplength=420,
                justify="center",
            ).pack(pady=(4, 12))

        if action_text and callable(on_action):
            ModernButton(self, text=action_text, command=on_action, variant="primary", bg=COLORS["card"]).pack(pady=(4, 0))


# =============================================================================
# DATA TABLE (ttk.Treeview + Empty State + Scrollbars)
# =============================================================================

class DataTable(tk.Frame):
    """
    Reusable professional table wrapping ttk.Treeview with scrollbars,
    status tag styling, and empty-state rendering.
    """

    def __init__(self, parent, columns, on_select=None, on_double_click=None, empty_title="No records found", empty_subtitle="", empty_icon="books"):
        """
        Args:
            columns (list): List of tuples (col_id, heading, width, anchor)
        """
        super().__init__(parent, bg=COLORS["card"])
        self.columns = columns
        self.on_select = on_select
        self.on_double_click = on_double_click

        self.table_wrap = tk.Frame(self, bg=COLORS["card"])
        self.table_wrap.pack(fill="both", expand=True)

        col_ids = [c[0] for c in columns]
        self.tree = ttk.Treeview(
            self.table_wrap,
            columns=col_ids,
            show="headings",
            style="Library.Treeview",
            selectmode="browse",
        )

        for col_id, heading, width, anchor in columns:
            self.tree.heading(col_id, text=heading, anchor=anchor)
            self.tree.column(col_id, width=width, minwidth=max(50, int(width * 0.6)), anchor=anchor, stretch=True)

        self.v_scroll = ttk.Scrollbar(
            self.table_wrap, orient="vertical", command=self.tree.yview, style="Library.Vertical.TScrollbar"
        )
        self.tree.configure(yscrollcommand=self.v_scroll.set)

        self.tree.pack(side="left", fill="both", expand=True)
        self.v_scroll.pack(side="right", fill="y")

        # Visual row tags
        self.tree.tag_configure("odd", background=COLORS["card"])
        self.tree.tag_configure("even", background=COLORS["table_row_alt"])
        self.tree.tag_configure("danger", background=COLORS["danger_bg"], foreground=COLORS["danger_fg"])
        self.tree.tag_configure("warning", background=COLORS["warning_bg"], foreground=COLORS["warning_fg"])
        self.tree.tag_configure("success", background=COLORS["success_bg"], foreground=COLORS["success_fg"])

        self.empty_view = EmptyState(
            self, title=empty_title, subtitle=empty_subtitle, icon_name=empty_icon
        )

        self.tree.bind("<<TreeviewSelect>>", self._handle_select)
        self.tree.bind("<Double-1>", self._handle_double_click)

    def _handle_select(self, _event):
        if callable(self.on_select):
            self.on_select(self.get_selected_values())

    def _handle_double_click(self, _event):
        if callable(self.on_double_click):
            vals = self.get_selected_values()
            if vals is not None:
                self.on_double_click(vals)

    def set_rows(self, rows, tag_fn=None):
        """
        Replaces all rows in the table.
        Args:
            rows (list): List of value tuples/lists matching `columns`.
            tag_fn (callable): Optional fn(row, index) -> tag string.
        """
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not rows:
            self.table_wrap.pack_forget()
            self.empty_view.pack(fill="both", expand=True)
            return

        self.empty_view.pack_forget()
        self.table_wrap.pack(fill="both", expand=True)

        for idx, row in enumerate(rows):
            tag = tag_fn(row, idx) if callable(tag_fn) else ("even" if idx % 2 else "odd")
            self.tree.insert("", "end", values=row, tags=(tag,))

    def get_selected_values(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.tree.item(sel[0], "values")


# =============================================================================
# FORM FIELD & DIALOGS
# =============================================================================

class FormField(tk.Frame):
    """Consistent labeled text input with optional required indicator."""

    def __init__(self, parent, label, required=False, default="", bg=None):
        bg_c = bg or COLORS["card"]
        super().__init__(parent, bg=bg_c)

        lbl_row = tk.Frame(self, bg=bg_c)
        lbl_row.pack(fill="x", pady=(0, 4))
        tk.Label(
            lbl_row, text=label, font=FONTS["body_bold"], fg=COLORS["text_dark"], bg=bg_c
        ).pack(side="left")
        if required:
            tk.Label(
                lbl_row, text=" *", font=FONTS["body_bold"], fg=COLORS["danger_fg"], bg=bg_c
            ).pack(side="left")

        self.box = tk.Frame(
            self,
            bg=COLORS["card"],
            highlightbackground=COLORS["border_strong"],
            highlightthickness=1,
            padx=10,
            pady=7,
        )
        self.box.pack(fill="x")

        self.var = tk.StringVar(value=str(default) if default is not None else "")
        self.entry = tk.Entry(
            self.box,
            textvariable=self.var,
            font=FONTS["body"],
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            relief="flat",
            bd=0,
            insertbackground=COLORS["text_dark"],
        )
        self.entry.pack(fill="x")

        self.entry.bind("<FocusIn>", lambda _e: self.box.configure(highlightbackground=COLORS["primary"]))
        self.entry.bind("<FocusOut>", lambda _e: self.box.configure(highlightbackground=COLORS["border_strong"]))

    def get(self):
        return self.var.get().strip()

    def set(self, val):
        self.var.set("" if val is None else str(val))


class BaseDialog(tk.Toplevel):
    """Clean modal dialog centered over the parent window."""

    def __init__(self, parent, title, width=480, height=440):
        super().__init__(parent)
        self._parent_win = parent
        self._init_width = width
        self._init_height = height
        self.title(title)
        self.configure(bg=COLORS["bg"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Header (always at top)
        self.header = tk.Frame(self, bg=COLORS["card"], padx=22, pady=16)
        self.header.pack(side="top", fill="x")
        tk.Label(
            self.header,
            text=title,
            font=FONTS["section_title"],
            fg=COLORS["text_dark"],
            bg=COLORS["card"],
            anchor="w",
        ).pack(fill="x")
        tk.Frame(self, bg=COLORS["border"], height=1).pack(side="top", fill="x")

        # Footer (packed BEFORE body with side="bottom" so body never pushes buttons out)
        self.footer = tk.Frame(self, bg=COLORS["card"], padx=22, pady=12)
        self.footer.pack(side="bottom", fill="x")
        tk.Frame(self, bg=COLORS["border"], height=1).pack(side="bottom", fill="x")

        # Inline error container above body (collapses to 0px when empty)
        self.error_wrap = tk.Frame(self, bg=COLORS["bg"], padx=22)
        self.error_wrap.pack(side="top", fill="x")

        self.error_lbl = tk.Label(
            self.error_wrap,
            text="",
            font=FONTS["small"],
            fg=COLORS["danger_fg"],
            bg=COLORS["danger_bg"],
            padx=10,
            pady=6,
            wraplength=width - 50,
            justify="left",
            anchor="w",
        )

        # Body
        self.body = tk.Frame(self, bg=COLORS["bg"], padx=22, pady=16)
        self.body.pack(side="top", fill="both", expand=True)

        self._center_geometry(width, height)
        self.bind("<Escape>", lambda _e: self.destroy())

    def _center_geometry(self, width, height):
        self.update_idletasks()
        parent = self._parent_win
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        w = min(width, max(320, screen_w - 40))
        h = min(height, max(200, screen_h - 80))

        if parent is not None and parent.winfo_width() > 1:
            px = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
            py = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
        else:
            px = (screen_w - w) // 2
            py = (screen_h - h) // 2

        px = max(10, min(px, screen_w - w - 10))
        py = max(10, min(py, screen_h - h - 40))
        self.geometry(f"{w}x{h}+{px}+{py}")

    def fit_to_content(self):
        """Ensures dialog height expands if content or Windows DPI scaling requires more space."""
        self.update_idletasks()
        w = max(self._init_width, self.winfo_reqwidth())
        h = max(self._init_height, self.winfo_reqheight())
        self._center_geometry(w, h)

    def show_error(self, message):
        self.error_lbl.configure(text=message)
        self.error_lbl.pack(fill="x", pady=(12, 0))
        self.fit_to_content()

    def clear_error(self):
        self.error_lbl.pack_forget()
        self.fit_to_content()


class ConfirmDialog(BaseDialog):
    """Styled confirmation dialog for destructive or important actions."""

    def __init__(self, parent, title, message, confirm_text="Confirm", danger=True, wait=True):
        super().__init__(parent, title, width=480, height=250)
        self.confirmed = False
        self._submitted = False

        tk.Label(
            self.body,
            text=message,
            font=FONTS["body"],
            fg=COLORS["text_dark"],
            bg=COLORS["bg"],
            wraplength=425,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        confirm_width = max(110, len(confirm_text) * 8 + 34)
        self.cancel_btn = ModernButton(
            self.footer,
            text="Cancel",
            command=self._cancel,
            variant="secondary",
            width=96,
            height=36,
            bg=COLORS["card"],
        )
        self.cancel_btn.pack(side="right", padx=(8, 0))

        self.confirm_btn = ModernButton(
            self.footer,
            text=confirm_text,
            command=self._confirm,
            variant="danger" if danger else "primary",
            width=confirm_width,
            height=36,
            bg=COLORS["card"],
        )
        self.confirm_btn.pack(side="right")

        self.fit_to_content()
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.bind("<Escape>", lambda _e: self._cancel())
        self.bind("<Return>", lambda _e: self._confirm())
        self.lift()
        self.focus_force()

        if wait:
            self.wait_window()

    def _cancel(self):
        if self._submitted:
            return
        self.confirmed = False
        self.destroy()

    def _confirm(self):
        if self._submitted:
            return
        self._submitted = True
        self.confirm_btn.set_disabled(True)
        self.confirmed = True
        self.destroy()


# =============================================================================
# TOAST NOTIFICATION BANNER
# =============================================================================

class ToastNotification(tk.Frame):
    """Non-blocking notification banner displayed briefly inside the main workspace."""

    TONES = {
        "success": (COLORS["success_bg"], COLORS["success_fg"], "#B5DFC2"),
        "error": (COLORS["danger_bg"], COLORS["danger_fg"], "#F2BDBD"),
        "warning": (COLORS["warning_bg"], COLORS["warning_fg"], "#F5D9A6"),
        "info": (COLORS["info_bg"], COLORS["info_fg"], "#C2D9F2"),
    }

    def __init__(self, parent):
        super().__init__(parent, padx=14, pady=10, highlightthickness=1)
        self._after_id = None
        self.lbl = tk.Label(self, text="", font=FONTS["body_bold"], anchor="w")
        self.lbl.pack(side="left")

        self.close_lbl = tk.Label(self, text="✕", font=FONTS["small"], cursor="hand2", padx=8)
        self.close_lbl.pack(side="right")
        self.close_lbl.bind("<Button-1>", lambda _e: self.hide())

    def show(self, message, tone="info", duration_ms=4000):
        bg_c, fg_c, border_c = self.TONES.get(tone, self.TONES["info"])
        self.configure(bg=bg_c, highlightbackground=border_c)
        self.lbl.configure(text=message, bg=bg_c, fg=fg_c)
        self.close_lbl.configure(bg=bg_c, fg=fg_c)

        self.place(relx=0.98, rely=0.03, anchor="ne")
        self.lift()

        if self._after_id is not None:
            self.after_cancel(self._after_id)
        self._after_id = self.after(duration_ms, self.hide)

    def hide(self):
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        self.place_forget()
