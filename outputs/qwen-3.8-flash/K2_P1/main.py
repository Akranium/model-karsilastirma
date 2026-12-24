# -*- coding: utf-8 -*-
"""
Conway's Game of Life — tek dosyalık Python + tkinter uygulaması.

Kurulum:
- Python 3 yükli olsun.
- tkinter çoğu Python kurulumunda gelir.
- Linux Debian/Ubuntu'da gerekirse: sudo apt install python3-tk

Çalıştırma:
1. Kodu conway.py adıyla kaydet.
2. Terminalde:
   python3 conway.py
"""

import tkinter as tk

VISIBLE_SIZE = 50
INTERNAL_SIZE = VISIBLE_SIZE + 2
CELL_SIZE = 10
INTERVAL_MS = 150

DEAD_COLOR = "#000000"
ALIVE_COLOR = "#ffffff"
GRID_COLOR = "#555555"


class GameOfLife:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Conway's Game of Life")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Dahili ızgara 52x52. Görünen hücreler 1..50 indekslerinde.
        # 0 ve 51 indeksleri görünmez, hep ölü sınır hücreleri.
        self.cells = [[0] * INTERNAL_SIZE for _ in range(INTERNAL_SIZE)]

        self.running = False
        self.after_id = None
        self.rect_ids = []

        self._build_ui()
        self._draw_visible_grid()
        self._redraw_cells()

    def _build_ui(self):
        top = tk.Frame(self.root)
        top.pack(fill="x", padx=8, pady=8)

        self.start_btn = tk.Button(top, text="Başlat", width=12, command=self._toggle)
        self.start_btn.pack(side="left")

        self.clear_btn = tk.Button(top, text="Temizle", width=12, command=self._clear)
        self.clear_btn.pack(side="left", padx=(8, 0))

        self.status = tk.Label(top, text="Düzenleme modu: tıklayarak hücreler")
        self.status.pack(side="left", padx=12)

        canvas_side = VISIBLE_SIZE * CELL_SIZE + 1
        self.canvas = tk.Canvas(
            self.root,
            width=canvas_side,
            height=canvas_side,
            bg=DEAD_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(padx=8, pady=(0, 8))
        self.canvas.bind("<Button-1>", self._on_click)

    def _draw_visible_grid(self):
        self.rect_ids = [[None] * VISIBLE_SIZE for _ in range(VISIBLE_SIZE)]

        for r in range(VISIBLE_SIZE):
            y = r * CELL_SIZE
            for c in range(VISIBLE_SIZE):
                x = c * CELL_SIZE
                rect = self.canvas.create_rectangle(
                    x,
                    y,
                    x + CELL_SIZE,
                    y + CELL_SIZE,
                    outline=GRID_COLOR,
                    fill=DEAD_COLOR,
                    width=1,
                )
                self.rect_ids[r][c] = rect

    def _on_click(self, event):
        # Simülasyon çalışırken tıklama etkisiz.
        if self.running:
            return

        c = int(event.x // CELL_SIZE)
        r = int(event.y // CELL_SIZE)

        if 0 <= r < VISIBLE_SIZE and 0 <= c < VISIBLE_SIZE:
            # Görünen hücre (r, c) -> dahili hücre (r+1, c+1)
            self.cells[r + 1][c + 1] ^= 1
            self._draw_cell(r, c)

    def _draw_cell(self, r, c):
        alive = self.cells[r + 1][c + 1] == 1
        fill = ALIVE_COLOR if alive else DEAD_COLOR
        self.canvas.itemconfigure(self.rect_ids[r][c], fill=fill)

    def _redraw_cells(self):
        for r in range(VISIBLE_SIZE):
            for c in range(VISIBLE_SIZE):
                self._draw_cell(r, c)

    def _toggle(self):
        if self.running:
            self._stop()
        else:
            self._start()

    def _start(self):
        if self.running:
            return

        self.running = True
        self.start_btn.config(text="Durdur")
        self.status.config(text="Simülasyon çalışıyor")
        self.after_id = self.root.after(INTERVAL_MS, self._tick)

    def _stop(self):
        self.running = False

        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.start_btn.config(text="Başlat")
        self.status.config(text="Durdu: düzenleme modu")

    def _tick(self):
        if not self.running:
            return

        self._simulate()
        self._redraw_cells()
        self.after_id = self.root.after(INTERVAL_MS, self._tick)

    def _clear(self):
        self._stop()

        for row in self.cells:
            for c in range(INTERNAL_SIZE):
                row[c] = 0

        self._redraw_cells()
        self.status.config(text="Düzenleme modu: tıklayarak hücreler")

    def _on_close(self):
        self._stop()
        self.root.destroy()

    def _neighbor_count(self, r, c):
        g = self.cells

        return (
            g[r - 1][c - 1] + g[r - 1][c] + g[r - 1][c + 1]
            + g[r][c - 1]
            + g[r][c + 1]
            + g[r + 1][c - 1] + g[r + 1][c] + g[r + 1][c + 1]
        )

    def _simulate(self):
        # Yeni nesil ayrı bir diziye yazılır.
        new = [[0] * INTERNAL_SIZE for _ in range(INTERNAL_SIZE)]
        g = self.cells

        # Yalnızca görünmez sınırın içindeki 50x50 hücre güncellenir.
        # Sınır hücreleri 0 ve 51 indekslerindedir; hiç yazılmaz, ölü kalır.
        for r in range(1, VISIBLE_SIZE + 1):
            for c in range(1, VISIBLE_SIZE + 1):
                n = self._neighbor_count(r, c)

                if g[r][c] == 1:
                    new[r][c] = 1 if n == 2 or n == 3 else 0
                else:
                    new[r][c] = 1 if n == 3 else 0

        self.cells = new


if __name__ == "__main__":
    app = GameOfLife()
    app.root.mainloop()
