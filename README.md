# Futoshiki Blitz — entry

A fast exact Futoshiki solver in pure Python. It keeps a bitmask domain per
cell, propagates row/column singletons, hidden singles and inequality
bounds (including static chain bounds), then branches on the
minimum-remaining-values cell.

In grading it reads the batch from `/input/<id>.in` and writes the solved
grids to `/output/<id>.out`. Run by hand, it also reads stdin:

```sh
python3 main.py < puzzles.txt
```

Entered in the make.fun bounty "Futoshiki Blitz: Fastest Inequality Grid
Solver" (https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).
