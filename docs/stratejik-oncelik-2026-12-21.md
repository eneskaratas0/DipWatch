# DipWatch 7.8 — Stratejik öncelik | 21 Aralık 2026

## Puan ve kapsam

5.575 olayın 63'ünde modelin önem puanı vardı. Mevcut onem alanı korunur. Yeni oncelik alanı dışa aktarım sırasında hesaplanır. Taban 1 puandır. Askeri, ekonomik veya diplomatik konu eşleşmesi, jeopolitik terim, konu ile birlikte Türkiye bağlantısı ve konu ile birlikte en az iki kaynak grubu birer puan getirir. Model puanı daha yüksekse o değer kullanılır. Rutin veya tekrar işareti bir puan düşürür. İnceleme uyarısı üst sınırı 3 yapar. Kritik aday 5 alır. 5 alan her olay kritik aday değildir.

Türkçe ve İngilizce başlıklardaki sınırlı kalıplar kullanılır. Türkiye bağlantısı ülke, kurum veya kişi adından çıkarılır. Farklı başlıklardan gelen işaretler birikebilir. Eşleşmeyen olayın düşük puanı gerçek önemini göstermeyebilir.

## Bildirimler

Son altı saatte en az iki farklı kaynak grubunun açık acil durum ifadesi içeren haber başlığı gerekir. Analiz, soru, bazı olasılık ve inkâr kalıpları dışlanır. Çelişki uyarısı kritik etiketi engeller. Bildirimler mevcut yeni olay ve büyüme kurallarına tabidir. Sadece etiket değişimi ikinci bir mesaj tetiklemez. Daha önceki kaynak, bölge, kelime ve model puanı eşikleri korunur.

İsteğe bağlı bildirim.yaml seçenekleri min_oncelik (varsayılan 0, süzme kapalı) ve rutinleri_ele (varsayılan false). Filtreler arşivden kayıt silmez. Günlük web listesinde önce kritik adaylar, sonra öncelik ve kaynak sayısı kullanılır. JSON ve Markdown çıktılarında puan bulunur.

## Çevrimdışı ölçüm

9.655 haber, 5.575 olay. Arşiv dışa aktarımında 1–5 puan dağılımı sırasıyla 4.832, 418, 227, 89, 9. Askeri 419, diplomatik 149, ekonomik 149. Konular örtüşebilir. Türkiye işareti 272, rutin veya tekrar 34.

Mevcut olay grupları sabit tutularak yayın sırasıyla acil kalıp eşleşmelerinde o ana kadarki haberler değerlendirildi. 4046, 6340 ve 6426 en az bir kez kritik aday oldu. Gerçek toplama gecikmesi ve Telegram teslimatı simüle edilmedi. Bu bir doğruluk ölçümü değildir.

68 birim testi ve 8 kalite kontrolü geçti. Canlı mesaj gönderilmedi, arşiv değiştirilmedi.
