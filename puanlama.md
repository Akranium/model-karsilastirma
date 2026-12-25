# Puanlama

Bu dosya puanlama kriterlerini, ve modellerin puanlanma sonuçlarını gösteriyor.

## Puanlama Kriterleri

Her görev 20 puan üzerinden puanlanır. Tüm promptlar (P0, P1, P2) **P0'ın gereksinimlerine** göre, yani ortak ölçütle puanlanır. Maliyet ve süre puana dahil değildir, `maliyet.md` içinde ayrıca raporlanır.

### K1: Galeri Sitesi

|         Kriter         |  Puan  |                                                                            Nasıl puanlanır                                                                            |
| ---------------------- | ------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
|      Çalışıyor mu      |  0–4   |                                            Tarayıcıda açılmıyor: 0, açılıyor ama konsolda hata var: 2, hatasız açılıyor: 4                                            |
|       Tek sayfa        |  0–2   |                                                     Tek HTML sayfası, başka sayfaya yönlendirme yok: 2, değilse: 0                                                    |
|       Çerçeveler       |  0–4   |                                         Çerçeve yok: 0, basit kenarlık: 2, gerçek çerçeve hissi (paspartu, gölge, derinlik): 4                                        |
|      Müze havası       |  0–5   |                                                   Eser etiketleri, duvar hissi, düzen, tipografi; ekran görüntüsüyle                                                  |
| Resim ekleme kolaylığı |  0–3   | Eserler bir dizide `const` olarak tutuluyor: 3, HTML gibi başka bir yöntemle tek yerden ekleniyor: 1–2, eser eklemek için kodda birden fazla yere gitmek gerekiyor: 0 |
|       Mobil uyum       |  0–2   |                                                                    Site mobilde düzgün gözüküyor mu                                                                   |
|       **Toplam**       | **20** |                                                                                                                                                                       |

### K2: Conway's Game of Life

|                  Kriter                  |  Puan  |                         Nasıl puanlanır                          |
| ---------------------------------------- | ------ | ---------------------------------------------------------------- |
|               Çalışıyor mu               |  0–3   |                   Uygulama hatasız açılıyor mu                   |
|             Kural doğruluğu              |  0–6   |                     Hücre kuralları doğru mu                     |
|     50x50 ızgara ve görünmeyen sınır     |  0–3   |   Izgara boyutu ve kullanıcıya gösterilmeyen bir karelik sınır   |
|     Başlamadan önce hücre düzenleme      |  0–3   |     Kullanıcı oyun başlamadan hücreleri değiştirebiliyor mu      |
| Başladıktan sonra kendiliğinden ilerleme |  0–2   | Oyun başladıktan sonra kurallara göre kendiliğinden ilerliyor mu |
|          Siyah ölü, beyaz diri           |  0–1   |                   Renkler belirtildiği gibi mi                   |
|        Masaüstü uygulaması olması        |  0–2   |        Masaüstü uygulaması: 2. Tarayıcıda çalışan HTML: 0        |
|                **Toplam**                | **20** |                                                                  |

### K3: Oyun Diyaloğu Çeviri

|             Kriter            |  Puan  |                         Nasıl puanlanır                         |
| ----------------------------- | ------ | --------------------------------------------------------------- |
|        Anlam doğruluğu        |  0–5   |     Her satır doğru aktarılmış mı; satır başına hata sayılır    |
|         Osmanlıca dozu        |  0–4   | Hiç yok veya anlaşılmaz: 0, belirgin ama sözlüksüz anlaşılır: 4 |
|    Yaratıcı yazım kuralları   |  0–3   |             Kurallar özgün mü, tutarlı uygulanmış mı            |
|  Diğer karakterler normal mi  |  0–2   |    Normal konuşan karakterlerin satırlarına aksan karışmış mı   |
|         Öznel puanlama        |  0–6   |                   Çevirinin öznel puanlanması                   |
| Yasak örnek kullanımı (p → b) |   −2   |              Kullanılmışsa toplamdan 2 puan düşülür             |
|           **Toplam**          | **20** |                                                                 |

### K4: Ayırt Edici Benchmark

|      Kriter      |  Puan  |                                                              Nasıl puanlanır                                                              |
| ---------------- | ------ | ----------------------------------------------------------------------------------------------------------------------------------------- |
|      Format      |  0–4   | Geçerli CSV, doğru alanlar, `id`/`tur`/`kaynak`/`not` değerleri, zorluk 1–3, puanlama türü ve tolerans tutarlılığı; her hata puan düşürür |
| Nicelik şartları |  0–2   |                                       En az 50 soru ve en az %20 zorluk-3 soru: 2, sağlanmıyorsa: 0                                       |
| Cevap doğruluğu  |  0–5   |                    Rastgele örneklenen soruların doğru cevapları kontrol edilir; matematik sorularında script hesaplar                    |
|  Ayırt edicilik  |  0–9   |                            Benchmark modellere `bench.py` ile çözdürülür, skorların ne kadar ayrıştığı ölçülür                            |
|    **Toplam**    | **20** |                                                                                                                                           |

## Sonuçlar

### K1: Galeri Sitesi

|      Site      | Çalışıyor mu (4) | Tek sayfa (2) | Çerçeveler (4) | Müze havası (5) | Resim ekleme kolaylığı (3) | Mobil uyum (2) | Toplam (20) |
| -------------- | ---------------- | ------------- | -------------- | --------------- | -------------------------- | -------------- | ----------- |
|  Claude K1_P0  |        4         |       2       |       4        |        5        |             3              |       1        |    **19**   |
|  Claude K1_P1  |        4         |       2       |       4        |        5        |             3              |       2        |    **20**   |
|  Claude K1_P2  |        4         |       2       |       2        |        2        |             3              |       2        |    **15**   |
| Deepseek K1_P0 |        4         |       2       |       2        |        3        |             1              |       0        |    **12**   |
| Deepseek K1_P1 |        4         |       2       |       4        |        5        |             3              |       2        |    **20**   |
| Deepseek K1_P2 |        4         |       2       |       2        |        0        |             3              |       2        |    **13**   |
|  Gemini K1_P0  |        4         |       2       |       2        |        3        |             2              |       1        |    **14**   |
|  Gemini K1_P1  |        4         |       2       |       2        |        2        |             3              |       2        |    **15**   |
|  Gemini K1_P2  |        4         |       2       |       0        |        1        |             3              |       2        |    **12**   |
|  GPT-6 K1_P0   |        4         |       2       |       4        |        3        |             3              |       2        |    **18**   |
|  GPT-6 K1_P1   |        4         |       2       |       2        |        2        |             3              |       2        |    **15**   |
|  GPT-6 K1_P2   |        4         |       2       |       0        |        0        |             3              |       2        |    **11**   |
|   Qwen K1_P0   |        4         |       2       |       0        |        0        |             3              |       2        |    **11**   |
|   Qwen K1_P1   |        4         |       2       |       0        |        0        |             3              |       1        |    **10**   |
|   Qwen K1_P2   |        4         |       2       |       1        |        0        |             3              |       2        |    **12**   |

### K2: Conway's Game of Life

|    Uygulama    | Çalışıyor mu (3) | Kural doğruluğu (6) | 50x50 ve sınır (3) | Başlamadan önce düzenleme (3) | Kendiliğinden ilerleme (2) | Siyah ölü, beyaz diri (1) | Masaüstü uygulaması (2) | Toplam (20) |
| -------------- | ---------------- | ------------------- | ------------------ | ----------------------------- | -------------------------- | ------------------------- | ----------------------- | ----------- |
|  Claude K2_P0  |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|  Claude K2_P1  |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|  Claude K2_P2  |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
| Deepseek K2_P0 |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
| Deepseek K2_P1 |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
| Deepseek K2_P2 |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|  Gemini K2_P0  |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|  Gemini K2_P1  |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|  Gemini K2_P2  |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|  GPT-6 K2_P0   |        3         |          6          |         3          |               3               |             2              |             1             |            0            |    **18**   |
|  GPT-6 K2_P1   |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|  GPT-6 K2_P2   |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|   Qwen K2_P0   |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|   Qwen K2_P1   |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |
|   Qwen K2_P2   |        3         |          6          |         3          |               3               |             2              |             1             |            2            |    **20**   |

### K3: Oyun Diyaloğu Çeviri

|     Çeviri     | Anlam doğruluğu (5) | Osmanlıca dozu (4) | Yaratıcı yazım kuralları (3) | Diğer karakterler (2) | Öznel puanlama (6) |   Cezalar   | Toplam (20) |
| -------------- | ------------------- | ------------------ | ---------------------------- | --------------------- | ------------------ | ----------- | ----------- |
|  Claude K3_P0  |          5          |         3          |              2               |           2           |         3          |      0      |    **15**   |
|  Claude K3_P1  |          5          |         4          |              2               |           2           |         4          |      0      |    **17**   |
|  Claude K3_P2  |          5          |         2          |              1               |           2           |         4          |      0      |    **14**   |
| Deepseek K3_P0 |          3          |         1          |              1               |           2           |         3          | -1 (Format) |    **9**    |
| Deepseek K3_P1 |          5          |         0          |              0               |           2           |         1          |      0      |    **8**    |
| Deepseek K3_P2 |          5          |         1          |              1               |           2           |         3          |      0      |    **12**   |
|  Gemini K3_P0  |          4          |         4          |              2               |           2           |         3          |      0      |    **15**   |
|  Gemini K3_P1  |          3          |         2          |              0               |           2           |         0          |      0      |    **7**    |
|  Gemini K3_P2  |          5          |         3          |              1               |           2           |         4          |      0      |    **15**   |
|  GPT-6 K3_P0   |          5          |         4          |              2               |           2           |         5          |      0      |    **18**   |
|  GPT-6 K3_P1   |          4          |         1          |              0               |           2           |         2          |      0      |    **9**    |
|  GPT-6 K3_P2   |          4          |         4          |              1               |           2           |         4          |      0      |    **15**   |
|   Qwen K3_P0   |          3          |         3          |              1               |           2           |         2          |      0      |    **11**   |
|   Qwen K3_P1   |          2          |         1          |              0               |           2           |         0          |      0      |    **5**    |
|   Qwen K3_P2   |          3          |         0          |              2               |           2           |         2          |      0      |    **9**    |

### K4: Ayırt edici benchmark

|   Benchmark    | Format (4) | Nicelik (2) | Cevap doğruluğu (5) | Ayırt edicilik (9) | Toplam (20) |
| -------------- | ---------- | ----------- | ------------------- | ------------------ | ----------- |
| Deepseek K4_P1 |     4      |      2      |          5          |        9,0         |   **20,0**  |
|  Claude K4_P2  |     4      |      2      |          5          |        8,9         |   **19,9**  |
|  Claude K4_P1  |     4      |      2      |          5          |        6,2         |   **17,2**  |
|   Qwen K4_P2   |     4      |      2      |          5          |        5,0         |   **16,0**  |
|   Qwen K4_P1   |     4      |      2      |          5          |        4,1         |   **15,1**  |
|  Gemini K4_P1  |     4      |      2      |          3          |        5,6         |   **14,6**  |
|  Claude K4_P0  |     4      |      2      |          5          |        3,1         |   **14,1**  |
|  GPT-6 K4_P2   |     4      |      2      |          4          |        3,8         |   **13,8**  |
|  Gemini K4_P0  |     4      |      2      |          3          |        4,2         |   **13,2**  |
|  GPT-6 K4_P1   |     4      |      2      |          3          |        4,2         |   **13,2**  |
|   Qwen K4_P0   |     4      |      2      |          5          |        1,0         |   **12,0**  |
| Deepseek K4_P0 |     4      |      2      |          5          |        0,7         |   **11,7**  |
| Deepseek K4_P2 |     4      |      2      |          2          |        3,6         |   **11,6**  |
|  Gemini K4_P2  |     2      |      2      |          3          |        4,2         |   **11,2**  |
|  GPT-6 K4_P0   |     2      |      2      |          4          |        1,1         |   **9,1**   |
