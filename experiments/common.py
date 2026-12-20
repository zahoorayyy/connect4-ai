import pathlib
import random

from src.board import Board
from src.elo import play_game, wilson_interval

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEED = 42


def play_match(agent, opponent, games, seed=SEED, opening_plies=2):
    wins = draws = losses = 0
    for g in range(games):
        rng = random.Random(seed + g // 2)
        first, second = (agent, opponent) if g % 2 == 0 else (opponent, agent)
        winner = play_game(first, second, opening_plies, rng)
        if winner == 0:
            draws += 1
        else:
            agent_won = (winner == 1) == (first is agent)
            wins += agent_won
            losses += not agent_won
    return wins, draws, losses


def summarize(wins, draws, losses):
    games = wins + draws + losses
    points = wins + 0.5 * draws
    low, high = wilson_interval(points, games)
    return {"games": games, "wins": wins, "draws": draws, "losses": losses,
            "score_rate": round(points / games, 3), "ci_low": round(low, 3), "ci_high": round(high, 3)}


def random_positions(count, min_plies=6, max_plies=16, seed=SEED):
    rng = random.Random(seed)
    positions = []
    while len(positions) < count:
        board = Board()
        for _ in range(rng.randint(min_plies, max_plies)):
            if board.is_terminal():
                break
            board.make_move(rng.choice(board.legal_moves()))
        if not board.is_terminal():
            positions.append(board)
    return positions
