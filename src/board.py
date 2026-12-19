import numpy as np

ROWS, COLS = 6, 7
EMPTY, P1, P2 = 0, 1, 2
COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


class Board:
    def __init__(self):
        self.grid = np.zeros((ROWS, COLS), dtype=np.int8)
        self.heights = [0] * COLS
        self.history = []
        self.player = P1
        self.winner = EMPTY

    def copy(self):
        other = Board()
        other.grid = self.grid.copy()
        other.heights = self.heights[:]
        other.history = self.history[:]
        other.player = self.player
        other.winner = self.winner
        return other

    def legal_moves(self):
        return [c for c in range(COLS) if self.heights[c] < ROWS]

    def ordered_moves(self):
        return [c for c in COLUMN_ORDER if self.heights[c] < ROWS]

    def make_move(self, col):
        if self.heights[col] >= ROWS:
            raise ValueError("column is full")
        row = ROWS - 1 - self.heights[col]
        self.grid[row, col] = self.player
        self.heights[col] += 1
        self.history.append((row, col, self.winner))
        if self._wins_at(row, col, self.player):
            self.winner = self.player
        self.player = 3 - self.player

    def undo_move(self):
        row, col, previous_winner = self.history.pop()
        self.grid[row, col] = EMPTY
        self.heights[col] -= 1
        self.player = 3 - self.player
        self.winner = previous_winner

    def _wins_at(self, row, col, player):
        for dr, dc in DIRECTIONS:
            count = 1
            for sign in (1, -1):
                r, c = row + sign * dr, col + sign * dc
                while 0 <= r < ROWS and 0 <= c < COLS and self.grid[r, c] == player:
                    count += 1
                    r += sign * dr
                    c += sign * dc
            if count >= 4:
                return True
        return False

    def is_winning_move(self, col, player=None):
        if self.heights[col] >= ROWS:
            return False
        player = player or self.player
        row = ROWS - 1 - self.heights[col]
        self.grid[row, col] = player
        result = self._wins_at(row, col, player)
        self.grid[row, col] = EMPTY
        return result

    def is_full(self):
        return len(self.history) == ROWS * COLS

    def is_terminal(self):
        return self.winner != EMPTY or self.is_full()

    def key(self):
        return self.grid.tobytes()

    def __str__(self):
        symbols = {EMPTY: ".", P1: "X", P2: "O"}
        lines = [" ".join(symbols[int(v)] for v in row) for row in self.grid]
        lines.append(" ".join(str(c) for c in range(COLS)))
        return "\n".join(lines)
