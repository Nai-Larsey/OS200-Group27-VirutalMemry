"""Makes one folder per group member. Each folder runs on its own.

Run from the full project:   python tools/split_modules.py "OUTPUT FOLDER"
It never overwrites an existing folder, so nobody's work can be lost.
"""
import shutil
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent

# Every member needs these files. Agree as a group before changing one of them.
SHARED = ("main.py", "requirements.txt", ".gitignore", "AI_USAGE.md", "checks.py",
          "modules/__init__.py", "modules/input_data.py",
          "gui/__init__.py", "gui/app.py", "gui/charts.py", "gui/components.py",
          "gui/dashboard.py", "gui/info_views.py", "gui/theme.py",
          "data", "tests/__init__.py", "tests/report.py", "tests/test_input_data.py",
          "docs/DEFENCE_GUIDE.md", "docs/GITHUB_GUIDE.md", "tools/combine.py")

MEMBERS = {
    "member-1-paging-tlb": {
        "title": "Module 1: Paging Address Translation with a TLB",
        "about": "Translates virtual addresses into physical addresses. It shows the TLB, the "
                 "page table, page faults, and every step of the calculation.",
        "own": ("modules/paging_tlb.py", "gui/paging_view.py", "tests/test_paging_tlb.py"),
        "borrowed": (), "test": "tests.test_paging_tlb", "pictures": ("module1",)},
    "member-2-page-replacement": {
        "title": "Module 2: Page Replacement Algorithms",
        "about": "Runs FIFO, LRU, Optimal and Clock on the same reference string. It shows "
                 "every step and compares the page faults.",
        "own": ("algorithms", "modules/page_replacement.py", "gui/replacement_view.py",
                "tests/test_replacement.py"),
        "borrowed": (), "test": "tests.test_replacement",
        "pictures": ("module2_steps", "module2_comparison")},
    "member-3-belady-anomaly": {
        "title": "Module 3: Belady's Anomaly",
        "about": "Runs the algorithms with different numbers of frames, draws page faults "
                 "against frames, and detects Belady's Anomaly.",
        "own": ("modules/belady_anomaly.py", "gui/belady_view.py", "tests/test_belady.py"),
        "borrowed": ("algorithms",), "test": "tests.test_belady", "pictures": ("module3",)},
}

README = """# {title}

Part of the group project **Virtual Memory Simulator** (Operating Systems, Option 3).

{about}

![Screenshot](assets/screenshots/{picture}.png)

| | |
|---|---|
| Member | <FULL NAME> |
| Index number | <INDEX NUMBER> |
| Module 1 repository | <LINK> |
| Module 2 repository | <LINK> |
| Module 3 repository | <LINK> |

## Run and test

```
python -m pip install -r requirements.txt
python main.py
python -m unittest
```

Only this module's tests: `python -m unittest {test}`

## Files of this module

{own}
{borrowed}
All other files are shared by the whole group: the window, file loading and sample data.

## Combine with the other two modules

Download all three repositories into one folder, then run this inside any of them:

```
python tools/combine.py ../member-1-paging-tlb ../member-2-page-replacement ../member-3-belady-anomaly ../combined
```

Then start `main.py` in the `combined` folder.

## AI assistance

This project was written with the help of an AI assistant (Claude). See `AI_USAGE.md`.
"""


def copy(name, target):
    source, destination = PROJECT / name, target / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        shutil.copytree(source, destination, ignore=shutil.ignore_patterns("__pycache__"))
    else:
        shutil.copy2(source, destination)


def as_list(names):
    return "\n".join(f"- `{name}{'/' if (PROJECT / name).is_dir() else ''}`" for name in names)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    output = Path(sys.argv[1])
    if output.exists():
        sys.exit(f"{output} already exists. Choose a new folder name.")
    for folder, member in MEMBERS.items():
        target = output / folder
        pictures = [f"assets/screenshots/{name}.png" for name in member["pictures"]]
        for name in (*SHARED, *member["own"], *member["borrowed"], *pictures):
            copy(name, target)
        borrowed = ""
        if member["borrowed"]:
            borrowed = ("\nUsed here but owned by the Module 2 member:\n\n"
                        + as_list(member["borrowed"]) + "\n")
        text = README.format(title=member["title"], about=member["about"], test=member["test"],
                             picture=member["pictures"][0], own=as_list(member["own"]),
                             borrowed=borrowed)
        (target / "README.md").write_text(text, encoding="utf-8")
        print("Created", target)


if __name__ == "__main__":
    main()
