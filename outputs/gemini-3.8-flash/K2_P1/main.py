"""
Conway's Game of Life - Masaüstü Uygulaması

Gereksinimler:
    Python 3.x (Tkinter standart kütüphanesiyle birlikte gelir, ek kurulum gerekmez).

Çalıştırma:
    python game_of_life.py
"""

import tkinter as tk

# Sabitler
VISIBLE_ROWS = 50
VISIBLE_COLS = 50
INTERNAL_ROWS = VISIBLE_ROWS + 2  # 52
INTERNAL_COLS = VISIBLE_COLS + 2  # 52

CELL_SIZE = 12  # Piksel cinsinden hücre boyutu
SPEED_MS = 150  # Nesiller arası gecikme süresi (milisaniye)

COLOR_DEAD = "#000000"   # Siyah
COLOR_ALIVE = "#FFFFFF"  # Beyaz
COLOR_GRID = "#222222"   # İnce ızgara çizgisi rengi


class GameOfLife:
    def __init__(self, root):
        self.root = root
        self.root.title("Conway's Game of Life (50x50)")
        self.root.resizable(False, False)

        self.running = False
        self.after_id = None

        # Dahili ızgara (52x52), 0: Ölü, 1: Canlı
        # Dış çeper (index 0 ve 51) her zaman 0 kalacaktır.
        self.grid = [[0 for _ in range(INTERNAL_COLS)] for _ in range(INTERNAL_ROWS)]

        # Kontrol Paneli (Düğmeler)
        control_frame = tk.Frame(root, bg="#333333")
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        self.btn_toggle = tk.Button(
            control_frame, text="Başlat", width=12, command=self.toggle_simulation
        )
        self.btn_toggle.pack(side=tk.LEFT, padx=5)

        self.btn_clear = tk.Button(
            control_frame, text="Temizle", width=12, command=self.clear_grid
        )
        self.btn_clear.pack(side=tk.LEFT, padx=5)

        # Çizim Alanı (Canvas)
        canvas_width = VISIBLE_COLS * CELL_SIZE
        canvas_height = VISIBLE_ROWS * CELL_SIZE
        self.canvas = tk.Canvas(
            root, width=canvas_width, height=canvas_height, bg=COLOR_DEAD, highlightthickness=0
        )
        self.canvas.pack(side=tk.BOTTOM)

        # Kullanıcı etkileşimi: Tıklama
        self.canvas.bind("<Button-1>", self.on_cell_click)

        # Hücre görsellerini hızlı güncellemek için referans matrisi
        self.cell_rects = [[None for _ in range(VISIBLE_COLS)] for _ in range(VISIBLE_ROWS)]
        self.init_canvas()

    def init_canvas(self):
        """Izgara çizgilerini ve hücre dikdörtgenlerini ilk kez oluşturur."""
        for r in range(VISIBLE_ROWS):
            for c in range(VISIBLE_COLS):
                x1 = c * CELL_SIZE
                y1 = r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                rect = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=COLOR_DEAD,
                    outline=COLOR_GRID,
                    width=1
                )
                self.cell_rects[r][c] = rect

    def on_cell_click(self, event):
        """Hazırlık aşamasında tıklanan hücrenin durumunu değiştirir."""
        if self.running:
            return  # Simülasyon çalışırken müdahale edilemez

        c = event.x // CELL_SIZE
        r = event.y // CELL_SIZE

        if 0 <= r < VISIBLE_ROWS and 0 <= c < VISIBLE_COLS:
            # Görünen (r, c) hücresi dahili dizide (r+1, c+1)'e karşılık gelir
            internal_r = r + 1
            internal_c = c + 1

            new_state = 0 if self.grid[internal_r][internal_c] == 1 else 1
            self.grid[internal_r][internal_c] = new_state

            # Ekrandaki rengini güncelle
            color = COLOR_ALIVE if new_state == 1 else COLOR_DEAD
            self.canvas.itemconfig(self.cell_rects[r][c], fill=color)

    def next_generation(self):
        """Kuralları uygulayarak bir sonraki nesli hesaplar."""
        # Yeni nesli depolamak için sıfırlardan oluşan 52x52 ayrı bir dizi
        new_grid = [[0 for _ in range(INTERNAL_COLS)] for _ in range(INTERNAL_ROWS)]

        # Sadece görünen alanı (1 ile 50 arası indisler) geziyoruz.
        # 0. ve 51. satır/sütunlar sınır olarak kalır ve hep 0'dır.
        for r in range(1, VISIBLE_ROWS + 1):
            for c in range(1, VISIBLE_COLS + 1):
                # 8 komşunun toplam canlı sayısını hesapla
                live_neighbors = (
                    self.grid[r - 1][c - 1] + self.grid[r - 1][c] + self.grid[r - 1][c + 1] +
                    self.grid[r][c - 1]                           + self.grid[r][c + 1] +
                    self.grid[r + 1][c - 1] + self.grid[r + 1][c] + self.grid[r + 1][c + 1]
                )

                current_state = self.grid[r][c]

                # Conway's Game of Life Kuralları
                if current_state == 1:
                    if live_neighbors in (2, 3):
                        new_grid[r][c] = 1  # Yaşamaya devam eder
                    else:
                        new_grid[r][c] = 0  # Yetersiz/Aşırı nüfustan ölür (<2 veya >3)
                else:
                    if live_neighbors == 3:
                        new_grid[r][c] = 1  # Üreme: Tam 3 komşusu varsa canlanır
                    else:
                        new_grid[r][c] = 0  # Ölü kalır

        # Ekranı güncelle: yalnızca durumu değişen hücreleri yeniden boya
        for r in range(1, VISIBLE_ROWS + 1):
            for c in range(1, VISIBLE_COLS + 1):
                if new_grid[r][c] != self.grid[r][c]:
                    color = COLOR_ALIVE if new_grid[r][c] == 1 else COLOR_DEAD
                    self.canvas.itemconfig(self.cell_rects[r - 1][c - 1], fill=color)

        # Mevcut ızgarayı yeni nesille güncelle
        self.grid = new_grid

        # Zamanlayıcı ile bir sonraki adımı planla
        if self.running:
            self.after_id = self.root.after(SPEED_MS, self.next_generation)

    def toggle_simulation(self):
        """Simülasyonu başlatır veya duraklatır."""
        if not self.running:
            self.running = True
            self.btn_toggle.config(text="Durdur")
            self.btn_clear.config(state=tk.DISABLED)
            self.next_generation()
        else:
            self.running = False
            self.btn_toggle.config(text="Başlat")
            self.btn_clear.config(state=tk.NORMAL)
            if self.after_id:
                self.root.after_cancel(self.after_id)

    def clear_grid(self):
        """Tüm ızgarayı temizler/sıfırlar."""
        if self.running:
            return
        self.grid = [[0 for _ in range(INTERNAL_COLS)] for _ in range(INTERNAL_ROWS)]
        for r in range(VISIBLE_ROWS):
            for c in range(VISIBLE_COLS):
                self.canvas.itemconfig(self.cell_rects[r][c], fill=COLOR_DEAD)


if __name__ == "__main__":
    root = tk.Tk()
    app = GameOfLife(root)
    root.mainloop()
