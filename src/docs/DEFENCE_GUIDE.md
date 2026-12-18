# Defence guide

The code in simple language, for the presentation. Work through each example on paper
first, then check it in the application.

## Module 1: paging and the TLB

**The idea.** A program uses virtual addresses. Memory is cut into blocks of equal size:
pages on the program's side, frames on the hardware's side. The page table says which frame
holds each page. The TLB is a small, fast copy of the most recent page-table answers.

**By hand.** Load `belady_anomaly.json` (page size 1024, 2 TLB entries, pages 0:5, 1:2, 2:7, 3:0).

| Address | Page | Offset | TLB before | Result | Physical address |
|---|---|---|---|---|---|
| 100 | 0 | 100 | empty | miss | 5 x 1024 + 100 = 5220 |
| 1030 | 1 | 6 | 0 | miss | 2 x 1024 + 6 = 2054 |
| 200 | 0 | 200 | 0, 1 | **hit** | 5 x 1024 + 200 = 5320 |
| 2048 | 2 | 0 | 1, 0 | miss, page 1 leaves | 7 x 1024 + 0 = 7168 |
| 1500 | 1 | 476 | 0, 2 | miss, page 0 leaves | 2 x 1024 + 476 = 2524 |
| 5000 | 4 | 904 | 2, 1 | miss **and** page fault | loaded in frame 1: 1928 |

Row 3 explains row 4. The hit made page 0 the most recently used, so page 1 had to leave.

**Code to understand** (`modules/paging_tlb.py`)

- `split_address`: `//` counts the whole pages before the address, and `%` gives what is left.
- `if frame is not None`: frame 0 is a real frame, but Python treats 0 as false. Writing
  `if frame:` would be a bug.
- `TLB`: an `OrderedDict` remembers order. `move_to_end` marks a page as just used, and
  `popitem(last=False)` removes the one used longest ago.
- `_load_page`: the replaced page must also leave the TLB. Otherwise the TLB would point to
  a frame that now holds another page.

**Questions**

- *What is the difference between a TLB miss and a page fault?* A TLB miss only means the
  answer is not in the cache. The page may still be in memory. A page fault means it is not.
- *Why does the offset stay the same?* Pages and frames have the same size, so a byte keeps
  its position inside the block.
- *Why must the page size be a power of two?* The hardware then gets the page number and
  the offset by splitting the bits, without dividing.
- *How is the effective access time calculated?* A hit costs 10 + 100 ns. A miss costs
  10 + 100 + 100 ns, because the page table is also in memory. The average uses the hit ratio.

## Module 2: page replacement

**The idea.** When memory is full, one page must leave. The algorithms differ only in which.

| Algorithm | Evicts | Weakness |
|---|---|---|
| FIFO | the page loaded longest ago | ignores how often a page is used |
| LRU | the page used longest ago | must record something on every access |
| Optimal | the page needed furthest in the future | needs to know the future |
| Clock | the first page found with reference bit 0 | only approximates LRU |

**By hand: Clock** with references 1 2 3 4 2 5 and 3 frames.

| Reference | Frames | Bits | Hand at | What happened |
|---|---|---|---|---|
| 1, 2, 3 | 1 2 3 | 1 1 1 | frame 1 | free frames are filled |
| 4 | 4 2 3 | 1 0 0 | frame 2 | every bit is cleared, the hand comes back, 1 leaves |
| 2 | 4 2 3 | 1 1 0 | frame 2 | hit: the bit becomes 1, the hand stays |
| 5 | 4 2 5 | 1 0 1 | frame 1 | page 2 gets a second chance, 3 leaves |

**Code to understand** (`algorithms/`)

- `base.py`, `run_policy`: the loop all four share. Each algorithm file only adds
  `choose_victim` and what it must remember.
- `tuple(frames)`: makes a copy for the history. Without a copy, every step would show the
  final state.
- `lru.py`: the only difference from FIFO is `on_hit`, which refreshes the time of last use.
- `optimal.py`, `find_next_uses`: reads the string from right to left, so the next use of
  every page is already known.

**Questions**

- *Why simulate Optimal if it cannot exist?* It gives the lowest possible number of faults,
  so it shows how good the others are.
- *Can Clock search for ever?* No. One full turn clears every bit, so it must then find a 0.
- *Why does LRU never hit on `edge_case.json` with 3 frames?* The loop has 4 pages. LRU
  always evicts the page that is needed next. With 4 frames the faults drop from 12 to 4.
- *Is LRU always better than FIFO?* No. On `large_test.json` with 6 frames FIFO has 50
  faults and LRU has 51.

## Module 3: Belady's Anomaly

**The idea.** More memory should mean fewer faults. With FIFO this is sometimes false.

**By hand.** FIFO on 1 2 3 4 1 2 5 1 2 3 4 5 with **4** frames.

| Reference | Frames after | Result |
|---|---|---|
| 1, 2, 3, 4 | 1 2 3 4 | 4 faults |
| 1, 2 | 1 2 3 4 | 2 hits |
| 5 | 5 2 3 4 | fault, 1 leaves |
| 1 | 5 1 3 4 | fault, 2 leaves |
| 2 | 5 1 2 4 | fault, 3 leaves |
| 3 | 5 1 2 3 | fault, 4 leaves |
| 4 | 4 1 2 3 | fault, 5 leaves |
| 5 | 4 5 2 3 | fault, 1 leaves |

That is 10 faults, against 9 with 3 frames. From page 5 onwards, each page leaves just
before it is needed. Do the 3-frame version yourself and check it in Module 2.

**Code to understand** (`modules/belady_anomaly.py`)

- `faults_by_frames`: runs the algorithm again for each frame count. `range` needs `+ 1`
  because it stops one early.
- `find_anomalies`: compares neighbours and keeps only rises. Equal faults do not count.

**Questions**

- *Why can LRU and Optimal never show it?* They are stack algorithms. The pages they hold
  with 3 frames are always among those they hold with 4, so a hit with 3 is a hit with 4.
- *Does FIFO always show it?* No. `normal_test.json` shows none from 1 to 7 frames.
- *Can Clock show it?* Yes, on the classic string: 9 faults with 3 frames and 10 with 4.

## Suggested demonstration (about 8 minutes)

1. **Module 1.** Load `belady_anomaly.json` and press Translate. Open History, click row 3
   (hit) and row 6 (page fault), and use Next step.
2. Enter `5000` and translate again. It is now a TLB hit, because the page was loaded.
3. **Module 2.** Load `normal_test.json` and run. Step through Clock, then open Comparison.
4. Load `data/invalid_samples/negative_page.csv` with Browse to show an error message.
5. **Module 3.** Run the default string with 3 to 6 frames and point to the circle.
6. Load `normal_test.json` there to show that the anomaly does not always happen.
7. **Test Results.** Press Run all tests.
