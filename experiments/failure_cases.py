import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from experiments.common import SEED, random_positions
from experiments.plotting import DATA_DIR, draw_board, ensure_dirs
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.evaluation import WIN_SCORE

INF = float("inf")


def deep_analysis(board, shallow_col, depth):
    agent = AlphaBetaAgent(depth=depth, win_block_check=False)
    agent._prepare(board)
    work = board.copy()
    best_col, best_value = agent._root_search(work, depth)
    work.make_move(shallow_col)
    shallow_value = agent._alphabeta(work, depth - 1, -INF, INF, False)
    return best_col, best_value, shallow_value


def classify(best_value, shallow_value):
    if shallow_value <= -WIN_SCORE and best_value > -WIN_SCORE:
        return "horizon_forced_loss"
    if best_value >= WIN_SCORE and shallow_value < WIN_SCORE:
        return "missed_forced_win"
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shallow", type=int, default=4)
    parser.add_argument("--deep", type=int, default=8)
    parser.add_argument("--positions", type=int, default=150)
    parser.add_argument("--per-type", type=int, default=1)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    ensure_dirs()
    agent = AlphaBetaAgent(depth=args.shallow)
    found = {"horizon_forced_loss": [], "missed_forced_win": []}
    report = [f"Failure cases: agent depth {args.shallow} vs reference depth {args.deep}, seed {args.seed}", ""]

    for index, board in enumerate(random_positions(args.positions, 8, 22, args.seed)):
        if all(len(v) >= args.per_type for v in found.values()):
            break
        if agent._quick_move(board) is not None:
            continue
        col = agent.choose_move(board)
        best_col, best_value, shallow_value = deep_analysis(board, col, args.deep)
        kind = classify(best_value, shallow_value)
        if kind and len(found[kind]) < args.per_type:
            number = len(found[kind]) + 1
            found[kind].append(index)
            title = f"{kind} #{number}: agent plays {col}, deep search prefers {best_col}"
            marks = {col: (f"agent {col}", "#d03a3a")}
            if best_col != col:
                marks[best_col] = (f"best {best_col}", "#1a7f37")
            draw_board(board, f"failure_{kind}_{number}.png", title, marks)
            report += [title, str(board), f"player to move: {'X' if board.player == 1 else 'O'}",
                       f"depth {args.shallow} agent move: {col}, deep value of that move: {shallow_value}",
                       f"depth {args.deep} best move: {best_col}, deep value: {best_value}", ""]
            print(title)

    for kind, items in found.items():
        print(f"{kind}: found {len(items)}")
    path = DATA_DIR / "failure_cases.txt"
    path.write_text("\n".join(report))
    print(f"saved {path}")


if __name__ == "__main__":
    main()
