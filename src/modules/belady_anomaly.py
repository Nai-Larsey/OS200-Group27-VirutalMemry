"""
Module name   : modules.belady_anomaly (Module 3)
Description   : Page faults against number of frames, and Belady's Anomaly.
Module owner  : <ERNEST ABOAGYE, 224IT02001287>
Main responsibilities:
    * Run an algorithm separately for every frame count in a range.
    * Detect every place where MORE frames gave MORE page faults.
    * Explain the outcome in words.
"""
from dataclasses import dataclass

from algorithms import ALGORITHMS


@dataclass(frozen=True)
class Anomaly:
    """Going from `fewer_frames` to `more_frames` increased the faults."""
    fewer_frames: int
    more_frames: int
    faults_before: int
    faults_after: int


@dataclass
class Experiment:
    """fault_counts looks like {"FIFO": {3: 9, 4: 10}, "LRU": {...}}."""
    references: list
    frame_counts: list
    fault_counts: dict
    anomalies: dict    # for example {"FIFO": [Anomaly(...)], "LRU": []}


def faults_by_frames(algorithm_name, references, min_frames, max_frames):
    """Run one algorithm once per frame count and return {frames: faults}."""
    if min_frames > max_frames:
        raise ValueError("The lowest number of frames cannot be larger than the highest.")
    algorithm = ALGORITHMS[algorithm_name]
    # The + 1 is needed because range() stops one before its end value.
    return {count: algorithm(references, count).faults
            for count in range(min_frames, max_frames + 1)}


def find_anomalies(fault_counts):
    """Compare each frame count with the next larger one.

    Only a RISE in faults counts; equal faults are not an anomaly. Checking
    neighbours is enough: if a larger frame count has more faults, the number
    must have risen between two neighbours somewhere on the way.
    """
    frames = sorted(fault_counts)
    return [Anomaly(fewer, more, fault_counts[fewer], fault_counts[more])
            for fewer, more in zip(frames, frames[1:])
            if fault_counts[more] > fault_counts[fewer]]


def run_experiment(references, min_frames, max_frames, algorithm_names=("FIFO",)):
    """Run the chosen algorithms over the whole range of frame counts."""
    fault_counts = {name: faults_by_frames(name, references, min_frames, max_frames)
                    for name in algorithm_names}
    anomalies = {name: find_anomalies(counts) for name, counts in fault_counts.items()}
    return Experiment(list(references), list(range(min_frames, max_frames + 1)),
                      fault_counts, anomalies)


def explain(experiment):
    """Describe the result in plain language, using only calculated values."""
    lines = []
    first, last = experiment.frame_counts[0], experiment.frame_counts[-1]
    for name, found in experiment.anomalies.items():
        if found:
            rises = "; ".join(f"{a.fewer_frames} to {a.more_frames} frames: "
                              f"{a.faults_before} to {a.faults_after} faults" for a in found)
            lines.append(f"{name}: Belady's Anomaly OCCURRED ({rises}).")
        elif first == last:
            lines.append(f"{name}: only one frame count was tested, so there is "
                         "nothing to compare.")
        else:
            lines.append(f"{name}: no anomaly from {first} to {last} frames.")

    if experiment.anomalies.get("FIFO"):
        lines.append("Why: FIFO evicts by loading order and ignores use. With more frames "
                     "the loading order changes, so a page can leave just before it is needed.")
    elif "FIFO" in experiment.anomalies and first != last:
        lines.append("FIFO can show the anomaly, but not on every reference string.")
    if experiment.anomalies.get("Clock"):
        lines.append("Clock can show the anomaly too, because it is FIFO with a second chance.")
    if {"LRU", "Optimal"} & set(experiment.anomalies):
        lines.append("LRU and Optimal can never show it. They are stack algorithms: the pages "
                     "they hold with n frames are always among those they hold with n + 1.")
    return lines
