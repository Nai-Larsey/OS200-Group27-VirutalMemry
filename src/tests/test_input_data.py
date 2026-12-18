"""Tests of typed input and of CSV/JSON files (shared)."""
import tempfile
import unittest
from pathlib import Path

from modules.input_data import (load_input_file, parse_addresses, parse_number,
                                parse_page_table, parse_reference_string)

DATA = Path(__file__).resolve().parent.parent / "data"


class TypedInputTests(unittest.TestCase):
    def check_refused(self, parser, texts):
        for text in texts:
            with self.subTest(text), self.assertRaises(ValueError):
                parser(text)

    def test_reference_string(self):
        for text in ("7, 0, 1", "7 0 1", "[7,0,1]", " 7;0 ; 1 "):
            self.assertEqual(parse_reference_string(text), [7, 0, 1])
        self.check_refused(parse_reference_string,
                           ("", " , ", "1 a", "1 -2", "1.5", "1 ²", "1 " * 2001))

    def test_addresses(self):
        self.assertEqual(parse_addresses("1030, 0x406"), [1030, 1030])
        self.check_refused(parse_addresses, ("0xZZ", "-5", "abc", ""))

    def test_number_limits(self):
        self.assertEqual(parse_number(" 3 ", "Frames"), 3)
        self.check_refused(lambda text: parse_number(text, "Frames", 1, 32),
                           ("", "0", "33", "x", "2.5", "-1"))

    def test_page_table(self):
        self.assertEqual(parse_page_table("0:2, 1:4"), {0: 2, 1: 4})
        self.assertEqual(parse_page_table(""), {})
        self.check_refused(parse_page_table, ("0", "0:", "0:1 0:2", "a:1"))


class FileTests(unittest.TestCase):
    def load_text(self, name, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / name
            path.write_text(text, encoding="utf-8")
            return load_input_file(path)

    def test_csv_and_json_samples_hold_the_same_data(self):
        samples = sorted(DATA.glob("*.json"))
        self.assertGreaterEqual(len(samples), 3)
        for path in samples:
            with self.subTest(path.name):
                self.assertEqual(load_input_file(path),
                                 load_input_file(DATA / "csv_samples" / f"{path.stem}.csv"))

    def test_example_file_from_the_project_brief(self):
        data = self.load_text("a.json", '{"reference_string": [7, 0, 1], "frames": 3}')
        self.assertEqual((data["reference_string"], data["frames"]), ([7, 0, 1], 3))

    def test_quoted_list_in_csv(self):
        data = self.load_text("a.csv", 'reference_string,"7, 0, 1"\nframes,3\n')
        self.assertEqual(data["reference_string"], [7, 0, 1])

    def test_missing_field_is_named_in_the_message(self):
        with self.assertRaisesRegex(ValueError, "missing field.*frames"):
            load_input_file(DATA / "invalid_samples" / "missing_frames.json",
                            required=("reference_string", "frames"))

    def test_invalid_files_are_refused(self):
        for name, text in (("a.json", "{bad"), ("a.json", "[1, 2]"), ("a.json", "{}"),
                           ("a.json", '{"reference_string": "701"}'),
                           ("a.json", '{"reference_string": [1, -1]}'),
                           ("a.json", '{"reference_string": []}'),
                           ("a.json", '{"frames": 0}'), ("a.json", '{"frames": true}'),
                           ("a.json", '{"page_table": [1]}'),
                           ("a.csv", ""), ("a.csv", "frames,three"),
                           ("a.csv", "reference_string,1,,x"),
                           ("a.csv", "frames,3\nframes,4"), ("a.txt", "frames,3")):
            with self.subTest(text), self.assertRaises(ValueError):
                self.load_text(name, text)
        with self.assertRaisesRegex(ValueError, "could not be opened"):
            load_input_file(DATA / "no_such_file.json")


if __name__ == "__main__":
    unittest.main()
