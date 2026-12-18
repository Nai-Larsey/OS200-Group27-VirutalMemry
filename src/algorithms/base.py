"""
Module name   : algorithms.base
Description   : The parts shared by all page replacement algorithms.
Module owner  : <FULL NAME, INDEX NUMBER> (Module 2)
Main responsibilities:
    * Define Step (one page reference) and SimulationResult (a whole run).
    * Run the loop that every algorithm shares.

HOW IT WORKS
All four algorithms behave the same on a hit, and the same on a fault when a
frame is free. They differ ONLY in which page leaves when memory is full. So the
loop is written once here, and each algorithm file answers just one question:
who is the victim?
"""
from dataclasses import dataclass, field

from checks import is_whole_number


@dataclass(frozen=True)
class Step:
    """What happened on one page reference."""
    page: int                     # the page that was requested
    frames: tuple                 # the frames AFTER this reference; None = empty
    fault: bool                   # True = Page Fault, False = Page Hit
    frame_index: int              # the frame (from 0) that was hit or filled
    evicted: int = None           # the page that was thrown out, or None
    reason: str = ""              # explanation in plain language
    reference_bits: tuple = None  # Clock only: the bits after this reference
    hand: int = None              # Clock only: the hand position afterwards


@dataclass
class SimulationResult:
    """The whole run of one algorithm on one reference string."""
    algorithm: str
    frame_count: int
    steps: list = field(default_factory=list)

    @property
    def total(self):
        return len(self.steps)

    @property
    def faults(self):
        return sum(step.fault for step in self.steps)

    @property
    def hits(self):
        return self.total - self.faults

    @property
    def hit_ratio(self):
        # With no references there is no ratio. Return 0 to avoid dividing by 0.
        return self.hits / self.total if self.total else 0.0

    @property
    def fault_ratio(self):
        return self.faults / self.total if self.total else 0.0


class ReplacementPolicy:
    """Base class of the four algorithms. `position` is the step, from 0."""
    name = ""

    def __init__(self, references, frame_count):
        self.frame_count = frame_count

    def on_load(self, index, position):
        """A page has just been put into frame `index`."""

    def on_hit(self, index, position):
        """The page in frame `index` has just been used again."""

    def choose_victim(self, frames, position):
        """Memory is full: return (frame index to empty, reason as text)."""
        raise NotImplementedError

    def extra_state(self):
        """Extra values to store in each Step. Only Clock uses this."""
        return {}


def run_policy(policy_class, references, frame_count):
    """Process the reference string one page at a time."""
    if not is_whole_number(frame_count, 1):
        raise ValueError("The number of frames must be a whole number of at least 1.")
    references = list(references)
    for page in references:
        if not is_whole_number(page):
            raise ValueError(f"Invalid page number {page!r}: "
                             "pages must be whole numbers, 0 or more.")

    policy = policy_class(references, frame_count)
    result = SimulationResult(policy_class.name, frame_count)
    frames = [None] * frame_count

    for position, page in enumerate(references):
        fault = page not in frames
        evicted = None
        if not fault:
            index = frames.index(page)
            policy.on_hit(index, position)
            reason = f"Page {page} is already in frame {index + 1}."
        else:
            if None in frames:    # a free frame is used before anything is evicted
                index = frames.index(None)
                reason = f"Page {page} is not in memory. Frame {index + 1} is free."
            else:
                index, why = policy.choose_victim(frames, position)
                evicted = frames[index]
                reason = f"Page {page} is not in memory. Evict page {evicted}: {why}"
            frames[index] = page
            policy.on_load(index, position)

        # tuple(frames) makes a COPY. If the list itself were stored, every step
        # would show the final state, because the list keeps changing.
        result.steps.append(Step(page, tuple(frames), fault, index, evicted,
                                 reason, **policy.extra_state()))
    return result
