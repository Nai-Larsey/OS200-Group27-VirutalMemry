"""
Module name   : gui.info_views
Description   : The Test Results and About screens.
Module owner  : <FULL NAME, INDEX NUMBER> (shared)
Main responsibilities:
    * Run the real unit tests and show every result.
    * Describe the project and its design choices.
"""
import json
import platform
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk

import matplotlib

from gui.components import PROJECT, Card, DataTable, TextPanel, TileRow
from gui.theme import px


class TestResultsView(ttk.Frame):
    title = "Test Results"
    subtitle = "Run the project's unit tests and see every result."

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.report = None    # filled in by the background thread
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, px(10)))
        self.button = ttk.Button(top, text="Run all tests", style="Primary.TButton",
                                 command=self.run)
        self.button.pack(side="left")
        ttk.Label(top, text="The same tests as: python -m unittest", style="Muted.TLabel").pack(
            side="left", padx=px(12))
        self.tiles = TileRow(self, ["Tests run", "Passed", "Not passed", "Time"])
        self.tiles.pack(fill="x", pady=(0, px(10)))
        card = Card(self)
        card.pack(fill="both", expand=True)
        self.details = TextPanel(card.body, height=5)
        self.details.pack(side="bottom", fill="x", pady=(px(8), 0))
        self.details.show([("Details of any failure appear here.", "muted")])
        self.table = DataTable(card.body, [("Area", 110, "w"), ("Group", 220, "w"),
                                           ("Test", 430, "w"), ("Result", 80)])
        self.table.pack(fill="both", expand=True)

    def run(self):
        self.button.state(["disabled"])
        self.report = None
        self.table.clear()
        self.tiles.clear()
        self.details.show([("Running...", "muted")])
        self.app.set_status("Running the tests...")
        # A background thread keeps the window usable. It must not touch any
        # widget, so it only stores the report, and _wait picks the report up.
        threading.Thread(target=self._run_in_background, daemon=True).start()
        self._wait()

    def _run_in_background(self):
        try:
            done = subprocess.run([sys.executable, "-m", "tests.report"], cwd=PROJECT,
                                  capture_output=True, text=True, timeout=180,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            self.report = json.loads(done.stdout)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            self.report = {"error": f"The tests could not be run: {error}"}

    def _wait(self):
        if self.report is None:
            self.after(100, self._wait)
        else:
            self.button.state(["!disabled"])
            self._show(self.report)

    def _show(self, report):
        if "error" in report:
            self.details.show([(report["error"], "bad")])
            self.app.set_status(report["error"], "error")
            return
        tests = report["tests"]
        problems = [test for test in tests if test["result"] != "Pass"]
        for test in tests:
            self.table.add((test["area"], test["group"], test["name"], test["result"]),
                           "bad" if test in problems else "")
        self.tiles.set({"Tests run": len(tests), "Passed": len(tests) - len(problems),
                        "Not passed": len(problems), "Time": f"{report['seconds']:.1f} s"})
        if problems:
            self.details.show([f"{test['name']} ({test['result']})\n{test['details']}"
                               for test in problems])
            self.app.set_status(f"{len(problems)} test(s) did not pass.", "error")
        else:
            self.details.show([("Every test passed.", "good")])
            self.app.set_status(f"All {len(tests)} tests passed.", "success")


class AboutView(ttk.Frame):
    title = "About"
    subtitle = "Project information and design choices."

    def __init__(self, parent, app):
        super().__init__(parent)
        card = Card(self, padding=18)
        card.pack(fill="both", expand=True)
        self.panel = TextPanel(card.body)
        self.panel.pack(fill="both", expand=True)
        self.panel.show([
            ("Virtual Memory Simulator", "heading"),
            "Operating Systems group semester project, Option 3. Every result is calculated "
            "while the program runs. No internet connection is needed.",
            ("Design choices", "heading"),
            "•  The TLB uses LRU replacement, and a TLB hit counts as a use.",
            "•  After a page fault the page goes into the lowest free frame. If memory is full, "
            "the least recently used page is replaced and its TLB entry is removed.",
            "•  Physical memory must equal page size x frames, and the page size must be a "
            "power of two.",
            "•  Clock sets the reference bit to 1 on loading and on every hit. A hit does not "
            "move the hand.",
            "•  When several pages are never used again, Optimal evicts the one in the "
            "lowest-numbered frame.",
            "•  Belady's Anomaly is reported only when faults rise, not when they stay equal.",
            ("Limits", "heading"),
            "2000 references; 32 frames in Modules 2 and 3; 4096 pages and frames in Module 1.",
            ("Group members", "heading"),
            "Names, index numbers and module owners are listed in README.md.",
            ("AI assistance", "heading"),
            "This project was written with the help of an AI assistant (Claude). AI_USAGE.md "
            "says what it did.",
            ("Technology", "heading"),
            f"Python {platform.python_version()}, Tkinter {tk.TkVersion}, "
            f"Matplotlib {matplotlib.__version__}",
        ])
