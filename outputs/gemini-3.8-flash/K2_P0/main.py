import pygame
import sys
import random

# --- AYARLAR VE SABİTLER ---
VISIBLE_GRID_SIZE = 50       # Görünür ızgara boyutu (50x50)
BORDER_SIZE = 1              # Görünmez sınır kalınlığı
TOTAL_GRID_SIZE = VISIBLE_GRID_SIZE + (2 * BORDER_SIZE)  # 52x52

CELL_SIZE = 14               # Her karenin piksel cinsinden boyutu
WIDTH = VISIBLE_GRID_SIZE * CELL_SIZE
HEIGHT = VISIBLE_GRID_SIZE * CELL_SIZE

# Renkler
COLOR_DEAD = (0, 0, 0)       # Siyah (Ölü)
COLOR_ALIVE = (255, 255, 255)# Beyaz (Diri)
COLOR_GRID = (40, 40, 40)    # Izgara çizgileri

FPS = 10                     # Oyunun akış hızı (Tur/Saniye)

def create_grid():
    """Tüm hücreleri 0 (ölü) olan 52x52'lik bir matris oluşturur."""
    return [[0 for _ in range(TOTAL_GRID_SIZE)] for _ in range(TOTAL_GRID_SIZE)]

def get_next_generation(grid):
    """Conway's Game of Life kurallarına göre bir sonraki turu hesaplar."""
    new_grid = create_grid()

    # Sadece görünür kısımlar üzerinde geziniyoruz (1'den 50'ye kadar indeksler)
    # 0 ve 51. indeksler görünmez sınırlardır.
    for r in range(1, VISIBLE_GRID_SIZE + 1):
        for c in range(1, VISIBLE_GRID_SIZE + 1):
            # 8 komşudaki canlı hücre sayısını bul
            live_neighbors = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    live_neighbors += grid[r + dr][c + dc]

            # Kurallar:
            if grid[r][c] == 1:
                # Canlı hücre kuralı: 2 veya 3 komşu ile yaşar, aksi halde ölür.
                if live_neighbors in (2, 3):
                    new_grid[r][c] = 1
                else:
                    new_grid[r][c] = 0
            else:
                # Ölü hücre kuralı: Tam olarak 3 komşusu varsa canlanır.
                if live_neighbors == 3:
                    new_grid[r][c] = 1

    return new_grid

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Conway's Game of Life | [BOŞLUK]: Başlat/Durdur | [C]: Temizle | [R]: Rastgele")
    clock = pygame.time.Clock()

    grid = create_grid()
    is_running = False
    mouse_pressed = False
    draw_mode = 1  # 1: Canlandır, 0: Öldür

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Klavye kontrolleri
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    is_running = not is_running  # Simülasyonu Başlat / Durdur
                elif event.key == pygame.K_c:
                    grid = create_grid()         # Ekranı temizle
                    is_running = False
                elif event.key == pygame.K_r:
                    # Rastgele canlı hücreler ata
                    grid = create_grid()
                    for r in range(1, VISIBLE_GRID_SIZE + 1):
                        for c in range(1, VISIBLE_GRID_SIZE + 1):
                            grid[r][c] = 1 if random.random() < 0.2 else 0

            # Fare ile hücre değiştirme (Çizim yapma)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Sol tık
                    mouse_pressed = True
                    mx, my = pygame.mouse.get_pos()
                    c = (mx // CELL_SIZE) + 1
                    r = (my // CELL_SIZE) + 1
                    if 1 <= r <= VISIBLE_GRID_SIZE and 1 <= c <= VISIBLE_GRID_SIZE:
                        # Tıklanan hücrenin tersini hedef mod yap
                        draw_mode = 0 if grid[r][c] == 1 else 1
                        grid[r][c] = draw_mode

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    mouse_pressed = False

            elif event.type == pygame.MOUSEMOTION and mouse_pressed:
                # Fare basılı tutularak sürüklendiğinde çizim yap
                mx, my = pygame.mouse.get_pos()
                c = (mx // CELL_SIZE) + 1
                r = (my // CELL_SIZE) + 1
                if 1 <= r <= VISIBLE_GRID_SIZE and 1 <= c <= VISIBLE_GRID_SIZE:
                    grid[r][c] = draw_mode

        # Simülasyon çalışıyorsa sonraki nesile geç
        if is_running:
            grid = get_next_generation(grid)

        # --- EKRANI ÇİZME ---
        screen.fill(COLOR_DEAD)

        for r in range(1, VISIBLE_GRID_SIZE + 1):
            for c in range(1, VISIBLE_GRID_SIZE + 1):
                # Ekrana çizerken sınır payını (1 kare) çıkarıyoruz
                screen_x = (c - 1) * CELL_SIZE
                screen_y = (r - 1) * CELL_SIZE

                # Hücre diri ise beyaz çiz
                if grid[r][c] == 1:
                    pygame.draw.rect(screen, COLOR_ALIVE, (screen_x, screen_y, CELL_SIZE, CELL_SIZE))

                # Izgara çizgileri
                pygame.draw.rect(screen, COLOR_GRID, (screen_x, screen_y, CELL_SIZE, CELL_SIZE), 1)

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
