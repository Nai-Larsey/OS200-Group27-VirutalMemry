# GitHub and presentation guide

Three members, three modules, three repositories. The modules are joined for the final
presentation.

No repository or commit has been created for you. The history must show who really did
what, so commit your own work from your own account.

## Who does what

| | Member 1 | Member 2 | Member 3 |
|---|---|---|---|
| Module | Paging and TLB | Page replacement | Belady's Anomaly |
| Folder | `member-1-paging-tlb` | `member-2-page-replacement` | `member-3-belady-anomaly` |
| Logic | `modules/paging_tlb.py` | `algorithms/`, `modules/page_replacement.py` | `modules/belady_anomaly.py` |
| Screen | `gui/paging_view.py` | `gui/replacement_view.py` | `gui/belady_view.py` |
| Tests | `tests/test_paging_tlb.py` | `tests/test_replacement.py` | `tests/test_belady.py` |
| Shared part to explain | File loading: `modules/input_data.py` | Window and menu: `gui/app.py` | Charts: `gui/charts.py` |

Module 3 runs Member 2's algorithms, so Member 3's folder has a copy of `algorithms/`.
Member 2 owns that code, and Member 3 should say so.

## Post your module (each member, own computer, own account)

1. Create an **empty** repository on GitHub, without a README. Name it like your folder.
2. Open a terminal in your folder. Use the email address of your GitHub account.

```
git init -b main
git config user.name "Your Name"
git config user.email "your-github-email"
git add .
git commit -m "Add starting version of my module, created with AI assistance"
git remote add origin https://github.com/YOUR-ACCOUNT/member-1-paging-tlb.git
git push -u origin main
```

3. Do your own work and commit each piece separately:

```
python -m unittest
git add .
git commit -m "Add hand-worked test for a TLB with one entry"
git push
```

Own work to do: fill in your name, work an example by hand and add it as a test, add a
sample file, improve a message or add a feature. Record it in `AI_USAGE.md`. You must be
able to explain every line of your module.

**Change only the files of your own module.** If a shared file must change, agree first and
give all three members the same new version.

## Join the modules

Do this on the presentation computer. Put the three repositories side by side:

```
git clone https://github.com/ACCOUNT-1/member-1-paging-tlb.git
git clone https://github.com/ACCOUNT-2/member-2-page-replacement.git
git clone https://github.com/ACCOUNT-3/member-3-belady-anomaly.git
python member-1-paging-tlb/tools/combine.py member-1-paging-tlb member-2-page-replacement member-3-belady-anomaly combined
cd combined
python -m unittest
python main.py
```

The combined application has all three modules in the menu. It works because the program
looks for module screens when it starts and adds each one it finds.

If `combine.py` names a shared file that differs, agree on one version, copy it into all
three folders, and run it again. Delete the old `combined` folder before joining again.

## Presentation plan (about 12 minutes)

| Time | Who | What to show |
|---|---|---|
| 1 min | Member 1 | The Dashboard: what virtual memory is and the three modules |
| 3 min | Member 1 | **Own folder.** Load `belady_anomaly.json` and translate. Replay a hit and a page fault from History. |
| 3 min | Member 2 | **Own folder.** Load `normal_test.json` and run. Step through Clock, then show Comparison. |
| 3 min | Member 3 | **Own folder.** Run the default string. Show the anomaly and why LRU never has it. |
| 2 min | All | **Combined application.** Pass one set of data through all three modules, as below. |

The joint demonstration:

1. Member 1 opens Paging & TLB, enters `0, 1024, 2048, 3072, 0, 1024, 4096, 0, 1024, 2048, 3072, 4096`
   with the default settings, and presses Translate.
2. Member 1 opens History and presses **Use these pages in Page Replacement**.
3. Member 2 presses Run all four, opens Comparison, and presses **Use this string in
   Belady's Anomaly**.
4. Member 3 presses Run experiment. The pages are 0 1 2 3 0 1 4 0 1 2 3 4, and FIFO rises
   from 9 to 10 faults between 3 and 4 frames.

The night before: clone, combine and run everything on the presentation computer. Keep a
copy of the `combined` folder on a USB stick in case there is no internet.
