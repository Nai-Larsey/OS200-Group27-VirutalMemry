"""
Module name   : gui.belady_view (screen of Module 3)
Description   : Shows page faults against frames and detects Belady's Anomaly.
Module owner  : <ERNEST ABOAGYE, 224IT02001287>
Main responsibilities:
    * Read the reference string and the range of frame counts.
    * Show the results table, the line chart and the explanation.
"""
import tkinter as tk
from tkinter import ttk

from algorithms import ALGORITHMS
from gui import theme
from gui.charts import draw_fault_lines
from gui.components import Card, ChartPanel, DataTable, ModuleView, TextPanel
from gui.theme import px
from modules import input_data
from modules.belady_anomaly import explain, run_experiment

DEFAULT_REFERENCES = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]


class BeladyView(ModuleView):
    title = "Belady's Anomaly"
    subtitle = "Does more memory always mean fewer page faults? Test it here."
    required_fields = ("reference_string",)

    # ----- layout -----
    def build_inputs(self):
        self.add_heading("Experiment input", 0)
        self.add_field("references", "Reference string", 1, span=2)
        self.add_field("min_frames", "Lowest number of frames", 2, 0)
        self.add_field("max_frames", "Highest number", 2, 1)
        ttk.Label(self.inputs, text="Compare FIFO with", style="CardMuted.TLabel").grid(
            row=3, column=0, sticky="w", pady=(px(8), 0))
        boxes = ttk.Frame(self.inputs, style="Card.TFrame")
        boxes.grid(row=4, column=0, columnspan=2, sticky="w")
        self.compare = {}
        for name in ALGORITHMS:
            if name != "FIFO":    # FIFO always runs: the experiment is about FIFO
                self.compare[name] = tk.BooleanVar()
                ttk.Checkbutton(boxes, text=name, variable=self.compare[name]).pack(
                    side="left", padx=(0, px(10)))
        self.add_run_and_reset(5, "Run experiment")

    def build_results(self):
        self.results.columnconfigure(0, weight=5, uniform="area")
        self.results.columnconfigure(1, weight=4, uniform="area")
        self.results.rowconfigure(1, weight=1)
        self.banner = tk.Label(self.results, font=theme.HEADING, anchor="w", padx=px(14),
                               pady=px(10))
        self.banner.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, px(10)))

        chart = Card(self.results)
        chart.grid(row=1, column=0, sticky="nsew", padx=(0, px(10)), pady=(0, px(10)))
        self.chart = ChartPanel(chart.body)
        self.chart.pack(fill="both", expand=True)
        table = Card(self.results, "Total page faults")
        table.grid(row=1, column=1, sticky="nsew", pady=(0, px(10)))
        self.table = DataTable(table.body, self._columns(["FIFO"]))
        self.table.pack(fill="both", expand=True)

        bottom = Card(self.results, "Explanation")
        bottom.grid(row=2, column=0, columnspan=2, sticky="nsew")
        row = ttk.Frame(bottom.body, style="Card.TFrame")
        row.pack(side="bottom", fill="x", pady=(px(8), 0))
        ttk.Button(row, text="Save chart (PNG)",
                   command=lambda: self.ask_save("module3_chart.png", self.chart)).pack(side="left")
        ttk.Button(row, text="Save results (CSV)",
                   command=lambda: self.ask_save("module3_results.csv", self.table)).pack(
            side="left", padx=px(8))
        self.explanation = TextPanel(bottom.body, height=7)
        self.explanation.pack(fill="both", expand=True)

    @staticmethod
    def _columns(names):
        return [("Frames", 62), ("FIFO", 55), ("Change", 66),
                *((name, 62) for name in names if name != "FIFO")]

    # ----- input -----
    def set_defaults(self):
        self.put("references", DEFAULT_REFERENCES)
        self.put("min_frames", 3)
        self.put("max_frames", 6)
        for name, variable in self.compare.items():
            variable.set(name != "Clock")

    def apply_file(self, data):
        lowest = data.get("min_frames", 1)
        self.put("references", data["reference_string"])
        self.put("min_frames", lowest)
        self.put("max_frames", data.get("max_frames", max(7, lowest)))

    # ----- simulation -----
    def simulate(self):
        references = input_data.parse_reference_string(self.get("references"))
        limit = input_data.MAX_FRAMES
        low = input_data.parse_number(self.get("min_frames"), "Lowest number of frames", 1, limit)
        high = input_data.parse_number(self.get("max_frames"), "Highest number of frames", 1, limit)
        names = ["FIFO"] + [name for name, chosen in self.compare.items() if chosen.get()]
        experiment = run_experiment(references, low, high, names)
        self._show_table(experiment)
        self._show_verdict(experiment)
        self.chart.show(draw_fault_lines, experiment)
        self.app.set_status(f"Ran {', '.join(names)} with {low} to {high} frames on "
                            f"{len(references)} references.", "success")

    def clear(self):
        self.table.clear()
        self.chart.clear()
        self.explanation.show([])
        self.banner.configure(text="Press Run experiment to begin.", bg=theme.CARD,
                              fg=theme.MUTED)

    # ----- showing results -----
    def _show_table(self, experiment):
        counts = experiment.fault_counts
        anomalies = {anomaly.more_frames for anomaly in experiment.anomalies["FIFO"]}
        self.table.set_columns(self._columns(counts))
        previous = None
        for frames in experiment.frame_counts:
            faults = counts["FIFO"][frames]
            if previous is None:
                change = "-"
            elif faults == previous:
                change = "0"
            else:
                change = f"{faults - previous:+d}"    # the + shows the sign of a rise
            others = [counts[name][frames] for name in counts if name != "FIFO"]
            self.table.add((frames, faults, change, *others),
                           "bad" if frames in anomalies else "")
            previous = faults

    def _show_verdict(self, experiment):
        affected = [name for name, found in experiment.anomalies.items() if found]
        if affected:
            self.banner.configure(text=f"Belady's Anomaly detected: {', '.join(affected)}",
                                  bg=theme.BAD_SOFT, fg=theme.BAD)
        else:
            self.banner.configure(text="No Belady's Anomaly in this range of frames",
                                  bg=theme.GOOD_SOFT, fg=theme.GOOD)
        self.explanation.show([(line, "bad") if "OCCURRED" in line else line
                               for line in explain(experiment)])
