"""
Module name   : gui.charts
Description   : Draws the Matplotlib charts.
Module owner  : <FULL NAME, INDEX NUMBER> (Modules 2 and 3)
Main responsibilities:
    * Bar chart: total page faults of each algorithm (Module 2).
    * Line chart: page faults against number of frames (Module 3).
These functions do not use Tkinter, so reports/make_results.py uses them too.
"""
from matplotlib.ticker import MaxNLocator

from gui import theme


def _prepare_axes(figure, title, x_label, y_label):
    axes = figure.add_subplot()
    axes.set_title(title, loc="left", fontsize=11, fontweight="bold", color=theme.TEXT)
    axes.set_xlabel(x_label, fontsize=9, color=theme.MUTED)
    axes.set_ylabel(y_label, fontsize=9, color=theme.MUTED)
    axes.tick_params(colors=theme.MUTED, labelsize=9, length=0)
    axes.grid(axis="y", color="#e4e8ee", linewidth=0.8)
    axes.set_axisbelow(True)
    axes.spines[["top", "right", "left"]].set_visible(False)
    axes.spines["bottom"].set_color(theme.BORDER)
    axes.yaxis.set_major_locator(MaxNLocator(integer=True))    # faults are whole numbers
    return axes


def draw_fault_bars(figure, results):
    """results: {algorithm name: SimulationResult}"""
    run = next(iter(results.values()))
    axes = _prepare_axes(figure,
                         f"Page faults: {run.frame_count} frames, {run.total} references",
                         "Algorithm", "Total page faults")
    bars = axes.bar(list(results), [result.faults for result in results.values()], width=0.4,
                    color=[theme.ALGORITHM_COLOURS[name] for name in results])
    axes.bar_label(bars, padding=3, fontsize=10, fontweight="bold", color=theme.TEXT)
    axes.margins(y=0.15)


def draw_fault_lines(figure, experiment):
    """One line per algorithm. Every anomaly is circled and labelled."""
    axes = _prepare_axes(figure, "Page faults against number of frames",
                         "Number of frames", "Total page faults")
    # Algorithms often have equal totals. Earlier lines are drawn thicker, so they
    # stay visible around a line that lies exactly on top of them.
    layers = len(experiment.fault_counts)
    for number, (name, counts) in enumerate(experiment.fault_counts.items(), start=1):
        extra = layers - number
        axes.plot(list(counts), list(counts.values()), label=name,
                  linewidth=1.8 + 1.2 * extra, markersize=6.5 + 2.2 * extra,
                  color=theme.ALGORITHM_COLOURS[name], marker=theme.ALGORITHM_MARKERS[name],
                  markeredgecolor="white", markeredgewidth=1.2)

    labels = {}    # point -> texts, because two algorithms may share a point
    for name, anomalies in experiment.anomalies.items():
        for a in anomalies:
            labels.setdefault((a.more_frames, a.faults_after), []).append(
                f"{name}: {a.faults_before} to {a.faults_after}")
            axes.plot([a.fewer_frames, a.more_frames], [a.faults_before, a.faults_after],
                      color=theme.BAD, linewidth=11, alpha=0.22, zorder=1)
    for (frames, faults), texts in labels.items():
        axes.plot(frames, faults, "o", markersize=21, markerfacecolor="none",
                  markeredgecolor=theme.BAD, markeredgewidth=2, gid="anomaly")
        axes.annotate("Anomaly\n" + "\n".join(texts), (frames, faults), xytext=(15, 11),
                      textcoords="offset points", fontsize=9, fontweight="bold",
                      color=theme.BAD)

    axes.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=12))
    axes.margins(x=0.08)
    highest = max(max(counts.values()) for counts in experiment.fault_counts.values())
    axes.set_ylim(0, highest * 1.35 + 1)    # room above for the anomaly label
    if len(experiment.fault_counts) > 1:
        figure.legend(loc="outside lower center", ncols=4, frameon=False, fontsize=9,
                      labelcolor=theme.TEXT)
