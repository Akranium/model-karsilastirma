"""
Conway's Game of Life
Kurulum: Python 3 yeterlidir; ek kütüphane gerekmez.
Çalıştırma: python game_of_life.py
"""

import tkinter as tk

VISIBLE_SIZE = 50
INTERNAL_SIZE = VISIBLE_SIZE + 2
CELL_SIZE = 12
INTERVAL_MS = 150

BACKGROUND = "black"
LIVE_COLOR = "white"
GRID_COLOR = "#444444"


class GameOfLife:
    def __init__(self, root):
        self.root = root
        self.root.title("Conway's Game of Life")

        # Kenarlardaki hücreler dahil 52×52 dizi.
        self.board = self.empty_board()
        self.running = False
        self.after_id = None

        controls = tk.Frame(root)
        controls.pack(pady=8)

        self.start_button = tk.Button(
            controls, text="Başlat", command=self.start
        )
        self.start_button.pack(side=tk.LEFT, padx=4)

        tk.Button(
            controls, text="Sıfırla", command=self.reset
        ).pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(
            root,
            width=VISIBLE_SIZE * CELL_SIZE,
            height=VISIBLE_SIZE * CELL_SIZE,
            background=BACKGROUND,
            highlightthickness=0,
        )
        self.canvas.pack(padx=8, pady=(0, 8))
        self.canvas.bind("<Button-1>", self.toggle_cell)

        self.draw_board()

    @staticmethod
    def empty_board():
        return [
            [0 for _ in range(INTERNAL_SIZE)]
            for _ in range(INTERNAL_SIZE)
        ]

    def draw_board(self):
        self.canvas.delete("all")

        for row in range(VISIBLE_SIZE):
            for col in range(VISIBLE_SIZE):
                # Görünen (row, col), dahili dizide (row+1, col+1)'dir.
                alive = self.board[row + 1][col + 1]
                x1 = col * CELL_SIZE
                y1 = row * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=LIVE_COLOR if alive else BACKGROUND,
                    outline=GRID_COLOR,
                    width=1,
                )

    def toggle_cell(self, event):
        if self.running:
            return

        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE

        if 0 <= row < VISIBLE_SIZE and 0 <= col < VISIBLE_SIZE:
            self.board[row + 1][col + 1] ^= 1
            self.draw_board()

    def start(self):
        if self.running:
            return

        self.running = True
        self.start_button.config(state=tk.DISABLED)
        self.advance()

    def advance(self):
        if not self.running:
            return

        # Yeni nesil ayrı bir diziye yazılır; hesaplama yalnızca self.board'u okur.
        next_board = self.empty_board()

        for row in range(1, VISIBLE_SIZE + 1):
            for col in range(1, VISIBLE_SIZE + 1):
                neighbors = sum(
                    self.board[row + dr][col + dc]
                    for dr in (-1, 0, 1)
                    for dc in (-1, 0, 1)
                    if dr != 0 or dc != 0
                )

                if self.board[row][col]:
                    next_board[row][col] = int(neighbors in (2, 3))
                else:
                    next_board[row][col] = int(neighbors == 3)

        self.board = next_board
        self.draw_board()
        self.after_id = self.root.after(INTERVAL_MS, self.advance)

    def reset(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.running = False
        self.board = self.empty_board()
        self.start_button.config(state=tk.NORMAL)
        self.draw_board()


if __name__ == "__main__":
    root = tk.Tk()
    GameOfLife(root)
    root.mainloop()
