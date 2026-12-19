import argparse

from src.board import Board, COLS
from src.agents.random_agent import RandomAgent
from src.agents.minimax_agent import MinimaxAgent
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.agents.iterative_agent import IterativeDeepeningAgent
from src.evaluation import evaluate

SYMBOLS = {1: "X", 2: "O"}


def build_agent(kind, depth, time_limit, seed):
    if kind == "random":
        return RandomAgent(seed)
    if kind == "minimax":
        return MinimaxAgent(depth=depth, seed=seed)
    if kind == "minimax-eval":
        return MinimaxAgent(depth=depth, eval_fn=evaluate, seed=seed, name=f"MinimaxEval(d={depth})")
    if kind == "alphabeta":
        return AlphaBetaAgent(depth=depth)
    if kind == "iterative":
        return IterativeDeepeningAgent(time_limit=time_limit)
    raise ValueError(f"unknown agent: {kind}")


def ask_human_move(board):
    legal = board.legal_moves()
    while True:
        text = input(f"Your move {legal}: ").strip()
        if text.isdigit() and int(text) in legal:
            return int(text)
        print("Invalid column, try again.")


def describe(agent):
    return (f"{agent.name} played, nodes={agent.last_nodes}, "
            f"time={agent.last_time:.3f}s, depth={agent.last_depth}")


def play(players, verbose=True):
    board = Board()
    while not board.is_terminal():
        if verbose:
            print()
            print(board)
            print(f"Player {SYMBOLS[board.player]} to move")
        agent = players[board.player]
        if agent is None:
            col = ask_human_move(board)
        else:
            col = agent.choose_move(board)
            if verbose:
                print(f"{describe(agent)}, column={col}")
        board.make_move(col)
    print()
    print(board)
    if board.winner:
        print(f"Winner: {SYMBOLS[board.winner]}")
    else:
        print("Draw")
    return board.winner


def parse_args():
    parser = argparse.ArgumentParser(description="Connect Four AI")
    parser.add_argument("--mode", choices=["human", "aivai"], default="human")
    parser.add_argument("--agent", default="alphabeta", help="AI opponent in human mode")
    parser.add_argument("--agent1", default="alphabeta", help="first player in aivai mode")
    parser.add_argument("--agent2", default="random", help="second player in aivai mode")
    parser.add_argument("--depth", type=int, default=5)
    parser.add_argument("--time", type=float, default=0.5, help="time limit for iterative agent")
    parser.add_argument("--ai-first", action="store_true", help="AI moves first in human mode")
    parser.add_argument("--seed", type=int, default=0)
    return parser.parse_args()


def main():
    args = parse_args()
    if args.mode == "human":
        ai = build_agent(args.agent, args.depth, args.time, args.seed)
        players = {1: ai, 2: None} if args.ai_first else {1: None, 2: ai}
        print(f"You are {'O' if args.ai_first else 'X'}. Columns are 0 to {COLS - 1}.")
    else:
        players = {
            1: build_agent(args.agent1, args.depth, args.time, args.seed),
            2: build_agent(args.agent2, args.depth, args.time, args.seed + 1),
        }
    play(players)


if __name__ == "__main__":
    main()
