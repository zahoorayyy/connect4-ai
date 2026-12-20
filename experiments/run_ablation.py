import argparse
import pathlib
import sys
from functools import partial

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from experiments.common import SEED, play_match, summarize
from experiments.plotting import bar_plot, print_table, save_csv
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.evaluation import DEFAULT_WEIGHTS, evaluate, zero_eval


def variants():
    full = dict(DEFAULT_WEIGHTS)
    yield "Full evaluation", partial(evaluate, weights=full)
    for feature in ("center", "three", "two", "opp_three"):
        weights = dict(full)
        weights[feature] = 0
        yield f"Without {feature}", partial(evaluate, weights=weights)
    yield "No heuristic", zero_eval


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=100)
    parser.add_argument("--depth", type=int, default=4)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    opponent = AlphaBetaAgent(depth=args.depth, name="Reference")
    rows = []
    for name, eval_fn in variants():
        agent = AlphaBetaAgent(depth=args.depth, eval_fn=eval_fn, name=name)
        result = summarize(*play_match(agent, opponent, args.games, args.seed))
        rows.append({"variant": name, **result})
        print(f"{name} done")

    print_table(rows)
    save_csv("ablation.csv", rows)
    bar_plot("ablation.png", [r["variant"] for r in rows], [r["score_rate"] for r in rows],
             "Score rate vs full-evaluation reference",
             f"Evaluation ablation (depth {args.depth}, {args.games} games, seed {args.seed})",
             low=[r["ci_low"] for r in rows], high=[r["ci_high"] for r in rows],
             baseline=0.5, ylim=(0, 1))


if __name__ == "__main__":
    main()
