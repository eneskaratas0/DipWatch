# DipWatch 7.4 — Olay bütünlüğü | 21 Aralık 2026

## Uygulama

- 7.4.1 Türkçe ve İngilizce adlar için başlangıç sözlüğü 4 kişi, 5 kurum ve 7 ülke içerir. Özel soyadı ve sıfat kullanımı ile Orta Asya başlıklarındaki farklı ülke adları için sınırlı çelişki kuralları uygulanır. Kapsam dışındaki adlar tanınmayabilir.
- 7.4.2 Çok dilli vektörlerde en yakın aday çelişkiliyse sıradaki uyumlu aday aranır. Dilleri tamamen farklı gruplar için eşik altındaki adayın en az bir ortak tanınan adı olmalıdır. Otomatik eşik değişmedi.
- 7.4.3 Proje kökünde `python -m collector.olay_incele data/dipwatch.db` komutu arşivi salt okunur açar. Her olay için en yakın uygun adayı arar ve yinelenen çiftleri tek kez JSON satırı olarak yazar. Eksik vektörleri üretmez.
- 7.4.4 Puan, son 15 vektörden hesaplanan olay merkezlerinin kosinüs benzerliğinin 100 katıdır. Olasılık olarak yorumlanamaz. Eşik kontrolü yuvarlamadan önce yapılır. Ortak adlar ve diller grup düzeyindedir. Başlıklar iki gruptan birer örnektir. Diller kesişiyorsa diller_arasi alanı false olur.

## Çevrimdışı ölçüm

Arşivin son vektörlü yayın tarihi 18 Ekim 2026. Son 72 saat için 23 adayın 3'ü 85 eşiğine ulaştı, 20'si 80–85 inceleme aralığında kaldı. Bu 20 çiftin birinde dil kümeleri ayrıydı (7564 ve 7510, 80,566 puan). Adaylar doğrulanmış tekrar sayılmaz. Hiçbiri bu taramada birleştirilmedi.

7.3 raporundaki 9.655 haberlik IDF tabanı ve 746 izole aynı dil çifti ile TF-IDF karşılaştırması tekrarlandı. 425 yerine 423 çift birleşti. Yalnız 7895 ve 8347 ayrıldı. Bunlar kural geliştirmede kullanılan örneklerdir. Önceki 20 farklı olay çiftindeki hata 4'ten 2'ye düştü. İETT kazaları ve Avrupa Parlamentosu kararları hâlâ karışıyor. 10 aynı olay çifti birlikte kaldı. Bağımsız doğruluk ölçümü yapılmadı. Yeni kurallar aynı olayı farklı aktörlerle anlatan başlıkları ayırabilir.

44 birim testi ve 8 kalite kontrolü geçti. Arşiv değişmedi, canlı model çağrısı yapılmadı.
