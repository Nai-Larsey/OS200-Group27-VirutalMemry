"""
Module name   : gui.paging_view (screen of Module 1)
Description   : Shows paging address translation with a TLB.
Module owner  : <EMMANUEL NAI LARSEY, 224IT02001290>
Main responsibilities:
    * Read the settings and addresses and pass them to modules.paging_tlb.
    * Draw the translation path and explain it step by step.
    * Show the page table, the TLB, the totals and the history.
"""
import tkinter as tk
from tkinter import ttk

from gui import theme
from gui.components import Card, DataTable, ModuleView, TextPanel, TileRow
from gui.theme import px
from modules import input_data
from modules.paging_tlb import (MEMORY_TIME_NS, TLB_TIME_NS, PagingConfig, PagingSimulator,
                                effective_access_time, generate_page_table, page_references)

DEFAULTS = {"page_size": 1024, "frame_count": 8, "memory_size": 8192, "virtual_pages": 8,
            "tlb_size": 2, "page_table": "0:2, 1:4, 3:0", "addresses": "1030"}

# The boxes of the diagram, in order. modules.paging_tlb uses the same names.
STAGES = ("address", "split", "tlb", "table", "frame", "physical")


class TranslationDiagram(tk.Canvas):
    """Virtual address -> page + offset -> TLB -> page table -> frame -> physical."""
    COLOURS = {"normal": (theme.ACCENT_SOFT, theme.ACCENT), "good": (theme.GOOD_SOFT, theme.GOOD),
               "warn": (theme.WARN_SOFT, theme.WARN), "bad": (theme.BAD_SOFT, theme.BAD),
               "skipped": (theme.BACKGROUND, theme.MUTED)}

    def __init__(self, parent):
        super().__init__(parent, height=px(172), bg=theme.CARD, highlightthickness=0)
        self.record = None
        self.reached = -1    # index of the last stage to light up
        self.bind("<Configure>", lambda event: self.redraw())

    def show(self, record, stage=None):
        self.record = record
        self.reached = STAGES.index(stage) if record else -1
        self.redraw()

    def _values(self):
        """(text, colour name) for each of the six boxes."""
        r = self.record
        if r is None:
            return [("", "normal")] * 6
        if r.tlb_hit:
            tlb, table = ("HIT", "good"), ("not needed", "skipped")
        elif r.page_fault:
            tlb, table = ("MISS", "warn"), ("PAGE FAULT", "bad")
        else:
            tlb, table = ("MISS", "warn"), ("valid bit 1", "good")
        shown = lambda value: "none" if value is None else value
        return [(r.virtual_address, "normal"), (f"{r.page} + {r.offset}", "normal"), tlb, table,
                (shown(r.frame), "normal"), (shown(r.physical_address), "normal")]

    def redraw(self):
        self.delete("all")
        titles = ("Virtual address", "Page + offset", "TLB", "Page table", "Frame number",
                  "Physical address")
        gap, top, bottom = px(22), px(50), px(110)
        box = (self.winfo_width() - px(8) - 5 * gap) / 6
        left = [px(4) + i * (box + gap) for i in range(6)]
        centre = [x + box / 2 for x in left]
        hit = self.record is not None and self.record.tlb_hit

        for i, (title, (value, kind)) in enumerate(zip(titles, self._values())):
            lit = i <= self.reached
            fill, line = self.COLOURS[kind] if lit else (theme.BACKGROUND, theme.BORDER)
            self.create_rectangle(left[i], top, left[i] + box, bottom, fill=fill, outline=line,
                                  width=px(2) if lit and kind != "skipped" else 1)
            self.create_text(centre[i], top + px(17), text=title, font=theme.SMALL,
                             fill=theme.TEXT if lit else theme.MUTED)
            if lit:
                self.create_text(centre[i], top + px(40), text=value, font=theme.BOLD, fill=line)

        middle = (top + bottom) / 2
        for i in range(5):
            # After a TLB hit the two arrows around the page table are not used.
            used = i < self.reached and not (hit and i in (2, 3))
            self._arrow([left[i] + box, middle, left[i + 1], middle], used, theme.ACCENT)

        # The shortcut over the page table, used after a TLB hit.
        used = hit and self.reached >= 4
        self._arrow([centre[2], top, centre[2], px(25), centre[4], px(25), centre[4], top],
                    used, theme.GOOD)
        self.create_text(centre[3], px(12), text="TLB hit: skip the page table",
                         font=theme.SMALL, fill=theme.GOOD if used else theme.MUTED)

        # The offset goes straight to the physical address.
        used = self.reached >= 5
        low = px(136)
        self._arrow([centre[1], bottom, centre[1], low, centre[5], low, centre[5], bottom],
                    used, theme.ACCENT)
        self.create_text(centre[3], low + px(14), text="the offset is copied unchanged",
                         font=theme.SMALL, fill=theme.TEXT if used else theme.MUTED)

    def _arrow(self, points, used, colour):
        self.create_line(*points, arrow="last", width=px(2) if used else 1,
                         fill=colour if used else theme.DISABLED)


class PagingView(ModuleView):
    title = "Paging & TLB"
    subtitle = "Translate virtual addresses to physical addresses, one step at a time."
    required_fields = ("addresses", "page_size")

    # ----- layout -----
    def build_inputs(self):
        self.add_heading("Memory settings", 0)
        self.add_field("page_size", "Page size (bytes)", 1, 0)
        self.add_field("frame_count", "Physical frames", 1, 1)
        self.add_field("memory_size", "Physical memory (bytes)", 2, 0)
        self.add_field("virtual_pages", "Virtual pages", 2, 1)
        self.add_field("tlb_size", "TLB entries", 3, 0)
        ttk.Button(self.inputs, text="Random table", command=self.randomise).grid(
            row=3, column=1, sticky="sew", padx=(px(8), 0))
        self.add_field("page_table", "Pages in memory at start (page:frame)", 4, span=2)
        self.load_on_fault = tk.BooleanVar()
        ttk.Checkbutton(self.inputs, text="Load the page after a page fault",
                        variable=self.load_on_fault).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=(px(6), 0))
        self.add_heading("Virtual address", 6)
        self.add_field("addresses", "One or more, decimal or hexadecimal (0x406)", 7, span=2)
        self.add_run_and_reset(8, "Translate")

        # Memory size = page size x frames, so typing one updates the other.
        self.entries["page_size"].bind("<KeyRelease>", self._update_memory_size)
        self.entries["frame_count"].bind("<KeyRelease>", self._update_memory_size)
        self.entries["memory_size"].bind("<KeyRelease>", self._update_frame_count)

    def build_results(self):
        self.tiles = TileRow(self.results, ["TLB hits", "TLB misses", "Hit ratio", "Miss ratio",
                                            "Page-table lookups", "Page faults"])
        self.tiles.pack(fill="x", pady=(0, px(10)))
        self.tabs = ttk.Notebook(self.results)
        self.tabs.pack(fill="both", expand=True)
        self._build_translation_tab()
        self._build_history_tab()

    def _build_translation_tab(self):
        page = ttk.Frame(self.tabs)
        self.tabs.add(page, text="Translation")
        for column, weight in enumerate((3, 2, 3)):
            page.columnconfigure(column, weight=weight, uniform="area")
        page.rowconfigure(1, weight=1)

        path = Card(page)
        path.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, px(10)))
        self.diagram = TranslationDiagram(path.body)
        self.diagram.pack(fill="x")
        controls = ttk.Frame(path.body, style="Card.TFrame")
        controls.pack(fill="x", pady=(px(6), 0))
        self.back_button = ttk.Button(controls, text="Previous step",
                                      command=lambda: self.move(-1))
        self.back_button.pack(side="left")
        self.next_button = ttk.Button(controls, text="Next step", command=lambda: self.move(1))
        self.next_button.pack(side="left", padx=px(8))
        self.progress = ttk.Label(controls, style="CardMuted.TLabel")
        self.progress.pack(side="left")

        steps = Card(page, "What happened")
        steps.grid(row=1, column=0, sticky="nsew")
        self.steps = TextPanel(steps.body)
        self.steps.pack(fill="both", expand=True)
        tlb = Card(page, "TLB (LRU)")
        tlb.grid(row=1, column=1, sticky="nsew", padx=px(10))
        ttk.Label(tlb.body, text="The top row leaves first.", style="CardMuted.TLabel").pack(
            side="bottom", anchor="w", pady=(px(4), 0))
        self.tlb_table = DataTable(tlb.body, [("Page", 50), ("Frame", 50)])
        self.tlb_table.pack(fill="both", expand=True)
        table = Card(page, "Page table")
        table.grid(row=1, column=2, sticky="nsew")
        self.page_table = DataTable(table.body, [("Page Number", 92), ("Frame Number", 102),
                                                 ("Valid Bit", 66)])
        self.page_table.pack(fill="both", expand=True)

    def _build_history_tab(self):
        card = Card(self.tabs)
        self.tabs.add(card, text="History")
        ttk.Label(card.body, text="Click a row to replay that translation step by step.",
                  style="CardMuted.TLabel").pack(anchor="w", pady=(0, px(6)))
        buttons = ttk.Frame(card.body, style="Card.TFrame")
        buttons.pack(side="bottom", fill="x")
        ttk.Button(buttons, text="Save history (CSV)",
                   command=lambda: self.ask_save("module1_history.csv", self.history)).pack(
            side="left")
        self.send_button = ttk.Button(buttons, text="Use these pages in Page Replacement",
                                      command=lambda: self.guard(self.send_pages))
        self.send_button.pack(side="left", padx=px(8))
        self.average = ttk.Label(card.body, style="Card.TLabel")
        self.average.pack(side="bottom", anchor="w", pady=px(8))
        self.history = DataTable(card.body, [
            ("#", 40), ("Virtual address", 110), ("Page", 55), ("Offset", 65), ("Result", 165),
            ("Frame", 55), ("Physical address", 120), ("Left the TLB", 95)])
        self.history.pack(fill="both", expand=True)
        self.history.tree.bind("<<TreeviewSelect>>", self._replay_selected)

    # ----- input -----
    def _number_or_zero(self, name):
        text = self.get(name).strip()
        return int(text) if text.isascii() and text.isdigit() else 0

    def _update_memory_size(self, event=None):
        size = self._number_or_zero("page_size") * self._number_or_zero("frame_count")
        if size:
            self.put("memory_size", size)

    def _update_frame_count(self, event=None):
        page_size, memory = self._number_or_zero("page_size"), self._number_or_zero("memory_size")
        if page_size and memory and memory % page_size == 0:
            self.put("frame_count", memory // page_size)

    def set_defaults(self):
        for name, value in DEFAULTS.items():
            self.put(name, value)
        self.load_on_fault.set(True)

    def apply_file(self, data):
        size, table = data["page_size"], data.get("page_table", {})
        # A value missing from the file gets a sensible size that fits the data.
        if "physical_frames" in data:
            frames = data["physical_frames"]
        elif "physical_memory_size" in data:
            frames = max(1, data["physical_memory_size"] // size)
        else:
            frames = max([8] + [frame + 1 for frame in table.values()])
        largest_page = max(page_references(data["addresses"], size) + list(table))
        self.put("page_size", size)
        self.put("frame_count", frames)
        self.put("memory_size", data.get("physical_memory_size", size * frames))
        self.put("virtual_pages", data.get("virtual_pages", largest_page + 1))
        self.put("tlb_size", data.get("tlb_size", 4))
        self.put("page_table", input_data.format_page_table(table))
        self.put("addresses", data["addresses"])

    def read_config(self, page_table):
        number = lambda name, label: input_data.parse_number(self.get(name), label)
        return PagingConfig(
            page_size=number("page_size", "Page size"),
            frame_count=number("frame_count", "Physical frames"),
            virtual_pages=number("virtual_pages", "Virtual pages"),
            tlb_size=number("tlb_size", "TLB entries"),
            memory_size=number("memory_size", "Physical memory"),
            page_table=page_table, load_on_fault=self.load_on_fault.get())

    def randomise(self):
        self.guard(self._randomise)

    def _randomise(self):
        config = self.read_config(page_table={})
        table = generate_page_table(config.virtual_pages, config.frame_count)
        self.put("page_table", input_data.format_page_table(table))
        self.app.set_status("New random page table. The next translation starts a new simulation.")

    # ----- simulation -----
    def simulate(self):
        config = self.read_config(input_data.parse_page_table(self.get("page_table")))
        addresses = input_data.parse_addresses(self.get("addresses"))
        # The TLB and the totals are kept between runs, unless a setting changed.
        is_new = self.simulator is None or self.simulator.config != config
        simulator = PagingSimulator(config) if is_new else self.simulator
        for address in addresses:
            simulator.check_address(address)    # check them all before changing anything
        if is_new:
            self.clear()
            self.simulator = simulator
        for address in addresses:
            self._add_to_history(simulator.translate(address))
        self._show_totals()
        last = simulator.history[-1]
        self.show_record(last)
        self.app.set_status(f"Translated {len(addresses)} address(es). "
                            f"Last one: {last.virtual_address}, {last.outcome}.", "success")

    def clear(self):
        self.simulator = None
        self.record = None
        self.event_index = 0
        self.tiles.clear()
        for table in (self.history, self.tlb_table, self.page_table):
            table.clear()
        self.average.configure(text="")
        self.progress.configure(text="")
        self.diagram.show(None)
        self.steps.show([("Press Translate to see every step here.", "muted")])
        self._update_buttons()

    # ----- showing results -----
    def _add_to_history(self, record):
        shown = lambda value: "-" if value is None else value
        colour = "good" if record.tlb_hit else "bad" if record.page_fault else "warn"
        self.history.add((len(self.simulator.history), record.virtual_address, record.page,
                          record.offset, record.outcome, shown(record.frame),
                          shown(record.physical_address), shown(record.tlb_evicted)), colour)

    def _show_totals(self):
        s = self.simulator
        self.tiles.set({"TLB hits": s.tlb_hits, "TLB misses": s.tlb_misses,
                        "Hit ratio": f"{s.hit_ratio:.1%}", "Miss ratio": f"{s.miss_ratio:.1%}",
                        "Page-table lookups": s.page_table_lookups, "Page faults": s.page_faults})
        self.average.configure(
            text=f"Effective access time: {effective_access_time(s.hit_ratio):.1f} ns  "
                 f"(TLB {TLB_TIME_NS} ns, memory {MEMORY_TIME_NS} ns, page faults not counted)")

    def show_record(self, record, event_index=None):
        """Show one translation. Without event_index, show all of its steps."""
        self.record = record
        self.event_index = len(record.events) - 1 if event_index is None else event_index
        # The TLB and page table are shown as they were after this translation.
        self.tlb_table.clear()
        for page, frame in record.tlb_after:
            self.tlb_table.add((page, frame), "current" if page == record.page else "")
        self.page_table.clear()
        for page, frame, valid in self.simulator.page_table_rows(record.page_table_after):
            colour = "current" if page == record.page else "" if valid else "muted"
            item = self.page_table.add((page, "-" if frame is None else frame, valid), colour)
            if page == record.page:
                self.page_table.tree.see(item)
        self._show_event()

    def _show_event(self):
        events = self.record.events[:self.event_index + 1]
        lines = [f"{number}. {text}" for number, (_, text) in enumerate(events, start=1)]
        self.steps.show(lines[:-1] + [(lines[-1], "bold")], follow=True)
        self.diagram.show(self.record, events[-1][0])
        self.progress.configure(text=f"Address {self.record.virtual_address}: step "
                                     f"{self.event_index + 1} of {len(self.record.events)}")
        self._update_buttons()

    def move(self, change):
        self.event_index += change
        self._show_event()

    def _update_buttons(self):
        last = len(self.record.events) - 1 if self.record else 0
        self.back_button.state(["!disabled" if self.event_index > 0 else "disabled"])
        self.next_button.state(["!disabled" if self.event_index < last else "disabled"])

    def _replay_selected(self, event):
        chosen = self.history.tree.selection()
        if chosen:
            row = self.history.tree.index(chosen[0])
            self.show_record(self.simulator.history[row], event_index=0)
            self.tabs.select(0)

    def send_pages(self):
        if self.simulator is None:
            raise ValueError("Translate some addresses first.")
        addresses = [record.virtual_address for record in self.simulator.history]
        self.app.send_references("Page Replacement", page_references(
            addresses, self.simulator.config.page_size))
