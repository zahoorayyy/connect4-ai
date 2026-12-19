import time

from src.agents import Agent, SearchTimeout
from src.evaluation import WIN_SCORE, evaluate

INF = float("inf")
EXACT, LOWER, UPPER = 0, 1, 2


class AlphaBetaAgent(Agent):
    def __init__(self, depth=4, eval_fn=evaluate, use_ordering=True, use_tt=True,
                 win_block_check=True, name=None):
        super().__init__()
        self.depth = depth
        self.eval_fn = eval_fn
        self.use_ordering = use_ordering
        self.use_tt = use_tt
        self.win_block_check = win_block_check
        self.name = name or f"AlphaBeta(d={depth})"
        self.nodes = 0
        self.me = 1
        self.tt = {}
        self.deadline = None

    def _moves(self, board, hint=None):
        moves = board.ordered_moves() if self.use_ordering else board.legal_moves()
        if hint in moves:
            moves.remove(hint)
            moves.insert(0, hint)
        return moves

    def _quick_move(self, board):
        if not self.win_block_check:
            return None
        opponent = 3 - board.player
        for col in board.legal_moves():
            if board.is_winning_move(col):
                return col
        for col in board.legal_moves():
            if board.is_winning_move(col, opponent):
                return col
        return None

    def _prepare(self, board):
        self.me = board.player
        self.nodes = 0
        self.tt = {}

    def _finish(self, depth):
        self.last_nodes = self.nodes
        self.last_table_size = len(self.tt)
        self.last_depth = depth

    def select_move(self, board):
        self._prepare(board)
        quick = self._quick_move(board)
        if quick is not None:
            self._finish(0)
            return quick
        move, _ = self._root_search(board.copy(), self.depth)
        self._finish(self.depth)
        return move

    def _root_search(self, board, depth, hint=None):
        alpha, beta = -INF, INF
        best_move, best_value = None, -INF
        for col in self._moves(board, hint):
            board.make_move(col)
            score = self._alphabeta(board, depth - 1, alpha, beta, False)
            board.undo_move()
            if score > best_value:
                best_value, best_move = score, col
            alpha = max(alpha, best_value)
        return best_move, best_value

    def _alphabeta(self, board, depth, alpha, beta, maximizing):
        self.nodes += 1
        if self.deadline is not None and self.nodes % 1024 == 0 and time.perf_counter() > self.deadline:
            raise SearchTimeout
        if board.winner:
            bonus = WIN_SCORE + depth
            return -bonus if maximizing else bonus
        if board.is_full():
            return 0
        if depth == 0:
            return self.eval_fn(board, self.me)

        key, tt_move = None, None
        if self.use_tt:
            key = board.key()
            entry = self.tt.get(key)
            if entry:
                stored_depth, flag, stored_value, tt_move = entry
                if stored_depth >= depth:
                    if flag == EXACT:
                        return stored_value
                    if flag == LOWER:
                        alpha = max(alpha, stored_value)
                    else:
                        beta = min(beta, stored_value)
                    if alpha >= beta:
                        return stored_value

        original_alpha, original_beta = alpha, beta
        best_move = None
        if maximizing:
            value = -INF
            for col in self._moves(board, tt_move):
                board.make_move(col)
                score = self._alphabeta(board, depth - 1, alpha, beta, False)
                board.undo_move()
                if score > value:
                    value, best_move = score, col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
        else:
            value = INF
            for col in self._moves(board, tt_move):
                board.make_move(col)
                score = self._alphabeta(board, depth - 1, alpha, beta, True)
                board.undo_move()
                if score < value:
                    value, best_move = score, col
                beta = min(beta, value)
                if alpha >= beta:
                    break

        if self.use_tt:
            if value <= original_alpha:
                flag = UPPER
            elif value >= original_beta:
                flag = LOWER
            else:
                flag = EXACT
            self.tt[key] = (depth, flag, value, best_move)
        return value
