# DipWatch 7.9 — Stratejik hafıza | 21 Aralık 2026

## Kullanım

Proje kökünde PowerShell ile çalıştırın.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m collector.hafiza İran ABD --gun 7
.\.venv\Scripts\python.exe -X utf8 -m collector.hafiza İran nükleer --gun 3 --son 2026-10-18T16:22:51Z
```

Varsayılan bitiş son arşiv yayınıdır. --db ile başka bir SQLite dosyası seçilebilir. Veri tabanı salt okunur açılır. İki eşit dönemin her birinde eşleşen benzersiz olaylar sayılır. Aynı olay iki dönemde bulunabilir. iki_donemde alanı bu kimlikleri gösterir. zincir her olayın son eşleşen yayınını kronolojik verir. konular içindeki sayı çiftlerinde önce eski dönem gelir.

Terimler aynı başlıkta ya da o başlığın tanınan Türkçe etiketlerinde birlikte aranır. Aktör çiftleri yalnızca aynı başlıkta anılmaları halinde sayılır. Sözlük sınırlıdır. Eşleşme nedensellik, iş birliği veya krizin sürdüğüne dair kesin kanıt sağlamaz.

## Dışa aktarım

JSON ve web olay sayfalarında ilk yayından önceki 30 gün içinde aynı aktör ve konuyu paylaşan en fazla üç farklı olayın kaynak bağlantısı gösterilir. Eşleştirme ilk haber başlığını esas alır. Güncel başlık açılır bölümde görülebilir. Geçmiş olaylar birleştirilmez. Model çağrısı yapılmaz.

## Arşiv denemesi

5.575 olay ve 9.655 haber üzerinde 92 olay için 229 öneri üretildi. 92 olay sayfasında eşleşen başlığın görüntülendiği kontrol edildi. Önerilerin isabet oranı ölçülmedi.

18 Ekim 2026 16.22 UTC itibarıyla İran ve ABD sorgusu önceki yedi günde 3.600 olaydan 46, son yedi günde 1.501 olaydan 15 eşleşme buldu. Bir olay ortak, toplam 60 farklı olay var. Arşiv yoğunluğu değiştiğinden bu sayılardan kriz şiddeti çıkarılamaz.

73 birim testi ve 8 kalite kontrolü geçti. Canlı siteye dağıtım yapılmadı.
