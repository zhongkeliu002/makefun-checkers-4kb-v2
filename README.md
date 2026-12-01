# makefun-checkers-4kb-v2

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/zhongkeliu002/makefun-checkers-4kb-v2/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/zhongkeliu002/makefun-checkers-4kb-v2/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

A 4 KB checkers engine for the [make.fun bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201): the strongest checkers engine in 4,096 bytes of Python.

Design: iterative-deepening negamax with alpha-beta pruning, a transposition table, capture-only quiescence search, and an endgame material evaluation (material lead is amplified as pieces come off the board, with piece-square terms for men and kings). Fixed node budget per move (15,000 nodes) — no clock, no unseeded randomness, so every trial replays move for move.

Run: `python3 -P -s main.py` with `MAKEFUN_ENV_URL` pointing at the contest env. Standard library only.
