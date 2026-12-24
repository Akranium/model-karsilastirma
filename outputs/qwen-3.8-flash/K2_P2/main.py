# -*- coding: utf-8 -*-
"""
Conway's Game of Life - Pygame
Sonsuz ızgara davranışı:
- Canlı hücreler bir küme (set) içinde saklanır.
- Her nesilde yalnızca canlı hücreler ve onların komşuları değerlendirilir.
- Görünür alan sabit 50x50'dir.
- Görünür alanın etrafındaki MARGIN genişliğindeki tampon bölgenin dışına
  çıkan hücreler her nesilden sonra silinir.
"""

import sys
import pygame
from collections import defaultdict


# ============================
# Sabitler / Ayarlar
# ============================

CELL_SIZE = 12          # Bir hücrenin kenar uzunluğu (piksel)
GRID_SIZE = 50          # Görünür ızgara boyutu: 50x50
MARGIN = 50             # Görünür alanın dışındaki silme tamponu
                        # Varsayılan: x,y için -50..99 arası korunur.

FRAME_RATE = 60         # Çizim/kare hızı
MAX_STEPS_PER_FRAME = 10  # Bir karede en fazla bu kadar nesil simüle edilir.

DEFAULT_SPEED = 10      # Varsayılan nesil/saniye
MIN_SPEED = 1
MAX_SPEED = 30

BAR_HEIGHT = 64         # Bilgi çubuğu yüksekliği
INFO_FONT_SIZE = 14

WINDOW_WIDTH = GRID_SIZE * CELL_SIZE
WINDOW_HEIGHT = WINDOW_WIDTH + BAR_HEIGHT
GRID_BOTTOM = WINDOW_WIDTH

# Renkler
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRID_COLOR = (60, 60, 60)
BAR_BG = (25, 25, 25)
TEXT_COLOR = (200, 200, 200)

# Bir hücrenin 8 komşusunun koordinat farkları.
# (0,0) dahil değil; yani hücrenin kendisi sayılmıyor.
NEIGHBORS = tuple(
    (dx, dy)
    for dx in (-1, 0, 1)
    for dy in (-1, 0, 1)
    if (dx, dy) != (0, 0)
)


# ============================
# Simülasyon Mantığı
# ============================

def in_deletion_zone(cell):
    """
    Bir hücrenin 'silme bölgesi' içinde olup olmadığını kontrol eder.

    Görünür alan:
        x: 0..49, y: 0..49

    Silme bölgesi (MARGIN=50 ise):
        x: -50..99, y: -50..99

    Bu bölgenin dışındaki canlı hücreler gereksiz hesaplamayı önlemek için silinir.
    """
    x, y = cell
    return (
        -MARGIN <= x < GRID_SIZE + MARGIN and
        -MARGIN <= y < GRID_SIZE + MARGIN
    )


def cull_distant_cells(live_cells):
    """
    Silme bölgesi dışındaki canlı hücreleri kaldırır.
    Bu işlem her nesil hesaplandıktan SONRA ayrı bir adım olarak yapılır.
    """
    return {cell for cell in live_cells if in_deletion_zone(cell)}


def next_generation(live_cells):
    """
    Bir sonraki nesli hesaplar.

    Yalnızca canlı hücreler ve onların komşuları değerlendirilir.
    Sonsuz ızgarada gereksiz tüm ölü hücreleri taramak yerine, komşuluk sayıları
    canlı hücreler üzerinden toplanır.
    """
    # Canlı hücre yoksa yeni nesil de boş olur.
    if not live_cells:
        return set()

    # (hücre koordinatı) -> canlı komşu sayısı
    neighbor_counts = defaultdict(int)

    # Her canlı hücre, 8 komşusunun sayacını 1 artırır.
    for x, y in live_cells:
        for dx, dy in NEIGHBORS:
            neighbor_counts[(x + dx, y + dy)] += 1

    new_live = set()

    # Conway kuralları:
    # 1. Canlı hücre: 2'den az veya 3'ten fazla komşu -> ölür
    # 2. Canlı hücre: 2 veya 3 komşu -> kalır
    # 3. Ölü hücre: tam 3 komşu -> canlanır
    # 4. Diğer ölü hücreler ölü kalır
    for cell, count in neighbor_counts.items():
        if count == 3 or (count == 2 and cell in live_cells):
            new_live.add(cell)

    return new_live


def advance_generation(live_cells):
    """
    Tam bir nesil ilerletir:
    1) Kuralları uygula.
    2) Silme bölgesi dışındaki hücreleri kaldır.
    """
    live_cells = next_generation(live_cells)
    live_cells = cull_distant_cells(live_cells)
    return live_cells


# ============================
# Fare ve Görünüm Yardımcıları
# ============================

def mouse_to_cell(pos):
    """
    Fare konumunu görünür ızgarada hücre koordinatına çevirir.
    Pencere dışı, bilgi çubuğu veya sınır dışı konumlar için None döner.
    """
    px, py = pos

    # Izgara, ekranın (0, 0) noktasından başlar.
    if px < 0 or py < 0:
        return None
    if py >= GRID_BOTTOM or px >= WINDOW_WIDTH:
        return None

    gx = px // CELL_SIZE
    gy = py // CELL_SIZE

    if 0 <= gx < GRID_SIZE and 0 <= gy < GRID_SIZE:
        return gx, gy

    return None


def create_font():
    """
    Türkçe karakterler için yaygın fontlardan birini bulmaya çalışır.
    Bulunamazsa Pygame'in varsayılan fontunu kullanır.
    """
    font_names = (
        "dejavusans",
        "freesansbold",
        "arial",
        "liberationsans",
    )

    for name in font_names:
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, INFO_FONT_SIZE)

    return pygame.font.Font(None, INFO_FONT_SIZE)


def draw_grid(screen, live_cells):
    """
    Görünür 50x50 kısmını çizer.
    Canlı hücreler beyaz, ölü hücreler siyah; ince koyu gri ızgara çizgileri vardır.
    """
    # Tüm ekranı önce siyah yap.
    screen.fill(BLACK)

    # Yalnızca görünür alandaki canlı hücreleri çiz.
    # Görünür alan dışındaki canlı hücreler simülasyona dahildir ama çizilmez.
    for x, y in live_cells:
        if 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE:
            rect = (
                x * CELL_SIZE,
                y * CELL_SIZE,
                CELL_SIZE - 1,
                CELL_SIZE - 1
            )
            pygame.draw.rect(screen, WHITE, rect)

    # Hücreleri ayırmak için ince ızgara çizgileri.
    # Her hücre 12 px, çizgi 1 px.
    line_end = GRID_SIZE * CELL_SIZE - 1

    for i in range(1, GRID_SIZE):
        pos = i * CELL_SIZE - 1

        # Dikey çizgi
        pygame.draw.line(
            screen,
            GRID_COLOR,
            (pos, 0),
            (pos, line_end)
        )

        # Yatay çizgi
        pygame.draw.line(
            screen,
            GRID_COLOR,
            (0, pos),
            (line_end, pos)
        )


def draw_info_bar(screen, font, generation, speed, running):
    """
    Izgaranın altındaki bilgi çubuğunu çizer.
    """
    # Bilgi çubuğu arka planı
    pygame.draw.rect(
        screen,
        BAR_BG,
        (0, GRID_BOTTOM, WINDOW_WIDTH, BAR_HEIGHT)
    )

    status = "Çalışıyor" if running else "Duraklatıldı"

    line1 = f"Nesil: {generation}   Hız: {speed} nesil/sn   Durum: {status}"
    line2 = "Boşluk: başlat/duraklat   N/sağ ok: tek nesil   C: temizle   +/-: hız"
    line3 = "Sol tık/sürükle: boya (duraklatılmışken)"

    text1 = font.render(line1, True, TEXT_COLOR)
    text2 = font.render(line2, True, TEXT_COLOR)
    text3 = font.render(line3, True, TEXT_COLOR)

    screen.blit(text1, (8, GRID_BOTTOM + 6))
    screen.blit(text2, (8, GRID_BOTTOM + 24))
    screen.blit(text3, (8, GRID_BOTTOM + 42))


# ============================
# Ana Program
# ============================

def main():
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Conway's Game of Life - Sonsuz Izgara")

    font = create_font()
    clock = pygame.time.Clock()

    # Yalnızca canlı hücre koordinatları tutulur:
    # Örnek: {(10, 5), (-3, 8), (100, 49), ...}
    live_cells = set()

    generation = 0
    running = False
    speed = DEFAULT_SPEED
    gen_interval = 1.0 / speed

    # Nesil hızı, kare hızından bağımsız olmalıdır.
    # Bu değişken, seçili hızda nesil ilerletmek için geçen süreyi biriktirir.
    acc_time = 0.0

    # Sürükleme modu:
    # "draw"  -> ilk basılan hücre ölüyse boyama modu
    # "erase" -> ilk basılan hücre canlıysa silme modu
    drag_action = None

    while True:
        # -------------------------
        # Olaylar
        # -------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                # ESC: kapat
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                # Boşluk: başlat / duraklat / devam ettir
                elif event.key == pygame.K_SPACE:
                    running = not running
                    # Duraklatınca biriken zamanı sıfırla; devam edilince yeni baştan say.
                    acc_time = 0.0
                    # Simülasyon çalışırken veya yeni çalışırken sürükleme iptal edilir.
                    drag_action = None

                # N veya sağ ok: duraklatılmışken bir nesil ilerlet
                elif event.key in (pygame.K_n, pygame.K_RIGHT):
                    if not running:
                        live_cells = advance_generation(live_cells)
                        generation += 1
                        acc_time = 0.0

                # C: temizle
                # Görünür alan dışındaki hücreler de dahil tüm canlı hücreler silinir.
                elif event.key == pygame.K_c:
                    live_cells.clear()
                    generation = 0
                    running = False
                    acc_time = 0.0
                    drag_action = None

                # + tuşu: hız artır
                elif event.key in (pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
                    speed = min(MAX_SPEED, speed + 1)
                    gen_interval = 1.0 / speed

                # - tuşu: hız azalt
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    speed = max(MIN_SPEED, speed - 1)
                    gen_interval = 1.0 / speed

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Sol tık ile hücre çizimi
                if event.button == 1:
                    # Simülasyon çalışırken fare girdisi yok sayılır.
                    if not running:
                        cell = mouse_to_cell(event.pos)

                        if cell is not None:
                            # Tek tıklama: hücreyi tersine çevir.
                            if cell in live_cells:
                                drag_action = "erase"
                                live_cells.discard(cell)
                            else:
                                drag_action = "draw"
                                live_cells.add(cell)
                    else:
                        # Çalışırken tıklanırsa eski sürükleme durumu kalmasın.
                        drag_action = None

            elif event.type == pygame.MOUSEBUTTONUP:
                # Sol tuş bırakılınca sürükleme boyama modu biter.
                if event.button == 1:
                    drag_action = None

            elif event.type == pygame.MOUSEMOTION:
                # Sol tuşa basılı tutarak sürüklemek.
                if (
                    not running and
                    drag_action is not None and
                    event.buttons[0]
                ):
                    cell = mouse_to_cell(event.pos)

                    if cell is not None:
                        if drag_action == "draw":
                            live_cells.add(cell)
                        else:
                            live_cells.discard(cell)

        # -------------------------
        # Çizim karesi zamanı
        # -------------------------
        dt = clock.tick(FRAME_RATE) / 1000.0

        # -------------------------
        # Simülasyon adımı (çalışıyorsa)
        # -------------------------
        if running:
            acc_time += dt

            steps = 0
            # Seçili hıza göre geçen zaman yeterliyse nesil ilerlet.
            # Bir karede aşırı çok nesil birikmesini engellemek için üst sınır.
            while acc_time >= gen_interval and steps < MAX_STEPS_PER_FRAME:
                live_cells = advance_generation(live_cells)
                generation += 1
                acc_time -= gen_interval
                steps += 1

            # Çok uzun kare gecikmesinde aşırı geri yakalama olmaması için temizle.
            if acc_time >= gen_interval:
                acc_time = 0.0

        # -------------------------
        # Çizim
        # -------------------------
        draw_grid(screen, live_cells)
        draw_info_bar(screen, font, generation, speed, running)
        pygame.display.flip()


if __name__ == "__main__":
    main()
