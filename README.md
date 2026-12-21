# Field Lab

What should happen if an inventory closes halfway through a transfer? This offline Python simulation checks whether every item can be accounted for after a pickup, partial merge or swap. A second model plans one step at a time over a fresh grid survey.

## Reproduce the interruption

Python 3.9 or newer. No packages, game client or server required.

```sh
python3 -m lab
python3 -m unittest discover -s tests -v
```

The replay starts with 72 stone and two wood. Each row is a separate chance to interrupt the same sequence.

| Action | Slot 0 | Slot 1 | Slot 2 | In hand |
| --- | --- | --- | --- | --- |
| Start | 60 stone | 12 stone | 2 wood | Empty |
| Pick up slot 1 | 60 stone | Empty | 2 wood | 12 stone |
| Fill slot 0 | 64 stone | Empty | 2 wood | 8 stone |
| Swap with slot 2 | 64 stone | Empty | 8 stone | 2 wood |
| Close | 64 stone | 2 wood | 8 stone | Empty |

[Inventory.close](lab/inventory.py) tries matching stacks first, then empty slots. If the entire hand cannot fit, it returns the original open inventory. Immutable states make this rollback explicit.

[The bounded test](tests/test_inventory.py) explores 125 starting states and 16 four-click sequences. At each of 8,000 interruption points it checks item counts, repeatability and whether the available space permits closing. This covers the stated model with two slots, five possible slot values and a stack limit of 64.

## Navigation under uncertainty

[Terrain](lab/terrain.py) rebuilds the map from one survey. A missing or repeated column cannot prove a cell is safe. [The planner](lab/survival.py) uses breadth-first search, returns only the first step and changes its goal to shelter at night or low health. [Replay tests](tests/test_terrain.py) show what happens when an obstacle blocks the direct route.

The model assumes a flat grid and a single actor. It does not simulate network delays, gravity or changes by another player.

Project by Rain, developed with AI assistance.
