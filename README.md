# connect4-ai
# AlphaConnect: An Adaptive Alpha-Beta Search Agent for Connect Four

CS272 Artificial Intelligence term project (BSAI-2k25, Fall 2026), NUST SEECS, Department of Computing.
Project P07: Connect Four AI. Individual submission.

**Author:** HAMZA ZAHOOR : 554239 
**Repository:** https://github.com/zahoorayyy/connect4-ai

## Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Project structure](#project-structure)
4. [Installation](#installation)
5. [Usage](#usage)
6. [Problem formulation](#problem-formulation)
7. [Agents](#agents)
8. [Experiments and results](#experiments-and-results)
9. [Completeness and optimality](#completeness-and-optimality)
10. [Failure cases and limitations](#failure-cases-and-limitations)
11. [Reproducibility](#reproducibility)
12. [Acknowledgements](#acknowledgements)

## Overview

Connect Four is a deterministic, fully observable, two-player zero-sum game with about 4.5 trillion positions, so exhaustive search is impossible and pruning plus heuristics are essential. This project implements the game, a set of baselines, and an Alpha-Beta agent with a heuristic evaluation function, then compares them with controlled experiments on temporal cost, spatial cost and decision quality, and analyses where the agent fails.

## Features

- Complete game environment with make/undo moves, win and draw detection, and a console interface (human vs AI, AI vs AI)
- Baselines: random agent and plain Minimax (depth 2 or 3, no pruning)
- Proposed agent: Alpha-Beta pruning, heuristic evaluation, move ordering, transposition table, immediate win/block check
- Advancement A: iterative deepening with a per-move time budget (anytime search)
- Advancement B: Elo-rated round-robin tournament with 95% Wilson confidence intervals
- 27 unit tests and six reproducible experiment scripts that generate every table and figure

## Project structure

```
connect4-ai/
├── main.py              console game (human vs AI, AI vs AI)
├── conftest.py          lets pytest find the src package
├── requirements.txt     pinned package versions
├── src/
│   ├── board.py         rules, win detection, make/undo
│   ├── evaluation.py    heuristic evaluation and weights
│   ├── elo.py           round-robin, Elo ratings, Wilson intervals
│   └── agents/          random, minimax, alphabeta, iterative agents
├── tests/               27 unit tests
├── experiments/         experiment scripts, shared helpers, plotting
└── results/
    ├── data/            CSV tables and failure-case report
    └── plots/           figures
```

## Installation

Tested with Python 3.15.3, numpy 2.5.5, matplotlib 3.11.2 and pytest 9.2.0.
Hardware: [your CPU, RAM].

```
git clone https://github.com/zahoorayyy/connect4-ai.git
cd connect4-ai
pip install -r requirements.txt
python -m pytest
```

## Usage

Play against the AI (you are X and move first, columns 0 to 6):

```
python main.py
python main.py --depth 6
python main.py --agent iterative --time 1.0
python main.py --ai-first
python main.py --mode aivai --agent1 alphabeta --agent2 random
```

Agent names: `random`, `minimax`, `minimax-eval`, `alphabeta`, `iterative`.

Run the experiments from the project root, one at a time. Each prints a table and saves a CSV in `results/data` and figures in `results/plots`:

```
python experiments/run_depth_study.py --games 100 --depths 2 4 6 8
python experiments/run_pruning_compare.py
python experiments/run_ablation.py
python experiments/run_time_budget.py
python experiments/run_elo.py
python experiments/failure_cases.py
```

Add `--games` (or `--positions`) with a smaller number for a quick trial.

## Problem formulation

| Element | Definition |
|---|---|
| State | 6x7 grid (empty, X, O) and the player to move |
| Actions | Any column that is not full (at most 7) |
| Transition | The disc drops to the lowest empty cell and the turn switches |
| Terminal test | Four in a row, or a full board (draw) |
| Utility | Win +1,000,000 (plus remaining depth, so faster wins score higher), loss negative of that, draw 0 |
| Cutoff value | Heuristic evaluation at the depth limit |

## Agents

| Agent | Description |
|---|---|
| Random | Uniformly random legal column |
| Minimax (d=2, d=3) | Plain Minimax, win/loss-only evaluation, no pruning (baseline) |
| Alpha-Beta (d=2, 4, 6) | Alpha-Beta with heuristic evaluation, move ordering (center columns first), transposition table, win/block check |
| Iterative deepening | Searches depth 1, 2, 3 and so on until the time limit, and returns the best move of the last finished depth |

**Evaluation function** (from the player's point of view): `3 x (own minus opponent discs in the center column) + 5 x (windows with 3 own and 1 empty) + 2 x (windows with 2 own and 2 empty) - 4 x (windows with 3 opponent and 1 empty)`, over all 69 four-cell windows. Weights are in `src/evaluation.py`.

## Experiments and results

All experiments use seed 42. Games alternate the first player, and random openings are shared by both colours. Score rate counts a draw as half a win.

### 1. Depth study (Alpha-Beta, 100 games per opponent)

| Depth | Nodes/move | Time/move | Table entries | Score vs Random | Score vs Minimax d=2 (95% CI) |
|---|---|---|---|---|---|
| 2 | 26 | 2.8 ms | 7 | 1.00 | 0.915 (0.844 to 0.955) |
| 4 | 395 | 34.2 ms | 100 | 1.00 | 0.990 (0.946 to 0.998) |
| 6 | 3,567 | 341.8 ms | 829 | 1.00 | 1.000 (0.963 to 1.000) |
| 8 | 25,591 | 1,884.7 ms | 5,832 | 1.00 | 1.000 (0.963 to 1.000) |

Deeper search plays better but cost grows roughly 7 to 15 times per two extra plies. Costs are averaged over the same 20 fixed positions.

![Decision quality vs depth](results/plots/depth_winrate.png)
![Nodes vs depth](results/plots/depth_cost.png)

### 2. Pruning comparison (20 fixed positions)

| Depth | Variant | Nodes/move | Time/move | Table entries | Same move as Minimax | Node reduction |
|---|---|---|---|---|---|---|
| 5 | Minimax | 16,585 | 2,048 ms | 0 | 100% | 1.0x |
| 5 | Alpha-Beta | 2,477 | 223 ms | 0 | 100% | 6.7x |
| 5 | AB + move ordering | 1,382 | 102 ms | 0 | 100% | 12.0x |
| 5 | AB + ordering + TT | 1,106 | 84 ms | 292 | 100% | 15.0x |
| 4 | Minimax | 2,542 | 287 ms | 0 | 100% | 1.0x |
| 4 | AB + ordering + TT | 395 | 39 ms | 100 | 100% | 6.4x |

Pruning removes most of the work without changing the chosen move.

![Pruning nodes](results/plots/pruning_nodes.png)

### 3. Evaluation ablation (depth 4, 100 games vs full-evaluation reference)

| Variant | W / D / L | Score rate | 95% CI |
|---|---|---|---|
| Full evaluation (control) | 50 / 0 / 50 | 0.500 | 0.404 to 0.596 |
| Without center | 46 / 9 / 45 | 0.505 | 0.409 to 0.601 |
| Without three | 41 / 7 / 52 | 0.445 | 0.351 to 0.543 |
| Without two | 45 / 6 / 49 | 0.480 | 0.385 to 0.577 |
| Without opponent-threat | 38 / 0 / 62 | 0.380 | 0.291 to 0.478 |
| No heuristic | 13 / 7 / 80 | 0.165 | 0.105 to 0.250 |

The heuristic clearly helps and opponent-threat is the most important feature. The center, three and two features show no significant effect at depth 4, an inconclusive result, likely because search already sees many short tactics those features score.

![Ablation](results/plots/ablation.png)

### 4. Iterative deepening vs fixed depth (equal time, 40 games)

| Budget | Fixed depth | W / D / L | Score rate | 95% CI | Avg time (iterative / fixed) |
|---|---|---|---|---|---|
| 0.05 s | 4 | 22 / 3 / 15 | 0.588 | 0.434 to 0.726 | 56.9 / 13.6 ms |
| 0.10 s | 5 | 20 / 3 / 17 | 0.537 | 0.387 to 0.682 | 103.5 / 64.3 ms |
| 0.25 s | 5 | 20 / 1 / 19 | 0.512 | 0.363 to 0.659 | 229.5 / 102.8 ms |

No significant difference in strength. Iterative deepening uses more of the budget, but it always respects the time limit and adapts to each position.

### 5. Elo round-robin (7 agents, 20 games per pair)

| Agent | Elo | W / D / L | Score rate (95% CI) |
|---|---|---|---|
| AlphaBeta d=6 | 1410 | 102 / 0 / 18 | 0.850 (0.775 to 0.903) |
| IterDeepening 0.1 s | 1339 | 101 / 0 / 19 | 0.842 (0.766 to 0.896) |
| AlphaBeta d=4 | 1247 | 85 / 1 / 34 | 0.713 (0.626 to 0.786) |
| AlphaBeta d=2 | 1026 | 66 / 1 / 53 | 0.554 (0.465 to 0.640) |
| Minimax d=3 | 797 | 37 / 2 / 81 | 0.317 (0.240 to 0.404) |
| Minimax d=2 | 660 | 24 / 2 / 94 | 0.208 (0.145 to 0.289) |
| Random | 521 | 2 / 0 / 118 | 0.017 (0.005 to 0.059) |

AlphaBeta d=2 beats Minimax d=3 although it searches one ply less, which shows the value of the evaluation function. Elo is relative: ratings start at 1000 (K = 32) and depend on game order, so compare gaps, not absolute values.

![Elo ratings](results/plots/elo_ratings.png)

## Completeness and optimality

- **Completeness:** Minimax and Alpha-Beta are complete on the finite game tree when searched to terminal states. With a depth limit the agent can still miss a forced win that lies beyond its horizon (see failure cases).
- **Optimality:** Alpha-Beta returns the same value as Minimax (optimal against a perfect opponent) only if the search reaches terminal states. With a depth limit, the move is optimal only with respect to the heuristic evaluation. The pruning experiment confirms Alpha-Beta matches Minimax in 100% of tested positions.
- **Complexity:** Minimax visits about b^d nodes, and Alpha-Beta with good ordering about b^(d/2) in the best case (b is at most 7). Space is O(d) for the search stack plus the transposition table.

## Failure cases and limitations

Full details and board diagrams are in `results/data/failure_cases.txt` and `results/plots`.

1. **Walks into a forced loss (horizon effect).** The depth-4 agent plays column 4, which loses by force, because the loss only appears at depth 8. The deeper search prefers column 3.

![Horizon failure](results/plots/failure_horizon_forced_loss_1.png)

2. **Misses a forced win beyond its horizon.** The depth-4 agent plays column 3 instead of column 4, which wins by force. The heuristic rates its own move as good, but the win is too deep to see.

![Missed win](results/plots/failure_missed_forced_win_1.png)

Limitations: the evaluation weights are hand-set and not tuned; the ablation shows no clear effect for three of the four features at depth 4; search is single-threaded Python, so depth 8 already takes about 1.9 s per move.

## Reproducibility

Random seed 42 in every experiment. Search depths, time budgets, evaluation weights (`center 3, three 5, two 2, opp_three 4`), game counts and Elo settings (start 1000, K = 32) are set in the scripts and shown in the printed tables. Package versions are pinned in `requirements.txt`.

## Acknowledgements

Generative AI (Claude) was used as assistance for code structure, test design and drafting this README. All code was reviewed, run and understood by the author. Reference: Russell and Norvig, *Artificial Intelligence: A Modern Approach*, adversarial search chapter.
