import random

from src.agents import Agent


class RandomAgent(Agent):
    def __init__(self, seed=0):
        super().__init__()
        self.name = "Random"
        self.rng = random.Random(seed)

    def select_move(self, board):
        return self.rng.choice(board.legal_moves())
