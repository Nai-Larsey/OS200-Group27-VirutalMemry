"""
Module name   : algorithms.lru
Description   : Least Recently Used page replacement.
Module owner  : <FULL NAME, INDEX NUMBER> (Module 2)
Main responsibilities:
    * Evict the page whose LAST USE is furthest in the past.
"""
from algorithms.base import ReplacementPolicy, run_policy


class LruPolicy(ReplacementPolicy):
    name = "LRU"

    def __init__(self, references, frame_count):
        super().__init__(references, frame_count)
        self.last_used = [None] * frame_count    # step of the last use, per frame

    def on_load(self, index, position):
        self.last_used[index] = position

    def on_hit(self, index, position):
        # The one difference from FIFO: a hit also refreshes the page.
        self.last_used[index] = position

    def choose_victim(self, frames, position):
        index = min(range(self.frame_count), key=lambda i: self.last_used[i])
        return index, f"it was used longest ago (at step {self.last_used[index] + 1})."


def lru(references, frame_count):
    return run_policy(LruPolicy, references, frame_count)
