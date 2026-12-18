"""Tests of the screens: they press the real buttons of a hidden window."""
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from gui.app import SCREENS, SimulatorApp
from gui.components import DATA_FOLDER
from modules.page_replacement import compare_algorithms

SAMPLES = [*DATA_FOLDER.glob("*.json"), *(DATA_FOLDER / "csv_samples").glob("*.csv")]


class ScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.app = SimulatorApp()
        except tk.TclError as error:
            raise unittest.SkipTest(f"No screen is available: {error}")
        cls.app.withdraw()
        cls.errors = []    # Tkinter normally hides errors that happen in buttons
        cls.app.report_callback_exception = lambda *details: cls.errors.append(details)
        cls.paging = cls.app.screens["Paging & TLB"]
        cls.replacement = cls.app.screens["Page Replacement"]
        cls.belady = cls.app.screens["Belady's Anomaly"]

    @classmethod
    def tearDownClass(cls):
        cls.app.destroy()

    def setUp(self):
        self.errors.clear()
        for view in (self.paging, self.replacement, self.belady):
            view.reset_button.invoke()

    def tearDown(self):
        self.app.update()
        self.assertEqual(self.errors, [])

    def fill(self, view, **values):
        for name, value in values.items():
            view.put(name, value)
        view.run_button.invoke()

    # ----- whole application -----
    def test_every_menu_button_opens_its_screen(self):
        for name in SCREENS:
            self.app.navigation[name].invoke()
            self.assertEqual(self.app.current, name)

    def test_every_sample_file_runs_in_every_module(self):
        for view in (self.paging, self.replacement, self.belady):
            for path in SAMPLES:
                with self.subTest(view=view.title, file=path.name):
                    self.assertTrue(view.load_file(path), view.error.cget("text"))
                    self.assertTrue(view.run(), view.error.cget("text"))

    def test_invalid_files_show_a_message(self):
        for path in (DATA_FOLDER / "invalid_samples").iterdir():
            with self.subTest(path.name):
                self.assertFalse(self.replacement.load_file(path))
                self.assertIn(path.name, self.replacement.error.cget("text"))

    def test_invalid_input_shows_a_message(self):
        for view, values in ((self.paging, {"addresses": "9999999"}),
                             (self.paging, {"page_size": "1000", "memory_size": "8000"}),
                             (self.paging, {"frame_count": "0"}),
                             (self.replacement, {"references": ""}),
                             (self.replacement, {"frames": "0"}),
                             (self.replacement, {"references": "1, two"}),
                             (self.belady, {"min_frames": "6", "max_frames": "3"})):
            with self.subTest(view=view.title, values=values):
                view.reset_button.invoke()
                self.fill(view, **values)
                self.assertNotEqual(view.error.cget("text"), "")

    def test_reference_string_passes_through_all_modules(self):
        self.fill(self.paging, addresses="0, 1024, 2048, 0")
        self.paging.send_button.invoke()
        self.assertEqual(self.app.current, "Page Replacement")
        self.assertEqual(self.replacement.get("references"), "0, 1, 2, 0")
        self.replacement.run_button.invoke()
        self.replacement.send_button.invoke()
        self.assertEqual(self.app.current, "Belady's Anomaly")
        self.assertEqual(self.belady.get("references"), "0, 1, 2, 0")

    # ----- Module 1 -----
    def test_paging_totals_and_table(self):
        self.fill(self.paging, page_table="1:2", addresses="1030")
        self.fill(self.paging, addresses="1030")    # same settings: the TLB is kept
        self.assertEqual(self.paging.tiles.values["TLB hits"].cget("text"), 1)
        self.assertEqual(self.paging.tiles.values["Hit ratio"].cget("text"), "50.0%")
        self.assertEqual(self.paging.page_table.rows()[1], ("1", "2", "1"))
        self.assertEqual(self.paging.history.rows()[0][6], "2054")

    def test_changed_settings_start_a_new_simulation(self):
        self.fill(self.paging, addresses="1030")
        self.fill(self.paging, tlb_size="3")
        self.assertEqual(len(self.paging.history.rows()), 1)

    def test_previous_and_next_step(self):
        self.paging.run_button.invoke()
        full_text = self.paging.steps.content()
        while self.paging.back_button.instate(["!disabled"]):
            self.paging.back_button.invoke()
        self.assertEqual(len(self.paging.steps.content().splitlines()), 1)
        while self.paging.next_button.instate(["!disabled"]):
            self.paging.next_button.invoke()
        self.assertEqual(self.paging.steps.content(), full_text)

    def test_random_page_table_can_be_used(self):
        for _ in range(20):
            self.paging.randomise()
            self.paging.run_button.invoke()
            self.assertEqual(self.paging.error.cget("text"), "")

    def test_memory_size_follows_page_size_and_frames(self):
        self.paging.put("frame_count", 4)
        self.paging._update_memory_size()
        self.assertEqual(self.paging.get("memory_size"), "4096")
        self.paging.put("memory_size", 16384)
        self.paging._update_frame_count()
        self.assertEqual(self.paging.get("frame_count"), "16")

    # ----- Module 2 -----
    def test_frame_table_and_comparison_match_the_algorithms(self):
        references = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        for frames in (3, 4):
            self.fill(self.replacement, references=references, frames=frames)
            results = compare_algorithms(references, frames)
            self.assertEqual([(row[0], row[1], row[2]) for row in self.replacement.comparison.rows()],
                             [(name, str(r.faults), str(r.hits)) for name, r in results.items()])
            for name, result in results.items():
                self.replacement.algorithm_buttons[name].invoke()
                rows = self.replacement.frame_table.rows()
                self.assertEqual(sum(row[-2] == "Fault" for row in rows), result.faults)

    def test_playback_buttons(self):
        self.app.show("Page Replacement")
        view = self.replacement
        view.run_button.invoke()
        view.buttons["First"].invoke()
        self.assertEqual(view.frame_table.rows(), [])
        view.buttons["Forward"].invoke()
        view.buttons["Forward"].invoke()
        self.assertEqual(len(view.frame_table.rows()), 2)
        view.buttons["Back"].invoke()
        view.algorithm_buttons["LRU"].invoke()    # keeps the same step
        self.assertEqual(len(view.frame_table.rows()), 1)
        view.buttons["Last"].invoke()
        self.assertEqual(len(view.frame_table.rows()), 13)
        view.algorithm_buttons["FIFO"].invoke()

    def test_automatic_play(self):
        self.app.show("Page Replacement")
        view = self.replacement
        view.run_button.invoke()
        with patch("gui.replacement_view.PLAY_DELAY", 5):    # do not wait 800 ms per step
            view.buttons["Play"].invoke()    # at the end, so it starts again
            self.assertEqual(view.buttons["Play"].cget("text"), "Pause")
            deadline = time.monotonic() + 20
            while view.timer and time.monotonic() < deadline:
                self.app.update()
        self.assertTrue(view.playback.at_end)
        self.assertEqual(view.buttons["Play"].cget("text"), "Play")
        view.buttons["Play"].invoke()
        self.app.show("Dashboard")    # leaving the screen stops the playback
        self.assertIsNone(view.timer)

    # ----- Module 3 -----
    def test_anomaly_is_marked(self):
        self.belady.run_button.invoke()
        self.assertEqual([row[:3] for row in self.belady.table.rows()],
                         [("3", "9", "-"), ("4", "10", "+1"), ("5", "5", "-5"),
                          ("6", "5", "0")])
        self.assertIn("detected: FIFO", self.belady.banner.cget("text"))
        marks = [line for line in self.belady.chart.figure.axes[0].lines
                 if line.get_gid() == "anomaly"]
        self.assertEqual([(m.get_xdata()[0], m.get_ydata()[0]) for m in marks], [(4, 10)])

    def test_no_anomaly(self):
        self.fill(self.belady, references="1, 2, 3, 1, 2, 3")
        self.assertIn("No Belady", self.belady.banner.cget("text"))

    # ----- saving -----
    def test_charts_and_tables_are_saved(self):
        self.replacement.run_button.invoke()
        self.belady.run_button.invoke()
        with tempfile.TemporaryDirectory() as folder:
            for name, source in (("a.png", self.replacement.chart), ("b.png", self.belady.chart),
                                 ("c.csv", self.replacement.comparison),
                                 ("d.csv", self.belady.table)):
                path = Path(folder) / name
                self.belady._save(source, path)
                self.assertGreater(path.stat().st_size, 50)


if __name__ == "__main__":
    unittest.main()
