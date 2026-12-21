# DipWatch 7.7 — Türkçe özet denetimi | 21 Aralık 2026

## Bulgular ve uygulama

- Önceki akış ilk 25 haberi alıyordu. Yeni seçim, saptanan çelişki ve güncelleme kayıtlarını koruyarak en çok 12 kayıt kullanır. Güncel haberlere ve yayıncı çeşitliliğine öncelik verir. Başlık 300, açıklama 250 karakterle sınırlıdır. Aynı başlığın farklı açıklamaları ayrı aday olabilir.
- Haberlerdeki talimatların yok sayılması, belirsizliklerin korunması, tarafsız Türkçe ve tutarlı kurum adları istenir. Dil kalitesi otomatik olarak ölçülmedi.
- Her iddia için geçerli haber kodları gerekir. Program yayıncı adlarını metne ekler. Başlıktaki rakamlar kullanılan haberlerde, cümledeki rakamlar ilgili kaynakların başlık veya açıklamasında aranır. Sayının doğru kişi veya olaya bağlandığı garanti edilemez.
- Çelişen kayıtların aynı cümlede birlikte kullanılması reddedilir. İki kaydın da anılması gerekir. Olası güncelleme ve tek kaynak grubu uyarıları eklenir. Farklı kaza uyarısı veya 12'den fazla zorunlu kayıt varsa özet çağrısı atlanır. Geçersiz yanıt önceki özeti değiştirmez.
- İstem 2–4 cümle önerir, denetim 1–4 kayıt kabul eder. Özet yanıt üst sınırı 4.000'den 1.200 tokene indi. Birleştirme çağrılarının sınırı değişmedi.

## Çevrimdışı ölçüm

7.6 ile karşılaştırmada arşivde en az iki kaynak adına sahip 1.097 aktif olay kullanıldı. Her olay için bir istek varsayıldı. Ücretsiz istemcinin sistem ve kullanıcı mesajları toplamı 2.225.379 karakterden 1.832.999'a indi (%17,6). Çıktı tarifi hariç sistem ve haber metni 1.589.119'dan 1.528.033'e indi. Claude'un ayrı JSON şeması 492'den 701 karaktere çıktı. Sağlayıcı bazında token, maliyet, ret ve kesilme oranları canlı ölçülmedi.

62 birim testi ve 8 kalite kontrolü geçti. Sahte istemcilerle yanıt denetlendi. Arşiv salt okunur açıldı. Eski özetler yeniden yazılmadı.
