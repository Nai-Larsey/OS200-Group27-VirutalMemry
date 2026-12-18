# Report template (6 to 10 pages)

Replace every *instruction in italics* with your own words. Run
`python -m reports.make_results` first: the tables and charts are then in
`reports/results/`. Screenshots are in `assets/screenshots/`.

**Title page.** *Project title, course, lecturer, date, names and index numbers.*

## 1. Introduction (half a page)

*What virtual memory is and why operating systems need it.*

## 2. Problem statement (a quarter page)

*What is hard to see or understand about paging, and how a simulator helps.*

## 3. Objectives (a quarter page)

*Start from the list in README.md.*

## 4. System design and architecture (1 page)

*Describe the three layers and how the modules connect. This diagram may help:*

```
gui/          shows inputs, tables and charts
   |
modules/      paging_tlb | page_replacement | belady_anomaly | input_data
   |
algorithms/   base (shared loop) + FIFO, LRU, Optimal, Clock
```

## 5. The three modules (1 to 2 pages)

*For each module: inputs, processing and outputs, with one screenshot.*

## 6. Algorithms (1 page)

*Explain how each algorithm chooses a victim. Give one example that you worked by hand.*

## 7. Test cases (half a page)

| Test case | File | Why it was chosen |
|---|---|---|
| Normal | `normal_test` | |
| Large | `large_test` | |
| Edge case | `edge_case` | |
| Anomaly | `belady_anomaly` | |

*Run the unit tests yourselves. Give the number that passed and a screenshot of the Test
Results screen.*

## 8. Results (1 to 2 pages)

*Copy the tables and charts you need from `results/RESULTS.md`.*

## 9. Discussion (1 page)

*Answer these from your results:*

- *Which algorithm was best, and how far were the others from Optimal?*
- *On `large_test` with 6 frames, why can FIFO have fewer faults than LRU?*
- *Why does nothing except Optimal get a hit on `edge_case` with 3 frames?*
- *Where did Belady's Anomaly appear, and why never with LRU?*
- *How did the TLB size change the hit ratio? Try 1, 2, 4 and 8 entries.*
- *Limitations: one process, no dirty bit, page-fault time not counted.*

## 10. Individual contributions (half a page)

| Member | Index number | Real contribution | Commits or pull requests |
|---|---|---|---|
| | | | |

## 11. Use of AI (a quarter page)

*Summarise AI_USAGE.md honestly, including how the group checked the work.*

## 12. Conclusion (a quarter page)

*What you learned, and what you would add next.*

## References

*The textbook and course notes you actually used.*
