import unittest
from itertools import product

from lab.inventory import Inventory, Stack


class RecoveryTests(unittest.TestCase):
    def test_partial_merge_then_swap(self):
        initial = Inventory((Stack("ore", 60), Stack("ore", 12), Stack("wood", 2)))
        partial = initial.click(1).click(0)
        self.assertEqual(partial.hand, Stack("ore", 8))
        swapped = partial.click(2)
        self.assertEqual(swapped.hand, Stack("wood", 2))
        self.assertEqual(swapped.close().slots,
                         (Stack("ore", 64), Stack("wood", 2), Stack("ore", 8)))
        self.assertEqual(swapped.close().totals(), initial.totals())

    def test_no_space_rolls_back_even_after_partial_merge(self):
        full = Inventory((Stack("ore", 63), Stack("wood", 1)), Stack("ore", 2))
        self.assertIs(full.close(), full)
        self.assertFalse(full.closed)

    def test_prioritizes_matching_stacks(self):
        state = Inventory((None, Stack("ore", 55), Stack("ore", 61)), Stack("ore", 12))
        self.assertEqual(state.close().slots, (None, Stack("ore", 64), Stack("ore", 64)))

    def test_small_state_space(self):
        choices = [None, Stack("ore", 1), Stack("ore", 63), Stack("ore", 64), Stack("wood", 2)]
        for left, right, hand in product(choices, repeat=3):
            start = Inventory((left, right), hand)
            for clicks in product((0, 1), repeat=4):
                current = start
                for index in clicks:
                    current = current.click(index)
                    end = current.close()
                    self.assertEqual(current.totals(), start.totals())
                    self.assertEqual(end.totals(), start.totals())
                    self.assertEqual(end.close(), end)
                    capacity = sum(64 if s is None else 64 - s.count
                                   for s in current.slots
                                   if s is None or (current.hand and s.item == current.hand.item))
                    self.assertEqual(end.closed, not current.hand or current.hand.count <= capacity)
                    if not end.closed:
                        self.assertIs(end, current)

    def test_invalid_inputs_and_click_after_close(self):
        for amount in (True, 0, 65, -1, 1.5):
            with self.assertRaises(ValueError):
                Stack("ore", amount)
        state = Inventory((None,))
        for index in (-1, 1, True):
            with self.assertRaises(IndexError):
                state.click(index)
        with self.assertRaises(RuntimeError):
            state.close().click(0)
