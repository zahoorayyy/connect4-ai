import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from experiments.common import SEED
from experiments.plotting import bar_plot, print_table, save_csv
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.agents.iterative_agent import IterativeDeepeningAgent
from src.agents.minimax_agent import MinimaxAgent
from src.agents.random_agent import RandomAgent
from src.elo import round_robin


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=20, help="games per pair")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    agents = [
        RandomAgent(args.seed),
        MinimaxAgent(depth=2, seed=args.seed),
        MinimaxAgent(depth=3, seed=args.seed),
        AlphaBetaAgent(depth=2),
        AlphaBetaAgent(depth=4),
        AlphaBetaAgent(depth=6),
        IterativeDeepeningAgent(time_limit=0.1),
    ]
    result = round_robin(agents, games_per_pair=args.games, seed=args.seed)

    rows = []
    for agent in agents:
        rec = result["records"][agent.name]
        low, high = result["intervals"][agent.name]
        rows.append({"agent": agent.name, "elo": round(result["ratings"][agent.name]), **rec,
                     "score_rate": round((rec["wins"] + 0.5 * rec["draws"]) / rec["games"], 3),
                     "ci_low": round(low, 3), "ci_high": round(high, 3),
                     "avg_nodes_per_move": round(agent.total_nodes / max(agent.moves_played, 1)),
                     "avg_time_ms_per_move": round(1000 * agent.total_time / max(agent.moves_played, 1), 2)})
    rows.sort(key=lambda r: -r["elo"])
    print_table(rows)
    save_csv("elo_ratings.csv", rows)
    bar_plot("elo_ratings.png", [r["agent"] for r in rows], [r["elo"] for r in rows],
             "Elo rating (start 1000, K = 32)", f"Round-robin Elo ({args.games} games per pair, seed {args.seed})")
    bar_plot("elo_score_rate.png", [r["agent"] for r in rows], [r["score_rate"] for r in rows],
             "Overall score rate", "Score rate with 95% Wilson interval",
             low=[r["ci_low"] for r in rows], high=[r["ci_high"] for r in rows], baseline=0.5, ylim=(0, 1))


if __name__ == "__main__":
    main()
