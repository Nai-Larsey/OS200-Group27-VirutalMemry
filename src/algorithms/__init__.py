"""The four page replacement algorithms.

Each is called the same way:  algorithm(references, frame_count) -> SimulationResult
"""
from algorithms.clock import clock
from algorithms.fifo import fifo
from algorithms.lru import lru
from algorithms.optimal import optimal

ALGORITHMS = {"FIFO": fifo, "LRU": lru, "Optimal": optimal, "Clock": clock}
