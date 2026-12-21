"""A bounded inventory with an explicit hand slot and an all-or-nothing close."""

from collections import Counter
from dataclasses import dataclass, replace
from typing import Optional, Tuple


@dataclass(frozen=True)
class Stack:
    item: str
    count: int

    def __post_init__(self):
        if not isinstance(self.item, str) or not self.item.strip():
            raise ValueError("expected an item name")
        if type(self.count) is not int or not 1 <= self.count <= 64:
            raise ValueError("a stack holds 1 to 64 items")


Slot = Optional[Stack]


@dataclass(frozen=True)
class Inventory:
    slots: Tuple[Slot, ...]
    hand: Slot = None
    closed: bool = False

    def __post_init__(self):
        if not isinstance(self.slots, tuple) or any(
            s is not None and not isinstance(s, Stack) for s in (*self.slots, self.hand)
        ):
            raise ValueError("expected a tuple of stacks or empty slots")
        if self.closed and self.hand is not None:
            raise ValueError("cannot close while carrying a stack")

    def totals(self):
        counts = Counter()
        for stack in (*self.slots, self.hand):
            if stack:
                counts[stack.item] += stack.count
        return counts

    def click(self, index: int):
        """Pick up, drop, swap or top up. A full matching slot is a no-op."""
        if self.closed:
            raise RuntimeError("inventory is closed")
        if type(index) is not int or not 0 <= index < len(self.slots):
            raise IndexError(index)
        target, hand = self.slots[index], self.hand
        if target and hand and target.item == hand.item:
            moved = min(64 - target.count, hand.count)
            target = replace(target, count=target.count + moved)
            hand = replace(hand, count=hand.count - moved) if moved < hand.count else None
        else:
            target, hand = hand, target
        slots = self.slots[:index] + (target,) + self.slots[index + 1:]
        return Inventory(slots, hand)

    def close(self):
        """Fill matching stacks before empty slots. Return the original on failure."""
        if self.closed:
            return self
        trial = self
        for empty in (False, True):
            for index, slot in enumerate(trial.slots):
                if trial.hand is None:
                    return replace(trial, closed=True)
                if (slot is None) == empty and (empty or slot.item == trial.hand.item):
                    trial = trial.click(index)
        return self if trial.hand else replace(trial, closed=True)
