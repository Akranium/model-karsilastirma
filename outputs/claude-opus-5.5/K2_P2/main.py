"""
Conway's Game of Life - Pygame ile masaüstü uygulaması.

Önemli tasarım kararları:
- Hücreler sabit boyutlu bir dizide DEĞİL, yalnızca canlı hücrelerin (x, y)
  koordinatlarını tutan bir kümede (set) saklanır. Böylece ızgara teorik olarak
  sonsuzdur; koordinatlar negatif dahil her tam sayı olabilir.
- Ekranda yalnızca x: 0..49, y: 0..49 penceresi görünür.
- Görünür alanın her kenarından MARGIN hücre uzaklıktaki silme sınırının
  dışına çıkan hücreler, her nesilden SONRA ayrı bir adımda silinir.
- Simülasyon mantığı (saf fonksiyonlar) çizim ve girdi kodundan ayrıdır.
- Ekran 60 FPS ile yenilenir; nesiller seçili hıza göre bağımsız ilerler.
"""

import sys
from collections import Counter

import pygame

# ---------------------------------------------------------------------------
# SABİTLER
# ---------------------------------------------------------------------------

# Görünür ızgara boyutu (hücre sayısı)
GRID_WIDTH = 50
GRID_HEIGHT = 50

# Her hücrenin piksel cinsinden boyutu
CELL_SIZE = 12

# Silme sınırı: Görünür alanın her kenarından itibaren tampon bölge genişliği.
# Varsayılan 50 ile hesaplanan bölge x: -50..99, y: -50..99 olur.
MARGIN = 50

# Bilgi çubuğunun yüksekliği (piksel)
INFO_BAR_HEIGHT = 66

# Pencere boyutları (piksel)
GRID_PIXEL_WIDTH = GRID_WIDTH * CELL_SIZE
GRID_PIXEL_HEIGHT = GRID_HEIGHT * CELL_SIZE
WINDOW_WIDTH = GRID_PIXEL_WIDTH
WINDOW_HEIGHT = GRID_PIXEL_HEIGHT + INFO_BAR_HEIGHT

# Renkler (R, G, B)
COLOR_DEAD = (0, 0, 0)            # Ölü hücre: siyah
COLOR_ALIVE = (255, 255, 255)     # Canlı hücre: beyaz
COLOR_GRID_LINE = (40, 40, 40)    # İnce, koyu gri ızgara çizgileri
COLOR_INFO_BG = (25, 25, 35)      # Bilgi çubuğu arka planı
COLOR_INFO_TEXT = (220, 220, 220) # Bilgi çubuğu metni
COLOR_INFO_HINT = (150, 150, 160) # Tuş rehberi metni
COLOR_RUNNING = (110, 220, 110)   # "Çalışıyor" durum rengi
COLOR_PAUSED = (240, 190, 80)     # "Duraklatıldı" durum rengi
COLOR_SEPARATOR = (70, 70, 90)    # Izgara ile bilgi çubuğu arasındaki çizgi

# Hız sınırları (nesil / saniye)
MIN_SPEED = 1
MAX_SPEED = 30
DEFAULT_SPEED = 10

# Ekran yenileme hızı (kare / saniye) - nesil hızından bağımsızdır
FPS = 60

# Bir karede en fazla kaç nesil hesaplanabileceği (takılma sonrası
# birikmiş zamanın programı kilitlemesini önlemek için güvenlik sınırı)
MAX_STEPS_PER_FRAME = 5

# Silme bölgesinin sınırları (dahil). MARGIN'den otomatik hesaplanır.
CULL_MIN_X = -MARGIN
CULL_MAX_X = GRID_WIDTH - 1 + MARGIN
CULL_MIN_Y = -MARGIN
CULL_MAX_Y = GRID_HEIGHT - 1 + MARGIN

# Bir hücrenin 8 komşusunun göreli konumları
NEIGHBOR_OFFSETS = [
    (-1, -1), (0, -1), (1, -1),
    (-1, 0),           (1, 0),
    (-1, 1),  (0, 1),  (1, 1),
]


# ---------------------------------------------------------------------------
# SİMÜLASYON MANTIĞI (çizim ve girdiden tamamen bağımsız)
# ---------------------------------------------------------------------------

def next_generation(live_cells):
    """
    Verilen canlı hücre kümesinden bir sonraki nesli hesaplar.

    Yalnızca canlı hücreler ve onların komşuları değerlendirilir. Her canlı
    hücre, 8 komşusunun her birinin "komşu sayacını" 1 artırır. Sonuçta
    sayacı olmayan hücrelerin hiç canlı komşusu yoktur ve değerlendirilmesine
    gerek kalmaz (ölü kalırlar; canlıysalar ölürler).

    Tüm hücreler eş zamanlı güncellenir: Yeni küme yalnızca eski kümeye
    bakılarak oluşturulur, eski küme hesaplama sırasında değiştirilmez.

    Görünür alan için hiçbir özel durum yoktur; her koordinat aynı kurala tabidir.
    """
    neighbor_counts = Counter()
    for (x, y) in live_cells:
        for dx, dy in NEIGHBOR_OFFSETS:
            neighbor_counts[(x + dx, y + dy)] += 1

    new_cells = set()
    for cell, count in neighbor_counts.items():
        # Kural 3: Tam olarak 3 komşusu olan ölü hücre canlanır.
        # Kural 2: 2 veya 3 komşusu olan canlı hücre yaşamaya devam eder.
        # Kural 1 ve 4: Diğer tüm durumlarda hücre ölü olur / ölü kalır.
        if count == 3 or (count == 2 and cell in live_cells):
            new_cells.add(cell)
    return new_cells


def cull_distant_cells(live_cells,
                       min_x=CULL_MIN_X, max_x=CULL_MAX_X,
                       min_y=CULL_MIN_Y, max_y=CULL_MAX_Y):
    """
    Silme bölgesinin (sınırlar dahil) dışında kalan canlı hücreleri atar.

    Bu fonksiyon, kurallar uygulandıktan SONRA ayrı bir adım olarak çağrılır.
    Bölgenin içindeki hücreler, sınıra ne kadar yakın olursa olsun, kurallara
    göre normal davranır; yalnızca bölgenin dışına taşan hücreler silinir.
    Hiçbir şey karşı kenardan geri gelmez (sarmalama yoktur).
    """
    return {
        (x, y) for (x, y) in live_cells
        if min_x <= x <= max_x and min_y <= y <= max_y
    }


def step(live_cells):
    """Bir nesil ilerletir: önce kurallar, ardından uzak hücrelerin silinmesi."""
    return cull_distant_cells(next_generation(live_cells))


# ---------------------------------------------------------------------------
# YARDIMCI FONKSİYONLAR (koordinat dönüşümü)
# ---------------------------------------------------------------------------

def pixel_to_cell(pos):
    """
    Piksel konumunu (fare) görünür ızgaradaki hücre koordinatına çevirir.
    Konum ızgaranın dışındaysa (ör. bilgi çubuğu) None döndürür.
    """
    px, py = pos
    if px < 0 or py < 0 or px >= GRID_PIXEL_WIDTH or py >= GRID_PIXEL_HEIGHT:
        return None
    return (px // CELL_SIZE, py // CELL_SIZE)


def is_visible(cell):
    """Hücrenin görünür 50x50 pencerede olup olmadığını döndürür."""
    x, y = cell
    return 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT


# ---------------------------------------------------------------------------
# ÇİZİM
# ---------------------------------------------------------------------------

def load_font(size):
    """
    Türkçe karakterleri (ç, ğ, ı, ö, ş, ü) destekleyen bir sistem fontu dener;
    bulunamazsa Pygame'in varsayılan fontuna geri döner.
    """
    font = pygame.font.SysFont("dejavusans,arial,liberationsans,segoeui", size)
    if font is None:
        font = pygame.font.Font(None, size + 4)
    return font


def build_grid_surface():
    """
    Izgara çizgilerini önceden bir yüzeye çizer. Çizgiler hiç değişmediği için
    her karede yeniden hesaplamak yerine bu yüzey kopyalanır (blit).
    """
    surface = pygame.Surface((GRID_PIXEL_WIDTH, GRID_PIXEL_HEIGHT), pygame.SRCALPHA)
    for i in range(GRID_WIDTH + 1):
        x = i * CELL_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (x, 0), (x, GRID_PIXEL_HEIGHT - 1))
    for j in range(GRID_HEIGHT + 1):
        y = j * CELL_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (0, y), (GRID_PIXEL_WIDTH - 1, y))
    return surface


def draw_cells(screen, live_cells):
    """Görünür pencere içinde kalan canlı hücreleri beyaz kare olarak çizer."""
    # Izgara alanını siyah (ölü) renkle doldur
    screen.fill(COLOR_DEAD, pygame.Rect(0, 0, GRID_PIXEL_WIDTH, GRID_PIXEL_HEIGHT))
    for cell in live_cells:
        if is_visible(cell):
            x, y = cell
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            screen.fill(COLOR_ALIVE, rect)


def draw_info_bar(screen, fonts, generation, speed, running, total_cells):
    """Izgaranın altındaki bilgi çubuğunu (durum ve tuş rehberi) çizer."""
    font_main, font_hint = fonts
    bar_rect = pygame.Rect(0, GRID_PIXEL_HEIGHT, WINDOW_WIDTH, INFO_BAR_HEIGHT)
    screen.fill(COLOR_INFO_BG, bar_rect)
    pygame.draw.line(screen, COLOR_SEPARATOR,
                     (0, GRID_PIXEL_HEIGHT), (WINDOW_WIDTH, GRID_PIXEL_HEIGHT), 2)

    x = 8
    y = GRID_PIXEL_HEIGHT + 6

    # 1. satır: nesil, hız, durum (durum ayrı renkte)
    text_left = f"Nesil: {generation}   Hız: {speed} nesil/sn   Durum: "
    surf_left = font_main.render(text_left, True, COLOR_INFO_TEXT)
    screen.blit(surf_left, (x, y))

    status_text = "Çalışıyor" if running else "Duraklatıldı"
    status_color = COLOR_RUNNING if running else COLOR_PAUSED
    surf_status = font_main.render(status_text, True, status_color)
    screen.blit(surf_status, (x + surf_left.get_width(), y))

    # Toplam canlı hücre sayısı (görünmeyenler dahil) sağ tarafta
    surf_count = font_hint.render(f"Canlı: {total_cells}", True, COLOR_INFO_HINT)
    screen.blit(surf_count, (WINDOW_WIDTH - surf_count.get_width() - 8, y + 2))

    # 2. ve 3. satır: kısa tuş rehberi
    hint1 = "Boşluk: Başlat/Duraklat   N / Sağ ok: Tek nesil   C: Temizle"
    hint2 = "+ / -: Hız   Fare (duraklatılmışken): tıkla = değiştir, sürükle = boya"
    screen.blit(font_hint.render(hint1, True, COLOR_INFO_HINT), (x, y + 22))
    screen.blit(font_hint.render(hint2, True, COLOR_INFO_HINT), (x, y + 40))


# ---------------------------------------------------------------------------
# ANA PROGRAM (girdi işleme ve döngü)
# ---------------------------------------------------------------------------

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Conway's Game of Life")
    clock = pygame.time.Clock()

    fonts = (load_font(16), load_font(13))
    grid_surface = build_grid_surface()

    # --- Uygulama durumu ---
    live_cells = set()       # Canlı hücrelerin (x, y) koordinatları
    generation = 0           # Nesil sayacı
    speed = DEFAULT_SPEED    # Nesil / saniye
    running = False          # Simülasyon çalışıyor mu?
    time_accumulator = 0.0   # Bir sonraki nesle kadar biriken süre (ms)

    # --- Sürükleyerek boyama durumu ---
    dragging = False         # Sol tuş basılı mı?
    drag_makes_alive = True  # Sürükleme hücreleri canlandırıyor mu, siliyor mu?

    while True:
        # Kare süresi (ms). FPS'i sınırlar; hesaplamadan bağımsızdır.
        dt = clock.tick(FPS)

        # ----------------------- OLAYLAR -----------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    # Başlat / duraklat / devam ettir
                    running = not running
                    time_accumulator = 0.0
                    dragging = False  # Çalışırken boyama sürmesin

                elif event.key in (pygame.K_n, pygame.K_RIGHT):
                    # Yalnızca duraklatılmışken tam olarak bir nesil ilerlet
                    if not running:
                        live_cells = step(live_cells)
                        generation += 1

                elif event.key == pygame.K_c:
                    # Tüm hücreleri (görünmeyenler dahil) sil, sayacı sıfırla, duraklat
                    live_cells = set()
                    generation = 0
                    running = False
                    time_accumulator = 0.0
                    dragging = False

                elif (event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS)
                      or event.unicode == "+"):
                    # Hızı artır (farklı klavye düzenleri için birden çok tuş)
                    speed = min(MAX_SPEED, speed + 1)

                elif (event.key in (pygame.K_MINUS, pygame.K_KP_MINUS)
                      or event.unicode == "-"):
                    # Hızı azalt
                    speed = max(MIN_SPEED, speed - 1)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Simülasyon çalışırken fare girdisi yok sayılır
                if not running:
                    cell = pixel_to_cell(event.pos)
                    if cell is not None:
                        # Sürüklemenin modu ilk hücreye göre belirlenir:
                        # ilk hücre ölüyse canlandır, canlıysa sil.
                        drag_makes_alive = cell not in live_cells
                        dragging = True
                        # İlk hücreyi tersine çevir (tek tıklama davranışı)
                        if drag_makes_alive:
                            live_cells.add(cell)
                        else:
                            live_cells.discard(cell)

            elif event.type == pygame.MOUSEMOTION:
                if dragging and not running:
                    cell = pixel_to_cell(event.pos)
                    if cell is not None:
                        # Mod sabit olduğu için aynı hücre tekrar tekrar
                        # değişmez; titreme olmaz.
                        if drag_makes_alive:
                            live_cells.add(cell)
                        else:
                            live_cells.discard(cell)

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False

        # ----------------------- SİMÜLASYON ZAMANLAMASI -----------------------
        if running:
            # Aralık her karede güncel hızdan hesaplanır; hız değişikliği anında etkilidir.
            interval = 1000.0 / speed
            time_accumulator += dt
            steps_done = 0
            while time_accumulator >= interval and steps_done < MAX_STEPS_PER_FRAME:
                live_cells = step(live_cells)
                generation += 1
                time_accumulator -= interval
                steps_done += 1
            # Hız düşürüldüğünde veya takılma olduğunda birikmiş fazla süreyi at
            if time_accumulator > interval:
                time_accumulator = interval

        # ----------------------- ÇİZİM -----------------------
        draw_cells(screen, live_cells)
        screen.blit(grid_surface, (0, 0))
        draw_info_bar(screen, fonts, generation, speed, running, len(live_cells))
        pygame.display.flip()


if __name__ == "__main__":
    main()
