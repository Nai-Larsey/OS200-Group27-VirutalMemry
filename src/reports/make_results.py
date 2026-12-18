"""Runs every sample file and writes the tables and charts for the project report.

Run from the project folder:   python -m reports.make_results
Everything goes into reports/results/. Nothing is typed in by hand, so running
it again after a change always gives up-to-date results.
"""
from pathlib import Path

from matplotlib.figure import Figure

from algorithms import ALGORITHMS
from gui.charts import draw_fault_bars, draw_fault_lines
from modules.belady_anomaly import explain, run_experiment
from modules.input_data import load_input_file
from modules.page_replacement import compare_algorithms
from modules.paging_tlb import PagingConfig, PagingSimulator, effective_access_time

PROJECT = Path(__file__).resolve().parent.parent
OUTPUT = Path(__file__).resolve().parent / "results"
SAMPLES = ("normal_test", "large_test", "edge_case", "belady_anomaly")


def table(headings, rows):
    """A Markdown table."""
    lines = [headings, ["---"] * len(headings), *rows]
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in lines) + "\n"


def save_chart(draw, data, path):
    figure = Figure(figsize=(7, 4), layout="constrained")
    draw(figure, data)
    figure.savefig(path, dpi=200)


def module_1(data):
    simulator = PagingSimulator(PagingConfig(
        data["page_size"], data["physical_frames"], data["virtual_pages"], data["tlb_size"],
        data["page_table"]))
    for address in data["addresses"]:
        simulator.translate(address)
    return table(
        ["Addresses", "TLB hits", "TLB misses", "Hit ratio", "Page-table lookups",
         "Page faults", "Effective access time"],
        [[len(simulator.history), simulator.tlb_hits, simulator.tlb_misses,
          f"{simulator.hit_ratio:.1%}", simulator.page_table_lookups, simulator.page_faults,
          f"{effective_access_time(simulator.hit_ratio):.1f} ns"]])


def module_2(data, name):
    results = compare_algorithms(data["reference_string"], data["frames"])
    save_chart(draw_fault_bars, results, OUTPUT / f"{name}_algorithms.png")
    return table(["Algorithm", "Page faults", "Page hits", "Hit ratio", "Fault ratio"],
                 [[key, r.faults, r.hits, f"{r.hit_ratio:.1%}", f"{r.fault_ratio:.1%}"]
                  for key, r in results.items()])


def module_3(data, name):
    experiment = run_experiment(data["reference_string"], data["min_frames"],
                                data["max_frames"], tuple(ALGORITHMS))
    save_chart(draw_fault_lines, experiment, OUTPUT / f"{name}_frames.png")
    counts = experiment.fault_counts
    rows = [[frames, *(counts[key][frames] for key in counts)]
            for frames in experiment.frame_counts]
    notes = "\n".join(f"- {line}" for line in explain(experiment))
    return table(["Frames", *counts], rows) + "\n" + notes + "\n"


def main():
    OUTPUT.mkdir(exist_ok=True)
    parts = ["# Simulation results\n\nCreated by `python -m reports.make_results`. "
             "Do not edit by hand.\n"]
    for name in SAMPLES:
        data = load_input_file(PROJECT / "data" / f"{name}.json")
        parts += [f"## {data['name']}\n\nFile: `data/{name}.json`. {data['description']}\n",
                  f"**Module 1: paging and TLB** (page size {data['page_size']}, "
                  f"{data['physical_frames']} frames, {data['tlb_size']} TLB entries)\n",
                  module_1(data),
                  f"**Module 2: page replacement** ({data['frames']} frames, "
                  f"{len(data['reference_string'])} references)\n",
                  module_2(data, name), f"![Faults per algorithm]({name}_algorithms.png)\n",
                  "**Module 3: page faults against frames**\n",
                  module_3(data, name), f"![Faults against frames]({name}_frames.png)\n"]
    (OUTPUT / "RESULTS.md").write_text("\n".join(parts), encoding="utf-8")
    print(f"Wrote {len(list(OUTPUT.iterdir()))} files to {OUTPUT}")


if __name__ == "__main__":
    main()
