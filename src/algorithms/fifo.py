"""
Module name   : algorithms.fifo
Description   : First-In, First-Out page replacement.
Module owner  : <FULL NAME, INDEX NUMBER> (Module 2)
Main responsibilities:
    * Evict the page that was LOADED longest ago, however often it is used.
"""
from collections import deque

from algorithms.base import ReplacementPolicy, run_policy


class FifoPolicy(ReplacementPolicy):
    name = "FIFO"

    def __init__(self, references, frame_count):
        super().__init__(references, frame_count)
        self.queue = deque()    # (frame index, step it was loaded), oldest first

    def on_load(self, index, position):
        self.queue.append((index, position))

    # There is no on_hit here: FIFO ignores hits. That is its weakness, and it
    # is the reason FIFO can show Belady's Anomaly.

    def choose_victim(self, frames, position):
        index, loaded_at = self.queue.popleft()
        return index, f"it was loaded first (at step {loaded_at + 1})."


def fifo(references, frame_count):
    return run_policy(FifoPolicy, references, frame_count)
