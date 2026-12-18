"""Module 1 tests: paging and the TLB.   Owner: <EMMANUEL NAI LARSEY, 224IT02001290>"""
import unittest
from pathlib import Path

from modules.input_data import load_input_file
from modules.paging_tlb import (PagingConfig, PagingSimulator, effective_access_time,
                                generate_page_table, page_references, split_address)

DATA = Path(__file__).resolve().parent.parent / "data"
TABLE = {0: 5, 1: 2, 2: 7, 3: 0}


def make(**changes):
    """A simulator with 8 pages and 8 frames of 1024 bytes and a 2-entry TLB."""
    settings = dict(page_size=1024, frame_count=8, virtual_pages=8, tlb_size=2,
                    page_table=TABLE)
    settings.update(changes)
    return PagingSimulator(PagingConfig(**settings))


class AddressTranslationTests(unittest.TestCase):
    def test_page_number_and_offset(self):
        self.assertEqual(split_address(1030, 1024), (1, 6))    # 1030 = 1 x 1024 + 6

    def test_first_and_last_byte_of_a_page(self):
        self.assertEqual(split_address(1023, 1024), (0, 1023))
        self.assertEqual(split_address(1024, 1024), (1, 0))

    def test_physical_address(self):
        record = make().translate(1030)    # page 1 is in frame 2: 2 x 1024 + 6
        self.assertEqual((record.frame, record.physical_address), (2, 2054))

    def test_frame_zero_is_a_real_frame(self):
        simulator = make()
        first, second = simulator.translate(3077), simulator.translate(3077)
        self.assertFalse(first.page_fault)
        self.assertEqual(first.physical_address, 5)    # page 3 is in frame 0
        self.assertTrue(second.tlb_hit)

    def test_addresses_become_a_reference_string(self):
        self.assertEqual(page_references([100, 1030, 2048], 1024), [0, 1, 2])


class TlbTests(unittest.TestCase):
    def test_hits_misses_and_ratios(self):
        # By hand: 100 miss, 1030 miss, 200 HIT, 2048 miss, 1500 miss
        simulator = make()
        hits = [simulator.translate(a).tlb_hit for a in (100, 1030, 200, 2048, 1500)]
        self.assertEqual(hits, [False, False, True, False, False])
        self.assertEqual((simulator.tlb_hits, simulator.tlb_misses), (1, 4))
        self.assertEqual(simulator.page_table_lookups, 4)
        self.assertAlmostEqual(simulator.hit_ratio, 0.2)
        self.assertAlmostEqual(simulator.miss_ratio, 0.8)

    def test_full_tlb_removes_least_recently_used(self):
        # Pages 0, 1, 0, 2 with 2 entries. The hit protects page 0, so 1 leaves.
        simulator = make()
        for address in (0, 1024, 0):
            simulator.translate(address)
        record = simulator.translate(2048)
        self.assertEqual(record.tlb_evicted, 1)
        self.assertEqual(record.tlb_after, [(0, 5), (2, 7)])

    def test_tlb_miss_is_not_a_page_fault(self):
        record = make().translate(0)
        self.assertFalse(record.tlb_hit)
        self.assertFalse(record.page_fault)
        self.assertEqual(record.outcome, "TLB Miss")

    def test_effective_access_time(self):
        # 0.8 x (10 + 100) + 0.2 x (10 + 200) = 130
        self.assertAlmostEqual(effective_access_time(0.8, 10, 100), 130)


class PageFaultTests(unittest.TestCase):
    def test_page_is_loaded_into_lowest_free_frame(self):
        # Frames 0, 2, 5 and 7 are used, so page 4 goes to frame 1.
        # 5000 = 4 x 1024 + 904, so the physical address is 1 x 1024 + 904.
        simulator = make()
        record = simulator.translate(5000)
        self.assertTrue(record.page_fault)
        self.assertEqual((record.frame, record.physical_address), (1, 1928))
        self.assertEqual(simulator.page_table_rows()[4], (4, 1, 1))
        self.assertTrue(simulator.translate(5000).tlb_hit)

    def test_loading_switched_off(self):
        simulator = make(load_on_fault=False)
        for _ in range(2):
            record = simulator.translate(5000)
            self.assertTrue(record.page_fault)
            self.assertIsNone(record.physical_address)
        self.assertEqual(simulator.tlb.entries(), [])
        self.assertEqual(simulator.page_table_rows()[4], (4, None, 0))

    def test_replaced_page_also_leaves_the_tlb(self):
        # Both frames are in use. Page 2 replaces page 0 (least recently used).
        simulator = make(tlb_size=4, frame_count=2, virtual_pages=4, page_table={0: 1, 1: 0})
        simulator.translate(0)
        simulator.translate(1024)
        record = simulator.translate(2048)
        self.assertEqual((record.page_evicted, record.frame), (0, 1))
        self.assertNotIn(0, dict(simulator.tlb.entries()))
        self.assertTrue(simulator.translate(0).page_fault)

    def test_earlier_records_do_not_change(self):
        simulator = make()
        first = simulator.translate(0)
        simulator.translate(1024)
        self.assertEqual(first.tlb_after, [(0, 5)])


class InvalidInputTests(unittest.TestCase):
    def test_invalid_virtual_addresses(self):
        simulator = make()    # 8 pages x 1024 bytes: addresses 0 to 8191
        simulator.translate(8191)
        for bad in (8192, -1, 1.5, "10", True):
            with self.subTest(address=bad), self.assertRaises(ValueError):
                simulator.translate(bad)
        self.assertEqual(len(simulator.history), 1)

    def test_invalid_settings(self):
        for changes in ({"page_size": 1000}, {"page_size": 0}, {"frame_count": 0},
                        {"frame_count": -2}, {"tlb_size": 0}, {"virtual_pages": 0},
                        {"virtual_pages": 5000}, {"memory_size": 5000}):
            with self.subTest(changes), self.assertRaises(ValueError):
                make(**changes)

    def test_invalid_page_tables(self):
        for table in ({0: 8}, {8: 0}, {0: 1, 1: 1}):
            with self.subTest(table), self.assertRaises(ValueError):
                make(page_table=table)

    def test_generated_table_is_always_valid(self):
        for pages, frames in ((1, 1), (8, 8), (4, 16), (64, 8)):
            with self.subTest(pages=pages, frames=frames):
                table = generate_page_table(pages, frames, seed=1)
                make(virtual_pages=pages, frame_count=frames, page_table=table)


class SampleFileTests(unittest.TestCase):
    def test_every_sample_file_can_be_translated(self):
        for path in DATA.glob("*.json"):
            with self.subTest(path.name):
                data = load_input_file(path)
                simulator = PagingSimulator(PagingConfig(
                    data["page_size"], data["physical_frames"], data["virtual_pages"],
                    data["tlb_size"], data["page_table"]))
                for address in data["addresses"]:
                    simulator.translate(address)


if __name__ == "__main__":
    unittest.main()
