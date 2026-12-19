import numpy as np

from src.board import ROWS, COLS, EMPTY, P1, P2

WIN_SCORE = 1_000_000

DEFAULT_WEIGHTS = {"center": 3, "three": 5, "two": 2, "opp_three": 4}


def _build_windows():
    windows = []
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                end_r, end_c = r + 3 * dr, c + 3 * dc
                if 0 <= end_r < ROWS and 0 <= end_c < COLS:
                    windows.append([(r + i * dr, c + i * dc) for i in range(4)])
    arr = np.array(windows)
    return arr[:, :, 0], arr[:, :, 1]


WIN_R, WIN_C = _build_windows()
CENTER_COL = COLS // 2


def evaluate(board, player, weights=None):
    w = weights or DEFAULT_WEIGHTS
    other = P2 if player == P1 else P1
    vals = board.grid[WIN_R, WIN_C]
    own = (vals == player).sum(axis=1)
    opp = (vals == other).sum(axis=1)
    empty = 4 - own - opp
    score = w["three"] * int(np.sum((own == 3) & (empty == 1)))
    score += w["two"] * int(np.sum((own == 2) & (empty == 2)))
    score -= w["opp_three"] * int(np.sum((opp == 3) & (empty == 1)))
    center = board.grid[:, CENTER_COL]
    score += w["center"] * (int(np.sum(center == player)) - int(np.sum(center == other)))
    return score


def zero_eval(board, player):
    return 0
