import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from experiments.common import SEED, random_positions
from experiments.plotting import line_plot, print_table, save_csv
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.agents.minimax_agent import MinimaxAgent
from src.evaluation import evaluate

VARIANTS = {
    "Alpha-Beta": dict(use_ordering=False, use_tt=False),
    "AB + move ordering": dict(use_ordering=True, use_tt=False),
    "AB + ordering + TT": dict(use_ordering=True, use_tt=True),
}


def measure(agent, positions):
    moves, nodes, times, tables = [], 0, 0.0, 0
    for board in positions:
        moves.append(agent.choose_move(board))
        nodes += agent.last_nodes
        times += agent.last_time
        tables += agent.last_table_size
    n = len(positions)
    return moves, nodes / n, 1000 * times / n, tables / n


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--positions", type=int, default=20)
    parser.add_argument("--depths", type=int, nargs="+", default=[2, 3, 4, 5])
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    positions = random_positions(args.positions, seed=args.seed)
    rows = []
    for depth in args.depths:
        ref_plain = MinimaxAgent(depth=depth, eval_fn=evaluate, ordered=False, random_ties=False)
        ref_ordered = MinimaxAgent(depth=depth, eval_fn=evaluate, ordered=True, random_ties=False)
        plain_moves, mm_nodes, mm_time, _ = measure(ref_plain, positions)
        ordered_moves, _, _, _ = measure(ref_ordered, positions)
        rows.append({"depth": depth, "variant": "Minimax", "positions": len(positions),
                     "avg_nodes": round(mm_nodes), "avg_time_ms": round(mm_time, 2),
                     "avg_table_entries": 0, "same_move_as_minimax_pct": 100.0, "node_reduction_x": 1.0})
        for name, options in VARIANTS.items():
            agent = AlphaBetaAgent(depth=depth, win_block_check=False, eval_fn=evaluate, **options)
            moves, nodes, time_ms, tables = measure(agent, positions)
            reference = ordered_moves if options["use_ordering"] else plain_moves
            same = 100 * sum(a == b for a, b in zip(moves, reference)) / len(positions)
            rows.append({"depth": depth, "variant": name, "positions": len(positions),
                         "avg_nodes": round(nodes), "avg_time_ms": round(time_ms, 2),
                         "avg_table_entries": round(tables), "same_move_as_minimax_pct": round(same, 1),
                         "node_reduction_x": round(mm_nodes / nodes, 1)})
        print(f"depth {depth} done")

    print_table(rows)
    save_csv("pruning_compare.csv", rows)
    depths = args.depths
    names = ["Minimax"] + list(VARIANTS)
    line_plot("pruning_nodes.png", depths,
              {n: [r["avg_nodes"] for r in rows if r["variant"] == n] for n in names},
              "Search depth", "Average nodes expanded", "Nodes expanded: Minimax vs Alpha-Beta variants", logy=True)
    line_plot("pruning_time.png", depths,
              {n: [r["avg_time_ms"] for r in rows if r["variant"] == n] for n in names},
              "Search depth", "Average time per move (ms)", "Time per move: Minimax vs Alpha-Beta variants", logy=True)


if __name__ == "__main__":
    main()
