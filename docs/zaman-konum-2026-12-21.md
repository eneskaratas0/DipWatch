# DipWatch 7.6 — Zaman ve konum | 21 Aralık 2026

## Kapsam

1. Başlıklarda Türkiye'nin 81 il adı ile Riyad, Cibuti, Suudi Arabistan ve Türkiye için sınırlı Türkçe ve İngilizce yazımlar aranır. Yer adının geçmesi olayın orada gerçekleştiğini kanıtlamaz.
2. Kazalarda açık şehir, ülke veya kaza biçimi uyuşmazlığı, başlık ve sonradan önerilen olay birleşimlerinde engel oluşturur. Şehir bilinmediğinde yalnızca bu nedenle ret verilmez. Çukura düşme ile duvara çarpma ayrımı özel bir kuraldır.
3. Aynı türde artan sayılar için zaman sırası, artışı bildiren ifade ve yeni değer aranır. Ara başlık kullanıldığında ortak ülke de gerekir. Bu sinyal bağımsız teyit sağlamaz. Kaynak indeksleri sıfırdan başlar.
4. events.json içindeki kronoloji her haberin UTC yayın zamanını, başlıkta tanınan yerleri ve kaynak indeksini taşır. Saat dilimi eksikse UTC varsayılır. Yayın zamanı olayın başlangıcı olmayabilir.
5. Eski işareti dışa aktarma anına, geç alındı işareti kaydın arşive eklenme anına göre 72 saati aşan yayın yaşını gösterir. Eksik tarih bilinmiyor olarak bırakılır. Kayıt silinmez.

## Ölçüm

9.655 haber ve 5.575 olay salt okunur incelendi. 436 başlıkta şehir eşleşti. 959 kayıt yayınından 72 saatten fazla sonra alındı. Bu fark geçmişe dönük toplama veya tarih hatası da olabilir.

7.3 yöntemindeki aynı dilde 746 izole çift, kaza kuralları kapalı ve açık olarak karşılaştırıldı. TF-IDF eşleşmeleri 423'ten 421'e indi. Yalnız 4760 (Kayseri ve Burdur) ve 6193 (iki İETT kazası) ayrıldı. Bunlar geliştirme örnekleridir. Canlı model veya tam akış doğruluğu ölçülmedi.

Arşivde 4760 farklı kaza, 6426 Riyad 309 ve 300 yaralı farkı inceleme uyarısı aldı. 6811 Cibuti 109 ile en az 139 arasındaki değişim, aradaki artış haberiyle olası güncelleme olarak etiketlendi. Mevcut gruplar geriye dönük değiştirilmedi.

56 birim testi ve 8 kalite kontrolü geçti.
