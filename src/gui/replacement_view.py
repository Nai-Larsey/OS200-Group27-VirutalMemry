"""
Module name   : gui.replacement_view (screen of Module 2)
Description   : Plays back and compares FIFO, LRU, Optimal and Clock.
Module owner  : <ISAAC EZRA, 224IT02001299>
Main responsibilities:
    * Run all four algorithms on the same input.
    * Step forwards and backwards through one algorithm.
    * Show the comparison table and the bar chart.
"""
import tkinter as tk
from tkinter import ttk

from algorithms import ALGORITHMS
from gui import theme
from gui.charts import draw_fault_bars
from gui.components import Card, ChartPanel, DataTable, ModuleView
from gui.theme import px
from modules import input_data
from modules.page_replacement import Playback, best_algorithms, compare_algorithms

DEFAULT_REFERENCES = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
PLAY_DELAY = 800    # milliseconds between steps during automatic play


class MemoryDiagram(tk.Canvas):
    """The reference string with the current page marked, and the frames below."""
    LEFT = 80    # room for the row labels

    def __init__(self, parent):
        super().__init__(parent, height=px(140), bg=theme.CARD, highlightthickness=0)
        self.playback = None
        self.bind("<Configure>", lambda event: self.redraw())

    def show(self, playback):
        self.playback = playback
        self.redraw()

    def redraw(self):
        self.delete("all")
        if self.playback is None:
            self.create_text(px(4), px(66), anchor="w", fill=theme.MUTED, font=theme.BODY,
                             text="Enter a reference string and press Run all four.")
            return
        self._draw_references()
        self._draw_frames()

    def _draw_references(self):
        steps, position = self.playback.result.steps, self.playback.position
        cell = px(34)
        visible = max(1, (self.winfo_width() - px(self.LEFT)) // cell)
        # A long string scrolls so that the current page stays near the middle.
        first = max(0, min(position - visible // 2, len(steps) - visible))
        self.create_text(px(4), px(18), anchor="w", text="References", font=theme.SMALL,
                         fill=theme.MUTED)
        for place, step in enumerate(steps[first:first + visible]):
            number = first + place + 1
            x = px(self.LEFT) + place * cell
            if number == position:
                fill, colour = theme.ACCENT, "white"
            elif number < position:
                fill, colour = theme.BACKGROUND, theme.MUTED
            else:
                fill, colour = theme.CARD, theme.TEXT
            self.create_rectangle(x, px(5), x + cell - px(4), px(31), fill=fill,
                                  outline=theme.BORDER)
            self.create_text(x + (cell - px(4)) / 2, px(18), text=step.page, font=theme.BOLD,
                             fill=colour)

    def _draw_frames(self):
        count, step = self.playback.result.frame_count, self.playback.current_step
        self.create_text(px(4), px(76), anchor="w", text="Frames", font=theme.SMALL,
                         fill=theme.MUTED)
        width = min(px(74), (self.winfo_width() - px(self.LEFT + 4)) / count)
        roomy = width > px(50)    # with many frames only the essentials fit
        for index in range(count):
            x = px(self.LEFT) + index * width
            middle = x + (width - px(5)) / 2
            page = step.frames[index] if step else None
            fill, line, thickness = theme.CARD, theme.BORDER, 1
            if step and index == step.frame_index:
                fill, line = (theme.BAD_SOFT, theme.BAD) if step.fault else \
                             (theme.GOOD_SOFT, theme.GOOD)
                thickness = px(2)
            self.create_rectangle(x, px(56), x + width - px(5), px(96), fill=fill,
                                  outline=line, width=thickness)
            self.create_text(middle, px(76), text="-" if page is None else page,
                             font=theme.NUMBER if roomy else theme.SMALL, fill=theme.TEXT)
            if roomy:
                self.create_text(middle, px(46), text=f"Frame {index + 1}", font=theme.SMALL,
                                 fill=theme.MUTED)
            if step and step.reference_bits is not None:    # Clock only
                bit = step.reference_bits[index]
                self.create_text(middle, px(107), text=f"bit {bit}" if roomy else bit,
                                 font=theme.SMALL, fill=theme.MUTED)
                if index == step.hand:
                    self.create_text(middle, px(126), text="▲ hand" if roomy else "▲",
                                     font=theme.BOLD, fill=theme.ACCENT)


class ReplacementView(ModuleView):
    title = "Page Replacement"
    subtitle = "Run FIFO, LRU, Optimal and Clock on the same reference string."
    required_fields = ("reference_string", "frames")

    # ----- layout -----
    def build_inputs(self):
        self.timer = None    # the waiting "next step" of automatic play
        self.add_heading("Simulation input", 0)
        self.add_field("references", "Reference string", 1, span=2)
        self.add_field("frames", "Number of frames", 2)
        self.add_run_and_reset(3, "Run all four")

    def build_results(self):
        self.tabs = ttk.Notebook(self.results)
        self.tabs.pack(fill="both", expand=True)
        self._build_playback_tab()
        self._build_comparison_tab()

    def _build_playback_tab(self):
        page = ttk.Frame(self.tabs)
        self.tabs.add(page, text="Step by step")
        stage = Card(page)
        stage.pack(fill="x", pady=(0, px(10)))
        chooser = ttk.Frame(stage.body, style="Card.TFrame")
        chooser.pack(fill="x", pady=(0, px(10)))
        ttk.Label(chooser, text="Algorithm:", style="CardBold.TLabel").pack(side="left")
        self.algorithm = tk.StringVar(value="FIFO")
        self.algorithm_buttons = {}
        for name in ALGORITHMS:
            self.algorithm_buttons[name] = ttk.Radiobutton(
                chooser, text=name, value=name, variable=self.algorithm,
                command=self.show_algorithm)
            self.algorithm_buttons[name].pack(side="left", padx=(px(12), 0))
        self.diagram = MemoryDiagram(stage.body)
        self.diagram.pack(fill="x")
        # Two lines are always reserved, so nothing jumps between steps.
        self.reason = tk.Label(stage.body, bg=theme.CARD, font=theme.BOLD, height=2,
                               anchor="nw", justify="left")
        self.reason.pack(fill="x")
        self.reason.bind("<Configure>", lambda event: self.reason.configure(
            wraplength=event.width - px(8)))

        controls = ttk.Frame(stage.body, style="Card.TFrame")
        controls.pack(fill="x", pady=(px(6), 0))
        self.buttons = {}
        for text, command in (("First", lambda: self.go_to(0)),
                              ("Back", lambda: self.go_to(self.playback.position - 1)),
                              ("Play", self.toggle_play),
                              ("Forward", lambda: self.go_to(self.playback.position + 1)),
                              ("Last", lambda: self.go_to(self.playback.result.total))):
            self.buttons[text] = ttk.Button(controls, text=text, command=command, width=8)
            self.buttons[text].pack(side="left", padx=(0, px(6)))
        self.progress = ttk.Label(controls, style="CardMuted.TLabel")
        self.progress.pack(side="left", padx=px(6))

        table = Card(page)
        table.pack(fill="both", expand=True)
        ttk.Button(table.body, text="Save frame table (CSV)",
                   command=lambda: self.ask_save(
                       f"module2_{self.algorithm.get().lower()}_frames.csv",
                       self.frame_table)).pack(side="bottom", anchor="w", pady=(px(8), 0))
        self.frame_table = DataTable(table.body, self._frame_columns(3))
        self.frame_table.pack(fill="both", expand=True)

    def _build_comparison_tab(self):
        page = ttk.Frame(self.tabs)
        self.tabs.add(page, text="Comparison")
        summary = Card(page, "Same references, same number of frames")
        summary.pack(fill="x", pady=(0, px(10)))
        self.comparison = DataTable(summary.body, [
            ("Algorithm", 110), ("Page Faults", 100), ("Page Hits", 100), ("Hit Ratio", 100),
            ("Fault Ratio", 100)], height=4)
        self.comparison.pack(fill="x")
        self.verdict = ttk.Label(summary.body, style="CardBold.TLabel")
        self.verdict.pack(anchor="w", pady=(px(6), 0))

        chart = Card(page)
        chart.pack(fill="both", expand=True)
        row = ttk.Frame(chart.body, style="Card.TFrame")
        row.pack(side="bottom", fill="x", pady=(px(8), 0))
        ttk.Button(row, text="Save chart (PNG)",
                   command=lambda: self.ask_save("module2_chart.png", self.chart)).pack(side="left")
        ttk.Button(row, text="Save comparison (CSV)",
                   command=lambda: self.ask_save("module2_comparison.csv", self.comparison)).pack(
            side="left", padx=px(8))
        self.send_button = ttk.Button(row, text="Use this string in Belady's Anomaly",
                                      command=lambda: self.guard(self.send_string))
        self.send_button.pack(side="left")
        self.chart = ChartPanel(chart.body)
        self.chart.pack(fill="both", expand=True)

    @staticmethod
    def _frame_columns(count):
        return [("Page Reference", 115), *((f"Frame {n}", 70) for n in range(1, count + 1)),
                ("Result", 70), ("Evicted", 70)]

    # ----- input -----
    def set_defaults(self):
        self.put("references", DEFAULT_REFERENCES)
        self.put("frames", 3)

    def apply_file(self, data):
        self.put("references", data["reference_string"])
        self.put("frames", data["frames"])

    # ----- simulation -----
    def simulate(self):
        references = input_data.parse_reference_string(self.get("references"))
        frames = input_data.parse_number(self.get("frames"), "Number of frames", 1,
                                         input_data.MAX_FRAMES)
        self.clear()
        self.results_by_name = compare_algorithms(references, frames)
        self._show_comparison()
        self.show_algorithm()
        self.app.set_status(f"Ran all four algorithms on {len(references)} references with "
                            f"{frames} frame(s).", "success")

    def clear(self):
        self.stop()
        self.results_by_name = {}
        self.playback = None
        self.diagram.show(None)
        for label in (self.reason, self.progress, self.verdict):
            label.configure(text="")
        self.frame_table.clear()
        self.comparison.clear()
        self.chart.clear()
        self._update_buttons()

    def show_algorithm(self):
        """Show the chosen algorithm. Switching keeps the step, for comparing."""
        if not self.results_by_name:
            return    # nothing has been run yet; the choice is remembered
        self.stop()
        result = self.results_by_name[self.algorithm.get()]
        position = self.playback.position if self.playback else result.total
        self.playback = Playback(result)
        self.frame_table.set_columns(self._frame_columns(result.frame_count))
        self.go_to(position)

    # ----- playback -----
    def go_to(self, position):
        self.playback.go_to(position)
        self.diagram.show(self.playback)
        self._show_table()
        self._show_text()
        self._update_buttons()

    def toggle_play(self):
        if self.timer:
            self.stop()
            return
        if self.playback.at_end:
            self.go_to(0)    # pressing Play at the end starts again
        self.buttons["Play"].configure(text="Pause")
        self.timer = self.after(PLAY_DELAY, self._play_next)

    def _play_next(self):
        self.go_to(self.playback.position + 1)
        if self.playback.at_end:
            self.stop()
        else:
            self.timer = self.after(PLAY_DELAY, self._play_next)

    def stop(self):
        if self.timer:
            self.after_cancel(self.timer)
            self.timer = None
        self.buttons["Play"].configure(text="Play")

    on_leave = stop    # opening another screen stops automatic play

    def _show_table(self):
        # Only the rows that changed are added or removed, so long runs stay fast.
        tree, position = self.frame_table.tree, self.playback.position
        shown = tree.get_children()
        if len(shown) > position:
            tree.delete(*shown[position:])
        for step in self.playback.result.steps[len(shown):position]:
            self.frame_table.add(
                (step.page, *("-" if page is None else page for page in step.frames),
                 "Fault" if step.fault else "Hit",
                 "-" if step.evicted is None else step.evicted), "bad" if step.fault else "good")
        rows = tree.get_children()
        if rows:
            tree.see(rows[-1])

    def _show_text(self):
        step, result = self.playback.current_step, self.playback.result
        if step is None:
            self.reason.configure(text="All frames are empty. Press Forward to begin.",
                                  fg=theme.MUTED)
        else:
            self.reason.configure(
                text=f"{'PAGE FAULT' if step.fault else 'PAGE HIT'}: {step.reason}",
                fg=theme.BAD if step.fault else theme.GOOD)
        position = self.playback.position
        faults = sum(past.fault for past in result.steps[:position])
        self.progress.configure(text=f"Step {position} of {result.total}   |   Faults {faults}"
                                     f"   |   Hits {position - faults}")

    def _update_buttons(self):
        can_go_back = self.playback is not None and self.playback.position > 0
        can_go_on = self.playback is not None and not self.playback.at_end
        for name, enabled in (("First", can_go_back), ("Back", can_go_back),
                              ("Play", self.playback is not None),
                              ("Forward", can_go_on), ("Last", can_go_on)):
            self.buttons[name].state(["!disabled" if enabled else "disabled"])

    # ----- comparison -----
    def _show_comparison(self):
        best = best_algorithms(self.results_by_name)
        for name, result in self.results_by_name.items():
            self.comparison.add((name, result.faults, result.hits, f"{result.hit_ratio:.1%}",
                                 f"{result.fault_ratio:.1%}"), "good" if name in best else "")
        self.verdict.configure(text=f"Fewest page faults: {', '.join(best)}")
        self.chart.show(draw_fault_bars, self.results_by_name)

    def send_string(self):
        self.app.send_references("Belady's Anomaly",
                                 input_data.parse_reference_string(self.get("references")))
