"""Deterministic fixed-step game engine, independent of the GUI."""
from collections import deque
from dataclasses import dataclass
import heapq
import random
import json
import tempfile
from pathlib import Path

WIDTH, HEIGHT, FLOOR = 480, 640, 570
BIRD_X, RADIUS, PIPE_WIDTH = 116, 14, 66
DT = 1 / 120

@dataclass
class Pipe:
    x: float
    center: float
    gap: float
    scored: bool = False

    @property
    def top(self): return self.center - self.gap / 2
    @property
    def bottom(self): return self.center + self.gap / 2

class Game:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.reset()

    def reset(self):
        self.y, self.v = 270., 0.
        self.score, self.ticks = 0, 0
        self.state = 'ready'
        self.pipes = deque()
        self.last_center = 275.
        self.spawn(520.)

    @property
    def level(self): return 1 + self.score // 5
    @property
    def speed(self): return min(260., 155. + 12 * (self.level - 1))
    @property
    def gap(self): return max(130., 182. - 6 * (self.level - 1))

    def spawn(self, x):
        # Bound gap-centre transitions as well as distance from screen edges.
        low, high = 80 + self.gap/2, FLOOR - 70 - self.gap/2
        lo, hi = max(low, self.last_center-85), min(high, self.last_center+85)
        center = self.rng.uniform(lo, hi)
        self.pipes.append(Pipe(x, center, self.gap))
        self.last_center = center

    def flap(self):
        if self.state == 'ready': self.state = 'playing'
        if self.state == 'playing': self.v = -305.

    def toggle_pause(self):
        if self.state == 'playing': self.state = 'paused'
        elif self.state == 'paused': self.state = 'playing'

    def collides(self):
        if self.y-RADIUS <= 0 or self.y+RADIUS >= FLOOR: return True
        # Ordered deque: skip left-side pipes, stop at first future pipe.
        for p in self.pipes:
            if p.x > BIRD_X+RADIUS: break
            if p.x+PIPE_WIDTH < BIRD_X-RADIUS: continue
            if self.y-RADIUS <= p.top or self.y+RADIUS >= p.bottom: return True
        return False

    def step(self):
        if self.state != 'playing': return
        self.ticks += 1
        self.v = min(480., self.v + 980 * DT)
        self.y += self.v * DT
        speed = self.speed
        for p in self.pipes: p.x -= speed*DT
        if self.collides():
            self.state = 'over'; return
        for p in self.pipes:
            if not p.scored and p.x+PIPE_WIDTH < BIRD_X-RADIUS:
                p.scored = True; self.score += 1
            if p.x > BIRD_X+RADIUS: break
        while self.pipes and self.pipes[0].x+PIPE_WIDTH < 0:
            self.pipes.popleft()
        if not self.pipes or self.pipes[-1].x <= WIDTH-208:
            self.spawn(self.pipes[-1].x+230 if self.pipes else WIDTH+40)

class Leaderboard:
    """Bounded min-heap; ties are allowed, each entry is a finished run."""
    def __init__(self, path, limit=5):
        if type(limit) is not int or limit < 1:
            raise ValueError('limit must be a positive integer')
        self.path, self.limit, self.heap = Path(path), limit, []
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(data,list): raise ValueError('invalid scores')
            for n in data:
                if type(n) is int and n >= 0: self.add(n)
        except (OSError, ValueError): pass

    def add(self, score):
        if type(score) is not int or score < 0: raise ValueError('invalid score')
        if len(self.heap)<self.limit: heapq.heappush(self.heap, score)
        elif score>self.heap[0]: heapq.heapreplace(self.heap,score)

    def scores(self): return sorted(self.heap, reverse=True)

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Each save owns its temporary file, avoiding collisions between processes.
        temp = None
        try:
            with tempfile.NamedTemporaryFile(
                mode='w', encoding='utf-8', dir=self.path.parent,
                prefix=f'.{self.path.name}.', suffix='.tmp', delete=False,
            ) as stream:
                temp = Path(stream.name)
                json.dump(self.scores(), stream)
            temp.replace(self.path)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)
