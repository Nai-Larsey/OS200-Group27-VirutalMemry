"""
Module name   : algorithms.optimal
Description   : Optimal page replacement (also called Belady's MIN).
Module owner  : <FULL NAME, INDEX NUMBER> (Module 2)
Main responsibilities:
    * Evict the page whose NEXT USE is furthest in the future.

A real operating system cannot see the future, so Optimal is only a benchmark:
no algorithm can have fewer page faults than it does.
"""
from algorithms.base import ReplacementPolicy, run_policy

NEVER = float("inf")    # larger than any step, so "never used again" is furthest


def find_next_uses(references):
    """For every step, find the step where the same page is used next.

    Working from right to left means the next use is always known already.
    Example: [1, 2, 1] gives [2, NEVER, NEVER].
    """
    next_uses = [NEVER] * len(references)
    seen_at = {}
    for position in range(len(references) - 1, -1, -1):
        page = references[position]
        next_uses[position] = seen_at.get(page, NEVER)
        seen_at[page] = position
    return next_uses


class OptimalPolicy(ReplacementPolicy):
    name = "Optimal"

    def __init__(self, references, frame_count):
        super().__init__(references, frame_count)
        self.next_uses = find_next_uses(references)
        self.next_use_in_frame = [NEVER] * frame_count

    def on_load(self, index, position):
        self.next_use_in_frame[index] = self.next_uses[position]

    def on_hit(self, index, position):
        self.next_use_in_frame[index] = self.next_uses[position]

    def choose_victim(self, frames, position):
        # max() returns the first maximum. So when several pages are never used
        # again, the one in the lowest-numbered frame leaves.
        index = max(range(self.frame_count), key=lambda i: self.next_use_in_frame[i])
        next_use = self.next_use_in_frame[index]
        if next_use == NEVER:
            return index, "it is never used again."
        return index, f"its next use is furthest away (at step {next_use + 1})."


def optimal(references, frame_count):
    return run_policy(OptimalPolicy, references, frame_count)
