import unittest,tempfile
from pathlib import Path
from engine import Game,Pipe,Leaderboard,BIRD_X,FLOOR,PIPE_WIDTH,RADIUS

class EngineTests(unittest.TestCase):
    def test_seed(self):self.assertEqual(Game(9).pipes,Game(9).pipes)
    def test_flap(self):
        g=Game();g.flap();y=g.y;g.step();self.assertLess(g.y,y);self.assertEqual(g.state,'playing')
    def test_pause(self):
        g=Game();g.flap();g.toggle_pause();s=(g.y,g.ticks);g.step();self.assertEqual(s,(g.y,g.ticks));g.toggle_pause();self.assertEqual(g.state,'playing')
    def test_reset(self):
        g=Game();g.score=12;g.reset();self.assertEqual((g.state,g.score,g.ticks,len(g.pipes)),('ready',0,0,1))
    def test_floor_and_ceiling(self):
        g=Game();g.y=FLOOR-RADIUS;self.assertTrue(g.collides());g.y=RADIUS;self.assertTrue(g.collides())
    def test_gap_and_pipe_collision(self):
        g=Game();g.pipes.clear();g.pipes.append(Pipe(BIRD_X,275,160));g.y=275;self.assertFalse(g.collides());g.y=195;self.assertTrue(g.collides())
    def test_future_pipe_not_collision(self):
        g=Game();g.pipes.clear();g.pipes.append(Pipe(400,300,130));g.y=100;self.assertFalse(g.collides())
    def test_score_once(self):
        g=Game();g.flap();g.v=0;g.pipes.clear();g.pipes.append(Pipe(BIRD_X-RADIUS-PIPE_WIDTH-1,270,180));g.step();g.step();self.assertEqual(g.score,1)
    def test_deque_cleanup(self):
        g=Game();g.flap();g.pipes.clear();g.pipes.append(Pipe(-100,270,180,True));g.pipes.append(Pipe(300,270,180));g.step();self.assertEqual(len(g.pipes),1);self.assertGreater(g.pipes[0].x,0)
    def test_gap_bounds(self):
        g=Game(17)
        for i in range(100):
            last=g.last_center;g.score=i;g.spawn(600+i*230);p=g.pipes[-1];self.assertGreaterEqual(p.top,80);self.assertLessEqual(p.bottom,FLOOR-70);self.assertLessEqual(abs(p.center-last),85.000001)
    def test_difficulty_caps(self):
        g=Game();g.score=1000;self.assertEqual(g.speed,260);self.assertEqual(g.gap,130)
    def test_death_stops_simulation(self):
        g=Game();g.flap();g.y=FLOOR;g.v=1;g.step();self.assertEqual(g.state,'over');s=g.ticks;g.step();self.assertEqual(g.ticks,s)

    def test_seeded_replay(self):
        first, second = Game(42), Game(42)
        for tick in range(360):
            if tick % 60 == 0:
                first.flap()
                second.flap()
            first.step()
            second.step()
            self.assertEqual(
                (first.state, first.y, first.v, first.score, first.ticks, first.pipes),
                (second.state, second.y, second.v, second.score, second.ticks, second.pipes),
            )

    def test_pause_freezes_obstacles_and_score(self):
        g = Game(9)
        g.flap()
        g.step()
        g.toggle_pause()
        snapshot = (g.y, g.v, g.score, g.ticks, tuple(p.x for p in g.pipes))
        for _ in range(120):
            g.step()
        self.assertEqual(snapshot, (g.y, g.v, g.score, g.ticks, tuple(p.x for p in g.pipes)))
        g.toggle_pause()
        g.step()
        self.assertEqual(g.ticks, snapshot[3] + 1)


class ScoreTests(unittest.TestCase):
    def test_heap_and_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scores.json';b=Leaderboard(p,3)
            for n in [2,9,1,4,9,3]:b.add(n)
            self.assertEqual(b.scores(),[9,9,4]);b.save();self.assertEqual(Leaderboard(p,3).scores(),[9,9,4])
    def test_corrupt_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scores.json';p.write_text('not JSON');self.assertEqual(Leaderboard(p).scores(),[])
    def test_invalid_score(self):
        with tempfile.TemporaryDirectory() as d:
            b=Leaderboard(Path(d)/'scores.json');self.assertRaises(ValueError,b.add,-1);self.assertRaises(ValueError,b.add,True)

    def test_loading_mixed_scores_keeps_only_valid_top_entries(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'scores.json'
            p.write_text('[12, true, -3, 4, 9, 9, "100", 2.5, null]')
            self.assertEqual(Leaderboard(p, 3).scores(), [12, 9, 9])

    def test_single_entry_heap_retains_personal_best(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'nested' / 'scores.json'
            board = Leaderboard(p, limit=1)
            for score in [0, 4, 4, 2, 10, 5]:
                board.add(score)
            self.assertEqual(board.scores(), [10])
            board.save()
            self.assertEqual(Leaderboard(p, 1).scores(), [10])
