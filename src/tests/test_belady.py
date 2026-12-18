"""Module 3 tests: Belady's Anomaly.   Owner: <Ernest Aboagye, 224IT02001287>"""
import random
import unittest

from modules.belady_anomaly import (Anomaly, explain, faults_by_frames, find_anomalies,
                                    run_experiment)

BELADY = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]


class FaultsByFramesTests(unittest.TestCase):
    def test_hand_worked_totals(self):
        for name, faults in (("FIFO", [12, 12, 9, 10, 5]), ("LRU", [12, 12, 10, 8, 5]),
                             ("Optimal", [12, 9, 7, 6, 5])):
            with self.subTest(name):
                self.assertEqual(faults_by_frames(name, BELADY, 1, 5),
                                 dict(zip(range(1, 6), faults)))

    def test_range_includes_both_ends(self):
        self.assertEqual(list(faults_by_frames("FIFO", BELADY, 3, 6)), [3, 4, 5, 6])

    def test_invalid_ranges(self):
        for low, high in ((5, 3), (0, 3), (-1, 2)):
            with self.subTest(low=low, high=high), self.assertRaises(ValueError):
                faults_by_frames("FIFO", BELADY, low, high)


class AnomalyDetectionTests(unittest.TestCase):
    def test_anomaly_is_found(self):
        self.assertEqual(find_anomalies({3: 9, 4: 10, 5: 5}), [Anomaly(3, 4, 9, 10)])

    def test_equal_faults_are_not_an_anomaly(self):
        self.assertEqual(find_anomalies({1: 12, 2: 12, 3: 8}), [])

    def test_more_than_one_anomaly(self):
        self.assertEqual(len(find_anomalies({1: 5, 2: 6, 3: 4, 4: 7})), 2)

    def test_one_or_no_frame_counts(self):
        self.assertEqual(find_anomalies({3: 9}), [])
        self.assertEqual(find_anomalies({}), [])

    def test_classic_string_from_start_to_end(self):
        experiment = run_experiment(BELADY, 3, 6, ("FIFO", "LRU", "Optimal"))
        self.assertEqual(experiment.anomalies,
                         {"FIFO": [Anomaly(3, 4, 9, 10)], "LRU": [], "Optimal": []})
        self.assertIn("FIFO: Belady's Anomaly OCCURRED (3 to 4 frames: 9 to 10 faults).",
                      explain(experiment))

    def test_explanation_without_an_anomaly(self):
        text = " ".join(explain(run_experiment([1, 2, 3, 1], 1, 4)))
        self.assertIn("FIFO: no anomaly", text)
        self.assertNotIn("OCCURRED", text)

    def test_lru_and_optimal_never_show_it(self):
        generator = random.Random(1)    # fixed seed: the same strings every time
        for _ in range(50):
            references = [generator.randrange(8) for _ in range(40)]
            experiment = run_experiment(references, 1, 9, ("LRU", "Optimal"))
            self.assertEqual(experiment.anomalies, {"LRU": [], "Optimal": []})


if __name__ == "__main__":
    unittest.main()
