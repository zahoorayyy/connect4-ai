import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from experiments.common import SEED, play_match, random_positions, summarize
from experiments.plotting import bar_plot, print_table, save_csv
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.agents.iterative_agent import IterativeDeepeningAgent


def calibrate_depth(budget, positions, max_depth=10):
    best = 1
    for depth in range(1, max_depth + 1):
        agent = AlphaBetaAgent(depth=depth, win_block_check=False)
        total = 0.0
        for board in positions:
            agent.choose_move(board)
            total += agent.last_time
        if total / len(positions) <= budget:
            best = depth
        else:
            break
    return best


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=40)
    parser.add_argument("--budgets", type=float, nargs="+", default=[0.05, 0.1, 0.25])
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    positions = random_positions(10, seed=args.seed)
    rows = []
    for budget in args.budgets:
        fixed_depth = calibrate_depth(budget, positions)
        iterative = IterativeDeepeningAgent(time_limit=budget)
        fixed = AlphaBetaAgent(depth=fixed_depth)
        result = summarize(*play_match(iterative, fixed, args.games, args.seed))
        rows.append({"budget_s": budget, "fixed_depth": fixed_depth, **result,
                     "iter_avg_time_ms": round(1000 * iterative.total_time / iterative.moves_played, 1),
                     "fixed_avg_time_ms": round(1000 * fixed.total_time / fixed.moves_played, 1)})
        print(f"budget {budget}s done")

    print_table(rows)
    save_csv("time_budget.csv", rows)
    bar_plot("time_budget.png", [f"{r['budget_s']}s vs d={r['fixed_depth']}" for r in rows],
             [r["score_rate"] for r in rows], "Iterative deepening score rate",
             f"Iterative deepening vs fixed depth, equal time ({args.games} games)",
             low=[r["ci_low"] for r in rows], high=[r["ci_high"] for r in rows],
             baseline=0.5, ylim=(0, 1))


if __name__ == "__main__":
    main()
