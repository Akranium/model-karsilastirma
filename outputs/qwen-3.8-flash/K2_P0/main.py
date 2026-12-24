import random
import tkinter as tk
from tkinter import ttk

# Görünür ızgara 50x50.
# Hesaplamalar için etrafında 1 hücrelik kullanıcıya görünmeyen bir ölü sınır var:
# toplam 52x52.
GRID = 50
PAD = 1
PADDED = GRID + 2 * PAD
CELL = 10

COLOR_DEAD = "#000000"
COLOR_ALIVE = "#FFFFFF"
COLOR_BG = "#111111"
COLOR_GRID = "#555555"


class GameOfLife:
    def __init__(self, root):
        self.root = root
        self.root.title("Conway's Game of Life - 50x50")
        self.root.resizable(False, False)

        # self.grid: 52x52 iç veri. Kenarlar daima False/ölü kalır.
        self.grid = [[False] * PADDED for _ in range(PADDED)]

        self.running = False
        self.after_id = None
        self.delay = 100
        self.paint_value = None

        # Sol panel
        side = ttk.Frame(root)
        side.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        self.toggle_button = ttk.Button(side, text="Başlat", command=self.toggle_running)
        self.toggle_button.pack(fill=tk.X, pady=(0, 5))

        ttk.Button(side, text="Bir adım", command=self.step_once).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(side, text="Temizle", command=self.clear).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(side, text="Rastgele", command=self.randomize).pack(fill=tk.X, pady=(0, 5))

        ttk.Label(side, text="Hız").pack(anchor="w", pady=(10, 0))
        speed = ttk.Scale(side, from_=1, to=60, command=self.set_speed)
        speed.set(10)
        speed.pack(fill=tk.X)

        ttk.Label(
            side,
            text="Düzenlemek için\noyunu durdur.",
            foreground="gray"
        ).pack(anchor="w", pady=(10, 0))

        # Canvas: sadece görünür 50x50
        self.canvas = tk.Canvas(
            root,
            width=GRID * CELL,
            height=GRID * CELL,
            bg=COLOR_BG
        )
        self.canvas.pack(side=tk.LEFT, padx=10, pady=10)

        # Görünür hücreleri canvas üzerinde tut
        self.cell_ids = [[None] * GRID for _ in range(GRID)]

        for r in range(GRID):
            for c in range(GRID):
                x1 = c * CELL
                y1 = r * CELL
                x2 = x1 + CELL
                y2 = y1 + CELL

                self.cell_ids[r][c] = self.canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    outline=COLOR_GRID,
                    fill=COLOR_DEAD
                )

        # Fare ile boyama: tıklama toggler, sürükleme aynı değeri boyar.
        self.canvas.bind("<Button-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

    def set_speed(self, value):
        # Hız slider'ı: 1 - 60 FPS benzeri
        fps = max(1.0, float(value))
        self.delay = int(1000 / fps)

    def visible_to_internal(self, row, col):
        # Görünür 50x50 indekslerini 52x52 iç indekse çevirir.
        return row + PAD, col + PAD

    def is_visible(self, row, col):
        return 0 <= row < GRID and 0 <= col < GRID

    def get_visible(self, row, col):
        r, c = self.visible_to_internal(row, col)
        return self.grid[r][c]

    def set_visible(self, row, col, value):
        r, c = self.visible_to_internal(row, col)
        self.grid[r][c] = value

        self.canvas.itemconfig(
            self.cell_ids[row][col],
            fill=COLOR_ALIVE if value else COLOR_DEAD
        )

    def on_press(self, event):
        if self.running:
            return

        row = int(event.y // CELL)
        col = int(event.x // CELL)

        if self.is_visible(row, col):
            self.paint_value = not self.get_visible(row, col)
            self.set_visible(row, col, self.paint_value)

    def on_drag(self, event):
        if self.running or self.paint_value is None:
            return

        row = int(event.y // CELL)
        col = int(event.x // CELL)

        if self.is_visible(row, col):
            self.set_visible(row, col, self.paint_value)

    def on_release(self, event):
        self.paint_value = None

    def clear(self):
        self.stop_running()

        for r in range(GRID):
            for c in range(GRID):
                self.set_visible(r, c, False)

    def randomize(self, density=0.25):
        """
        density: canlı olma olasılığı. 0.25 = %25 ihtimalle canlı.
        """
        self.stop_running()

        for r in range(GRID):
            for c in range(GRID):
                self.set_visible(r, c, random.random() < density)

    def stop_running(self):
        if self.running:
            self.running = False

        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.toggle_button.configure(text="Başlat")

    def toggle_running(self):
        if self.running:
            self.stop_running()
        else:
            self.running = True
            self.toggle_button.configure(text="Durdur")
            self.loop()

    def loop(self):
        if not self.running:
            return

        self.step_once()

        if self.running:
            self.after_id = self.root.after(self.delay, self.loop)
        else:
            self.after_id = None

    def step_once(self):
        # Yeni nesil için yeni bir ızgara üret.
        # Kenarlar yine False olarak başlar, yani ölü sınır korunur.
        new_grid = [[False] * PADDED for _ in range(PADDED)]

        # Sadece görünür 50x50 kısmı hesapla.
        # İç indeksler 1..50.
        for row in range(PAD, GRID + PAD):
            for col in range(PAD, GRID + PAD):
                alive = self.grid[row][col]
                neighbours = self.neighbour_count(row, col)

                if alive:
                    # Canlı hücre: 2 veya 3 canlı komşu varsa yaşar.
                    new_grid[row][col] = neighbours in (2, 3)
                else:
                    # Ölü hücre: tam 3 canlı komşu varsa dirilir.
                    new_grid[row][col] = neighbours == 3

        self.grid = new_grid
        self.redraw()

    def neighbour_count(self, row, col):
        """
        8 komşuyu sayar.
        row/col iç ızgarada görünür hücre olmalı.
        PAD=1 olduğu için komşular 0..51 aralığında kalır.
        """
        total = 0

        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue

                rr = row + dr
                cc = col + dc

                if self.grid[rr][cc]:
                    total += 1

        return total

    def redraw(self):
        for r in range(GRID):
            for c in range(GRID):
                alive = self.grid[r + PAD][c + PAD]

                self.canvas.itemconfig(
                    self.cell_ids[r][c],
                    fill=COLOR_ALIVE if alive else COLOR_DEAD
                )


def main():
    root = tk.Tk()
    GameOfLife(root)
    root.mainloop()


if __name__ == "__main__":
    main()
