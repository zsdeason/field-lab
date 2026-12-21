"""Replay one detached flat-lab survey. No client, server or control interface."""
from dataclasses import replace

from lab.survival import decide


def observed_decision(view, samples):
    """Replace the whole map from (x, z, grass_below, air_at_feet, air_at_head).

    All probes must belong to one survey at one elevation. Missing, repeated
    or inconclusive columns cannot establish footing. Goals come from view.
    """
    if view.stopped:
        return decide(view)
    seen = set()
    clear = set()
    if samples is None:
        return decide(replace(view, clear=frozenset()))
    for row in samples:
        if not isinstance(row, (tuple, list)) or len(row) != 5:
            return decide(replace(view, clear=frozenset()))
        x, z, grass, feet, head = row
        if type(x) is not int or type(z) is not int:
            return decide(replace(view, clear=frozenset()))
        cell = (x, z)
        if cell in seen:
            clear.discard(cell)
        elif grass is True and feet is True and head is True:
            clear.add(cell)
        seen.add(cell)
    return decide(replace(view, clear=frozenset(clear)))
