# Algorithms and design decisions

## Obstacle management

The deque contains pipes ordered by x coordinate. Every simulation step subtracts the same distance from all pipes, preserving their order. New pipes append at the right with positive spacing; expired pipes are removed from the left. This gives amortised O(1) insertion and removal without the shifting cost of list.pop(0). Each tick updates and renders active pipes in O(n) time. Memory is O(n), with n bounded by the viewport and spawn spacing. Scoring checks only relevant pipes and marks each cleared obstacle exactly once.

## Collision and motion

The bird has a fixed x coordinate and moves vertically. Its collision rectangle extends 14 pixels in each direction; the decorative beak is outside the hitbox. For a pipe, horizontal overlap is checked first, then the bird must fit completely in the gap. Touching a boundary counts as a collision. Ordered pipes let the scan stop once a pipe begins to the right of the bird. The check is O(n) worst case, O(1) per candidate. This is an AABB approximation, not exact sprite-mask collision.

Semi-implicit Euler integration at 120 Hz updates velocity before position. Gravity is 980 px/s², flap velocity is -305 px/s, fall speed is capped at 480 px/s. With these caps a simulation step moves at most 4 px vertically and about 2.17 px horizontally; this reduces tunnelling risk. This is not a general continuous-collision solver. The visual frame rate is independent of the simulation step rate. Elapsed time is capped after a stall to avoid an unbounded catch-up loop.

## Procedural generation

Each pipe's gap centre is sampled uniformly from the intersection of the screen-safe range and the previous centre ±85 px. Difficulty increases every five cleared pipes, but speed is capped at 260 px/s and gap width is floored at 130 px. These bounds aim to avoid sudden difficulty spikes; they do not constitute a mathematical guarantee that every sequence is beatable. Playtesting remains useful.

## Leaderboard

A min-heap of capacity K stores the top scores, including ties. While it has fewer than K entries, push. Otherwise compare the new score with the minimum, and replace the root only when the new score is greater. By induction the heap contains the best K observed values (with arbitrary equal-score selection). Insertion/replacement costs O(log K), rejection O(1), and storage O(K). Display uses sorting at O(K log K). Persistence stores only the retained scores, not a complete run history.

## State machine

Ready → Playing → Over. Playing ↔ Paused. Reset returns to Ready from any state; action in Over resets and starts. Paused/Ready/Over do not advance simulation. The GUI records a finished score once before accepting a normal retry. Input uses a set of held keys for expected O(1) membership checks; OS autorepeat behaviour may vary.

## Interview exercises

- Replace the deque with a list and explain the cost of removing from the front.
- Prove the top-K heap invariant with an example sequence, including tied scores.
- Add a deterministic replay based on input ticks, and explain the storage trade-off.
- Write tests for exact edge contact, simultaneous scoring and collision, and invalid save data.
- Compare AABB, circle-rectangle and pixel-mask collision detection.
- Explain why the engine can be tested without a GUI and why the time-step cap matters.
