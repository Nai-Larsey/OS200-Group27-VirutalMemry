"""Creates the sample input files, each one as JSON and as CSV.

Run:  python data/make_samples.py
The large test is random, but the fixed seed gives the same file every time.
"""
import csv
import json
import random
from pathlib import Path

FOLDER = Path(__file__).resolve().parent


def make_large_references(length=200, pages=20, seed=2026):
    """Copy how real programs behave: a few pages are popular, then others are."""
    generator = random.Random(seed)
    references, start = [], 0
    while len(references) < length:
        popular = [(start + i) % pages for i in range(5)]
        for _ in range(25):
            references.append(generator.choice(popular) if generator.random() < 0.85
                              else generator.randrange(pages))
        start += generator.randint(2, 5)
    return references[:length]


def build_samples():
    large = make_large_references()
    offsets = random.Random(1)
    return {
        "normal_test": {
            "name": "Normal test: textbook reference string",
            "description": "20 references that separate the four algorithms.",
            "reference_string": [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1],
            "frames": 3, "min_frames": 1, "max_frames": 7,
            "page_size": 4096, "physical_frames": 16, "virtual_pages": 8, "tlb_size": 4,
            "page_table": {"0": 3, "1": 8, "2": 1, "3": 6, "4": 4},
            "addresses": [0, 4095, 4096, 8200, 12288, 16384, 10, 4100, 20500]},
        "large_test": {
            "name": "Large test: 200 references and 100 addresses",
            "description": "Generated with a fixed seed. Popular pages change over time.",
            "reference_string": large,
            "frames": 6, "min_frames": 2, "max_frames": 14,
            "page_size": 1024, "physical_frames": 12, "virtual_pages": 20, "tlb_size": 4,
            "page_table": {"0": 2, "1": 7, "2": 0, "3": 5, "4": 10, "5": 3},
            "addresses": [page * 1024 + offsets.randrange(1024) for page in large[:100]]},
        "edge_case": {
            "name": "Tricky edge case: a loop one page bigger than memory",
            "description": "LRU never hits with 3 frames. The addresses test the first and last "
                           "byte of pages, frame 0, a TLB with one entry, and full memory.",
            "reference_string": [1, 2, 3, 4] * 3,
            "frames": 3, "min_frames": 1, "max_frames": 6,
            "page_size": 256, "physical_frames": 2, "virtual_pages": 4, "tlb_size": 1,
            "page_table": {"0": 1, "1": 0},
            "addresses": [0, 255, 256, 511, 512, 1023]},
        "belady_anomaly": {
            "name": "Belady's Anomaly: the classic string",
            "description": "FIFO has more faults with 4 frames than with 3.",
            "reference_string": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
            "frames": 3, "min_frames": 3, "max_frames": 6,
            "page_size": 1024, "physical_frames": 8, "virtual_pages": 8, "tlb_size": 2,
            "page_table": {"0": 5, "1": 2, "2": 7, "3": 0},
            "addresses": [100, 1030, 200, 2048, 1500, 5000]},
    }


def write_json(path, sample):
    lines = [f"  {json.dumps(key)}: {json.dumps(value)}" for key, value in sample.items()]
    path.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")


def write_csv(path, sample):
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["field", "value"])
        for key, value in sample.items():
            if key == "page_table":
                value = [f"{page}:{frame}" for page, frame in value.items()]
            writer.writerow([key, *(value if isinstance(value, list) else [value])])


if __name__ == "__main__":
    for filename, content in build_samples().items():
        write_json(FOLDER / f"{filename}.json", content)
        write_csv(FOLDER / "csv_samples" / f"{filename}.csv", content)
        print("Created", filename)
