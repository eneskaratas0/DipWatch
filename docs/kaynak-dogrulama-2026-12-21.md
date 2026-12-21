# DipWatch 7.5 — Kaynak değerlendirmesi | 21 Aralık 2026

## Nasıl okunur?

1. İzlenebilirlik için başlık, yayıncı, HTTP(S) adresi ve ayrıştırılabilir tarih 25'er puan getirir. Tarih toplama zamanı da olabilir. 9.655 kaydın tamamı 100 aldı. Bu ölçü arşivde yayıncıları ayırt etmiyor.
2. Dışa aktarılan dönemde yayıncının yer aldığı olaylar içinde, başka bir kaynak grubu bulunan ve uyarı almayanların yüzdesi ortak yayın puanıdır. 10 olaydan azında puan verilmez. Arşivde 63 yayıncının 62'si bu koşulu sağladı. Özgün habercilik düşük puan alabilir. Editoryal güvenilirlik veya doğruluk çıkarımı yapılmamalıdır.
3. BBC, DW, TRT Haber, Euronews ve Anadolu Ajansı alt yayınları birleştirilir. Reuters, AP, AFP ve Anadolu Ajansı için belirli açık atıflar, birebir normalleştirilmiş uzun başlıklar (6+ kelime) veya özetler (15+ kelime) aynı gruba bağlanır. Gizli ortak kaynaklar ve farklı ifadeli kopyalar kaçabilir. Aynı başlık bağımsız haberlerde de görülebilir.
4. Başlıklardaki Türkçe ve İngilizce ölüm, yaralanma, doğrulama ve yalanlama ifadeleri benzer bağlamlarda karşılaştırılır. Bazı alt sınırlar korunur. Uyarı bir inceleme işaretidir. Farklı dillerdeki iddialar çevrilmez, tam metin ve dış doğrulama kullanılmaz.
5. events.json içinde kaynak_profilleri ve olay başına dogrulama yer alır. Uyarı indeksleri sıfırdan başlayarak kaynaklar dizisine işaret eder. Tek grup işareti uyarıyla birlikte korunur. Markdown ve Telegram'da uyarı varsa durum etiketinde önceliklidir. Ham kaynak sayıları ve bildirim eşikleri değişmedi.

## Arşiv denetimi

5.575 olayın 4.539'u tek, 615'i iki, 421'i en az üç kaynak grubunda. 203 olayda sayım düştü, 61'i tek gruba indi. Üç inceleme uyarısı bu dağılıma dahildir.

- 4760 — Kayseri ve Burdur kazaları birlikte kümelenmiş.
- 6426 — Riyad için 309 ve 300 yaralı bildirimleri.
- 6811 — Cibuti açıklarında 109 ve en az 139 ölüm bildirimleri.

Son iki fark güncelleme olabilir. Salt okunur arşiv ile geçici klasörde tam JSON ve Markdown aktarımı denendi. 50 birim testi ve 8 kalite kontrolü geçti. Canlı bildirim gönderilmedi.
