"""
Conway's Game of Life (Python + tkinter)

Kurulum:
  - Python 3.8 veya üstü yeterli. tkinter standart kütüphanede gelir.
  - Bazı Linux dağıtımlarında tkinter ayrı pakettir:
      Debian/Ubuntu:  sudo apt install python3-tk
      Fedora:         sudo dnf install python3-tkinter
      Arch:           sudo pacman -S tk

Çalıştırma:
  python3 game_of_life.py

Kullanım:
  - Hazırlık aşamasında hücrelere tıklayarak ölü/canlı durumunu değiştirin.
  - "Başlat" düğmesine basınca simülasyon başlar. Simülasyon çalışırken
    tıklamaların hiçbir etkisi olmaz.
"""

import tkinter as tk

# --- Ayarlar ---------------------------------------------------------------
GORUNEN = 50              # Kullanıcıya gösterilen ızgara: 50x50
BOYUT = GORUNEN + 2       # Dahili dizi: 52x52 (her yanda 1 hücrelik görünmez sınır)
HUCRE_PX = 12             # Bir hücrenin ekrandaki boyutu (piksel)
ARALIK_MS = 150           # İki nesil arası süre (ms)

OLU_RENK = "black"
CANLI_RENK = "white"
CIZGI_RENK = "#3a3a3a"    # Hücreler arasındaki ince ızgara çizgisi


# --- Oyun mantığı ----------------------------------------------------------
def bos_izgara():
    """52x52, tamamen ölü (0) hücrelerden oluşan yeni bir dizi döndürür."""
    return [[0] * BOYUT for _ in range(BOYUT)]


def sonraki_nesil(izgara):
    """
    Bir önceki nesle (izgara) bakarak yeni nesli AYRI bir dizide hesaplar.
    'izgara' hiçbir şekilde değiştirilmez.
    """
    yeni = bos_izgara()  # Sınır dahil her şey 0 ile başlar

    # Sadece görünen hücreler (1..50) üzerinde dolaşılır.
    # Sınır satır/sütunları (0 ve 51) hiç işlenmez, bu yüzden hep 0 kalır.
    for r in range(1, BOYUT - 1):
        ust = izgara[r - 1]
        orta = izgara[r]
        alt = izgara[r + 1]
        for c in range(1, BOYUT - 1):
            # 8 komşunun toplamı: yatay, dikey ve çapraz
            komsu = (ust[c - 1] + ust[c] + ust[c + 1] +
                     orta[c - 1] +          orta[c + 1] +
                     alt[c - 1] + alt[c] + alt[c + 1])

            if orta[c] == 1:
                # Canlı hücre:
                #   komsu < 2  -> ölür (yalnızlık)
                #   komsu > 3  -> ölür (aşırı kalabalık)
                #   komsu 2/3  -> canlı kalır
                yeni[r][c] = 1 if komsu in (2, 3) else 0
            else:
                # Ölü hücre:
                #   komsu == 3 -> canlanır
                #   aksi halde ölü kalır
                yeni[r][c] = 1 if komsu == 3 else 0

    return yeni


# --- Arayüz ----------------------------------------------------------------
class HayatOyunu:
    def __init__(self, kok):
        self.kok = kok
        self.kok.title("Conway's Game of Life")
        self.kok.resizable(False, False)

        self.izgara = bos_izgara()
        self.calisiyor = False
        self.nesil = 0

        genislik = GORUNEN * HUCRE_PX + 1
        self.tuval = tk.Canvas(kok, width=genislik, height=genislik,
                               bg=CIZGI_RENK, highlightthickness=0)
        self.tuval.pack(padx=10, pady=10)

        alt_cubuk = tk.Frame(kok)
        alt_cubuk.pack(pady=(0, 10))

        self.baslat_dugme = tk.Button(alt_cubuk, text="Başlat", width=12,
                                      command=self.baslat)
        self.baslat_dugme.pack(side=tk.LEFT, padx=5)

        self.durum = tk.Label(alt_cubuk, text="Hazırlık: hücrelere tıklayın")
        self.durum.pack(side=tk.LEFT, padx=5)

        # Her görünen hücre için bir dikdörtgen oluştur ve kimliğini sakla.
        # Dikdörtgenin kenar çizgisi ızgara çizgisini oluşturur.
        self.kareler = [[None] * BOYUT for _ in range(BOYUT)]
        for r in range(1, BOYUT - 1):
            for c in range(1, BOYUT - 1):
                x0 = (c - 1) * HUCRE_PX
                y0 = (r - 1) * HUCRE_PX
                self.kareler[r][c] = self.tuval.create_rectangle(
                    x0, y0, x0 + HUCRE_PX, y0 + HUCRE_PX,
                    fill=OLU_RENK, outline=CIZGI_RENK, width=1)

        self.tuval.bind("<Button-1>", self.tikla)

    def boya(self, r, c, deger):
        renk = CANLI_RENK if deger else OLU_RENK
        self.tuval.itemconfigure(self.kareler[r][c], fill=renk)

    def tikla(self, olay):
        # Simülasyon çalışırken tıklamalar yok sayılır
        if self.calisiyor:
            return

        sutun = olay.x // HUCRE_PX
        satir = olay.y // HUCRE_PX
        if not (0 <= satir < GORUNEN and 0 <= sutun < GORUNEN):
            return

        # Ekran koordinatını dahili diziye çevir (+1: sınırı atla)
        r, c = satir + 1, sutun + 1
        self.izgara[r][c] = 1 - self.izgara[r][c]
        self.boya(r, c, self.izgara[r][c])

    def baslat(self):
        if self.calisiyor:
            return
        self.calisiyor = True
        self.baslat_dugme.config(state=tk.DISABLED)
        self.adim()

    def adim(self):
        yeni = sonraki_nesil(self.izgara)

        # Sadece durumu değişen hücreleri yeniden boya
        for r in range(1, BOYUT - 1):
            eski_satir = self.izgara[r]
            yeni_satir = yeni[r]
            for c in range(1, BOYUT - 1):
                if eski_satir[c] != yeni_satir[c]:
                    self.boya(r, c, yeni_satir[c])

        self.izgara = yeni  # Yeni nesil artık "mevcut" nesil
        self.nesil += 1
        self.durum.config(text=f"Nesil: {self.nesil}")

        self.kok.after(ARALIK_MS, self.adim)


if __name__ == "__main__":
    kok = tk.Tk()
    HayatOyunu(kok)
    kok.mainloop()
