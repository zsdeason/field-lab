from dataclasses import replace
import unittest

from lab.survival import Decision, View
from lab.terrain import observed_decision


# Detached cold lab survey, feet Y=-60. Each row tests grass, air, air.
# A stocked chest occupies (0, 3). Goals and player stats are synthetic.
SURVEY = (
    (-1, 1, True, True, True),
    (0, 1, True, True, True),
    (1, 1, True, True, True),
    (-1, 2, True, True, True),
    (0, 2, True, True, True),
    (1, 2, True, True, True),
    (-1, 3, True, True, True),
    (0, 3, True, False, True),
    (1, 3, True, True, True),
    (-1, 4, True, True, True),
    (0, 4, True, True, True),
    (1, 4, True, True, True),
    (-1, 5, True, True, True),
    (0, 5, True, True, True),
    (1, 5, True, True, True),
)


class Terrain(unittest.TestCase):
    view = View(frozenset({(0, 3)}), (0, 2), frozenset({(0, 1)}),
                frozenset({(0, 4)}), 20, 20, 0, False, stopped=False)

    def test_replay_and_retreat(self):
        self.assertEqual(observed_decision(self.view, SURVEY),
                         Decision("step", "supplies", (1, 2)))
        self.assertEqual(observed_decision(replace(self.view, night=True), SURVEY),
                         Decision("step", "shelter", (0, 1)))

    def test_no_stale_route_through_chest(self):
        lane = [row for row in SURVEY if row[0] == 0]
        self.assertEqual(observed_decision(self.view, lane), Decision("hold", "no safe route"))

    def test_incomplete_or_duplicate_footing(self):
        here = (0, 2, True, True, True)
        for rows in [None, [], [here, (0, 3)], [here, here], [(0, 2, False, True, True)],
                     [(0, 2, True, True, None)], [(0, 2, True, 1, True)],
                     [(0.0, 2, True, True, True)]]:
            self.assertEqual(observed_decision(self.view, rows), Decision("hold", "uncertain"))

    def test_stop_precedes_survey(self):
        self.assertEqual(observed_decision(replace(self.view, stopped=True), None),
                         Decision("hold", "anchor"))
