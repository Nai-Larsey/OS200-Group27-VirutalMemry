"""Joins the three members' folders into one complete application.

Run:   python tools/combine.py MODULE1 MODULE2 MODULE3 OUTPUT

The three folders are only read, never changed. If two members changed the same
shared file in different ways, the program names the file and stops, so that the
group can decide which version is right.
"""
import sys
from pathlib import Path

# The file that shows which module a folder contains.
MARKERS = {1: "modules/paging_tlb.py", 2: "modules/page_replacement.py",
           3: "modules/belady_anomaly.py"}
PERSONAL = ("README.md", "AI_USAGE.md")    # different for every member, so all are kept
SKIPPED = {".git", "__pycache__", ".venv", "results"}


def read_folder(folder):
    """Return {path inside the folder: content} for every file."""
    return {path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*"))
            if path.is_file() and not SKIPPED & set(path.relative_to(folder).parts)}


def same(first, second):
    # Git on Windows may change the line endings. That is not a real difference.
    return first.replace(b"\r\n", b"\n") == second.replace(b"\r\n", b"\n")


def combine(folders):
    """Return ({path: content}, [paths that differ])."""
    members = {}
    for folder in folders:
        files = read_folder(folder)
        numbers = [number for number, marker in MARKERS.items() if marker in files]
        if len(numbers) != 1:
            raise ValueError(f"{folder} must contain exactly one module, but has {len(numbers)}.")
        if numbers[0] in members:
            raise ValueError(f"Module {numbers[0]} was given twice.")
        members[numbers[0]] = files

    combined, conflicts = {}, []
    # Module 2 comes first. It owns algorithms/, so its version of those files is
    # used even if the copy in Module 3's folder is older.
    for number in sorted(members, key=lambda n: n != 2):
        for name, content in members[number].items():
            if name in PERSONAL:
                combined[f"docs/module-{number}-{name}"] = content
            elif name not in combined:
                combined[name] = content
            elif not same(combined[name], content) and not name.startswith("algorithms/"):
                conflicts.append(name)
    return combined, sorted(set(conflicts))


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    *folders, output = map(Path, sys.argv[1:])
    for folder in folders:
        if not folder.is_dir():
            sys.exit(f"Folder not found: {folder}")
    if output.exists():
        sys.exit(f"{output} already exists. Delete it or choose another name.")
    try:
        combined, conflicts = combine(folders)
    except ValueError as error:
        sys.exit(str(error))
    if conflicts:
        sys.exit("Nothing was combined. These shared files are not the same in every folder:\n  "
                 + "\n  ".join(conflicts)
                 + "\nAgree on one version and copy it into all three folders.")
    for name, content in combined.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    print(f"Combined all three modules into {output.resolve()}")
    print(f'Start it with:  python "{output / "main.py"}"')


if __name__ == "__main__":
    main()
