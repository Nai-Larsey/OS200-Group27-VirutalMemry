"""
Module name   : modules.paging_tlb (Module 1)
Description   : Paging address translation with a Translation Lookaside Buffer.
Module owner  : <EMMANUEL NAI LARSEY, 224IT02001290>
Main responsibilities:
    * Split a virtual address into a page number and an offset.
    * Look in the TLB, then (only after a miss) in the page table.
    * Handle page faults and work out the physical address.
    * Count TLB hits, TLB misses, page-table lookups and page faults.

A TLB MISS IS NOT A PAGE FAULT
    TLB miss   : the translation is not in the small, fast TLB. The page may
                 still be in memory, so the page table is checked next.
    Page fault : the page table's valid bit is 0. The page is not in memory.

REPLACEMENT POLICY
    The TLB uses LRU: when it is full, the least recently used entry leaves.
    Physical memory also uses LRU when a page fault finds no free frame.
"""
import random
from collections import OrderedDict
from dataclasses import dataclass, field

from checks import is_whole_number

MAX_TABLE_SIZE = 4096    # keeps the page table on the screen usable

# Example timings for the effective access time, in nanoseconds.
TLB_TIME_NS = 10
MEMORY_TIME_NS = 100


def split_address(virtual_address, page_size):
    """Return (page number, offset). Example: 1030 and 1024 give (1, 6)."""
    # How many whole pages fit before the address, and what is left over.
    return virtual_address // page_size, virtual_address % page_size


def physical_address(frame, offset, page_size):
    """Frame f starts at address f x page size. The offset never changes."""
    return frame * page_size + offset


def page_references(addresses, page_size):
    """Turn addresses into a reference string. This links Module 1 to Module 2."""
    return [split_address(address, page_size)[0] for address in addresses]


def effective_access_time(hit_ratio, tlb_time=TLB_TIME_NS, memory_time=MEMORY_TIME_NS):
    """Average time of one memory access, not counting page faults.

    Hit : TLB lookup + 1 memory access (the data).
    Miss: TLB lookup + 2 memory accesses (the page table, then the data).
    """
    hit_cost = tlb_time + memory_time
    miss_cost = tlb_time + 2 * memory_time
    return hit_ratio * hit_cost + (1 - hit_ratio) * miss_cost


def generate_page_table(virtual_pages, frame_count, seed=None):
    """Make a random, valid {page: frame} table for the given sizes.

    About three quarters of the frames are filled, so that both pages in memory
    and page faults can be shown.
    """
    generator = random.Random(seed)
    resident = min(virtual_pages, max(1, frame_count * 3 // 4))
    pages = sorted(generator.sample(range(virtual_pages), resident))
    frames = generator.sample(range(frame_count), resident)    # never repeats a frame
    return dict(zip(pages, frames))


@dataclass
class PagingConfig:
    """The settings of one simulation. Every value is checked on creation."""
    page_size: int
    frame_count: int
    virtual_pages: int
    tlb_size: int
    page_table: dict = field(default_factory=dict)    # {page: frame} at the start
    memory_size: int = None       # in bytes; calculated if not given
    load_on_fault: bool = True    # True = demand paging, False = only report faults

    def __post_init__(self):
        for label, value, largest in (
                ("Page size", self.page_size, None),
                ("Physical frames", self.frame_count, MAX_TABLE_SIZE),
                ("Virtual pages", self.virtual_pages, MAX_TABLE_SIZE),
                ("TLB entries", self.tlb_size, MAX_TABLE_SIZE)):
            if not is_whole_number(value, 1):
                raise ValueError(f"{label} must be a whole number of at least 1.")
            if largest and value > largest:
                raise ValueError(f"{label} cannot be more than {largest}.")
        # In binary a power of two has a single 1, so n & (n - 1) gives 0.
        # Hardware needs this so that the offset is just the lowest address bits.
        if self.page_size & (self.page_size - 1):
            raise ValueError("Page size must be a power of two, such as 256, 1024 or 4096.")

        expected = self.page_size * self.frame_count
        if self.memory_size is None:
            self.memory_size = expected
        if self.memory_size != expected:
            raise ValueError(f"Physical memory must equal page size x frames: "
                             f"{self.page_size} x {self.frame_count} = {expected} bytes, "
                             f"not {self.memory_size}.")
        self._check_page_table()

    def _check_page_table(self):
        owner = {}    # frame -> page that uses it
        for page, frame in self.page_table.items():
            if not is_whole_number(page) or page >= self.virtual_pages:
                raise ValueError(f"Page table: page {page} does not exist. "
                                 f"Pages go from 0 to {self.virtual_pages - 1}.")
            if not is_whole_number(frame) or frame >= self.frame_count:
                raise ValueError(f"Page table: frame {frame} does not exist. "
                                 f"Frames go from 0 to {self.frame_count - 1}.")
            if frame in owner:
                raise ValueError(f"Page table: pages {owner[frame]} and {page} "
                                 f"cannot both use frame {frame}.")
            owner[frame] = page

    @property
    def virtual_size(self):
        return self.virtual_pages * self.page_size


class TLB:
    """A small cache of page -> frame translations with LRU replacement."""

    def __init__(self, size):
        self.size = size
        # An OrderedDict remembers order: least recently used first, newest last.
        self._entries = OrderedDict()

    def lookup(self, page):
        """Return the frame, or None on a miss. (Frame 0 is a real answer!)"""
        if page not in self._entries:
            return None
        self._entries.move_to_end(page)    # a hit counts as a use
        return self._entries[page]

    def insert(self, page, frame):
        """Store a translation. Return the page that had to leave, or None."""
        removed = None
        if page not in self._entries and len(self._entries) >= self.size:
            removed, _ = self._entries.popitem(last=False)    # least recently used
        self._entries[page] = frame
        self._entries.move_to_end(page)
        return removed

    def remove(self, page):
        self._entries.pop(page, None)

    def entries(self):
        """[(page, frame), ...] from least to most recently used."""
        return list(self._entries.items())


@dataclass
class Translation:
    """Everything that happened while translating one address."""
    virtual_address: int
    page: int
    offset: int
    tlb_hit: bool = False
    page_fault: bool = False
    frame: int = None               # None = the page was not loaded
    physical_address: int = None
    tlb_evicted: int = None         # page that left the TLB because it was full
    page_evicted: int = None        # page that left physical memory
    # (stage, explanation) pairs. The stage names match the diagram in the GUI.
    events: list = field(default_factory=list)
    tlb_after: list = field(default_factory=list)
    page_table_after: dict = field(default_factory=dict)

    def log(self, stage, text):
        self.events.append((stage, text))

    @property
    def outcome(self):
        if self.tlb_hit:
            return "TLB Hit"
        return "TLB Miss + Page Fault" if self.page_fault else "TLB Miss"


class PagingSimulator:
    """Translates addresses one at a time and keeps the totals."""

    def __init__(self, config):
        self.config = config
        self.tlb = TLB(config.tlb_size)
        self.history = []
        # Only pages with valid bit 1 are stored. They are kept in order of use,
        # least recent first, so the LRU page can be found when memory is full.
        self._resident = OrderedDict(sorted(config.page_table.items()))

    # ----- totals -----
    @property
    def tlb_hits(self):
        return sum(record.tlb_hit for record in self.history)

    @property
    def tlb_misses(self):
        return len(self.history) - self.tlb_hits

    @property
    def page_table_lookups(self):
        # The page table is read once for every TLB miss and never after a hit.
        return self.tlb_misses

    @property
    def page_faults(self):
        return sum(record.page_fault for record in self.history)

    @property
    def hit_ratio(self):
        return self.tlb_hits / len(self.history) if self.history else 0.0

    @property
    def miss_ratio(self):
        return self.tlb_misses / len(self.history) if self.history else 0.0

    def page_table_rows(self, mapping=None):
        """[(page, frame or None, valid bit)] for every virtual page."""
        mapping = self._resident if mapping is None else mapping
        return [(page, mapping.get(page), int(page in mapping))
                for page in range(self.config.virtual_pages)]

    # ----- translation -----
    def check_address(self, address):
        if not is_whole_number(address):
            raise ValueError(f"Invalid virtual address {address!r}: "
                             "it must be a whole number, 0 or more.")
        if address >= self.config.virtual_size:
            raise ValueError(
                f"Invalid virtual address {address}: there are {self.config.virtual_pages} "
                f"virtual pages of {self.config.page_size} bytes, so the largest address "
                f"is {self.config.virtual_size - 1}.")

    def translate(self, address):
        """Translate one virtual address and return its Translation record."""
        self.check_address(address)
        size = self.config.page_size
        page, offset = split_address(address, size)
        record = Translation(address, page, offset)
        record.log("address", f"The CPU asks for virtual address {address}.")
        record.log("split", f"Page = {address} // {size} = {page}. "
                            f"Offset = {address} % {size} = {offset}.")

        # First the TLB, because it is fast.
        frame = self.tlb.lookup(page)
        if frame is not None:    # not "if frame:", because frame 0 is valid
            record.tlb_hit = True
            record.log("tlb", f"TLB HIT: page {page} is in the TLB, "
                              "so the page table is not needed.")
            record.log("frame", f"The frame number is {frame}.")
        else:
            record.log("tlb", f"TLB MISS: page {page} is not in the TLB. Check the page table.")
            frame = self._search_page_table(record)
            if frame is None:
                record.log("frame", "Loading after a fault is switched off, so there is no "
                                    "frame and no physical address. The TLB does not change.")
            else:
                self._store_in_tlb(record, frame)

        if frame is not None:
            self._resident.move_to_end(page)    # remember the use, for LRU
            record.frame = frame
            record.physical_address = physical_address(frame, offset, size)
            record.log("physical", f"Physical address = {frame} x {size} + {offset} "
                                   f"= {record.physical_address}.")

        # Copies, so that earlier translations can be shown again later.
        record.tlb_after = self.tlb.entries()
        record.page_table_after = dict(self._resident)
        self.history.append(record)
        return record

    def _search_page_table(self, record):
        """Return the frame of the page, loading the page first if necessary."""
        page = record.page
        if page in self._resident:
            frame = self._resident[page]
            record.log("table", f"Page table: page {page} has valid bit 1 and frame {frame}. "
                                "It is in memory, so this is NOT a page fault.")
            return frame
        record.page_fault = True
        record.log("table", f"PAGE FAULT: page {page} has valid bit 0. It is not in memory.")
        return self._load_page(record) if self.config.load_on_fault else None

    def _load_page(self, record):
        """Demand paging: use a free frame, or replace the LRU page."""
        used = set(self._resident.values())
        frame = next((f for f in range(self.config.frame_count) if f not in used), None)
        if frame is not None:
            record.log("table", f"The operating system loads page {record.page} "
                                f"into free frame {frame}.")
        else:
            victim, frame = self._resident.popitem(last=False)    # least recently used
            record.page_evicted = victim
            # The victim's old translation is now wrong, so the TLB must drop it.
            self.tlb.remove(victim)
            record.log("table", f"Memory is full. Page {victim} (least recently used) leaves "
                                f"frame {frame} and the TLB. Page {record.page} is loaded there.")
        self._resident[record.page] = frame
        return frame

    def _store_in_tlb(self, record, frame):
        record.tlb_evicted = self.tlb.insert(record.page, frame)
        text = f"The frame is {frame}. Store page {record.page} -> frame {frame} in the TLB"
        if record.tlb_evicted is not None:
            text += f"; it was full, so page {record.tlb_evicted} (least recently used) leaves"
        record.log("frame", text + ".")
