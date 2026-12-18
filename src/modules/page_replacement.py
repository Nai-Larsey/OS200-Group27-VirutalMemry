"""
Module name   : modules.page_replacement (Module 2)
Description   : Runs, compares and replays the page replacement algorithms.
Module owner  : <ISAAC EZRA, 224IT02001299>
Main responsibilities:
    * Run all four algorithms on the SAME reference string and frame count.
    * Keep the playback position used to step forwards and backwards.
The algorithms themselves are in the algorithms/ folder.
"""
from algorithms import ALGORITHMS


def compare_algorithms(references, frame_count):
    """Return {algorithm name: SimulationResult} for all four algorithms."""
    return {name: algorithm(references, frame_count)
            for name, algorithm in ALGORITHMS.items()}


def best_algorithms(results):
    """Names of the algorithms with the fewest faults (there may be a tie)."""
    fewest = min(result.faults for result in results.values())
    return [name for name, result in results.items() if result.faults == fewest]


class Playback:
    """A position inside a finished simulation.

    The whole run is calculated once and every step is stored. Moving backwards
    therefore only means showing an earlier step; nothing is recalculated.
    position = number of steps shown (0 = before the first reference).
    """

    def __init__(self, result):
        self.result = result
        self.position = 0

    @property
    def current_step(self):
        return self.result.steps[self.position - 1] if self.position else None

    @property
    def at_end(self):
        return self.position == self.result.total

    def go_to(self, position):
        # Keep the position in range, so no button can run off either end.
        self.position = max(0, min(position, self.result.total))
        return self.position

    def forward(self):
        return self.go_to(self.position + 1)

    def back(self):
        return self.go_to(self.position - 1)
