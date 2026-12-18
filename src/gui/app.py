"""
Module name   : gui.app
Description   : The main window: sidebar, title, content area and status bar.
Module owner  : <FULL NAME, INDEX NUMBER> (shared)
Main responsibilities:
    * Create every screen and switch between them.
    * Show status messages and pass reference strings between modules.
"""
import importlib
import importlib.util
import tkinter as tk
from tkinter import ttk

from gui import theme
from gui.dashboard import Dashboard
from gui.info_views import AboutView, TestResultsView
from gui.theme import px

MODULE_SCREENS = (    # menu name, file, class
    ("Paging & TLB", "gui.paging_view", "PagingView"),
    ("Page Replacement", "gui.replacement_view", "ReplacementView"),
    ("Belady's Anomaly", "gui.belady_view", "BeladyView"),
)


def find_screens():
    """Return the screens whose files are in this folder.

    Each member's own folder holds one module, and the combined folder holds all
    three. The same program works in both, because it only offers what it finds.
    """
    screens = {"Dashboard": Dashboard}
    for name, file, class_name in MODULE_SCREENS:
        if importlib.util.find_spec(file):
            screens[name] = getattr(importlib.import_module(file), class_name)
    screens["Test Results"] = TestResultsView
    screens["About"] = AboutView
    return screens


SCREENS = find_screens()


class SimulatorApp(tk.Tk):
    def __init__(self):
        theme.enable_sharp_text()
        super().__init__()
        theme.apply_theme(self)
        self.title("Virtual Memory Simulator")
        width = min(px(1440), int(self.winfo_screenwidth() * 0.96))
        height = min(px(790), int(self.winfo_screenheight() * 0.88))
        self.geometry(f"{width}x{height}+{(self.winfo_screenwidth() - width) // 2}+{px(10)}")
        self.minsize(min(px(1280), width), min(px(700), height))
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.current = None
        self._build_sidebar()
        self._build_content()
        self.show("Dashboard")

    def _build_sidebar(self):
        bar = tk.Frame(self, bg=theme.SIDEBAR)
        bar.grid(row=0, column=0, rowspan=2, sticky="ns")
        tk.Label(bar, text="Virtual Memory\nSimulator", bg=theme.SIDEBAR, fg="white",
                 font=theme.HEADING, justify="left").pack(anchor="w", padx=px(18), pady=px(20))
        self.navigation = {}
        for name in SCREENS:
            self.navigation[name] = tk.Button(
                bar, text=name, anchor="w", relief="flat", bd=0, width=19, padx=px(18),
                pady=px(9), font=theme.BODY, bg=theme.SIDEBAR, fg=theme.SIDEBAR_TEXT,
                activebackground=theme.SIDEBAR_ACTIVE, activeforeground="white", cursor="hand2",
                command=lambda chosen=name: self.show(chosen))
            self.navigation[name].pack(fill="x")

    def _build_content(self):
        area = ttk.Frame(self, padding=(px(20), px(14), px(20), px(10)))
        area.grid(row=0, column=1, sticky="nsew")
        area.columnconfigure(0, weight=1)
        area.rowconfigure(2, weight=1)
        self.heading = ttk.Label(area, style="Title.TLabel")
        self.heading.grid(row=0, column=0, sticky="w")
        self.subheading = ttk.Label(area, style="Muted.TLabel")
        self.subheading.grid(row=1, column=0, sticky="w", pady=(0, px(12)))
        self.status = tk.Label(self, anchor="w", font=theme.SMALL, padx=px(20), pady=px(6))
        self.status.grid(row=1, column=1, sticky="ew")

        # All screens share one grid cell. Showing one means hiding the others.
        self.screen_names = list(SCREENS)
        self.screens = {}
        for name, screen in SCREENS.items():
            self.screens[name] = screen(area, self)
            self.screens[name].grid(row=2, column=0, sticky="nsew")
            self.screens[name].grid_remove()
        self.set_status("Ready.")

    def show(self, name):
        if self.current:
            old = self.screens[self.current]
            if hasattr(old, "on_leave"):
                old.on_leave()
            old.grid_remove()
            self.navigation[self.current].configure(bg=theme.SIDEBAR, font=theme.BODY,
                                                    fg=theme.SIDEBAR_TEXT)
        self.current = name
        screen = self.screens[name]
        screen.grid()
        self.heading.configure(text=screen.title)
        self.subheading.configure(text=screen.subtitle)
        self.navigation[name].configure(bg=theme.SIDEBAR_ACTIVE, font=theme.BOLD, fg="white")

    def set_status(self, message, kind="info"):
        background, colour = {"info": (theme.CARD, theme.MUTED),
                              "success": (theme.GOOD_SOFT, theme.GOOD),
                              "error": (theme.BAD_SOFT, theme.BAD)}[kind]
        self.status.configure(text=message, bg=background, fg=colour)

    def send_references(self, name, references):
        """Pass a reference string from one module to the next."""
        if name not in self.screens:
            raise ValueError(f"The {name} module is not in this folder. "
                             "Use the combined application to pass data to it.")
        self.screens[name].receive_references(references)
        self.show(name)
        self.set_status(f"{len(references)} page references received. Press run when ready.",
                        "success")
