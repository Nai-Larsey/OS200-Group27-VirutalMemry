"""
Module name   : gui.dashboard
Description   : The first screen: introduction and links to the three modules.
Module owner  : <FULL NAME, INDEX NUMBER> (shared)
Main responsibilities:
    * Explain virtual memory briefly and open each module.
"""
import tkinter as tk
from tkinter import ttk

from gui import theme
from gui.components import Card
from gui.theme import px

INTRODUCTION = (
    "Virtual memory gives every program its own large address space, even when physical "
    "memory is small. The program's memory is divided into pages, and physical memory into "
    "frames of the same size. Only the pages in use need to be in a frame. The operating "
    "system loads other pages when they are needed and decides which pages to replace.")

CONNECTION = (
    "Module 1 turns addresses into page numbers. That list of pages is a reference string, "
    "which Module 2 replays when memory is full. Module 3 repeats Module 2's algorithms with "
    "different numbers of frames. Each module also works on its own.")

MODULES = (    # number, screen to open, heading, question, concepts
    (1, "Paging & TLB", "Paging address translation with a TLB",
     "How does a virtual address become a physical address?",
     ("Page number and offset", "TLB hit, TLB miss and page fault",
      "Page table and valid bit")),
    (2, "Page Replacement", "Page replacement algorithms",
     "Memory is full. Which page should leave?",
     ("FIFO, LRU, Optimal and Clock", "Step forwards and backwards",
      "Compare page faults")),
    (3, "Belady's Anomaly", "Belady's Anomaly",
     "Can more memory cause more page faults?",
     ("Page faults against frames", "Automatic detection",
      "FIFO compared with LRU and Optimal")),
)


class Dashboard(ttk.Frame):
    title = "Virtual Memory Simulator"
    subtitle = "Operating Systems group semester project, Option 3"

    def __init__(self, parent, app):
        super().__init__(parent)
        card = Card(self, "What is virtual memory?", padding=16)
        card.pack(fill="x")
        self._label(card.body, INTRODUCTION)

        row = ttk.Frame(self)
        row.pack(fill="x", pady=px(14))
        present = [module for module in MODULES if module[1] in app.screen_names]
        for column, (number, screen, heading, question, concepts) in enumerate(present):
            row.columnconfigure(column, weight=1, uniform="module")
            card = Card(row, padding=16)
            card.grid(row=0, column=column, sticky="nsew", padx=(px(14) if column else 0, 0))
            tk.Label(card.body, text=f"Module {number}", bg=theme.ACCENT_SOFT,
                     fg=theme.ACCENT_DARK, font=theme.BOLD, padx=px(8), pady=px(2)).pack(anchor="w")
            self._label(card.body, heading, "CardHeading.TLabel", (10, 4))
            self._label(card.body, question, pady=(0, 8))
            for concept in concepts:
                self._label(card.body, f"•  {concept}", "CardMuted.TLabel", (0, 3))
            # side="bottom" keeps the three buttons level with each other.
            ttk.Button(card.body, text=f"Open {screen}", style="Primary.TButton",
                       command=lambda name=screen: app.show(name)).pack(
                side="bottom", anchor="w", pady=(px(14), 0))

        card = Card(self, "How the modules connect", padding=16)
        card.pack(fill="x")
        self._label(card.body, CONNECTION)

    @staticmethod
    def _label(parent, text, style="Card.TLabel", pady=(0, 0)):
        label = ttk.Label(parent, text=text, style=style, justify="left")
        label.pack(fill="x", pady=(px(pady[0]), px(pady[1])))
        # Wrap the text again whenever the window is resized.
        label.bind("<Configure>", lambda event: label.configure(wraplength=event.width))
