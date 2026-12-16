"""Smoke test for the real Tk GUI; run from the project root with a display."""
import sys
import tempfile
import time
import tkinter as tk
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from game import App
from engine import FLOOR

with tempfile.TemporaryDirectory() as folder:
    root = tk.Tk()
    app = App(root, Path(folder) / 'scores.json')
    try:
        root.update()
        root.focus_force()
        root.update()
        def press(key):
            root.event_generate(f'<KeyPress-{key}>')
            root.event_generate(f'<KeyRelease-{key}>')
            root.update()
        press('space')
        assert app.game.state == 'playing'
        press('p')
        assert app.game.state == 'paused'
        press('p')
        assert app.game.state == 'playing'
        app.game.score = 3  # controlled test fixture, not an achieved score
        app.game.y = FLOOR
        for _ in range(8):
            time.sleep(.02)
            root.update()
        assert app.game.state == 'over' and app.saved
        assert app.board.scores() == [3]
        assert (Path(folder) / 'scores.json').exists()
        press('r')
        assert app.game.state == 'ready' and app.game.score == 0
    finally:
        root.destroy()
print('GUI smoke test passed')
