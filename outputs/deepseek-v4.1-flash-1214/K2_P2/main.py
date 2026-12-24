# -*- coding: utf-8 -*-
"""
Conway's Game of Life - Sonsuz Izgara

Canlı hücreler yalnızca (x, y) koordinatlarından oluşan bir kümede tutulur.
Görünen alan 50x50 hücredir; ancak simülasyon bunun dışında da MARGIN kadar
devam eder. Silme sınırının dışına çıkan hücreler her nesilden sonra silinir.
"""

import pygame

# ----------------------------- SABİTLER ------------------------------------

# Görünür ızgara
CELL_SIZE = 12
GRID_COLS = 50
GRID_ROWS = 50
GRID_WIDTH = CELL_SIZE * GRID_COLS
GRID_HEIGHT = CELL_SIZE * GRID_ROWS

# Görünür alanın her kenarından itibaren hesaplanacak tampon bölge.
# Varsayılan 50 ile hesaplama bölgesi:
# x: -50 .. 99, y: -50 .. 99
MARGIN = 50

# Canlı hücrelerin korunacağı bölgenin sınırları
MIN_X = -MARGIN
MAX_X = GRID_COLS - 1 + MARGIN
MIN_Y = -MARGIN
MAX_Y = GRID_ROWS - 1 + MARGIN

# Bilgi çubuğu ve pencere
INFO_HEIGHT = 92
WINDOW_WIDTH = GRID_WIDTH
WINDOW_HEIGHT = GRID_HEIGHT + INFO_HEIGHT

# Zamanlama ve hız
FPS = 60
DEFAULT_SPEED = 10          # nesil / saniye
MIN_SPEED = 1
MAX_SPEED = 30

# Renkler
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRID_LINE_COLOR = (48, 48, 48)
INFO_BG = (26, 26, 26)
TEXT_COLOR = (230, 230, 230)

# Bir hücrenin 8 komşusu
NEIGHBOR_OFFSETS = tuple(
    (dx, dy)
    for dx in (-1, 0, 1)
    for dy in (-1, 0, 1)
    if not (dx == 0 and dy == 0)
)


# ----------------------- SİMÜLASYON MANTIĞI --------------------------------

def next_generation(live_cells):
    """
    Verilen canlı hücre kümesinden bir sonraki nesli hesaplar.

    Yalnızca canlı hücreler ve onların komşuları değerlendirilir.
    Bu sayede ızgara sonsuzmuş gibi davranır ve sabit boyutlu bir dizi
    kullanmaya gerek kalmaz.
    """
    neighbor_counts = {}

    # Her canlı hücrenin 8 komşusu için canlı komşu sayısını artır.
    for x, y in live_cells:
        for dx, dy in NEIGHBOR_OFFSETS:
            neighbor = (x + dx, y + dy)
            neighbor_counts[neighbor] = neighbor_counts.get(neighbor, 0) + 1

    new_live_cells = set()

    # Canlı hücreler: 2 veya 3 komşuya sahip olanlar hayatta kalır.
    for cell in live_cells:
        count = neighbor_counts.get(cell, 0)
        if count == 2 or count == 3:
            new_live_cells.add(cell)

    # Ölü hücreler: tam olarak 3 canlı komşusu olanlar doğar.
    for cell, count in neighbor_counts.items():
        if count == 3 and cell not in live_cells:
            new_live_cells.add(cell)

    return new_live_cells


def is_inside_retention_zone(cell):
    """Hücrenin, hücrelerin silinmeden önce tutulacağı bölgede olup olmadığını döndürür."""
    x, y = cell
    return MIN_X <= x <= MAX_X and MIN_Y <= y <= MAX_Y


def prune_distant_cells(live_cells):
    """
    Koruma bölgesinin dışına çıkan canlı hücreleri kümeden siler.

    Bu işlem kuralların uygulanmasından sonra ayrı bir adım olarak çağrılır.
    """
    cells_to_remove = [
        cell for cell in live_cells
        if not is_inside_retention_zone(cell)
    ]

    for cell in cells_to_remove:
        live_cells.discard(cell)


def advance_generation(live_cells):
    """
    Tam bir nesil ilerletir:
    1) Kurallara göre sonraki nesli hesapla.
    2) Uzak hücreleri ayrı bir adımda sil.
    """
    new_live_cells = next_generation(live_cells)
    prune_distant_cells(new_live_cells)
    return new_live_cells


# --------------------- GİRDİ VE DÜZENLEME YARDIMCILARI ---------------------

def screen_to_cell(pos):
    """
    Pencere koordinatını ızgara hücresine çevirir.
    Görünür ızgara alanı dışındaysa None döndürür.
    """
    mouse_x, mouse_y = pos

    if 0 <= mouse_x < GRID_WIDTH and 0 <= mouse_y < GRID_HEIGHT:
        cell_x = mouse_x // CELL_SIZE
        cell_y = mouse_y // CELL_SIZE
        return (cell_x, cell_y)

    return None


def cells_on_line(start, end):
    """
    İki hücre arasındaki hücreleri Bresenham çizgi algoritmasıyla üretir.
    Hızlı fare hareketlerinde aradaki hücrelerin atlanmamasını sağlar.
    """
    x0, y0 = start
    x1, y1 = end

    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)

    step_x = 1 if x0 < x1 else -1
    step_y = 1 if y0 < y1 else -1

    error = dx + dy

    while True:
        yield (x0, y0)

        if x0 == x1 and y0 == y1:
            break

        twice_error = 2 * error

        if twice_error >= dy:
            error += dy
            x0 += step_x

        if twice_error <= dx:
            error += dx
            y0 += step_y


def set_cell_state(live_cells, cell, alive):
    """Bir hücreyi canlı veya ölü yapar."""
    if alive:
        live_cells.add(cell)
    else:
        live_cells.discard(cell)


# ------------------------------ ÇİZİM --------------------------------------

def make_font(size):
    """Türkçe karakterleri destekleyebilecek bir yazı tipi yükler."""
    for font_name in ("arial", "dejavusans", "liberationsans"):
        font_path = pygame.font.match_font(font_name)
        if font_path:
            return pygame.font.Font(font_path, size)

    return pygame.font.Font(None, size)


def draw_scene(screen, live_cells, generation, speed,
               simulation_running, font_status, font_help):
    """Görünür ızgarayı, hücreleri ve bilgi çubuğunu çizer."""
    screen.fill(BLACK)

    # Yalnızca görünür 50x50 penceredeki canlı hücreleri çiz.
    for x, y in live_cells:
        if 0 <= x < GRID_COLS and 0 <= y < GRID_ROWS:
            rect = (
                x * CELL_SIZE,
                y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )
            pygame.draw.rect(screen, WHITE, rect)

    # İnce koyu gri ızgara çizgileri
    for col in range(GRID_COLS + 1):
        x = col * CELL_SIZE
        pygame.draw.line(
            screen, GRID_LINE_COLOR,
            (x, 0), (x, GRID_HEIGHT), 1
        )

    for row in range(GRID_ROWS + 1):
        y = row * CELL_SIZE
        pygame.draw.line(
            screen, GRID_LINE_COLOR,
            (0, y), (GRID_WIDTH, y), 1
        )

    # Bilgi çubuğu
    info_top = GRID_HEIGHT
    pygame.draw.rect(
        screen, INFO_BG,
        (0, info_top, WINDOW_WIDTH, INFO_HEIGHT)
    )

    pygame.draw.line(
        screen, GRID_LINE_COLOR,
        (0, info_top), (WINDOW_WIDTH, info_top), 2
    )

    durum = "Çalışıyor" if simulation_running else "Duraklatıldı"

    status_text = (
        f"Nesil: {generation}    "
        f"Hız: {speed} nesil/sn    "
        f"Durum: {durum}"
    )

    help_text_1 = (
        "Boşluk: Başlat/Duraklat | "
        "N / Sağ Ok: Tek adım | "
        "C: Temizle"
    )

    help_text_2 = (
        "+ / -: Hız | "
        "Sol tık: Hücreyi çevir | "
        "Sol tık + sürükle: Boya / Sil"
    )

    screen.blit(
        font_status.render(status_text, True, TEXT_COLOR),
        (12, info_top + 10)
    )

    screen.blit(
        font_help.render(help_text_1, True, TEXT_COLOR),
        (12, info_top + 43)
    )

    screen.blit(
        font_help.render(help_text_2, True, TEXT_COLOR),
        (12, info_top + 65)
    )


# ------------------------------- ANA DÖNGÜ ---------------------------------

def main():
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Conway'in Yaşam Oyunu - Sonsuz Izgara")

    clock = pygame.time.Clock()

    font_status = make_font(20)
    font_help = make_font(14)

    # Yalnızca canlı hücrelerin koordinatlarını tutan küme.
    # Koordinatlar negatif dahil her tam sayı olabilir.
    live_cells = set()

    generation = 0
    simulation_running = False
    speed = DEFAULT_SPEED

    # Nesil zamanlaması için biriktirici
    accumulator = 0.0

    # Fare ile boyama durumu
    dragging = False
    paint_alive = True
    drag_last_cell = None

    app_running = True

    while app_running:
        # Pencere her zaman yaklaşık 60 FPS yenilenir.
        dt = clock.tick(FPS) / 1000.0

        # ----------------------------- OLAYLAR -----------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                app_running = False
                break

            elif event.type == pygame.KEYDOWN:
                # Boşluk: başlat / duraklat / devam ettir
                if event.key == pygame.K_SPACE:
                    simulation_running = not simulation_running
                    accumulator = 0.0

                    # Simülasyon başlarken yarım kalmış sürüklemeyi iptal et.
                    dragging = False
                    drag_last_cell = None

                # N veya Sağ Ok: yalnızca duraklatılmışken bir nesil ilerlet
                elif event.key in (pygame.K_n, pygame.K_RIGHT):
                    if not simulation_running:
                        live_cells = advance_generation(live_cells)
                        generation += 1
                        accumulator = 0.0

                # C: her yeri temizle, sayacı sıfırla ve duraklat
                elif event.key == pygame.K_c:
                    live_cells.clear()
                    generation = 0
                    simulation_running = False
                    accumulator = 0.0
                    dragging = False
                    drag_last_cell = None

                # +: hızı artır
                elif (
                    event.unicode == "+"
                    or event.key in (pygame.K_PLUS, pygame.K_KP_PLUS)
                    or (
                        event.key == pygame.K_EQUALS
                        and (event.mod & pygame.KMOD_SHIFT)
                    )
                ):
                    speed = min(MAX_SPEED, speed + 1)
                    accumulator = 0.0

                # -: hızı azalt
                elif (
                    event.unicode == "-"
                    or event.key in (pygame.K_MINUS, pygame.K_KP_MINUS)
                ):
                    speed = max(MIN_SPEED, speed - 1)
                    accumulator = 0.0

            # Sol fare tuşuna basıldığında hücre düzenlemeyi başlat.
            # Simülasyon çalışıyorsa fare girdisi tamamen yok sayılır.
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not simulation_running:
                    cell = screen_to_cell(event.pos)

                    if cell is not None:
                        # İlk hücre ölüyse sürükleme boyunca canlandır,
                        # canlıysa sürükleme boyunca sil.
                        paint_alive = cell not in live_cells
                        set_cell_state(live_cells, cell, paint_alive)

                        dragging = True
                        drag_last_cell = cell

            # Sürükleme sırasında fare hareketi
            elif event.type == pygame.MOUSEMOTION:
                if dragging and not simulation_running:
                    # Fare tuşu bırakılmışsa sürüklemeyi bitir.
                    if not event.buttons[0]:
                        dragging = False
                        drag_last_cell = None
                    else:
                        cell = screen_to_cell(event.pos)

                        # Pencere dışı veya bilgi çubuğu üzerindeyse yok say.
                        if cell is not None:
                            if drag_last_cell is not None:
                                for line_cell in cells_on_line(
                                    drag_last_cell, cell
                                ):
                                    set_cell_state(
                                        live_cells, line_cell, paint_alive
                                    )
                            else:
                                set_cell_state(
                                    live_cells, cell, paint_alive
                                )

                            drag_last_cell = cell

            # Fare tuşu bırakıldığında sürüklemeyi bitir.
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    dragging = False
                    drag_last_cell = None

        # ----------------------- SİMÜLASYON GÜNCELLEME ---------------------
        if simulation_running:
            accumulator += dt
            interval = 1.0 / speed

            # Seçili hıza göre gerekli sayıda nesli ilerlet.
            while accumulator >= interval:
                live_cells = advance_generation(live_cells)
                generation += 1
                accumulator -= interval
        else:
            accumulator = 0.0

        # ------------------------------ ÇİZİM ------------------------------
        draw_scene(
            screen,
            live_cells,
            generation,
            speed,
            simulation_running,
            font_status,
            font_help
        )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
