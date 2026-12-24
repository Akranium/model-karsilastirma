import tkinter as tk

# Görünen ızgara boyutu (50x50)
SIZE = 50
# Görünmeyen sınır (1 hücre her kenardan)
BORDER = 1
# İç toplam boyut: 52x52
TOTAL = SIZE + 2 * BORDER

# Ekrandaki her hücrenin piksel boyutu
CELL_SIZE = 12

ALIVE_COLOR = "white"
DEAD_COLOR = "black"


class GameOfLife:
    def __init__(self, root):
        self.root = root
        self.root.title("Conway'in Yaşam Oyunu")

        self.running = False
        self.after_id = None

        # İç ızgara: 52x52 (sınır hücreleri hep ölü kalır)
        self.grid = [[0] * TOTAL for _ in range(TOTAL)]

        # Görünen 50x50 için canvas
        canvas_size = SIZE * CELL_SIZE
        self.canvas = tk.Canvas(
            root, width=canvas_size, height=canvas_size, bg=DEAD_COLOR,
            highlightthickness=0
        )
        self.canvas.pack(padx=10, pady=10)

        # Hücre dikdörtgenleri (görünen 50x50)
        self.rects = {}
        for y in range(SIZE):
            for x in range(SIZE):
                rect = self.canvas.create_rectangle(
                    x * CELL_SIZE, y * CELL_SIZE,
                    (x + 1) * CELL_SIZE, (y + 1) * CELL_SIZE,
                    fill=DEAD_COLOR, outline="#333333"
                )
                self.rects[(x, y)] = rect

        self.canvas.bind("<Button-1>", self.toggle_cell)

        # Kontrol paneli
        ctrl = tk.Frame(root)
        ctrl.pack(padx=10, pady=5)

        self.btn = tk.Button(ctrl, text="Başlat", width=10, command=self.toggle_run)
        self.btn.pack(side=tk.LEFT, padx=5)

        tk.Button(ctrl, text="Temizle", width=10, command=self.clear).pack(side=tk.LEFT, padx=5)

        tk.Label(ctrl, text="Hız (ms):").pack(side=tk.LEFT, padx=(10, 0))
        self.speed = tk.Scale(ctrl, from_=50, to=1000, orient=tk.HORIZONTAL, length=150)
        self.speed.set(200)
        self.speed.pack(side=tk.LEFT)

    def toggle_cell(self, event):
        """Oyun çalışmıyorken tıklanan hücreyi canlı/ölü değiştir."""
        if self.running:
            return
        x = event.x // CELL_SIZE
        y = event.y // CELL_SIZE
        if 0 <= x < SIZE and 0 <= y < SIZE:
            gx, gy = x + BORDER, y + BORDER
            self.grid[gy][gx] = 1 - self.grid[gy][gx]
            self._refresh_cell(x, y)

    def _refresh_cell(self, x, y):
        gx, gy = x + BORDER, y + BORDER
        color = ALIVE_COLOR if self.grid[gy][gx] else DEAD_COLOR
        self.canvas.itemconfig(self.rects[(x, y)], fill=color)

    def _refresh_all(self):
        for y in range(SIZE):
            for x in range(SIZE):
                self._refresh_cell(x, y)

    def clear(self):
        if self.running:
            self.toggle_run()
        self.grid = [[0] * TOTAL for _ in range(TOTAL)]
        self._refresh_all()

    def toggle_run(self):
        self.running = not self.running
        if self.running:
            self.btn.config(text="Durdur")
            self.step()
        else:
            self.btn.config(text="Başlat")
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None

    def step(self):
        if not self.running:
            return

        new_grid = [[0] * TOTAL for _ in range(TOTAL)]

        # Sadece iç 50x50 için komşu sayımı yap
        for gy in range(1, TOTAL - 1):
            for gx in range(1, TOTAL - 1):
                neighbors = 0
                for dy in (-1, 0, 1):
                    row = self.grid[gy + dy]
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        neighbors += row[gx + dx]

                if self.grid[gy][gx]:
                    # Canlı hücre: 2 veya 3 komşu ile yaşar
                    new_grid[gy][gx] = 1 if neighbors in (2, 3) else 0
                else:
                    # Ölü hücre: tam 3 komşu ile canlanır
                    new_grid[gy][gx] = 1 if neighbors == 3 else 0

        self.grid = new_grid
        self._refresh_all()

        delay = int(self.speed.get())
        self.after_id = self.root.after(delay, self.step)


if __name__ == "__main__":
    root = tk.Tk()
    GameOfLife(root)
    root.mainloop()
