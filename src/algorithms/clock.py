"""
Module name   : algorithms.clock
Description   : Clock (Second Chance) page replacement.
Module owner  : <FULL NAME, INDEX NUMBER> (Module 2)
Main responsibilities:
    * Approximate LRU with one reference bit per frame and a moving hand.

RULES USED HERE
    * A page's reference bit becomes 1 when it is loaded and on every hit.
    * To find a victim, look at the frame under the hand:
          bit 1 -> set it to 0 (a second chance) and move the hand on;
          bit 0 -> evict this page.
    * After a page is loaded, the hand points to the next frame.
    * A hit never moves the hand.
Some textbooks load pages with bit 0, which can give different totals.
"""
from algorithms.base import ReplacementPolicy, run_policy


class ClockPolicy(ReplacementPolicy):
    name = "Clock"

    def __init__(self, references, frame_count):
        super().__init__(references, frame_count)
        self.bits = [0] * frame_count
        self.hand = 0

    def on_load(self, index, position):
        self.bits[index] = 1
        self.hand = (index + 1) % self.frame_count    # % wraps round the clock

    def on_hit(self, index, position):
        self.bits[index] = 1

    def choose_victim(self, frames, position):
        spared = []
        # This loop always ends. One full turn clears every bit, so at worst the
        # hand comes back to where it started and finds a 0 there.
        while self.bits[self.hand] == 1:
            self.bits[self.hand] = 0
            spared.append(str(frames[self.hand]))
            self.hand = (self.hand + 1) % self.frame_count
        reason = "the hand found its reference bit at 0"
        if spared:
            reason += f", after clearing the bit of page {', '.join(spared)}"
        return self.hand, reason + "."

    def extra_state(self):
        return {"reference_bits": tuple(self.bits), "hand": self.hand}


def clock(references, frame_count):
    return run_policy(ClockPolicy, references, frame_count)
