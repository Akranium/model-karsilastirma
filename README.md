# model-karsilastirma

Modellere promptlar verilip sonuçların karşılaştırıldığı bir karşılaştırma reposu.

## Promptlar

Kullanılan tüm promptlar `/prompts` altındadır. Prompt konuları 4 farklı alanda karşılaştırma yapabilmek üzere seçilmiştir.

- K1: Galeri Sitesi (Web Sitesi)
- K2: Conway's Game of Life (Masaüstü App)
- K3: Oyun Diyaloğu Çeviri (Çeviri)
- K4: Ayırt edici benchmark (Benchmark)

Her konu için 3 tane prompt yazılmıştır, bunlar ise aşağıdaki şekildedir:

- P0: Elle yazılmış orijinal prompt
- P1: Claude'a P0'ın verilip direkt yazdığı prompt
- P2: Claude'a P0'ın verilip 5 soru sorduktan sonra yazdığı prompt

Böylece bu 4 konunun ve 3 prompt biçiminin kombinasyonundan toplam 12 prompt var.

NOT: Claude promptları yazarken otomatik olarak rol, bağlam, kısıtlar vb. eklediği için P3 promptları yazılmadı, bu bağlamda 4 konu, 3 prompt ve 5 modelden toplam 60 sonuç var.

## Modeller

Ortaya çıkan 12 prompt birbirinden farklı 5 modele verildi ve sonuçlar not edildi. Claude alt ajanla, diğerleri OpenRouter ile çalıştırıldı. Seçilen 5 model şöyledir:

- Claude Opus 5.5 (araçsız)
- GPT-6 Luna
- Gemini 3.8 Flash
- Qwen 3.8 Flash
- Deepseek V4.1 Flash 1214
