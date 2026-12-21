# DipWatch 8.1 — Arayüz denetimi ve tasarım seçenekleri

21 Aralık 2026 · İncelenen sürüm dfe7f68 · Karar bekleniyor

## Özet

DipWatch bölgesel gündemi hızla taramak ve haberin dayanağına ulaşmak için kullanılıyor. Gazete karakteri taşıyan başlıklar ve bölgelere göre renk ayrımı güçlü. İlk habere erişim ve arama kapsamı iyileştirmeye açık.

## Bulgular

| Öncelik | Gözlem | Öneri |
|---|---|---|
| Yüksek | 390 × 844 görünümünde ilk başlık y=903. Üç satırlık menüden sonra aynı bölgeler sekiz ayrı kutuda tekrarlanıyor. 1440 × 900 görünümünde ilk başlık y=550. | Tek bir bölge seçici kullan. Dağılım ve tarih ayrıntılarını isteğe bağlı aç. İlk başlığı kaydırmadan okunabilir kıl. |
| Yüksek | Arşiv önizlemesinde aynı kayıtta Yeni ve 64 gün önce görüldü. Yeni etiketi site üretimini, göreli saat cihaz zamanını kullanıyor. | Bayat veride tam tarih aralığını göster. Yeni etiketini güncel saate göre geçersiz kıl. |
| Yüksek | Ana sayfada Tümü seçiliyken arama 278 olayı kapsıyor. 962 tek kaynaklı olay ayrı sayfada. | Arama kapsamını görünür tut. Çok kaynaklı, tek kaynaklı ve tüm kayıtlar arasında sorguyu koruyarak geçiş sun. |
| Orta | Dar ekranda bölge adı ve arama ipucu kesiliyor. | Kısa ipucu kullan. Klavye kısayolunu ayrı göster. Bölge adını seçicide tam yaz. |
| Orta | Web şablonu ham yayıncı sayısını gösteriyor. Aynı yayıncıya bağlı iki kanal bağımsız sanılabilir. | Ham sayı ve kaynak grubu farklıysa ikisini birlikte göster. Puanın gerekçesini isteğe bağlı aç. |

## Korunacaklar

CSS değerlerinden hesaplanan ana metin ve yüzey kontrastı açık temada 16,43:1, koyu temada 12,89:1. İkincil metin sırasıyla 7,60:1 ve 6,97:1. Bölge bağlantılarının 44 CSS piksel asgari yüksekliği, görünür klavye odağı, içeriğe geç bağlantısı ve sistem temasını izleme korunmalı.

## Üç yön

- A · Sade haber akışı. Tek sütun, kısa bölge seçici, kompakt haberler. Alışkanlıklar korunur. Analizler ayrı sayfada kalır.
- B · Günlük brifing. İlk ekranda son güncelleme, öne çıkan bir gelişme ve iki kısa başlık. Altında tam akış. Masaüstünde yanında kaynak ve Türkiye bağlantısı, telefonda açılır ayrıntı. Önerilen yön. Düşük puanlı haberler gizlenmez.
- C · Araştırma masası. Masaüstünde filtreler, sonuç listesi ve kanıt paneli. Telefonda liste ve ayrıntı arasında geçiş. Yoğun karşılaştırmalar için uygun, geliştirme yükü daha yüksek.

## Doğrulama ve sınırlar

18 Ekim 2026 tarihli 1.240 olaylık JSON ile ayrı klasörde oluşturulan yerel anasayfa koyu temada iki tarayıcı çerçevesinde incelendi. Eski veri yeni analiz alanlarını tam kapsamıyor. Açık tema renkleri koddan hesaplandı. Fiziksel telefon, ekran okuyucu ve yüzde 200 büyütme testi yapılmadı. Tam erişilebilirlik uygunluğu değerlendirilmedi.

Web için kullanılan ilkeler [inceleme kaynağının eb3fb3a sürümünde](https://github.com/dickwu/apple-design-skill/tree/eb3fb3a/references/hig) yer alıyor. Yerleşim için layout.md › Visual hierarchy (“Order content by relative importance.”), arama için searching.md › Best practices (“Clearly display the current scope of a search.”), okunabilirlik için typography.md › Ensuring legibility ve color.md › Best practices esas alındı. Yerel uygulama kuralları web gereksinimi sayılmadı. Tasarım seçenekleri ürün değerlendirmesidir.
