from dataclasses import replace
import unittest
from lab.survival import View, Decision, decide


class Survival(unittest.TestCase):
    scene = View(frozenset({(-1,0),(0,0),(0,1),(1,1),(2,1),(2,0)}),
                 (0,0), frozenset({(-1,0)}), frozenset({(2,0)}), 20, 20, 1, False)

    def test_default_and_mid_step_stop(self):
        self.assertEqual(decide(self.scene), Decision("hold","anchor"))
        view = replace(self.scene, stopped=False)
        self.assertEqual(decide(view).action, "step")
        self.assertEqual(decide(replace(view, position=(0,1), stopped=True, hunger=2)),
                         Decision("hold","anchor"))

    def test_walk_around_gap(self):
        view = replace(self.scene, stopped=False)
        for next_block in ((0,1),(1,1),(2,1),(2,0)):
            self.assertEqual(decide(view), Decision("step","supplies",next_block))
            view = replace(view, position=next_block)
        self.assertEqual(decide(view), Decision("inspect","supplies"))

    def test_lost_footing_and_new_obstacle(self):
        for missing in ((0,0),(1,1)):
            view = replace(self.scene, stopped=False, clear=self.scene.clear - {missing})
            self.assertEqual(decide(view).action, "hold")

    def test_replan_before_eating(self):
        view = replace(self.scene, stopped=False, position=(0,1), hunger=10)
        self.assertEqual(decide(view), Decision("eat","recover"))
        for danger in (dict(night=True), dict(health=6)):
            urgent = replace(view, **danger)
            self.assertEqual(decide(urgent), Decision("step","shelter",(0,0)))
            self.assertEqual(decide(replace(urgent, position=(-1,0))).action, "eat")
            self.assertEqual(decide(replace(urgent, position=(-1,0), food=0)).action, "hold")
