"""Module 2 tests: page replacement.   Owner: <ISAAC EZRA, 224IT02001299>"""
import unittest
from functools import lru_cache

from algorithms import ALGORITHMS, clock, fifo, lru, optimal
from modules.page_replacement import Playback, best_algorithms, compare_algorithms

BELADY = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
TEXTBOOK = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
LOOP = [1, 2, 3, 4] * 3


def fewest_possible_faults(references, frame_count):
    """Try EVERY possible victim at every fault and return the best total."""
    @lru_cache(maxsize=None)
    def search(position, memory):
        if position == len(references):
            return 0
        page = references[position]
        if page in memory:
            return search(position + 1, memory)
        if len(memory) < frame_count:
            return 1 + search(position + 1, memory | {page})
        return 1 + min(search(position + 1, (memory - {victim}) | {page})
                       for victim in memory)
    return search(0, frozenset())


class FifoTests(unittest.TestCase):
    def test_fault_totals(self):
        self.assertEqual(fifo(BELADY, 3).faults, 9)
        self.assertEqual(fifo(BELADY, 4).faults, 10)
        self.assertEqual(fifo(TEXTBOOK, 3).faults, 15)

    def test_frame_table_from_the_project_brief(self):
        steps = fifo([7, 0, 1, 2, 0], 3).steps
        self.assertEqual([step.frames for step in steps],
                         [(7, None, None), (7, 0, None), (7, 0, 1), (2, 0, 1), (2, 0, 1)])
        self.assertEqual([step.fault for step in steps], [True, True, True, True, False])

    def test_a_hit_does_not_protect_a_page(self):
        self.assertEqual(fifo([1, 2, 1, 3], 2).steps[3].evicted, 1)


class LruTests(unittest.TestCase):
    def test_fault_totals(self):
        self.assertEqual(lru(BELADY, 3).faults, 10)
        self.assertEqual(lru(BELADY, 4).faults, 8)
        self.assertEqual(lru(TEXTBOOK, 3).faults, 12)

    def test_a_hit_protects_a_page(self):
        # Page 1 was just used again, so 3 pushes out 2 (FIFO would evict 1).
        self.assertEqual(lru([1, 2, 1, 3], 2).steps[3].evicted, 2)

    def test_loop_bigger_than_memory_never_hits(self):
        self.assertEqual(lru(LOOP, 3).hits, 0)
        self.assertEqual(lru(LOOP, 4).faults, 4)


class OptimalTests(unittest.TestCase):
    def test_fault_totals(self):
        self.assertEqual(optimal(BELADY, 3).faults, 7)
        self.assertEqual(optimal(BELADY, 4).faults, 6)
        self.assertEqual(optimal(TEXTBOOK, 3).faults, 9)

    def test_evicts_a_page_never_used_again(self):
        self.assertEqual(optimal([1, 2, 3, 1], 2).steps[2].evicted, 2)

    def test_evicts_the_furthest_next_use(self):
        # When 4 arrives, page 1 is needed next, then 2, and 3 last of all.
        self.assertEqual(optimal(BELADY, 3).steps[3].evicted, 3)

    def test_no_choice_of_victims_can_do_better(self):
        for references in (BELADY, TEXTBOOK, LOOP):
            for frames in (1, 2, 3, 4):
                with self.subTest(references=references, frames=frames):
                    self.assertEqual(optimal(references, frames).faults,
                                     fewest_possible_faults(references, frames))


class ClockTests(unittest.TestCase):
    def test_fault_totals(self):
        self.assertEqual(clock(BELADY, 3).faults, 9)
        self.assertEqual(clock(BELADY, 4).faults, 10)
        self.assertEqual(clock(TEXTBOOK, 3).faults, 14)

    def test_bits_hand_and_second_chance(self):
        # By hand: loading 4 clears every bit and evicts 1. The hit on 2 sets its
        # bit again, so 5 skips 2 and evicts 3. (FIFO would evict 2.)
        steps = clock([1, 2, 3, 4, 2, 5], 3).steps
        self.assertEqual([(s.frames, s.reference_bits, s.hand) for s in steps[2:]],
                         [((1, 2, 3), (1, 1, 1), 0), ((4, 2, 3), (1, 0, 0), 1),
                          ((4, 2, 3), (1, 1, 0), 1), ((4, 2, 5), (1, 0, 1), 0)])
        self.assertEqual(steps[5].evicted, 3)


class EdgeCaseTests(unittest.TestCase):
    """Every check runs on all four algorithms."""

    def check_all(self, references, frames, faults):
        for name, algorithm in ALGORITHMS.items():
            with self.subTest(name):
                self.assertEqual(algorithm(references, frames).faults, faults)

    def test_empty_reference_string(self):
        self.check_all([], 3, 0)
        self.assertEqual(fifo([], 3).hit_ratio, 0)

    def test_one_frame(self):
        self.check_all([1, 2, 1, 1, 2], 1, 4)

    def test_repeated_page(self):
        self.check_all([5] * 10, 3, 1)

    def test_more_frames_than_unique_pages(self):
        self.check_all([1, 2, 1, 3, 2], 10, 3)

    def test_invalid_frames_and_pages(self):
        for algorithm in ALGORITHMS.values():
            for references, frames in (([1], 0), ([1], -1), ([1], 2.5), ([1], True),
                                       ([-1], 2), (["a"], 2), ([1.5], 2)):
                with self.subTest(references=references, frames=frames), \
                        self.assertRaises(ValueError):
                    algorithm(references, frames)


class ComparisonAndPlaybackTests(unittest.TestCase):
    def test_all_four_use_the_same_input(self):
        results = compare_algorithms(BELADY, 3)
        self.assertEqual({name: result.faults for name, result in results.items()},
                         {"FIFO": 9, "LRU": 10, "Optimal": 7, "Clock": 9})
        self.assertEqual(best_algorithms(results), ["Optimal"])

    def test_ratios(self):
        result = fifo(BELADY, 3)    # 9 faults and 3 hits in 12 references
        self.assertEqual((result.hits, result.hit_ratio, result.fault_ratio), (3, 0.25, 0.75))

    def test_playback_moves_both_ways_and_stops_at_the_ends(self):
        playback = Playback(fifo([7, 0], 2))
        self.assertIsNone(playback.current_step)
        self.assertEqual(playback.back(), 0)
        self.assertEqual([playback.forward() for _ in range(3)], [1, 2, 2])
        self.assertTrue(playback.at_end)
        playback.back()
        self.assertEqual(playback.current_step.page, 7)


if __name__ == "__main__":
    unittest.main()
