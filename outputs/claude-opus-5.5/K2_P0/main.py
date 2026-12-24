import tkinter as tk
import random

# --- Ayarlar ---
BOYUT = 50          # Görünür ızgara boyutu (50x50)
HUCRE = 12          # Bir hücrenin piksel boyutu
VARSAYILAN_GECIKME = 100  # Nesiller arası bekleme (ms)

OLU_RENK = "black"
DIRI_RENK = "white"
CIZGI_RENK = "#2a2a2a"


class GameOfLife:
    def __init__(self, root):
        self.root = root
        self.root.title("Conway's Game of Life")
        self.root.resizable(False, False)

        # (BOYUT + 2) x (BOYUT + 2) ızgara.
        # 0. ve (BOYUT + 1). satır/sütunlar görünmeyen sınırdır ve hep ölü (0) kalır.
        self.izgara = self._bos_izgara()

        self.calisiyor = False
        self.baslatildi = False   # Oyun bir kez başlatıldı mı?
        self.nesil = 0
        self.after_id = None
        self.boya_degeri = 1      # Sürükleyerek boyarken kullanılacak değer

        # --- Tuval ---
        self.canvas = tk.Canvas(
            root,
            width=BOYUT * HUCRE,
            height=BOYUT * HUCRE,
            bg=OLU_RENK,
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=(10, 5))

        # Sadece görünür hücreler için dikdörtgen çiz (1..BOYUT)
        self.kareler = [[None] * (BOYUT + 2) for _ in range(BOYUT + 2)]
        for i in range(1, BOYUT + 1):
            for j in range(1, BOYUT + 1):
                x0 = (j - 1) * HUCRE
                y0 = (i - 1) * HUCRE
                self.kareler[i][j] = self.canvas.create_rectangle(
                    x0, y0, x0 + HUCRE, y0 + HUCRE,
                    fill=OLU_RENK, outline=CIZGI_RENK,
                )

        self.canvas.bind("<Button-1>", self.tikla)
        self.canvas.bind("<B1-Motion>", self.surukle)

        # --- Kontroller ---
        kontrol = tk.Frame(root)
        kontrol.pack(padx=10, pady=5, fill="x")

        self.baslat_btn = tk.Button(kontrol, text="Başlat", width=9, command=self.baslat_duraklat)
        self.baslat_btn.pack(side="left", padx=2)

        self.adim_btn = tk.Button(kontrol, text="Adım", width=7, command=self.tek_adim)
        self.adim_btn.pack(side="left", padx=2)

        self.rastgele_btn = tk.Button(kontrol, text="Rastgele", width=8, command=self.rastgele)
        self.rastgele_btn.pack(side="left", padx=2)

        self.temizle_btn = tk.Button(kontrol, text="Temizle", width=8, command=self.temizle)
        self.temizle_btn.pack(side="left", padx=2)

        alt = tk.Frame(root)
        alt.pack(padx=10, pady=(0, 10), fill="x")

        tk.Label(alt, text="Gecikme (ms):").pack(side="left")
        self.hiz = tk.Scale(alt, from_=20, to=1000, orient="horizontal", length=180)
        self.hiz.set(VARSAYILAN_GECIKME)
        self.hiz.pack(side="left", padx=5)

        self.durum = tk.Label(alt, text="", anchor="e")
        self.durum.pack(side="right")

        # Boşluk tuşu ile başlat/duraklat
        self.root.bind("<space>", lambda e: self.baslat_duraklat())

        self.durum_guncelle()

    # ---------------- Yardımcılar ----------------
    @staticmethod
    def _bos_izgara():
        return [[0] * (BOYUT + 2) for _ in range(BOYUT + 2)]

    def hucre_koordinati(self, event):
        """Fare konumunu iç ızgara koordinatına (1..BOYUT) çevirir."""
        j = event.x // HUCRE + 1
        i = event.y // HUCRE + 1
        if 1 <= i <= BOYUT and 1 <= j <= BOYUT:
            return i, j
        return None

    def hucre_ayarla(self, i, j, deger):
        if self.izgara[i][j] != deger:
            self.izgara[i][j] = deger
            self.canvas.itemconfig(
                self.kareler[i][j], fill=DIRI_RENK if deger else OLU_RENK
            )

    def tumunu_ciz(self):
        for i in range(1, BOYUT + 1):
            for j in range(1, BOYUT + 1):
                self.canvas.itemconfig(
                    self.kareler[i][j],
                    fill=DIRI_RENK if self.izgara[i][j] else OLU_RENK,
                )

    def canli_sayisi(self):
        return sum(sum(satir) for satir in self.izgara)

    def durum_guncelle(self):
        if self.calisiyor:
            mod = "Çalışıyor"
        elif self.baslatildi:
            mod = "Duraklatıldı"
        else:
            mod = "Düzenleme"
        self.durum.config(
            text=f"{mod} | Nesil: {self.nesil} | Canlı: {self.canli_sayisi()}"
        )

    def duzenlenebilir_mi(self):
        # Hücreler sadece oyun başlamadan önce değiştirilebilir.
        return not self.baslatildi

    # ---------------- Fare olayları ----------------
    def tikla(self, event):
        if not self.duzenlenebilir_mi():
            return
        konum = self.hucre_koordinati(event)
        if konum is None:
            return
        i, j = konum
        # Tıklanan hücrenin tersi, sürükleme boyunca kullanılacak değer olur
        self.boya_degeri = 0 if self.izgara[i][j] else 1
        self.hucre_ayarla(i, j, self.boya_degeri)
        self.durum_guncelle()

    def surukle(self, event):
        if not self.duzenlenebilir_mi():
            return
        konum = self.hucre_koordinati(event)
        if konum is None:
            return
        i, j = konum
        self.hucre_ayarla(i, j, self.boya_degeri)
        self.durum_guncelle()

    # ---------------- Oyun mantığı ----------------
    def sonraki_nesil(self):
        eski = self.izgara
        yeni = self._bos_izgara()  # Sınır hücreleri 0 olarak kalır

        for i in range(1, BOYUT + 1):
            ust, orta, alt = eski[i - 1], eski[i], eski[i + 1]
            for j in range(1, BOYUT + 1):
                komsu = (
                    ust[j - 1] + ust[j] + ust[j + 1]
                    + orta[j - 1] + orta[j + 1]
                    + alt[j - 1] + alt[j] + alt[j + 1]
                )
                if orta[j] == 1:
                    # 2 veya 3 komşu: hayatta kalır; aksi hâlde ölür
                    yeni[i][j] = 1 if komsu in (2, 3) else 0
                else:
                    # Tam 3 komşu: canlanır
                    yeni[i][j] = 1 if komsu == 3 else 0

        # Sadece değişen hücreleri yeniden boya
        for i in range(1, BOYUT + 1):
            for j in range(1, BOYUT + 1):
                if yeni[i][j] != eski[i][j]:
                    self.canvas.itemconfig(
                        self.kareler[i][j],
                        fill=DIRI_RENK if yeni[i][j] else OLU_RENK,
                    )

        self.izgara = yeni
        self.nesil += 1
        self.durum_guncelle()

    def dongu(self):
        if not self.calisiyor:
            return
        self.sonraki_nesil()
        self.after_id = self.root.after(self.hiz.get(), self.dongu)

    # ---------------- Düğmeler ----------------
    def baslat_duraklat(self):
        if self.calisiyor:
            self.calisiyor = False
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.baslat_btn.config(text="Devam")
            self.adim_btn.config(state="normal")
        else:
            self.calisiyor = True
            self.baslatildi = True
            self.baslat_btn.config(text="Duraklat")
            self.adim_btn.config(state="disabled")
            self.rastgele_btn.config(state="disabled")
            self.dongu()
        self.durum_guncelle()

    def tek_adim(self):
        if self.calisiyor:
            return
        self.baslatildi = True
        self.rastgele_btn.config(state="disabled")
        self.baslat_btn.config(text="Devam")
        self.sonraki_nesil()

    def rastgele(self):
        if not self.duzenlenebilir_mi():
            return
        for i in range(1, BOYUT + 1):
            for j in range(1, BOYUT + 1):
                self.izgara[i][j] = 1 if random.random() < 0.25 else 0
        self.tumunu_ciz()
        self.durum_guncelle()

    def temizle(self):
        """Oyunu durdurur, ızgarayı temizler ve düzenleme moduna döner."""
        self.calisiyor = False
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.baslatildi = False
        self.nesil = 0
        self.izgara = self._bos_izgara()
        self.tumunu_ciz()
        self.baslat_btn.config(text="Başlat")
        self.adim_btn.config(state="normal")
        self.rastgele_btn.config(state="normal")
        self.durum_guncelle()


if __name__ == "__main__":
    root = tk.Tk()
    GameOfLife(root)
    root.mainloop()
