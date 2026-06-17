# 数字华容道 / 15-Puzzle

A pure-Python (stdlib only) console implementation of the classic **sliding
puzzle** (a.k.a. 15-puzzle / fifteen-puzzle / 数字华容道). Slide tiles into
the blank to restore numerical order. Bilingual UI (中文 / English),
configurable board size (3×3 / 4×4 / 5×5), guaranteed-solvable random
shuffle, A* hint, undo, persistent settings, top-10 leaderboard, and
minimal terminal-bell SFX.

> Goal: arrange tiles `1, 2, 3, ..., N²-1` in row-major order with the blank
> in the bottom-right corner, in as few moves as possible.

## Rules

- An `N×N` grid holds tiles `1..N²-1` plus one **blank** square.
- On each turn the player slides any tile that is **horizontally or vertically
  adjacent** to the blank — that tile moves into the blank, and the blank
  takes its previous position.
- The puzzle is solved when tiles read `1, 2, …, N²-1` left-to-right,
  top-to-bottom, with the blank in the bottom-right corner.
- The game shuffles via a random walk from the goal, so every starting
  position is **guaranteed solvable**.

## Features

- Three board sizes: 3×3 (8-puzzle), 4×4 (classic 15-puzzle), 5×5 (24-puzzle)
- A* search with Manhattan-distance heuristic for the **hint** command
  (returns the optimal next move within a configurable expansion budget)
- Bilingual: 中文 / English (toggle in Settings → 1)
- Persistent settings → `~/.fifteenpuzzle_settings.json`
- Persistent top-10 leaderboard → `~/.fifteenpuzzle_scores.json`
- Sound on/off + 4-level volume (terminal bell `\a`)
- Undo / reshuffle / hint / quit commands
- Pure Python 3 stdlib — no third-party packages

## Quickstart

```bash
git clone https://github.com/jkrandom-sudo/fifteen-puzzle.git
cd fifteen-puzzle
python3 game.py
```

## In-game commands

At your turn prompt:

| Input              | Effect                                              |
|--------------------|-----------------------------------------------------|
| `w` / `up`         | Slide a tile **up** (blank moves down)              |
| `s` / `down`       | Slide a tile **down**                               |
| `a` / `left`       | Slide a tile **left**                               |
| `d` / `right`      | Slide a tile **right**                              |
| `u`                | Undo the last move (or slide-up at start)           |
| `h`                | Hint — show the recommended slide direction         |
| `r`                | Reshuffle (start over with a new random scramble)   |
| `q`                | Abandon round, return to menu                       |

> Direction names refer to the **tile's** motion. The blank moves opposite.
> WASD-style controls (`w/a/s/d`) and word controls (`up`/`down`/`left`/`right`)
> are both accepted.

## Scoring

```
score = size × size × 100 − moves       (clamped to ≥ 0)
```

So a quicker solve scores higher, and bigger boards have more headroom. A
4×4 solve in 80 moves scores 1520; a 3×3 solve in 25 moves scores 875.

## Project layout

```
fifteen-puzzle/
├── game.py            # menu + round loop + parse_move
├── board.py           # Board class, slide rules, solvability check, shuffle
├── solver.py          # A* + Manhattan heuristic + hint()
├── i18n.py            # zh / en strings + t() helper
├── settings.py        # JSON settings persistence
├── score.py           # JSON leaderboard persistence
├── sound.py           # terminal-bell SFX
├── tests/
│   ├── test_board.py
│   ├── test_solver.py
│   ├── test_modules.py
│   ├── test_game.py
│   └── run_tests.py
└── README.md
```

## Running tests

```bash
python3 tests/run_tests.py
```

78 tests cover goal-grid construction, blank tracking, the inversion-based
solvability rule, slide legality, shuffle outputs (always solvable), undo,
A* solver correctness on random scrambles, hint determinism, settings/score
persistence, sound output, i18n fallbacks, and the menu / round loop flow
via a scripted-input helper.

## License

MIT
