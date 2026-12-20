import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from experiments.common import SEED, play_match, random_positions, summarize
from experiments.plotting import line_plot, print_table, save_csv
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.agents.minimax_agent import MinimaxAgent
from src.agents.random_agent import RandomAgent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=100)
    parser.add_argument("--positions", type=int, default=20)
    parser.add_argument("--depths", type=int, nargs="+", default=[2, 4, 6, 8])
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    positions = random_positions(args.positions, seed=args.seed)
    rows = []
    for depth in args.depths:
        agent = AlphaBetaAgent(depth=depth, win_block_check=False)
        nodes = times = tables = 0
        for board in positions:
            agent.choose_move(board)
            nodes += agent.last_nodes
            times += agent.last_time
            tables += agent.last_table_size
        n = len(positions)
        agent = AlphaBetaAgent(depth=depth, win_block_check=False)
        vs_random = summarize(*play_match(agent, RandomAgent(args.seed), args.games, args.seed, opening_plies=0))
        baseline = MinimaxAgent(depth=2, seed=args.seed)
        vs_baseline = summarize(*play_match(agent, baseline, args.games, args.seed))
        row = {"depth": depth, "games_each": args.games,
               "score_vs_random": vs_random["score_rate"],
               "wins_losses_draws_vs_random": f"{vs_random['wins']}/{vs_random['losses']}/{vs_random['draws']}",
               "score_vs_minimax_d2": vs_baseline["score_rate"],
               "ci_low_vs_minimax_d2": vs_baseline["ci_low"], "ci_high_vs_minimax_d2": vs_baseline["ci_high"],
               "wins_losses_draws_vs_minimax_d2": f"{vs_baseline['wins']}/{vs_baseline['losses']}/{vs_baseline['draws']}",
               "avg_nodes": round(nodes / n), "avg_time_ms": round(1000 * times / n, 2),
               "avg_table_entries": round(tables / n)}
        rows.append(row)
        print(f"depth {depth} done")

    print_table(rows)
    save_csv("depth_study.csv", rows)
    depths = [r["depth"] for r in rows]
    line_plot("depth_winrate.png", depths, {"vs Random": [r["score_vs_random"] for r in rows],
               "vs Minimax depth 2 (baseline)": [r["score_vs_minimax_d2"] for r in rows]},
              "Search depth", "Score rate", f"Decision quality vs depth ({args.games} games, seed {args.seed})")
    line_plot("depth_cost.png", depths, {"Nodes per move": [r["avg_nodes"] for r in rows]},
              "Search depth", "Average nodes expanded", "Temporal cost vs depth", logy=True)
    line_plot("depth_time.png", depths, {"Time per move (ms)": [r["avg_time_ms"] for r in rows]},
              "Search depth", "Average time per move (ms)", "Time per move vs depth", logy=True)
    line_plot("depth_space.png", depths, {"Transposition table entries": [r["avg_table_entries"] for r in rows]},
              "Search depth", "Average table entries", "Spatial cost vs depth", logy=True)


if __name__ == "__main__":
    main()
