# Skyhop

A small Flappy Bird-inspired arcade game written in Python, with original vector graphics and a data structures and algorithms-focused game engine. No external game assets or third-party Python packages are required.

## Play

Python 3.10+ with Tkinter. On Windows, the standard Python installer normally includes Tcl/Tk; on Debian/Ubuntu, install `python3-tk` if needed.

```bash
python game.py
```

| Control | Action |
|---|---|
| Space / Up / Mouse click | Start, flap or retry |
| P | Pause / resume |
| R | Reset to menu |
| Esc | Exit |

Fly through the gaps without touching the pipes, ceiling or ground. Each cleared obstacle earns one point. Speed increases and gap size decreases every five points, within fixed bounds. The five highest finished-run scores are saved locally in `~/.skyhop/scores.json`.

## DSA in actual gameplay

| Concept | Application | Complexity |
|---|---|---|
| Deque | Ordered obstacle queue; append new pipes, remove expired pipes from front | O(1) per append/pop |
| Min-heap | Keep only the best K finished runs | O(log K) insertion/replacement, O(K) storage |
| Ordered linear scan | Skip passed pipes and stop collision search at the first future pipe | O(n) worst case; early termination |
| Hash set | Track held keys to avoid repeated keypress handling | O(1) expected membership / update |
| AABB collision detection | Compare bird bounds with overlapping obstacle bounds | O(1) per candidate |
| Constrained pseudorandom generation | Generate gap centres inside screen and transition bounds | O(1) per pipe |
| Fixed-timestep integration | Update velocity, position and collision at 120 simulation ticks/s | O(n) per tick for active pipes |
| Sorting | Display K retained high scores in descending order | O(K log K) |

Here n is the active obstacle count and K is the leaderboard capacity (5). Active obstacles are bounded by screen geometry and the spawn spacing; the game does not keep an ever-growing list of past pipes. See [algorithm notes](docs/ALGORITHMS.md) for invariants, trade-offs and interview exercises.

## Structure

```text
engine.py          GUI-independent physics, obstacle queue, scoring, leaderboard
game.py            Tkinter renderer, input and event loop
tests/             Engine and leaderboard unit tests
scripts/           Optional GUI smoke test
docs/              Algorithm notes
.github/workflows/ Automated unit-test workflow
```

## Test

```bash
python -m unittest discover -s tests -v
python scripts/gui_smoke.py
```

The second command requires a graphical display. On headless Linux with Xvfb installed, use `xvfb-run -a python scripts/gui_smoke.py`.

Verification: 15 unit tests passed locally. A Tkinter smoke test under Xvfb exercised start, pause/resume, game-over score saving and reset. Windows-specific behaviour and extended playtesting have not been verified. The GitHub Actions workflow is supplied; its hosted result has not yet been verified.

## Design notes

The engine is independent of rendering and uses an injectable random seed for deterministic tests. The GUI accumulates elapsed time and caps unusually long frames, then runs fixed simulation steps. Focus loss pauses play. Scores use a bounded heap and are written via a temporary file and replacement; a corrupt or unavailable file falls back to an empty leaderboard. The game is intentionally offline. Artwork is drawn programmatically; it does not use the original Flappy Bird assets.

AI-assisted portfolio implementation. Review, run and modify the code yourself before presenting it in an interview.
