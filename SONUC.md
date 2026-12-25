# Sonuç

Bu dosya, model deneyinden çıkarılabilecek tüm sonuçları gösteriyor.

## Sonuç tablosu

Bu tablo, elde edilen tüm verilerin toplandığı bir özet tablosu. Daha detaylı sonuçlar için `maliyet.md` ve `puanlama.md`'ye bakabilirsiniz.

|          Model           | Toplam maliyet (USD) | Toplam süre (sn) | Toplam puan (240) | Puan başına maliyet (USD) | Puan başına süre (sn) |
| ------------------------ | -------------------- | ---------------- | ----------------- | ------------------------- | --------------------- |
|     Claude Opus 5.5      |        3.3048        |      1402.1      |       211.2       |          0.015648         |          6.64         |
|        GPT-6 Luna        |        0.0302        |      406.8       |       180.1       |          0.000168         |          2.26         |
| Deepseek V4.1 Flash 1214 |        0.0778        |      984.0       |       177.3       |          0.000439         |          5.55         |
|     Gemini 3.8 Flash     |        0.2761        |      519.0       |       177.0       |          0.001560         |          2.93         |
|      Qwen 3.8 Flash      |        0.1591        |      4073.1      |       161.1       |          0.000988         |         25.28         |

## Sonuç özetleri

### Genel özetler

- Claude Opus, açık ara en pahalı model. Bunun sebebi API ile kullanıldığında token ücretlerinin aşırı pahalı olması. Fakat promplar Claude Code'da alt ajanlara verildi, yani gerçekte API routing yok.
- En pahalı model olmasına rağmen, Claude Opus ayrıca yaklaşık 30 puan farkla diğer modellerden daha önde. 
- Qwen açık ara en yavaş model. Bunun sebebi arkada çok fazla reasoning token yemesi.

### Görev bazı özetler

#### K1: Galeri Sitesi

- Qwen çok karmaşık bir site yapmaya çalıştı, bu yüzden daha düşük puan aldı. Basit bit site üreterek daha fazla puan alabilirdi.
- P2 promptu müze havası etkisini ortadan kaldırdı. Bunun sebebi P0'dan P2 üretilirken verilen isteğin değişmesi.

#### K2: Conway's Game of Life

- Bu konudan P0'da uygulamayı web sitesi biçiminde yapan GPT hariç her model tam puan aldı. GPT de bu konu dışında tam puan aldı. Bu bakımdan bu benchmark ayırt edici değil. Bunun sebebi tahminimce bu uygulamanın kodlama bakımından modellerin öğrendiği ilk uygulamalardan biri olması.

#### K3: Oyun Diyaloğu Çeviri

- Çoğu model anlam doğruluğunu az çok korumuş.
- Deepseek ve Qwen osmanlıca dozunu genel olarak ayarlayamamış.
- Sonuçlar modelden ve prompttan bağımsız olarak çok fazla değişiyor. Bunun sebebi yaratıcı bir görev olduğu için temperature'un fazla olması.

#### K4: Ayırt edici benchmark

- Bu alanda da çok farklı sonuçlar var. Mesela P1'de birinciliğe oturan DeepSeek P0 ve P2'de son dörtte.
- P0'lar genel olarak altlarda bulunurken P1 ve P2'ler daha iyi sonuçlar elde etmişler. Yani prompt engineering'in pozitif etkisi olmuş.
