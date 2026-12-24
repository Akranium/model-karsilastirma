# Conway's Game of Life - Tkinter ile masaüstü arayüz
#
# Gereksinim:
#   - Python 3 (tkinter standart kütüphane ile birlikte gelir)
#   - Linux'ta tkinter yoksa: sudo apt install python3-tk
#
# Çalıştırma:
#   python3 game_of_life.py
#   Windows'ta: python game_of_life.py

import tkinter as tk

N = 50                 # Görünen ızgara: 50 x 50
SIZE = N + 2           # Görünmez sınır dahil: 52 x 52
CELL = 10              # Hücre boyutu (piksel)
CANVAS_SIZE = N * CELL
INTERVAL_MS = 150      # Nesil başına yaklaşık süre

DEAD = "#000000"
ALIVE = "#ffffff"
GRID_COLOR = "#333333"


class GameOfLifeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Conway's Game of Life - 50x50")

        # Dahili 52x52 dizi. 0 ve 51 indeksleri görünmez sınırdır.
        self.grid = [[0] * SIZE for _ in range(SIZE)]

        self.running = False
        self.after_id = None
        self.rects = [[None] * N for _ in range(N)]

        self.status_var = tk.StringVar(
            value="Hazırlık: hücrelere tıklayarak desen oluşturun."
        )

        top = tk.Frame(root)
        top.pack(padx=8, pady=(8, 4), fill="x")

        self.start_button = tk.Button(
            top, text="Başlat", command=self.start, width=10
        )
        self.start_button.pack(side="left", padx=2)

        self.stop_button = tk.Button(
            top, text="Durdur", command=self.stop, width=10, state=tk.DISABLED
        )
        self.stop_button.pack(side="left", padx=2)

        self.clear_button = tk.Button(
            top, text="Temizle", command=self.clear, width=10
        )
        self.clear_button.pack(side="left", padx=2)

        self.status_label = tk.Label(
            root, textvariable=self.status_var, anchor="w"
        )
        self.status_label.pack(fill="x", padx=8, pady=(0, 4))

        self.canvas = tk.Canvas(
            root,
            width=CANVAS_SIZE,
            height=CANVAS_SIZE,
            bg=DEAD,
            highlightthickness=0,
        )
        self.canvas.pack(padx=8, pady=(0, 8))

        # Görünen 50x50 hücreyi oluştur.
        for r in range(N):
            for c in range(N):
                x0 = c * CELL
                y0 = r * CELL
                x1 = x0 + CELL
                y1 = y0 + CELL

                item = self.canvas.create_rectangle(
                    x0, y0, x1, y1,
                    fill=DEAD,
                    outline=GRID_COLOR
                )
                self.rects[r][c] = item

        self.canvas.bind("<Button-1>", self.on_click)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_click(self, event):
        # Simülasyon çalışırken tıklamalar hiçbir şeyi değiştirmez.
        if self.running:
            return

        if not (0 <= event.x < CANVAS_SIZE and 0 <= event.y < CANVAS_SIZE):
            return

        col = event.x // CELL
        row = event.y // CELL

        if not (0 <= col < N and 0 <= row < N):
            return

        # Görünen hücreler dahili dizide 1..50 aralığındadır.
        rr = row + 1
        cc = col + 1

        self.grid[rr][cc] = 1 - self.grid[rr][cc]

        self.canvas.itemconfigure(
            self.rects[row][col],
            fill=ALIVE if self.grid[rr][cc] else DEAD
        )

    def start(self):
        if self.running:
            return

        self.running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.clear_button.config(state=tk.DISABLED)
        self.status_var.set("Çalışıyor: tıklamalar kilitli.")

        self.step()

    def stop(self):
        if not self.running:
            return

        self.running = False

        if self.after_id is not None:
            try:
                self.root.after_cancel(self.after_id)
            except tk.TclError:
                pass
            self.after_id = None

        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.clear_button.config(state=tk.NORMAL)
        self.status_var.set(
            "Durduruldu: hücrelere tıklayabilirsiniz."
        )

    def clear(self):
        if self.running:
            return

        self.grid = [[0] * SIZE for _ in range(SIZE)]
        self.refresh()
        self.status_var.set(
            "Temizlendi: hücrelere tıklayarak desen oluşturun."
        )

    def step(self):
        if not self.running:
            return

        # Yeni nesil ayrı bir diziye yazılır.
        new_grid = [[0] * SIZE for _ in range(SIZE)]

        # Yalnızca görünen 1..50 hücreleri hesaplanır.
        # Sınır hücreleri (0 ve 51) her zaman 0/ölü kalır.
        for r in range(1, N + 1):
            for c in range(1, N + 1):
                neighbors = 0

                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        neighbors += self.grid[r + dr][c + dc]

                # Conway kuralları
                if self.grid[r][c] == 1:
                    if neighbors == 2 or neighbors == 3:
                        new_grid[r][c] = 1
                else:
                    if neighbors == 3:
                        new_grid[r][c] = 1

        # Mevcut nesli yeni nesille değiştir.
        self.grid = new_grid
        self.refresh()

        if self.running:
            self.after_id = self.root.after(INTERVAL_MS, self.step)

    def refresh(self):
        for r in range(1, N + 1):
            for c in range(1, N + 1):
                fill = ALIVE if self.grid[r][c] else DEAD
                self.canvas.itemconfigure(
                    self.rects[r - 1][c - 1],
                    fill=fill
                )

    def on_close(self):
        self.running = False

        if self.after_id is not None:
            try:
                self.root.after_cancel(self.after_id)
            except tk.TclError:
                pass

        self.root.destroy()


def main():
    root = tk.Tk()
    GameOfLifeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
