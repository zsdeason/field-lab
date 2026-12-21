"""Offline flat-grid survival exercise. No Minecraft connection or input executor."""
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class View:
    # Coordinates in blocks, +x east, +z south. Only witnessed walkable cells.
    clear: frozenset
    position: tuple
    shelter: frozenset
    supplies: frozenset
    health: int
    hunger: int
    food: int
    night: bool
    stopped: bool = True


@dataclass(frozen=True)
class Decision:
    action: str
    goal: str
    destination: tuple = ()


def decide(view):
    """Return one proposed step. Recompute from a fresh observation after each step."""
    if view.stopped:
        return Decision("hold", "anchor")
    if (view.position not in view.clear or not 0 < view.health <= 20
            or not 0 <= view.hunger <= 20 or view.food < 0):
        return Decision("hold", "uncertain")
    retreat = view.night or view.health <= 8
    home = view.position in view.shelter
    if view.food and view.hunger <= 14 and (home or not retreat):
        return Decision("eat", "recover")
    goal, targets = ("shelter", view.shelter) if retreat else ("supplies", view.supplies)
    if view.position in targets:
        return Decision("hold" if retreat else "inspect", goal)

    # Breadth first over known flat footing. Carry the first step only.
    queue = deque([(view.position, None)])
    seen = {view.position}
    while queue:
        (x, z), first = queue.popleft()
        for cell in ((x, z-1), (x+1, z), (x, z+1), (x-1, z)):
            if cell in seen or cell not in view.clear:
                continue
            step = first or cell
            if cell in targets:
                return Decision("step", goal, step)
            seen.add(cell)
            queue.append((cell, step))
    return Decision("hold", "no safe route")
