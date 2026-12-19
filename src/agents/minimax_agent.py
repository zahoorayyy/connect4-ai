import random

from src.agents import Agent
from src.evaluation import WIN_SCORE, zero_eval

INF = float("inf")


class MinimaxAgent(Agent):
    def __init__(self, depth=2, eval_fn=zero_eval, ordered=False, random_ties=True, seed=0, name=None):
        super().__init__()
        self.depth = depth
        self.eval_fn = eval_fn
        self.ordered = ordered
        self.random_ties = random_ties
        self.rng = random.Random(seed)
        self.name = name or f"Minimax(d={depth})"
        self.nodes = 0
        self.me = 1

    def _moves(self, board):
        return board.ordered_moves() if self.ordered else board.legal_moves()

    def select_move(self, board):
        board = board.copy()
        self.me = board.player
        self.nodes = 0
        scores = {}
        for col in self._moves(board):
            board.make_move(col)
            scores[col] = self._minimax(board, self.depth - 1, False)
            board.undo_move()
        self.last_nodes = self.nodes
        self.last_depth = self.depth
        best_value = max(scores.values())
        best = [c for c, v in scores.items() if v == best_value]
        return self.rng.choice(best) if self.random_ties else best[0]

    def _minimax(self, board, depth, maximizing):
        self.nodes += 1
        if board.winner:
            bonus = WIN_SCORE + depth
            return -bonus if maximizing else bonus
        if board.is_full():
            return 0
        if depth == 0:
            return self.eval_fn(board, self.me)
        if maximizing:
            value = -INF
            for col in self._moves(board):
                board.make_move(col)
                value = max(value, self._minimax(board, depth - 1, False))
                board.undo_move()
            return value
        value = INF
        for col in self._moves(board):
            board.make_move(col)
            value = min(value, self._minimax(board, depth - 1, True))
            board.undo_move()
        return value
