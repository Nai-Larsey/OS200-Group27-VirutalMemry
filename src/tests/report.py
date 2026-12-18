"""Runs every unit test and prints the results as JSON.

The Test Results screen uses it. By hand:  python -m tests.report
"""
import json
import time
import unittest
from pathlib import Path

AREAS = {"test_paging_tlb": "Module 1", "test_replacement": "Module 2",
         "test_belady": "Module 3", "test_input_data": "Input files", "test_gui": "Screens"}


class RecordingResult(unittest.TestResult):
    """Remembers one row for every test."""

    def __init__(self):
        super().__init__()
        self.rows = {}

    def _record(self, test, result, details=""):
        parts = test.id().split(".")
        file, group, name = (["", ""] + parts)[-3:]
        self.rows[test.id()] = {"area": AREAS.get(file, file), "group": group, "name": name,
                                "result": result, "details": details}

    def addSuccess(self, test):
        self._record(test, "Pass")

    def addFailure(self, test, error):
        self._record(test, "Fail", self._exc_info_to_string(error, test))

    def addError(self, test, error):
        self._record(test, "Error", self._exc_info_to_string(error, test))

    def addSkip(self, test, reason):
        self._record(test, "Skipped", reason)

    def addSubTest(self, test, subtest, error):
        if error:    # a test with a failed subTest never reaches addSuccess
            self._record(test, "Fail", f"{subtest}\n{self._exc_info_to_string(error, test)}")


def main():
    root = Path(__file__).resolve().parent.parent
    suite = unittest.defaultTestLoader.discover(str(root / "tests"), top_level_dir=str(root))
    result = RecordingResult()
    start = time.perf_counter()
    suite.run(result)
    print(json.dumps({"tests": list(result.rows.values()),
                      "seconds": time.perf_counter() - start}))


if __name__ == "__main__":
    main()
