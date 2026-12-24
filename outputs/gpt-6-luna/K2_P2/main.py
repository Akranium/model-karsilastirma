import sys
from collections import Counter

import pygame


# -------------------- Ayarlar --------------------

CELL_SIZE = 12
GRID_WIDTH = 50
GRID_HEIGHT = 50
MARGIN = 50

MIN_SPEED = 1
MAX_SPEED = 30
DEFAULT_SPEED = 10
FPS = 60

STATUS_BAR_HEIGHT = 56

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRID_COLOR = (45, 45, 45)
STATUS_BACKGROUND = (30, 30, 30)
STATUS_TEXT_COLOR = (230, 230, 230)
HELP_TEXT_COLOR = (175, 175, 175)

BOARD_PIXEL_WIDTH = GRID_WIDTH * CELL_SIZE
BOARD_PIXEL_HEIGHT = GRID_HEIGHT * CELL_SIZE
WINDOW_WIDTH = BOARD_PIXEL_WIDTH
WINDOW_HEIGHT = BOARD_PIXEL_HEIGHT + STATUS_BAR_HEIGHT

# Silme sınırları: x ve y için varsayılan olarak -50 ile 99 arası.
MIN_COORD = -MARGIN
MAX_X_COORD = GRID_WIDTH - 1 + MARGIN
MAX_Y_COORD = GRID_HEIGHT - 1 + MARGIN

NEIGHBOR_OFFSETS = [
    (dx, dy)
    for dy in (-1, 0, 1)
    for dx in (-1, 0, 1)
    if dx != 0 or dy != 0
]


# -------------------- Simülasyon mantığı --------------------

def calculate_next_generation(live_cells: set[tuple[int, int]]) -> set[tuple[int, int]]:
    """Canlı hücreleri ve komşularını değerlendirerek sonraki nesli hesaplar."""
    neighbor_counts = Counter()

    # Yalnızca canlı hücrelerin komşularını say.
    for x, y in live_cells:
        for dx, dy in NEIGHBOR_OFFSETS:
            neighbor_counts[(x + dx, y + dy)] += 1

    next_live_cells = set()

    # Komşu sayısı 3 olan hücreler doğar; canlı olup 2 komşusu olanlar yaşar.
    for cell, count in neighbor_counts.items():
        if count == 3 or (count == 2 and cell in live_cells):
            next_live_cells.add(cell)

    return next_live_cells


def remove_distant_cells(live_cells: set[tuple[int, int]]) -> set[tuple[int, int]]:
    """Tampon bölgenin dışındaki canlı hücreleri ayrı bir adımda siler."""
    return {
        (x, y)
        for x, y in live_cells
        if MIN_COORD <= x <= MAX_X_COORD
        and MIN_COORD <= y <= MAX_Y_COORD
    }


def advance_one_generation(live_cells: set[tuple[int, int]]) -> set[tuple[int, int]]:
    """Önce normal kuralları uygular, sonra silme sınırını uygular."""
    next_cells = calculate_next_generation(live_cells)
    return remove_distant_cells(next_cells)


# -------------------- Çizim ve yardımcı işlevler --------------------

def get_cell_from_mouse_position(position: tuple[int, int]) -> tuple[int, int] | None:
    """Fare konumunu görünür ızgaradaki hücre koordinatına çevirir."""
    mouse_x, mouse_y = position
    board_top = STATUS_BAR_HEIGHT

    if not (0 <= mouse_x < BOARD_PIXEL_WIDTH):
        return None
    if not (board_top <= mouse_y < board_top + BOARD_PIXEL_HEIGHT):
        return None

    cell_x = mouse_x // CELL_SIZE
    cell_y = (mouse_y - board_top) // CELL_SIZE
    return cell_x, cell_y


def draw_board(
    screen: pygame.Surface,
    live_cells: set[tuple[int, int]],
) -> None:
    """Siyah arka planı, görünür canlı hücreleri ve ızgara çizgilerini çizer."""
    screen.fill(BLACK, (0, STATUS_BAR_HEIGHT, BOARD_PIXEL_WIDTH, BOARD_PIXEL_HEIGHT))

    # Sonsuz ızgaranın yalnızca görünür 50x50 penceresini çiz.
    for x, y in live_cells:
        if 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT:
            cell_rect = pygame.Rect(
                x * CELL_SIZE,
                STATUS_BAR_HEIGHT + y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            pygame.draw.rect(screen, WHITE, cell_rect)

    # Hücreleri ayırt etmek için ince ızgara çizgileri.
    for x in range(GRID_WIDTH + 1):
        pixel_x = x * CELL_SIZE
        pygame.draw.line(
            screen,
            GRID_COLOR,
            (pixel_x, STATUS_BAR_HEIGHT),
            (pixel_x, STATUS_BAR_HEIGHT + BOARD_PIXEL_HEIGHT),
        )

    for y in range(GRID_HEIGHT + 1):
        pixel_y = STATUS_BAR_HEIGHT + y * CELL_SIZE
        pygame.draw.line(
            screen,
            GRID_COLOR,
            (0, pixel_y),
            (BOARD_PIXEL_WIDTH, pixel_y),
        )


def draw_status_bar(
    screen: pygame.Surface,
    font: pygame.font.Font,
    small_font: pygame.font.Font,
    generation: int,
    speed: int,
    running: bool,
) -> None:
    """Nesil, hız, durum ve kısa tuş rehberini gösterir."""
    pygame.draw.rect(
        screen,
        STATUS_BACKGROUND,
        (0, 0, WINDOW_WIDTH, STATUS_BAR_HEIGHT),
    )

    status = "Çalışıyor" if running else "Duraklatıldı"
    main_text = f"Nesil: {generation}    Hız: {speed} nesil/sn    Durum: {status}"
    help_text = (
        "Boşluk: başlat/duraklat   N / →: tek nesil   "
        "C: temizle   +/-: hız   Fare: hücre düzenle"
    )

    main_surface = font.render(main_text, True, STATUS_TEXT_COLOR)
    help_surface = small_font.render(help_text, True, HELP_TEXT_COLOR)

    screen.blit(main_surface, (8, 5))
    screen.blit(help_surface, (8, 31))


# -------------------- Ana uygulama --------------------

def main() -> None:
    pygame.init()
    pygame.display.set_caption("Conway's Game of Life")

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 22)
    small_font = pygame.font.Font(None, 16)

    # Durum yalnızca canlı hücrelerin koordinatlarını tutar.
    live_cells: set[tuple[int, int]] = set()

    generation = 0
    speed = DEFAULT_SPEED
    running = False
    accumulator = 0.0

    # Sürükleyerek boyama durumu.
    drag_active = False
    drag_target_state = False

    while True:
        elapsed_seconds = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if event.key == pygame.K_SPACE:
                    running = not running
                    accumulator = 0.0
                    drag_active = False

                elif event.key in (pygame.K_n, pygame.K_RIGHT):
                    if not running:
                        live_cells = advance_one_generation(live_cells)
                        generation += 1
                        accumulator = 0.0

                elif event.key == pygame.K_c:
                    live_cells.clear()
                    generation = 0
                    running = False
                    accumulator = 0.0
                    drag_active = False

                elif (
                    event.key in (
                        pygame.K_PLUS,
                        pygame.K_KP_PLUS,
                    )
                    or event.unicode == "+"
                ):
                    speed = min(MAX_SPEED, speed + 1)

                elif (
                    event.key in (
                        pygame.K_MINUS,
                        pygame.K_KP_MINUS,
                    )
                    or event.unicode == "-"
                ):
                    speed = max(MIN_SPEED, speed - 1)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Oyun çalışırken fareyle hücre düzenlemesi yapılmaz.
                if not running:
                    cell = get_cell_from_mouse_position(event.pos)
                    if cell is not None:
                        drag_active = True
                        # Sürükleme boyunca ilk hücrenin hedef durumu uygulanır.
                        drag_target_state = cell not in live_cells
                        if drag_target_state:
                            live_cells.add(cell)
                        else:
                            live_cells.discard(cell)

            elif event.type == pygame.MOUSEMOTION:
                if not running and drag_active and event.buttons[0]:
                    cell = get_cell_from_mouse_position(event.pos)
                    if cell is not None:
                        if drag_target_state:
                            live_cells.add(cell)
                        else:
                            live_cells.discard(cell)

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                drag_active = False

        # Simülasyon zamanlayıcısı çizim kare hızından bağımsız çalışır.
        if running:
            accumulator += elapsed_seconds
            seconds_per_generation = 1.0 / speed

            while accumulator >= seconds_per_generation:
                live_cells = advance_one_generation(live_cells)
                generation += 1
                accumulator -= seconds_per_generation

        draw_board(screen, live_cells)
        draw_status_bar(screen, font, small_font, generation, speed, running)
        pygame.display.flip()


if __name__ == "__main__":
    main()
