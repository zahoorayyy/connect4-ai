import random

from src.board import Board
from src.evaluation import evaluate, WIN_R
from src.agents.random_agent import RandomAgent
from src.agents.minimax_agent import MinimaxAgent
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.agents.iterative_agent import IterativeDeepeningAgent
from src.elo import expected_score, update_ratings, wilson_interval, play_game


def play(moves):
    board = Board()
    for col in moves:
        board.make_move(col)
    return board


def test_window_count():
    assert WIN_R.shape[0] == 69


def test_random_agent_plays_legal_moves():
    agent = RandomAgent(seed=1)
    board = play([0] * 6)
    for _ in range(20):
        assert agent.choose_move(board) in board.legal_moves()


def test_alphabeta_takes_immediate_win():
    board = play([0, 1, 0, 1, 0, 6])
    assert AlphaBetaAgent(depth=3).choose_move(board) == 0


def test_alphabeta_blocks_opponent_win():
    board = play([0, 1, 0, 1, 0])
    assert AlphaBetaAgent(depth=3).choose_move(board) == 0
    board = play([0, 6, 1, 6, 2])
    assert AlphaBetaAgent(depth=3).choose_move(board) == 3


def test_search_finds_win_without_shortcut():
    board = play([0, 1, 0, 1, 0, 6])
    agent = AlphaBetaAgent(depth=3, win_block_check=False)
    assert agent.choose_move(board) == 0


def test_alphabeta_matches_minimax():
    minimax = MinimaxAgent(depth=4, eval_fn=evaluate, ordered=True, random_ties=False)
    alphabeta = AlphaBetaAgent(depth=4, use_tt=False, win_block_check=False)
    rng = random.Random(11)
    for _ in range(8):
        board = Board()
        for _ in range(rng.randint(0, 12)):
            board.make_move(rng.choice(board.legal_moves()))
        if board.is_terminal():
            continue
        assert minimax.choose_move(board) == alphabeta.choose_move(board)
        assert alphabeta.last_nodes <= minimax.last_nodes


def test_pruning_reduces_nodes():
    minimax = MinimaxAgent(depth=4, eval_fn=evaluate, ordered=True, random_ties=False)
    alphabeta = AlphaBetaAgent(depth=4, use_tt=False, win_block_check=False)
    board = Board()
    minimax.choose_move(board)
    alphabeta.choose_move(board)
    assert alphabeta.last_nodes < minimax.last_nodes


def test_agents_do_not_modify_board():
    board = play([3, 3, 2])
    before = board.grid.copy()
    for agent in (MinimaxAgent(depth=3), AlphaBetaAgent(depth=4), IterativeDeepeningAgent(time_limit=0.05)):
        agent.choose_move(board)
        assert (board.grid == before).all()
        assert len(board.history) == 3


def test_iterative_agent_respects_time_limit():
    agent = IterativeDeepeningAgent(time_limit=0.2)
    agent.choose_move(Board())
    assert agent.last_time < 0.6
    assert agent.last_depth >= 1


def test_evaluation_is_antisymmetric_for_center_play():
    board = play([3])
    assert evaluate(board, 1) > 0
    assert evaluate(board, 2) < 0


def test_alphabeta_beats_random():
    wins = 0
    for seed in range(6):
        winner = play_game(AlphaBetaAgent(depth=3), RandomAgent(seed), rng=random.Random(seed))
        wins += winner == 1
    assert wins == 6


def test_elo_math():
    assert abs(expected_score(1000, 1000) - 0.5) < 1e-9
    new_a, new_b = update_ratings(1000, 1000, 1.0)
    assert new_a > 1000 > new_b
    assert abs((new_a + new_b) - 2000) < 1e-9


def test_wilson_interval_bounds():
    low, high = wilson_interval(50, 100)
    assert 0 < low < 0.5 < high < 1
    assert wilson_interval(0, 0) == (0.0, 0.0)
