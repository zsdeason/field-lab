"""Run a small replay with a forced interruption after each click."""

from .inventory import Inventory, Stack
from .survival import View
from .terrain import observed_decision


def replay():
    view = View(frozenset(), (0, 0), frozenset(), frozenset({(0, 2)}),
                20, 20, 0, False, stopped=False)
    survey = [(x, z, True, (x, z) != (0, 1), True)
              for x in range(2) for z in range(3)]
    print("Direct path blocked:", observed_decision(view, survey))

    state = Inventory((Stack("stone", 60), Stack("stone", 12), Stack("wood", 2)))
    print("Starting inventory:", dict(state.totals()))
    for index in (1, 0, 2):
        state = state.click(index)
        recovered = state.close()
        if not recovered.closed or recovered.totals() != state.totals():
            raise RuntimeError("unexpected recovery result")
        print(f"Click {index} | carrying {state.hand} | recovered {dict(recovered.totals())}")


if __name__ == "__main__":
    replay()
