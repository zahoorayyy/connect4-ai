import math
import random
from itertools import combinations

from src.board import Board


def play_game(first, second, opening_plies=2, rng=None):
    rng = rng or random.Random()
    board = Board()
    for _ in range(opening_plies):
        board.make_move(rng.choice(board.legal_moves()))
    players = {1: first, 2: second}
    while not board.is_terminal():
        board.make_move(players[board.player].choose_move(board))
    return board.winner


def expected_score(rating_a, rating_b):
    return 1.0 / (1.0 + 10 ** ((rating_b - rating_a) / 400))


def update_ratings(rating_a, rating_b, score_a, k=32):
    expected_a = expected_score(rating_a, rating_b)
    new_a = rating_a + k * (score_a - expected_a)
    new_b = rating_b + k * ((1 - score_a) - (1 - expected_a))
    return new_a, new_b


def wilson_interval(successes, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - margin, centre + margin


def round_robin(agents, games_per_pair=20, k=32, start_rating=1000, seed=0, opening_plies=2):
    ratings = {a.name: float(start_rating) for a in agents}
    records = {a.name: {"wins": 0, "draws": 0, "losses": 0, "games": 0} for a in agents}
    for pair_index, (a, b) in enumerate(combinations(agents, 2)):
        for g in range(games_per_pair):
            rng = random.Random(seed + 1000 * pair_index + g // 2)
            first, second = (a, b) if g % 2 == 0 else (b, a)
            winner = play_game(first, second, opening_plies, rng)
            if winner == 0:
                score_a = 0.5
            else:
                winner_agent = first if winner == 1 else second
                score_a = 1.0 if winner_agent is a else 0.0
            ratings[a.name], ratings[b.name] = update_ratings(ratings[a.name], ratings[b.name], score_a, k)
            for agent, score in ((a, score_a), (b, 1 - score_a)):
                rec = records[agent.name]
                rec["games"] += 1
                if score == 1.0:
                    rec["wins"] += 1
                elif score == 0.0:
                    rec["losses"] += 1
                else:
                    rec["draws"] += 1
    intervals = {}
    for name, rec in records.items():
        points = rec["wins"] + 0.5 * rec["draws"]
        intervals[name] = wilson_interval(points, rec["games"])
    return {"ratings": ratings, "records": records, "intervals": intervals}
