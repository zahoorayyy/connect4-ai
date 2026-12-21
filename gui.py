import tkinter as tk
from tkinter import ttk

from src.board import Board, ROWS, COLS
from src.agents.alphabeta_agent import AlphaBetaAgent
from src.agents.iterative_agent import IterativeDeepeningAgent
from src.agents.minimax_agent import MinimaxAgent
from src.agents.random_agent import RandomAgent

BG, PANEL, BOARD, HOLE = "#0f172a", "#1e293b", "#1d4ed8", "#0b1220"
TEXT, MUTED, BAND = "#e2e8f0", "#94a3b8", "#2f63ea"
COLORS = {1: "#facc15", 2: "#ef4444"}
NAMES = {1: "yellow", 2: "red"}
OPPONENTS = {
    "Alpha-Beta depth 2": lambda: AlphaBetaAgent(depth=2),
    "Alpha-Beta depth 4": lambda: AlphaBetaAgent(depth=4),
    "Alpha-Beta depth 6": lambda: AlphaBetaAgent(depth=6),
    "Iterative deepening (0.5 s)": lambda: IterativeDeepeningAgent(time_limit=0.5),
    "Minimax depth 3 (baseline)": lambda: MinimaxAgent(depth=3),
    "Random (baseline)": lambda: RandomAgent(),
}


class ConnectFourApp:
    def __init__(self, root):
        self.root = root
        root.title("AlphaConnect: Connect Four AI")
        root.configure(bg=BG)
        root.resizable(False, False)
        screen_h = root.winfo_screenheight()
        self.cell = max(46, min(84, (screen_h - 330) // (ROWS + 1)))
        self.margin = 14
        self.score = {"you": 0, "ai": 0, "draw": 0}
        self.hover = None
        self.falling = None
        self.win_cells = []
        self.build_ui()
        self.center()
        self.new_game()

    def build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground="#f1f5f9", background="#cbd5e1", padding=4)
        style.configure("TButton", background="#3b82f6", foreground="white", padding=(12, 5), borderwidth=0)
        style.map("TButton", background=[("active", "#2563eb")])
        style.configure("TCheckbutton", background=BG, foreground=TEXT)
        style.map("TCheckbutton", background=[("active", BG)])

        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=16, pady=(12, 4))
        title = tk.Frame(header, bg=BG)
        title.pack(side="left")
        tk.Label(title, text="AlphaConnect", bg=BG, fg="white", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(title, text="Connect Four with Alpha-Beta search", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.score_var = tk.StringVar()
        tk.Label(header, textvariable=self.score_var, bg=PANEL, fg=TEXT, padx=12, pady=6,
                 font=("Segoe UI", 10, "bold")).pack(side="right")

        controls = tk.Frame(self.root, bg=BG)
        controls.pack(fill="x", padx=16, pady=6)
        tk.Label(controls, text="Opponent", bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="left")
        self.opponent_var = tk.StringVar(value="Alpha-Beta depth 4")
        box = ttk.Combobox(controls, textvariable=self.opponent_var, values=list(OPPONENTS),
                           state="readonly", width=25)
        box.pack(side="left", padx=8)
        box.bind("<<ComboboxSelected>>", self.on_opponent_change)
        self.first_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(controls, text="I play first", variable=self.first_var).pack(side="left", padx=6)
        ttk.Button(controls, text="New game", command=self.new_game).pack(side="right")

        width = COLS * self.cell + 2 * self.margin
        height = (ROWS + 1) * self.cell + self.margin
        self.canvas = tk.Canvas(self.root, width=width, height=height, bg=BG, highlightthickness=0)
        self.canvas.pack(padx=8)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Leave>", lambda e: self.set_hover(None))

        panel = tk.Frame(self.root, bg=PANEL)
        panel.pack(fill="x", padx=16, pady=(4, 14))
        self.status_label = tk.Label(panel, bg=PANEL, fg=TEXT, font=("Segoe UI", 12, "bold"), pady=6)
        self.status_label.pack()
        self.stats_var = tk.StringVar()
        tk.Label(panel, textvariable=self.stats_var, bg=PANEL, fg=MUTED, font=("Consolas", 9),
                 pady=2).pack(pady=(0, 6))

    def center(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - w) // 2
        y = max(0, (self.root.winfo_screenheight() - h) // 2 - 24)
        self.root.geometry(f"+{x}+{y}")

    def set_status(self, text, color=TEXT):
        self.status_label.config(text=text, fg=color)

    def update_score(self):
        self.score_var.set(f"You {self.score['you']}   |   AI {self.score['ai']}   |   Draws {self.score['draw']}")

    def on_opponent_change(self, event=None):
        self.score = {"you": 0, "ai": 0, "draw": 0}
        self.new_game()

    def new_game(self):
        self.board = Board()
        self.agent = OPPONENTS[self.opponent_var.get()]()
        self.human = 1 if self.first_var.get() else 2
        self.busy = False
        self.over = False
        self.falling = None
        self.win_cells = []
        self.stats_var.set("")
        self.update_score()
        self.draw()
        if self.human == 1:
            self.set_status(f"Your turn ({NAMES[1]}). Click a column.", COLORS[1])
        else:
            self.start_ai_turn()

    def cx(self, col):
        return self.margin + col * self.cell + self.cell / 2

    def cy(self, row):
        return self.cell + row * self.cell + self.cell / 2

    def on_motion(self, event):
        col = int((event.x - self.margin) // self.cell)
        self.set_hover(col if 0 <= col < COLS else None)

    def set_hover(self, col):
        if col != self.hover:
            self.hover = col
            self.draw()

    def on_click(self, event):
        if self.over or self.busy or self.board.player != self.human:
            return
        col = int((event.x - self.margin) // self.cell)
        if 0 <= col < COLS and col in self.board.legal_moves():
            self.busy = True
            self.drop(col)

    def drop(self, col):
        row = ROWS - 1 - self.board.heights[col]
        target = self.cy(row)
        self.falling = [col, self.cell / 2, self.board.player]
        speed = [self.cell / 14]
        gravity = self.cell / 22

        def step():
            speed[0] += gravity
            self.falling[1] += speed[0]
            if self.falling[1] >= target:
                self.falling = None
                self.finish_move(col)
            else:
                self.draw()
                self.root.after(14, step)

        step()

    def finish_move(self, col):
        self.board.make_move(col)
        self.win_cells = self.find_win()
        self.busy = False
        self.draw()
        if self.board.winner:
            self.over = True
            if self.board.winner == self.human:
                self.score["you"] += 1
                self.set_status("You win!", "#4ade80")
            else:
                self.score["ai"] += 1
                self.set_status("The AI wins.", "#f87171")
        elif self.board.is_full():
            self.over = True
            self.score["draw"] += 1
            self.set_status("Draw.", MUTED)
        elif self.board.player != self.human:
            self.start_ai_turn()
        else:
            self.set_status(f"Your turn ({NAMES[self.human]}). Click a column.", COLORS[self.human])
        self.update_score()
        self.draw()

    def start_ai_turn(self):
        self.busy = True
        self.set_status("AI is thinking...", COLORS[3 - self.human])
        self.root.after(80, self.ai_move)

    def ai_move(self):
        col = self.agent.choose_move(self.board)
        self.stats_var.set(f"{self.agent.name}  |  column {col}  |  nodes {self.agent.last_nodes}  |  "
                           f"{self.agent.last_time * 1000:.0f} ms  |  depth {self.agent.last_depth}")
        self.drop(col)

    def find_win(self):
        if not self.board.winner:
            return []
        grid = self.board.grid
        for r in range(ROWS):
            for c in range(COLS):
                player = grid[r, c]
                if player == 0:
                    continue
                for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                    cells = [(r + i * dr, c + i * dc) for i in range(4)]
                    if all(0 <= rr < ROWS and 0 <= cc < COLS and grid[rr, cc] == player for rr, cc in cells):
                        return cells
        return []

    def rounded_rect(self, x1, y1, x2, y2, r, **kw):
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2,
               x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.canvas.create_polygon(pts, smooth=True, **kw)

    def draw(self):
        c, cell, m = self.canvas, self.cell, self.margin
        radius = cell * 0.4
        c.delete("all")
        width = COLS * cell + 2 * m
        self.rounded_rect(2, cell - 4, width - 2, (ROWS + 1) * cell + m - 2, 22, fill=BOARD, outline="")
        playable = not (self.over or self.busy) and self.board.player == self.human
        if self.hover is not None and playable:
            x1 = m + self.hover * cell
            c.create_rectangle(x1, cell, x1 + cell, (ROWS + 1) * cell, fill=BAND, outline="")
            c.create_oval(self.cx(self.hover) - radius, cell / 2 - radius, self.cx(self.hover) + radius,
                          cell / 2 + radius, fill=COLORS[self.human], outline="")
        for r in range(ROWS):
            for col in range(COLS):
                value = int(self.board.grid[r, col])
                color = COLORS[value] if value else HOLE
                x, y = self.cx(col), self.cy(r)
                c.create_oval(x - radius, y - radius, x + radius, y + radius, fill=color, outline="#0b1f55", width=2)
        if self.falling:
            col, y, player = self.falling
            x = self.cx(col)
            c.create_oval(x - radius, y - radius, x + radius, y + radius, fill=COLORS[player], outline="#0b1f55", width=2)
        for r, col in self.win_cells:
            x, y = self.cx(col), self.cy(r)
            c.create_oval(x - radius - 3, y - radius - 3, x + radius + 3, y + radius + 3, outline="white", width=4)


def main():
    root = tk.Tk()
    ConnectFourApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
