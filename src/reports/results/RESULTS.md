# Simulation results

Created by `python -m reports.make_results`. Do not edit by hand.

## Normal test: textbook reference string

File: `data/normal_test.json`. 20 references that separate the four algorithms.

**Module 1: paging and TLB** (page size 4096, 16 frames, 4 TLB entries)

| Addresses | TLB hits | TLB misses | Hit ratio | Page-table lookups | Page faults | Effective access time |
| --- | --- | --- | --- | --- | --- | --- |
| 9 | 1 | 8 | 11.1% | 8 | 1 | 198.9 ns |

**Module 2: page replacement** (3 frames, 20 references)

| Algorithm | Page faults | Page hits | Hit ratio | Fault ratio |
| --- | --- | --- | --- | --- |
| FIFO | 15 | 5 | 25.0% | 75.0% |
| LRU | 12 | 8 | 40.0% | 60.0% |
| Optimal | 9 | 11 | 55.0% | 45.0% |
| Clock | 14 | 6 | 30.0% | 70.0% |

![Faults per algorithm](normal_test_algorithms.png)

**Module 3: page faults against frames**

| Frames | FIFO | LRU | Optimal | Clock |
| --- | --- | --- | --- | --- |
| 1 | 20 | 20 | 20 | 20 |
| 2 | 15 | 17 | 13 | 15 |
| 3 | 15 | 12 | 9 | 14 |
| 4 | 10 | 8 | 8 | 9 |
| 5 | 9 | 7 | 7 | 9 |
| 6 | 6 | 6 | 6 | 6 |
| 7 | 6 | 6 | 6 | 6 |

- FIFO: no anomaly from 1 to 7 frames.
- LRU: no anomaly from 1 to 7 frames.
- Optimal: no anomaly from 1 to 7 frames.
- Clock: no anomaly from 1 to 7 frames.
- FIFO can show the anomaly, but not on every reference string.
- LRU and Optimal can never show it. They are stack algorithms: the pages they hold with n frames are always among those they hold with n + 1.

![Faults against frames](normal_test_frames.png)

## Large test: 200 references and 100 addresses

File: `data/large_test.json`. Generated with a fixed seed. Popular pages change over time.

**Module 1: paging and TLB** (page size 1024, 12 frames, 4 TLB entries)

| Addresses | TLB hits | TLB misses | Hit ratio | Page-table lookups | Page faults | Effective access time |
| --- | --- | --- | --- | --- | --- | --- |
| 100 | 63 | 37 | 63.0% | 37 | 14 | 147.0 ns |

**Module 2: page replacement** (6 frames, 200 references)

| Algorithm | Page faults | Page hits | Hit ratio | Fault ratio |
| --- | --- | --- | --- | --- |
| FIFO | 50 | 150 | 75.0% | 25.0% |
| LRU | 51 | 149 | 74.5% | 25.5% |
| Optimal | 38 | 162 | 81.0% | 19.0% |
| Clock | 52 | 148 | 74.0% | 26.0% |

![Faults per algorithm](large_test_algorithms.png)

**Module 3: page faults against frames**

| Frames | FIFO | LRU | Optimal | Clock |
| --- | --- | --- | --- | --- |
| 2 | 142 | 141 | 108 | 142 |
| 3 | 108 | 103 | 73 | 105 |
| 4 | 86 | 76 | 54 | 83 |
| 5 | 70 | 60 | 43 | 71 |
| 6 | 50 | 51 | 38 | 52 |
| 7 | 49 | 46 | 34 | 45 |
| 8 | 46 | 44 | 31 | 45 |
| 9 | 44 | 41 | 29 | 44 |
| 10 | 43 | 39 | 28 | 41 |
| 11 | 37 | 38 | 27 | 37 |
| 12 | 36 | 36 | 26 | 36 |
| 13 | 36 | 35 | 25 | 35 |
| 14 | 35 | 34 | 24 | 34 |

- FIFO: no anomaly from 2 to 14 frames.
- LRU: no anomaly from 2 to 14 frames.
- Optimal: no anomaly from 2 to 14 frames.
- Clock: no anomaly from 2 to 14 frames.
- FIFO can show the anomaly, but not on every reference string.
- LRU and Optimal can never show it. They are stack algorithms: the pages they hold with n frames are always among those they hold with n + 1.

![Faults against frames](large_test_frames.png)

## Tricky edge case: a loop one page bigger than memory

File: `data/edge_case.json`. LRU never hits with 3 frames. The addresses test the first and last byte of pages, frame 0, a TLB with one entry, and full memory.

**Module 1: paging and TLB** (page size 256, 2 frames, 1 TLB entries)

| Addresses | TLB hits | TLB misses | Hit ratio | Page-table lookups | Page faults | Effective access time |
| --- | --- | --- | --- | --- | --- | --- |
| 6 | 2 | 4 | 33.3% | 4 | 2 | 176.7 ns |

**Module 2: page replacement** (3 frames, 12 references)

| Algorithm | Page faults | Page hits | Hit ratio | Fault ratio |
| --- | --- | --- | --- | --- |
| FIFO | 12 | 0 | 0.0% | 100.0% |
| LRU | 12 | 0 | 0.0% | 100.0% |
| Optimal | 6 | 6 | 50.0% | 50.0% |
| Clock | 12 | 0 | 0.0% | 100.0% |

![Faults per algorithm](edge_case_algorithms.png)

**Module 3: page faults against frames**

| Frames | FIFO | LRU | Optimal | Clock |
| --- | --- | --- | --- | --- |
| 1 | 12 | 12 | 12 | 12 |
| 2 | 12 | 12 | 9 | 12 |
| 3 | 12 | 12 | 6 | 12 |
| 4 | 4 | 4 | 4 | 4 |
| 5 | 4 | 4 | 4 | 4 |
| 6 | 4 | 4 | 4 | 4 |

- FIFO: no anomaly from 1 to 6 frames.
- LRU: no anomaly from 1 to 6 frames.
- Optimal: no anomaly from 1 to 6 frames.
- Clock: no anomaly from 1 to 6 frames.
- FIFO can show the anomaly, but not on every reference string.
- LRU and Optimal can never show it. They are stack algorithms: the pages they hold with n frames are always among those they hold with n + 1.

![Faults against frames](edge_case_frames.png)

## Belady's Anomaly: the classic string

File: `data/belady_anomaly.json`. FIFO has more faults with 4 frames than with 3.

**Module 1: paging and TLB** (page size 1024, 8 frames, 2 TLB entries)

| Addresses | TLB hits | TLB misses | Hit ratio | Page-table lookups | Page faults | Effective access time |
| --- | --- | --- | --- | --- | --- | --- |
| 6 | 1 | 5 | 16.7% | 5 | 1 | 193.3 ns |

**Module 2: page replacement** (3 frames, 12 references)

| Algorithm | Page faults | Page hits | Hit ratio | Fault ratio |
| --- | --- | --- | --- | --- |
| FIFO | 9 | 3 | 25.0% | 75.0% |
| LRU | 10 | 2 | 16.7% | 83.3% |
| Optimal | 7 | 5 | 41.7% | 58.3% |
| Clock | 9 | 3 | 25.0% | 75.0% |

![Faults per algorithm](belady_anomaly_algorithms.png)

**Module 3: page faults against frames**

| Frames | FIFO | LRU | Optimal | Clock |
| --- | --- | --- | --- | --- |
| 3 | 9 | 10 | 7 | 9 |
| 4 | 10 | 8 | 6 | 10 |
| 5 | 5 | 5 | 5 | 5 |
| 6 | 5 | 5 | 5 | 5 |

- FIFO: Belady's Anomaly OCCURRED (3 to 4 frames: 9 to 10 faults).
- LRU: no anomaly from 3 to 6 frames.
- Optimal: no anomaly from 3 to 6 frames.
- Clock: Belady's Anomaly OCCURRED (3 to 4 frames: 9 to 10 faults).
- Why: FIFO evicts by loading order and ignores use. With more frames the loading order changes, so a page can leave just before it is needed.
- Clock can show the anomaly too, because it is FIFO with a second chance.
- LRU and Optimal can never show it. They are stack algorithms: the pages they hold with n frames are always among those they hold with n + 1.

![Faults against frames](belady_anomaly_frames.png)
