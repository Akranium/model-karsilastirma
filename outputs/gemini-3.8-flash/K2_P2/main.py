import sys
from collections import Counter
import pygame

# ==============================================================================
# SABİTLER VE YAPILANDIRMA
# ==============================================================================

# Izgara ve Pencere Boyutları
GRID_WIDTH = 50       # Görünür alan hücre genişliği (x: 0 - 49)
GRID_HEIGHT = 50      # Görünür alan hücre yüksekliği (y: 0 - 49)
CELL_SIZE = 12        # Piksel cinsinden tek bir hücrenin boyutu
INFO_PANEL_HEIGHT = 60  # Alt bilgi çubuğunun piksel yüksekliği

WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE
WINDOW_HEIGHT = (GRID_HEIGHT * CELL_SIZE) + INFO_PANEL_HEIGHT

# Sonsuz Izgara Tampon Bölgesi (Silme Sınırı)
# Görünür alanın dışına doğru MARGIN kadar hücre hesaplanmaya devam eder.
# Bu sınırın dışına çıkan canlı hücreler her nesil sonunda silinir.
MARGIN = 50

# Hız Sınırları (Nesil / Saniye)
MIN_SPEED = 1
MAX_SPEED = 30
DEFAULT_SPEED = 10

# Renk Tanımları (R, G, B)
COLOR_DEAD = (15, 15, 15)          # Ölü hücre (Koyu siyah)
COLOR_ALIVE = (255, 255, 255)      # Canlı hücre (Beyaz)
COLOR_GRID = (40, 40, 40)          # İnce ızgara çizgileri
COLOR_PANEL_BG = (25, 25, 28)      # Bilgi paneli arka planı
COLOR_TEXT_PRIMARY = (230, 230, 230)
COLOR_TEXT_SECONDARY = (160, 160, 160)
COLOR_STATUS_RUNNING = (80, 200, 120)  # Yeşil
COLOR_STATUS_PAUSED = (230, 180, 50)   # Sarı


# ==============================================================================
# SİMÜLASYON MANTIĞI
# ==============================================================================

def get_next_generation(live_cells: set) -> set:
    """
    Conway's Game of Life kurallarına göre bir sonraki nesli hesaplar.
    Yalnızca canlı hücreleri ve onların komşularını değerlendirir.
    Negatif koordinatlar dahil sonsuz düzlemde çalışır.
    """
    # Canlı hücrelerin 8 komşusunu say
    neighbor_counts = Counter()
    for (x, y) in live_cells:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                neighbor_counts[(x + dx, y + dy)] += 1

    next_gen = set()
    # Kuralları uygula:
    # 1. 2 veya 3 canlı komşusu olan canlı hücre hayatta kalır.
    # 2. Tam olarak 3 canlı komşusu olan ölü hücre canlanır.
    for cell, count in neighbor_counts.items():
        if count == 3 or (count == 2 and cell in live_cells):
            next_gen.add(cell)

    return next_gen


def cull_distant_cells(live_cells: set) -> set:
    """
    Hesaplanan bölgenin (Görünür alan + MARGIN) dışına taşan hücreleri siler.
    Görünür alan: [0, GRID_WIDTH - 1], [0, GRID_HEIGHT - 1]
    Geçerli alan: [-MARGIN, GRID_WIDTH + MARGIN - 1]
    """
    min_x = -MARGIN
    max_x = GRID_WIDTH + MARGIN - 1
    min_y = -MARGIN
    max_y = GRID_HEIGHT + MARGIN - 1

    return {
        (x, y) for (x, y) in live_cells
        if min_x <= x <= max_x and min_y <= y <= max_y
    }


def step_simulation(live_cells: set) -> set:
    """
    Tek bir nesil adımı gerçekleştirir:
    1. Yeni nesli kurallara göre hesaplar.
    2. Tampon sınırın dışına çıkan hücreleri temizler.
    """
    next_gen = get_next_generation(live_cells)
    return cull_distant_cells(next_gen)


# ==============================================================================
# ÇİZİM VE GÖRSELLEŞTİRME
# ==============================================================================

def draw_grid(screen: pygame.Surface, live_cells: set):
    """Yalnızca görünür alandaki (0-49, 0-49) hücreleri ve ızgara çizgilerini çizer."""
    # Izgara arka planı (ölü hücreler)
    grid_rect = pygame.Rect(0, 0, WINDOW_WIDTH, GRID_HEIGHT * CELL_SIZE)
    pygame.draw.rect(screen, COLOR_DEAD, grid_rect)

    # Canlı hücreleri çiz
    for (x, y) in live_cells:
        if 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT:
            cell_rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, COLOR_ALIVE, cell_rect)

    # Izgara çizgileri
    for x in range(GRID_WIDTH + 1):
        px = x * CELL_SIZE
        pygame.draw.line(screen, COLOR_GRID, (px, 0), (px, GRID_HEIGHT * CELL_SIZE))

    for y in range(GRID_HEIGHT + 1):
        py = y * CELL_SIZE
        pygame.draw.line(screen, COLOR_GRID, (0, py), (WINDOW_WIDTH, py))


def draw_info_panel(screen: pygame.Surface, font_large: pygame.font.Font,
                    font_small: pygame.font.Font, generation: int,
                    speed: int, is_running: bool):
    """Alt bilgi çubuğunu ve kontroller rehberini çizer."""
    panel_rect = pygame.Rect(0, GRID_HEIGHT * CELL_SIZE, WINDOW_WIDTH, INFO_PANEL_HEIGHT)
    pygame.draw.rect(screen, COLOR_PANEL_BG, panel_rect)
    pygame.draw.line(screen, COLOR_GRID, (0, panel_rect.top), (WINDOW_WIDTH, panel_rect.top), 2)

    # Durum metni ve rengi
    status_text = "Çalışıyor" if is_running else "Duraklatıldı"
    status_color = COLOR_STATUS_RUNNING if is_running else COLOR_STATUS_PAUSED

    # Üst satır: Nesil, Hız, Durum
    info_surface_1 = font_large.render(f"Nesil: {generation}   |   Hız: {speed} nesil/sn", True, COLOR_TEXT_PRIMARY)
    status_surface = font_large.render(f"Durum: {status_text}", True, status_color)

    screen.blit(info_surface_1, (12, GRID_HEIGHT * CELL_SIZE + 8))
    screen.blit(status_surface, (WINDOW_WIDTH - status_surface.get_width() - 12, GRID_HEIGHT * CELL_SIZE + 8))

    # Alt satır: Tuş rehberi
    controls_text = "[Boşluk] Başlat/Durdur  |  [N / →] Adım  |  [C] Temizle  |  [+ / -] Hız"
    info_surface_2 = font_small.render(controls_text, True, COLOR_TEXT_SECONDARY)
    screen.blit(info_surface_2, (12, GRID_HEIGHT * CELL_SIZE + 34))


# ==============================================================================
# ANA DÖNGÜ VE GİRDİ YÖNETİMİ
# ==============================================================================

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Conway's Game of Life")

    clock = pygame.time.Clock()
    target_fps = 60

    # Yazı tipleri
    font_large = pygame.font.SysFont("segoe ui, arial, sans-serif", 15, bold=True)
    font_small = pygame.font.SysFont("segoe ui, arial, sans-serif", 12)

    # Simülasyon Durum Değişkenleri
    live_cells = set()
    generation = 0
    speed = DEFAULT_SPEED
    is_running = False

    # Zamanlayıcı (Nesil hızını pencere FPS'inden bağımsız kılmak için)
    time_accumulator = 0.0

    # Fare ile düzenleme durum değişkenleri
    is_dragging = False
    draw_mode = None  # True: Canlandır, False: Öldür

    while True:
        dt = clock.tick(target_fps) / 1000.0  # Saniye cinsinden geçen süre

        # ----------------------------------------------------------------------
        # ETKİNLİK YÖNETİMİ
        # ----------------------------------------------------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Klavye Girdileri
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    is_running = not is_running
                    is_dragging = False

                elif event.key in (pygame.K_n, pygame.K_RIGHT):
                    if not is_running:
                        live_cells = step_simulation(live_cells)
                        generation += 1

                elif event.key == pygame.K_c:
                    live_cells.clear()
                    generation = 0
                    is_running = False
                    is_dragging = False

                elif event.key in (pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
                    speed = min(MAX_SPEED, speed + 1)

                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    speed = max(MIN_SPEED, speed - 1)

            # Fare Tıklama (Hücre Düzenleme)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not is_running:
                    mx, my = event.pos
                    # Tıklamanın ızgara alanı içinde olup olmadığını kontrol et
                    if 0 <= my < GRID_HEIGHT * CELL_SIZE and 0 <= mx < WINDOW_WIDTH:
                        cell_x = mx // CELL_SIZE
                        cell_y = my // CELL_SIZE
                        cell = (cell_x, cell_y)

                        is_dragging = True
                        # İlk hücre ölü ise canlandırma moduna, canlı ise öldürme moduna geç
                        draw_mode = (cell not in live_cells)

                        if draw_mode:
                            live_cells.add(cell)
                        else:
                            live_cells.discard(cell)

            elif event.type == pygame.MOUSEMOTION:
                if is_dragging and not is_running:
                    mx, my = event.pos
                    if 0 <= my < GRID_HEIGHT * CELL_SIZE and 0 <= mx < WINDOW_WIDTH:
                        cell_x = mx // CELL_SIZE
                        cell_y = my // CELL_SIZE
                        cell = (cell_x, cell_y)

                        if draw_mode:
                            live_cells.add(cell)
                        else:
                            live_cells.discard(cell)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    is_dragging = False
                    draw_mode = None

        # ----------------------------------------------------------------------
        # SİMÜLASYON ZAMANLAYICISI
        # ----------------------------------------------------------------------
        if is_running:
            time_accumulator += dt
            step_interval = 1.0 / speed

            while time_accumulator >= step_interval:
                live_cells = step_simulation(live_cells)
                generation += 1
                time_accumulator -= step_interval
        else:
            time_accumulator = 0.0

        # ----------------------------------------------------------------------
        # EKRANA ÇİZİM
        # ----------------------------------------------------------------------
        draw_grid(screen, live_cells)
        draw_info_panel(screen, font_large, font_small, generation, speed, is_running)

        pygame.display.flip()


if __name__ == "__main__":
    main()
