"""
Module name   : gui.components
Description   : Interface parts that several screens share.
Module owner  : <FULL NAME, INDEX NUMBER> (shared)
Main responsibilities:
    * Cards, number tiles, tables, text panels and chart panels.
    * ModuleView: the layout (inputs on the left, results on the right) and the
      behaviour (files, error messages, saving) that the three modules share.
"""
import csv
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from gui import theme
from gui.theme import px
from modules.input_data import load_input_file

PROJECT = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT / "data"
REPORTS_FOLDER = PROJECT / "reports"


class Card(tk.Frame):
    """A white box with a thin border. Widgets go into `card.body`."""

    def __init__(self, parent, heading=None, padding=12):
        super().__init__(parent, bg=theme.CARD, highlightthickness=1,
                         highlightbackground=theme.BORDER, highlightcolor=theme.BORDER)
        if heading:
            ttk.Label(self, text=heading, style="CardHeading.TLabel").pack(
                anchor="w", padx=px(padding), pady=(px(padding), 0))
        self.body = ttk.Frame(self, style="Card.TFrame")
        self.body.pack(fill="both", expand=True, padx=px(padding),
                       pady=(px(6 if heading else padding), px(padding)))


class AutoScrollbar(ttk.Scrollbar):
    """A scroll bar that hides itself while everything fits. Use it with grid."""

    def set(self, first, last):
        if float(first) <= 0 and float(last) >= 1:
            self.grid_remove()
        else:
            self.grid()
        super().set(first, last)


class TileRow(ttk.Frame):
    """A row of small boxes, each with one number and its label."""

    def __init__(self, parent, labels):
        super().__init__(parent)
        self.values = {}
        for column, label in enumerate(labels):
            self.columnconfigure(column, weight=1)
            tile = Card(self, padding=8)
            tile.grid(row=0, column=column, sticky="nsew", padx=(px(8) if column else 0, 0))
            self.values[label] = ttk.Label(tile.body, text="-", style="CardNumber.TLabel")
            self.values[label].pack(anchor="w")
            ttk.Label(tile.body, text=label, style="CardMuted.TLabel").pack(anchor="w")

    def set(self, values):
        for label, value in values.items():
            self.values[label].configure(text=value)

    def clear(self):
        self.set(dict.fromkeys(self.values, "-"))


class DataTable(ttk.Frame):
    """A table with scroll bars and coloured rows."""
    ROW_COLOURS = {"good": (theme.GOOD_SOFT, theme.GOOD), "bad": (theme.BAD_SOFT, theme.BAD),
                   "warn": (theme.WARN_SOFT, theme.WARN), "muted": (theme.CARD, theme.MUTED),
                   "current": (theme.ACCENT_SOFT, theme.TEXT)}

    def __init__(self, parent, columns, height=3):
        super().__init__(parent, style="Card.TFrame")
        self.tree = ttk.Treeview(self, show="headings", height=height, selectmode="browse")
        down = AutoScrollbar(self, orient="vertical", command=self.tree.yview)
        across = AutoScrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=down.set, xscrollcommand=across.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        down.grid(row=0, column=1, sticky="ns")
        across.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        for tag, (background, text) in self.ROW_COLOURS.items():
            self.tree.tag_configure(tag, background=background, foreground=text)
        self.set_columns(columns)

    def set_columns(self, columns):
        """columns: (heading, width) pairs. Add "w" as a third value to align left."""
        self.clear()
        self.headings = [column[0] for column in columns]
        self.tree.configure(columns=self.headings)
        for heading, width, *anchor in columns:
            anchor = anchor[0] if anchor else "center"
            self.tree.heading(heading, text=heading, anchor=anchor)
            self.tree.column(heading, width=px(width), minwidth=px(width), anchor=anchor)

    def add(self, values, tag=""):
        return self.tree.insert("", "end", values=values, tags=(tag,))

    def clear(self):
        self.tree.delete(*self.tree.get_children())

    def rows(self):
        """Every row as a tuple of text, exactly as shown."""
        return [tuple(map(str, self.tree.item(item, "values"))) for item in self.tree.get_children()]

    def is_empty(self):
        return not self.tree.get_children()

    def save(self, path):
        """Write the table to a CSV file that Excel can open."""
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(self.headings)
            writer.writerows(self.rows())


class TextPanel(ttk.Frame):
    """Read-only text that wraps. Each line can have a style."""

    def __init__(self, parent, height=3):
        super().__init__(parent, style="Card.TFrame")
        self.text = tk.Text(self, height=height, width=20, wrap="word", font=theme.BODY,
                            bg=theme.CARD, fg=theme.TEXT, relief="flat", bd=0, cursor="arrow",
                            highlightthickness=0, spacing3=px(5), state="disabled")
        bar = AutoScrollbar(self, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=bar.set)
        self.text.grid(row=0, column=0, sticky="nsew")
        bar.grid(row=0, column=1, sticky="ns")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.text.tag_configure("bold", font=theme.BOLD)
        self.text.tag_configure("heading", font=theme.HEADING, spacing1=px(8))
        self.text.tag_configure("muted", foreground=theme.MUTED)
        self.text.tag_configure("good", foreground=theme.GOOD, font=theme.BOLD)
        self.text.tag_configure("bad", foreground=theme.BAD, font=theme.BOLD)

    def show(self, lines, follow=False):
        """lines: strings or (string, style) pairs. follow = scroll to the end."""
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for number, line in enumerate(lines):
            line, style = line if isinstance(line, tuple) else (line, "")
            self.text.insert("end", ("\n" if number else "") + line, style)
        self.text.configure(state="disabled")
        self.text.see("end" if follow else "1.0")

    def content(self):
        return self.text.get("1.0", "end").strip()


class ChartPanel(ttk.Frame):
    """Shows one Matplotlib chart, drawn by a function from gui/charts.py."""

    def __init__(self, parent):
        super().__init__(parent, style="Card.TFrame")
        self.figure = Figure(figsize=(4, 2.4), dpi=96, facecolor=theme.CARD,
                             layout="constrained")
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def show(self, draw, data):
        self.figure.clear()
        draw(self.figure, data)
        self.canvas.draw_idle()

    def clear(self):
        self.figure.clear()
        self.canvas.draw_idle()

    def is_empty(self):
        return not self.figure.axes

    def save(self, path):
        self.figure.savefig(path, dpi=200)


class ModuleView(ttk.Frame):
    """The common base of the three module screens.

    A subclass sets title, subtitle and required_fields, and provides
    build_inputs, build_results, set_defaults, apply_file, simulate and clear.
    """
    title = subtitle = ""
    required_fields = ()
    NO_FILE = "No file loaded. You can also type the values below."

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.fields = {}     # name -> tk.StringVar
        self.entries = {}    # name -> the entry box
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        panel = Card(self)
        panel.grid(row=0, column=0, sticky="ns", padx=(0, px(12)))
        self._build_file_section(panel.body)
        self.inputs = ttk.Frame(panel.body, style="Card.TFrame")
        self.inputs.pack(fill="x", pady=(px(8), 0))
        self.inputs.columnconfigure((0, 1), weight=1, uniform="field")
        self.build_inputs()
        self.error = ttk.Label(panel.body, style="CardError.TLabel", wraplength=px(260))
        self.error.pack(fill="x", pady=(px(8), 0))

        self.results = ttk.Frame(self)
        self.results.grid(row=0, column=1, sticky="nsew")
        self.build_results()
        self.set_defaults()
        self.clear()

    # ----- input panel -----
    def _build_file_section(self, parent):
        ttk.Label(parent, text="Input file (CSV or JSON)", style="CardHeading.TLabel").pack(
            anchor="w")
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=(px(6), px(4)))
        ttk.Button(row, text="Browse...", command=self.browse).pack(side="left")
        samples = ttk.Menubutton(row, text="Sample files")
        menu = tk.Menu(samples, tearoff=False, font=theme.BODY)
        # The list is read from the data folder, so new files appear by themselves.
        for path in [*sorted(DATA_FOLDER.glob("*.json")),
                     *sorted((DATA_FOLDER / "csv_samples").glob("*.csv"))]:
            menu.add_command(label=path.name, command=lambda p=path: self.load_file(p))
        samples.configure(menu=menu)
        samples.pack(side="left", padx=px(8))
        self.file_label = ttk.Label(parent, text=self.NO_FILE, style="CardMuted.TLabel",
                                    wraplength=px(260))
        self.file_label.pack(anchor="w")

    def add_heading(self, text, row):
        ttk.Label(self.inputs, text=text, style="CardHeading.TLabel").grid(
            row=row, column=0, columnspan=2, sticky="w", pady=(px(8), 0))

    def add_field(self, name, label, row, column=0, span=1):
        frame = ttk.Frame(self.inputs, style="Card.TFrame")
        frame.grid(row=row, column=column, columnspan=span, sticky="ew",
                   padx=(px(8) if column else 0, 0), pady=(px(6), 0))
        ttk.Label(frame, text=label, style="CardMuted.TLabel").pack(anchor="w")
        self.fields[name] = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=self.fields[name], width=16, font=theme.BODY)
        entry.pack(fill="x")
        entry.bind("<Return>", lambda event: self.run())    # Enter runs the simulation
        self.entries[name] = entry

    def add_run_and_reset(self, row, run_text):
        frame = ttk.Frame(self.inputs, style="Card.TFrame")
        frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(px(10), 0))
        self.run_button = ttk.Button(frame, text=run_text, style="Primary.TButton",
                                     command=self.run)
        self.run_button.pack(side="left")
        self.reset_button = ttk.Button(frame, text="Reset", command=self.reset)
        self.reset_button.pack(side="left", padx=px(8))

    def get(self, name):
        return self.fields[name].get()

    def put(self, name, value):
        if isinstance(value, (list, tuple)):
            value = ", ".join(map(str, value))
        self.fields[name].set(str(value))

    # ----- actions -----
    def guard(self, action, *arguments):
        """Run an action. If the input is wrong, explain it instead of crashing."""
        self.error.configure(text="")
        try:
            action(*arguments)
            return True
        except ValueError as error:
            self.error.configure(text=str(error))
            self.app.set_status(str(error), "error")
            return False

    def run(self):
        return self.guard(self.simulate)

    def reset(self):
        self.clear()
        self.set_defaults()
        self.error.configure(text="")
        self.file_label.configure(text=self.NO_FILE)
        self.app.set_status("Reset. Enter new values and run again.")

    def browse(self):
        path = filedialog.askopenfilename(
            parent=self, title="Choose an input file", initialdir=DATA_FOLDER,
            filetypes=[("Input files", "*.json *.csv"), ("All files", "*.*")])
        if path:
            self.load_file(path)

    def load_file(self, path):
        return self.guard(self._load_file, Path(path))

    def _load_file(self, path):
        data = load_input_file(path, self.required_fields)
        self.clear()    # old results must not be shown beside new input
        self.apply_file(data)
        self.file_label.configure(text=f"{path.name}: {data['name']}")
        self.app.set_status(f"Loaded {path.name}. Check the values, then run.", "success")

    def receive_references(self, references):
        """Take over a reference string from another module."""
        self.clear()
        self.put("references", references)
        self.file_label.configure(text="Reference string received from another module.")

    def ask_save(self, filename, source):
        """Ask where to save a DataTable or a ChartPanel, then save it."""
        if source.is_empty():
            self.app.set_status("There is nothing to save yet. Run the simulation first.", "error")
            return
        extension = Path(filename).suffix
        path = filedialog.asksaveasfilename(
            parent=self, initialdir=REPORTS_FOLDER, initialfile=filename,
            defaultextension=extension, filetypes=[(extension[1:].upper(), "*" + extension)])
        if path:
            self.guard(self._save, source, path)

    def _save(self, source, path):
        try:
            source.save(path)
        except OSError as error:
            raise ValueError(f"The file could not be saved ({error.strerror}).") from None
        self.app.set_status(f"Saved {path}", "success")
