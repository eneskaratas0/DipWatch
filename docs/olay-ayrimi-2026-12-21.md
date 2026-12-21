# DipWatch 7.3 — Olay ayrımı | 21 Aralık 2026

## Değişiklikler

TF-IDF eşiğini geçen bir adayın son 15 haberinden en az birinin başlığında iki ortak terim ve kısa başlıktaki terimlerin en az %25'i aranır. Sayılar ve listedeki takvim terimleri bu kanıta dahil edilmez. Yayın farkı varsayılan olarak en fazla 36 saattir. Yaptırım, tatbikat, görüşme ve Nobel kategorilerindeki açık çelişkiler kontrol edilir. Sonradan yapılan vektör ve dil modeli birleşimlerinde yalnızca konu ve kayıt kontrolleri uygulanır. Taşınmış bir kaynak ikinci kez yönlendirilmez.

Reuters fiyat sayfası son eki yeni RSS alımında elenir. Arşivde bu kalıba uyan 38 kayıt vardı, 28'i aynı olaydaydı. Arşive yazılmadı.

## Çevrimdışı karşılaştırma

9.655 haberin başlık ve özetlerinden ortak bir IDF tabanı kuruldu. Aynı dilde iki haber içeren 746 grubun her biri diğer olay adayları olmadan yayın sırasıyla bellekte yeniden oynatıldı. Önceki sürüm a696fc3 ile 695, yeni sürümle 425 çift birleşti. Bu fark tek başına kalite ölçüsü değildir. Canlı akış, vektör ve dil modeli çağrıları bu karşılaştırmaya dahil edilmedi.

| Elle seçilen örnekler | Önce birleşen | Sonra birleşen |
|---|---:|---:|
| Farklı olay (20) | 17 | 4 |
| Aynı olay (10) | 10 | 10 |

Farklı olay kimlikleri 7563, 3849, 8064, 8136, 7937, 7587, 6439, 3866, 6853, 4460, 4584, 8086, 4514, 4082, 7864, 7375, 6193, 7895, 5180, 8347.

Aynı olay kimlikleri 8001, 8173, 8099, 4605, 5101, 5528, 5061, 7601, 8006, 8002.

## Sınırlar

Örnekler rastgele seçilmedi. Kalan hatalar iki İETT kazası (6193), Özel soyadı ve özel sıfatı (7895), farklı Avrupa Parlamentosu kararları (5180) ve iki ülkenin Orta Asya politikaları (8347). Örneklem dışında 5936 numaralı AB açıklamasının iki aktarımı yaklaşık 43 saat fark nedeniyle ayrıldı. Zaman penceresini genişletmeden önce gecikmeli tekrarlar ayrı ölçülmeli.

Beş yeni test dahil 39 birim testi ve sekiz kalite kontrolü geçti.
