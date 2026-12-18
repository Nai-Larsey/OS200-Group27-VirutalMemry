"""
Module name   : gui.theme
Description   : One place for every colour, font and widget style.
Module owner  : <FULL NAME, INDEX NUMBER> (shared)
Main responsibilities:
    * Keep the colour scheme the same in every screen and chart.
"""
import ctypes
import sys
import tkinter as tk
from tkinter import ttk

SIDEBAR, SIDEBAR_ACTIVE, SIDEBAR_TEXT = "#15243b", "#28405f", "#d5deea"
BACKGROUND, CARD, BORDER = "#eef1f5", "#ffffff", "#d3dae3"
TEXT, MUTED, DISABLED = "#1b2430", "#56616f", "#a9b3bf"
ACCENT, ACCENT_DARK, ACCENT_SOFT = "#1d5fbf", "#174c99", "#e3edfb"
GOOD, GOOD_SOFT = "#13703f", "#dff3e7"    # hit, pass
BAD, BAD_SOFT = "#b3261e", "#fbe4e2"      # fault, fail, error
WARN, WARN_SOFT = "#8a5300", "#fdf0d8"    # TLB miss

# These four colours were checked to stay distinct for colour-blind readers.
# Each algorithm also has its own marker, so colour is never the only clue.
ALGORITHM_COLOURS = {"FIFO": "#257de0", "LRU": "#d9731a",
                     "Optimal": "#0f9f78", "Clock": "#a3246e"}
ALGORITHM_MARKERS = {"FIFO": "o", "LRU": "s", "Optimal": "^", "Clock": "D"}

FAMILY = "Segoe UI"
BODY, BOLD, SMALL = (FAMILY, 10), (FAMILY, 10, "bold"), (FAMILY, 9)
HEADING, NUMBER, TITLE = (FAMILY, 12, "bold"), (FAMILY, 15, "bold"), (FAMILY, 18, "bold")

_scale = 1.0


def enable_sharp_text():
    """Stop Windows from blurring the window on high-resolution screens."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass    # older Windows: everything still works, only less sharp


def px(size):
    """Convert a size designed for a normal screen into pixels on this screen."""
    return round(size * _scale)


def _use_tick_marks(root, style):
    """Draw check boxes with a tick. The theme's own mark is a cross, which can
    be misread as "switched off"."""
    size = px(15)
    root.tick_images = []    # Tkinter needs a reference, or the images disappear
    for ticked in (False, True):
        image = tk.PhotoImage(master=root, width=size + px(7), height=size)
        image.put(ACCENT if ticked else MUTED, to=(0, 0, size, size))
        if ticked:
            # Two strokes of white squares: short one down, long one up.
            unit, thick = size / 15, max(2, px(2))
            points = [(3 + i * 0.25, 7 + i * 0.25) for i in range(13)] + \
                     [(6 + i * 0.25, 10 - i * 0.28) for i in range(25)]
            for x, y in points:
                left, top = round(x * unit), round(y * unit)
                image.put("white", to=(left, top, left + thick, top + thick))
        else:
            image.put(CARD, to=(1, 1, size - 1, size - 1))
        root.tick_images.append(image)
    off, on = root.tick_images
    style.element_create("Tick.indicator", "image", off, ("selected", on))
    style.layout("TCheckbutton", [("Checkbutton.padding", {"sticky": "nswe", "children": [
        ("Tick.indicator", {"side": "left", "sticky": ""}),
        ("Checkbutton.focus", {"side": "left", "sticky": "w", "children": [
            ("Checkbutton.label", {"sticky": "nswe"})]})]})])


def apply_theme(root):
    global _scale
    # Follow the Windows display scaling, but never so far that a small laptop
    # screen can no longer show a whole page (780 is the height of the design).
    _scale = min(root.winfo_fpixels("1i") / 96, root.winfo_screenheight() * 0.88 / 780)
    root.tk.call("tk", "scaling", _scale * 96 / 72)    # fonts use the same scale
    root.configure(bg=BACKGROUND)
    style = ttk.Style(root)
    style.theme_use("clam")    # the built-in theme that can be fully recoloured
    style.configure(".", font=BODY, background=BACKGROUND, foreground=TEXT)

    style.configure("Card.TFrame", background=CARD)
    for name, font, colour in (("Card", BODY, TEXT), ("CardMuted", SMALL, MUTED),
                               ("CardBold", BOLD, TEXT), ("CardHeading", HEADING, TEXT),
                               ("CardNumber", NUMBER, TEXT), ("CardError", BOLD, BAD)):
        style.configure(f"{name}.TLabel", background=CARD, font=font, foreground=colour)
    style.configure("Title.TLabel", font=TITLE)
    style.configure("Muted.TLabel", foreground=MUTED)

    for name in ("TButton", "TMenubutton"):
        style.configure(name, padding=(px(10), px(5)), background=CARD, bordercolor=BORDER,
                        lightcolor=CARD, darkcolor=CARD, focuscolor=ACCENT)
        style.map(name, background=[("disabled", BACKGROUND), ("active", ACCENT_SOFT)],
                  foreground=[("disabled", DISABLED)])
    style.configure("Primary.TButton", background=ACCENT, foreground="white", font=BOLD,
                    bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT, focuscolor="white")
    style.map("Primary.TButton", foreground=[("disabled", "white")],
              background=[("disabled", DISABLED), ("active", ACCENT_DARK)])

    style.configure("TEntry", padding=px(4), fieldbackground=CARD, bordercolor=BORDER,
                    lightcolor=BORDER)
    style.map("TEntry", bordercolor=[("focus", ACCENT)], lightcolor=[("focus", ACCENT)])
    for name in ("TCheckbutton", "TRadiobutton"):
        style.configure(name, background=CARD, focuscolor=ACCENT, indicatorsize=px(13),
                        indicatorforeground=ACCENT, indicatormargin=(0, 0, px(6), 0))
        style.map(name, background=[("active", CARD)])

    _use_tick_marks(root, style)

    style.configure("TNotebook", background=BACKGROUND, bordercolor=BORDER,
                    lightcolor=BACKGROUND, darkcolor=BACKGROUND)
    style.configure("TNotebook.Tab", padding=(px(16), px(6)), background=BACKGROUND,
                    foreground=MUTED, bordercolor=BORDER, lightcolor=BACKGROUND)
    style.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", TEXT)],
              lightcolor=[("selected", ACCENT)], padding=[("selected", (px(16), px(6)))])
    style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                    rowheight=px(25), bordercolor=BORDER)
    style.configure("Treeview.Heading", background=BACKGROUND, font=BOLD, padding=px(4),
                    relief="flat")
    style.map("Treeview", background=[("selected", ACCENT_SOFT)],
              foreground=[("selected", TEXT)])
