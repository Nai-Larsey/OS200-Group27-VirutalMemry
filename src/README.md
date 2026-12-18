# Virtual Memory Simulator

Operating Systems group semester project, Option 3.

A desktop application that shows how virtual memory works: address translation with a TLB,
four page replacement algorithms, and Belady's Anomaly. Every result is calculated while
the program runs.

![Module 1](assets/screenshots/module1.png)

## Objectives

- Show each step of turning a virtual address into a physical address.
- Make the difference between a TLB miss and a page fault clear.
- Compare FIFO, LRU, Optimal and Clock on the same input.
- Show that more memory can cause more page faults, and explain why.

## Technologies

Python 3.10 or newer, Tkinter/ttk (screens), Matplotlib (charts), `csv` and `json` (files),
`unittest` (tests), Git and GitHub.

## The three modules

| Module | What it does | Logic | Screen |
|---|---|---|---|
| 1. Paging and TLB | Translates addresses, with page table, TLB, page faults and totals | `modules/paging_tlb.py` | `gui/paging_view.py` |
| 2. Page replacement | Runs, replays and compares four algorithms | `modules/page_replacement.py`, `algorithms/` | `gui/replacement_view.py` |
| 3. Belady's Anomaly | Runs a range of frame counts and detects the anomaly | `modules/belady_anomaly.py` | `gui/belady_view.py` |

The modules are linked by the **reference string**. Module 1 can send its page numbers to
Module 2, and Module 2 can send its string to Module 3. Each module also works alone.

## Features

- Step-by-step explanation and diagram of every translation, forwards and backwards.
- TLB hits, misses, ratios, page-table lookups, page faults and effective access time.
- Frame table, automatic play, comparison table and bar chart for the four algorithms.
- Faults against frames as a table and a line chart, with each anomaly circled.
- Input typed by hand or loaded from CSV or JSON, with clear error messages.
- Tables saved as CSV and charts saved as PNG.
- A screen that runs the unit tests.

## Install

1. Install Python 3.10 or newer from python.org. Tkinter is included.
2. Open a terminal in this folder and install Matplotlib. Only this step needs the internet.

```
python -m pip install -r requirements.txt
```

## Run

```
python main.py
```

## Test

```
python -m unittest
```

One module only: `python -m unittest tests.test_paging_tlb`, `tests.test_replacement` or
`tests.test_belady`. The **Test Results** screen runs the same tests. `tests/test_gui.py`
presses the real buttons of a hidden window and can take up to half a minute.

## Sample input files

Each file exists as JSON in `data/` and as CSV in `data/csv_samples/`, and works in all
three modules.

| File | Purpose |
|---|---|
| `normal_test` | Normal case: 20 references that separate the algorithms |
| `large_test` | Large case: 200 references and 100 addresses |
| `edge_case` | Tricky case: a loop one page bigger than memory, page boundaries, frame 0, full memory |
| `belady_anomaly` | The classic string on which FIFO gets worse with more frames |

`data/invalid_samples/` holds two broken files for demonstrating error messages. Open them
with **Browse...** in Page Replacement. `data/make_samples.py` recreates the valid files.

JSON format:

```json
{
  "reference_string": [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2],
  "frames": 3
}
```

CSV format, one field per line:

```
field,value
reference_string,7,0,1,2,0,3,0,4,2,3,0,3,2
frames,3
```

| Module | Required fields | Optional fields |
|---|---|---|
| 1 | `addresses`, `page_size` | `physical_frames`, `physical_memory_size`, `virtual_pages`, `tlb_size`, `page_table` |
| 2 | `reference_string`, `frames` | |
| 3 | `reference_string` | `min_frames`, `max_frames` |

A page table is written `{"0": 2, "1": 4}` in JSON and `page_table,0:2,1:4` in CSV.

## Expected outputs

Total page faults:

| File | Frames | FIFO | LRU | Optimal | Clock |
|---|---|---|---|---|---|
| `normal_test` | 3 | 15 | 12 | 9 | 14 |
| `large_test` | 6 | 50 | 51 | 38 | 52 |
| `edge_case` | 3 | 12 | 12 | 6 | 12 |
| `belady_anomaly` | 3 | 9 | 10 | 7 | 9 |
| `belady_anomaly` | 4 | **10** | 8 | 6 | **10** |

FIFO and Clock show Belady's Anomaly in the last two rows. LRU and Optimal do not.

Module 1 with `belady_anomaly`: 1 TLB hit, 5 TLB misses and 1 page fault. Address 1030 is
page 1, offset 6, frame 2, so its physical address is 2 x 1024 + 6 = 2054.

`python -m reports.make_results` writes all tables and charts to `reports/results/`.

## Design choices

Textbooks differ on these points, so know them before the presentation.

- The TLB uses LRU replacement, and a hit counts as a use.
- After a page fault, the page goes to the lowest free frame. If memory is full, the least
  recently used page is replaced and also leaves the TLB.
- Page size must be a power of two. Physical memory must equal page size x frames.
- Clock sets the reference bit to 1 on loading and on every hit. A hit does not move the hand.
- If several pages are never used again, Optimal evicts the one in the lowest frame.
- Limits: 2000 references, 32 frames (Modules 2 and 3), 4096 pages or frames (Module 1).

## Folder structure

```
VirtualMemorySimulator/
├── main.py              starts the application
├── requirements.txt
├── README.md
├── AI_USAGE.md          what the AI assistant did
├── checks.py            small check shared by all modules
├── algorithms/          base.py (shared loop), fifo.py, lru.py, optimal.py, clock.py
├── modules/             paging_tlb.py, page_replacement.py, belady_anomaly.py, input_data.py
├── gui/                 app.py, one file per screen, charts.py, components.py, theme.py
├── data/                sample files, csv_samples/, invalid_samples/, make_samples.py
├── tests/               one test file per module, plus input files and screens
├── tools/               split_modules.py, combine.py
├── docs/                DEFENCE_GUIDE.md, GITHUB_GUIDE.md
├── reports/             REPORT_TEMPLATE.md, make_results.py, results/
└── assets/              screenshots
```

## Group members

Fill this in, and replace `<FULL NAME, INDEX NUMBER>` at the top of each source file.

| Full name | Index number | GitHub account | Responsibility |
|---|---|---|---|
| | | | Module 1: Paging and TLB |
| | | | Module 2: Page replacement |
| | | | Module 3: Belady's Anomaly |

## GitHub collaboration

Each member posts one module to their own repository, and the three are joined for the
presentation. Steps and presentation plan: [docs/GITHUB_GUIDE.md](docs/GITHUB_GUIDE.md).

- `python tools/split_modules.py "NEW FOLDER"` makes one folder per member.
- `python tools/combine.py MODULE1 MODULE2 MODULE3 OUTPUT` joins them again.

## AI assistance

This project was written with the help of an AI assistant (Claude, by Anthropic).
[AI_USAGE.md](AI_USAGE.md) says what it did.
