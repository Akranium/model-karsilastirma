# Maliyet

Bu dosya modellerin fiyat ve süre cinsinden maliyetlerini gösteriyor. Her yanıtın ayrıntısı `outputs/<model>/<K?_P?>/usage.txt` dosyasında.

## Fiyat

Model fiyatları OpenRouter model listesinden (24.12.2026) alındı.

### Token fiyatları (1M token başına, USD)

|          Model           | Girdi | Çıktı |
| ------------------------ | ----- | ----- |
|     Claude Opus 5.5      |   4   |   20  |
|        GPT-6 Luna        |  0.1  |  0.5  |
|     Gemini 3.8 Flash     | 0.825 | 4.125 |
|      Qwen 3.8 Flash      |  0.15 |  0.47 |
| Deepseek V4.1 Flash 1214 |  0.02 |  0.1  |

### Prompt başına maliyet (USD)

| Prompt | Claude Opus 5.5 | GPT-6 Luna | Gemini 3.8 Flash | Qwen 3.8 Flash | Deepseek V4.1 Flash 1214 |
| ------ | --------------- | ---------- | ---------------- | -------------- | ------------------------ |
| K1_P0  |      0.1967     |   0.0023   |      0.0203      |     0.0161     |          0.0083          |
| K1_P1  |      0.7976     |   0.0042   |      0.0417      |     0.0175     |          0.0251          |
| K1_P2  |      0.2319     |   0.0028   |      0.0383      |     0.0094     |          0.0044          |
| K2_P0  |      0.1215     |   0.0014   |      0.0138      |     0.0064     |          0.0016          |
| K2_P1  |      0.0978     |   0.0008   |      0.0104      |     0.0043     |          0.0008          |
| K2_P2  |      0.1801     |   0.0021   |      0.0231      |     0.0137     |          0.0084          |
| K3_P0  |      0.0535     |   0.0009   |      0.0119      |     0.0061     |          0.0010          |
| K3_P1  |      0.1149     |   0.0013   |      0.0172      |     0.0107     |          0.0061          |
| K3_P2  |      0.2476     |   0.0025   |      0.0175      |     0.0225     |          0.0017          |
| K4_P0  |      0.3233     |   0.0022   |      0.0318      |     0.0109     |          0.0047          |
| K4_P1  |      0.3754     |   0.0046   |      0.0223      |     0.0175     |          0.0081          |
| K4_P2  |      0.5645     |   0.0050   |      0.0278      |     0.0239     |          0.0077          |
| Toplam |      3.3048     |   0.0302   |      0.2761      |     0.1591     |          0.0778          |

## Süre

Süreler saniye cinsinden.

### Yanıt başına karşılaştırılabilir süre (sn)

|  Prompt  | Claude Opus 5.5 | GPT-6 Luna | Gemini 3.8 Flash | Qwen 3.8 Flash | Deepseek V4.1 Flash 1214 |
| -------- | --------------- | ---------- | ---------------- | -------------- | ------------------------ |
|  K1_P0   |       77.5      |    26.1    |       41.0       |     323.1      |          146.2           |
|  K1_P1   |      334.8      |    54.0    |       54.5       |     335.7      |          142.6           |
|  K1_P2   |       83.7      |    34.5    |       64.5       |     263.7      |           79.6           |
|  K2_P0   |       46.6      |    20.8    |       25.9       |     227.7      |           9.5            |
|  K2_P1   |       38.0      |    11.0    |       18.4       |     133.1      |           23.8           |
|  K2_P2   |       67.9      |    23.8    |       37.2       |     499.3      |           50.7           |
|  K3_P0   |       31.0      |    14.6    |       30.6       |     208.8      |           22.1           |
|  K3_P1   |       58.4      |    21.4    |       35.3       |     242.8      |          142.7           |
|  K3_P2   |      124.0      |    36.4    |       41.8       |     475.4      |           65.3           |
|  K4_P0   |      137.8      |    27.9    |       70.1       |     329.0      |           73.7           |
|  K4_P1   |      159.9      |    64.2    |       43.3       |     592.3      |          117.9           |
|  K4_P2   |      242.5      |    72.1    |       56.4       |     442.2      |          109.9           |
|  Toplam  |      1402.1     |   406.8    |      519.0       |     4073.1     |          984.0           |
| Ortalama |      116.8      |    33.9    |       43.2       |     339.4      |           82.0           |

## Yöntem notları

- **OpenRouter ile çalışan modeller:** Tutarlar OpenRouter'ın her istek için faturaladığı gerçek tutardır.
- **Liste fiyatından sapma:** OpenRouter isteği farklı sağlayıcılara yönlendirebildiği için faturalanan tutar liste fiyatıyla hesaplanandan farklı olabiliyor. Gemini'de yaklaşık %10 daha ucuz, Deepseek'te bazı isteklerde 2–4 kat daha pahalı çıktı. Her usage.txt'de iki değer de var (`maliyet_usd`, `liste_fiyat_hesabi_usd`).
- **Claude Opus 5.5 API eşdeğeri:** Claude, OpenRouter üzerinden değil Claude Code alt ajanlarıyla çalıştırıldı ve token başına faturalanmadı. Tablodaki tutar, ajanın yaptığı tüm API istekleri (Claude Code sistem promptu, araç tanımları, önbellek yazma/okuma dahil) Anthropic'in resmi API fiyatlarıyla ödenseydi oluşacak tahmini tutardır.
