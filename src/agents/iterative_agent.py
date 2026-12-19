import time

from src.agents import SearchTimeout
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.evaluation import WIN_SCORE, evaluate


class IterativeDeepeningAgent(AlphaBetaAgent):
    def __init__(self, time_limit=0.5, max_depth=12, eval_fn=evaluate, use_ordering=True,
                 use_tt=True, win_block_check=True, name=None):
        super().__init__(depth=max_depth, eval_fn=eval_fn, use_ordering=use_ordering,
                         use_tt=use_tt, win_block_check=win_block_check,
                         name=name or f"IterDeepening({time_limit}s)")
        self.time_limit = time_limit
        self.max_depth = max_depth

    def select_move(self, board):
        self._prepare(board)
        quick = self._quick_move(board)
        if quick is not None:
            self._finish(0)
            return quick
        working = board.copy()
        best_move = working.ordered_moves()[0]
        reached = 0
        self.deadline = time.perf_counter() + self.time_limit
        try:
            for depth in range(1, self.max_depth + 1):
                move, value = self._root_search(working, depth, hint=best_move)
                best_move, reached = move, depth
                if abs(value) >= WIN_SCORE:
                    break
        except SearchTimeout:
            pass
        finally:
            self.deadline = None
        self._finish(reached)
        return best_move
