"""
Module name   : checks (shared)
Description   : A small check that all three modules use.
Module owner  : Shared by the whole group
Main responsibilities:
    * Decide whether a value is a whole number that is large enough.
"""


def is_whole_number(value, minimum=0):
    # In Python, True and False also count as int, so they are refused here.
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum
