"""
Module name   : modules.input_data (shared)
Description   : Reads and checks everything the user types or loads from a file.
Module owner  : <FULL NAME, INDEX NUMBER>
Main responsibilities:
    * Turn typed text into numbers, reference strings, addresses and tables.
    * Load CSV and JSON input files into the same kind of dictionary.
    * Raise ValueError with a helpful message for every kind of bad input.

FILE FIELDS (each module uses only the fields it needs)
    Any file : name, description
    Module 1 : addresses, page_size, physical_frames, physical_memory_size,
               virtual_pages, tlb_size, page_table
    Module 2 : reference_string, frames
    Module 3 : reference_string, min_frames, max_frames
A CSV file holds the same fields, one per line:  field,value,value,...
"""
import csv
import json
from pathlib import Path

from checks import is_whole_number

MAX_REFERENCES = 2000
MAX_FRAMES = 32

TEXT_FIELDS = ("name", "description")
LIST_FIELDS = ("reference_string", "addresses")
NUMBER_FIELDS = ("frames", "min_frames", "max_frames", "page_size", "physical_frames",
                 "virtual_pages", "tlb_size", "physical_memory_size")


# ----- typed text -----
def parse_number(text, label, minimum=1, maximum=None):
    text = text.strip()
    if not text:
        raise ValueError(f"{label} is empty. Please enter a whole number.")
    # isascii() refuses characters such as '²', which isdigit() would accept.
    if not (text.isascii() and text.isdigit()):
        raise ValueError(f"{label} must be a whole number, not '{text}'.")
    value = int(text)
    if value < minimum:
        raise ValueError(f"{label} must be at least {minimum}.")
    if maximum is not None and value > maximum:
        raise ValueError(f"{label} cannot be more than {maximum}.")
    return value


def _split_list(text, label):
    for separator in ",;[]":
        text = text.replace(separator, " ")
    parts = text.split()
    _check_length(parts, label)
    return parts


def _check_length(values, label):
    if not values:
        raise ValueError(f"{label} is empty. Please enter at least one number.")
    if len(values) > MAX_REFERENCES:
        raise ValueError(f"{label} has {len(values)} values. The limit is {MAX_REFERENCES}.")


def parse_reference_string(text):
    """'7, 0, 1' or '7 0 1' -> [7, 0, 1]"""
    parts = _split_list(text, "The reference string")
    return [parse_number(part, f"Reference {place}", minimum=0)
            for place, part in enumerate(parts, start=1)]


def parse_addresses(text):
    """Like a reference string, but hexadecimal (0x406) is allowed as well."""
    addresses = []
    for part in _split_list(text, "The virtual address"):
        if part.lower().startswith("0x"):
            try:
                addresses.append(int(part, 16))
            except ValueError:
                raise ValueError(f"'{part}' is not a valid hexadecimal address.") from None
        else:
            addresses.append(parse_number(part, "Virtual address", minimum=0))
    return addresses


def parse_page_table(text):
    """'0:2, 1:4' -> {0: 2, 1: 4}. Empty text = no page is in memory yet."""
    table = {}
    for part in text.replace(",", " ").replace(";", " ").split():
        page_text, colon, frame_text = part.partition(":")
        if not colon:
            raise ValueError(f"Page table entry '{part}' must look like page:frame, "
                             "for example 0:2.")
        page = parse_number(page_text, "Page table page", minimum=0)
        if page in table:
            raise ValueError(f"Page {page} appears twice in the page table.")
        table[page] = parse_number(frame_text, "Page table frame", minimum=0)
    return table


def format_page_table(table):
    return ", ".join(f"{page}:{frame}" for page, frame in table.items())


# ----- files -----
def load_input_file(path, required=()):
    """Read and check a .json or .csv file. Return its fields as a dictionary.

    `required` names the fields the calling module cannot work without.
    """
    path = Path(path)
    readers = {".json": _read_json, ".csv": _read_csv}
    if path.suffix.lower() not in readers:
        raise ValueError(f"{path.name}: only .json and .csv files can be loaded.")
    try:
        data = readers[path.suffix.lower()](path)
        if not set(data) - set(TEXT_FIELDS):
            raise ValueError("no simulator fields were found. Expected, for example, "
                             "'reference_string' and 'frames'.")
        missing = [name for name in required if name not in data]
        if missing:
            raise ValueError(f"missing field(s): {', '.join(missing)}.")
    except OSError as error:
        raise ValueError(f"{path.name}: the file could not be opened "
                         f"({error.strerror}).") from None
    except UnicodeDecodeError:
        raise ValueError(f"{path.name}: this is not a readable text file.") from None
    except (ValueError, csv.Error) as error:
        raise ValueError(f"{path.name}: {error}") from None
    data.setdefault("name", path.stem)
    return data


def _read_json(path):
    # utf-8-sig also accepts the hidden mark that Excel and Notepad may add.
    with open(path, encoding="utf-8-sig") as file:
        try:
            raw = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"not valid JSON (line {error.lineno}: {error.msg}).") from None
    if not isinstance(raw, dict):
        raise ValueError("the file must contain one JSON object: { ... }.")

    data = {}
    for key, value in raw.items():
        if key in TEXT_FIELDS:
            data[key] = str(value)
        elif key in LIST_FIELDS:
            if not isinstance(value, list):
                raise ValueError(f"'{key}' must be a list, such as [7, 0, 1].")
            _check_length(value, f"'{key}'")
            for item in value:
                if not is_whole_number(item):
                    raise ValueError(f"'{key}' contains {item!r}. Use whole numbers, 0 or more.")
            data[key] = value
        elif key in NUMBER_FIELDS:
            if not is_whole_number(value, 1):
                raise ValueError(f"'{key}' must be a whole number of at least 1, not {value!r}.")
            data[key] = value
        elif key == "page_table":
            if not isinstance(value, dict):
                raise ValueError('\'page_table\' must look like {"0": 2, "1": 4}.')
            # JSON keys are always text. The text parser turns them into numbers.
            data[key] = parse_page_table(" ".join(f"{p}:{f}" for p, f in value.items()))
    return data


def _read_csv(path):
    data = {}
    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.reader(file):
            cells = [cell.strip() for cell in row if cell.strip()]
            if not cells or cells[0].startswith("#") or cells[0].lower() == "field":
                continue    # blank line, comment or heading
            key, text = cells[0].lower(), " ".join(cells[1:])
            if key in data:
                raise ValueError(f"'{key}' appears more than once.")
            if key in TEXT_FIELDS:
                data[key] = text
            elif key == "reference_string":
                data[key] = parse_reference_string(text)
            elif key == "addresses":
                data[key] = parse_addresses(text)
            elif key in NUMBER_FIELDS:
                data[key] = parse_number(text, f"'{key}'")
            elif key == "page_table":
                data[key] = parse_page_table(text)
    return data
