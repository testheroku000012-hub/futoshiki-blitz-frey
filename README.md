# futoshiki-blitz-frey

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/testheroku000012-hub/futoshiki-blitz-frey/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/testheroku000012-hub/futoshiki-blitz-frey/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure Python 3.13 (standard library only).
Each cell keeps its candidate values as a bitmask. A work queue carries
every shrink: a settled cell leaves its row and column, and each
inequality pushes both bounds through still-empty cells, so a chain of
inequalities tightens every cell on it before any guessing. The opening
domains are trimmed by the longest inequality chain through each cell,
hidden singles are folded out of every row and column with two bitmask
accumulators (seen once / seen twice), and search branches on the
smallest open domain, most constrained first.

Input is a batch: line 1 is `T`, then per puzzle `N K`, the `N` grid
rows (`0` for empty), and `K` inequality lines `r1 c1 r2 c2` meaning
`grid[r1][c1] < grid[r2][c2]`. In grading the batch is read from the
single `/input/<id>.in` file and the solved grids are written to
`/output/<id>.out`; run by hand it reads stdin and writes stdout.

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=rcae6s1a&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
