import time


class SearchTimeout(Exception):
    pass


class Agent:
    name = "agent"

    def __init__(self):
        self.reset_stats()

    def reset_stats(self):
        self.last_nodes = 0
        self.last_time = 0.0
        self.last_table_size = 0
        self.last_depth = 0
        self.total_nodes = 0
        self.total_time = 0.0
        self.moves_played = 0

    def choose_move(self, board):
        self.last_nodes = 0
        self.last_table_size = 0
        self.last_depth = 0
        start = time.perf_counter()
        col = self.select_move(board)
        self.last_time = time.perf_counter() - start
        self.total_nodes += self.last_nodes
        self.total_time += self.last_time
        self.moves_played += 1
        return col

    def select_move(self, board):
        raise NotImplementedError
