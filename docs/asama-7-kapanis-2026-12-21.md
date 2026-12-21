# DipWatch 7.11 — Aşama 7 kapanış denetimi

21 Aralık 2026 · 9.655 haber, 5.575 olay · Başlangıç sürümü 9f940de

## Karar

Olay bağlantıları ve öncelik puanları editoryal incelemeyi destekleyebilir. Öncelikle otomatik eleme önerilmez. Kontrolde 20 olayın 12'si düşük, biri yüksek puanlandı. Yemen'deki çatışmalar (7933) 4 yerine 1 aldı. Bir sonraki değerlendirmede farklı olayları, Türkçe başlıkları ve kritik gelişmeleri daha fazla örneklemek gerekir.

## 7.11.1 — Örneklem

7–14 Ekim ve 15–18 Ekim 2026 yayınlarından sırasıyla 36 ve 20 çift seçildi. Aynı dilde, 36 saatten yakın kayıtlar arasında arşiv vektörü iç çarpımı en az 0,69 olan yakın komşular kullanıldı. Tekrarlanan olaylar ve önceki geliştirmede bilinen örnekler elendi. Öncelik için ayrıca 36 ve 20 olay seçildi. Dört grubun olay kimlikleri kesişmiyor.

Etiketleri asistan çıktı puanlarına bakmadan başlıklardan ve bazı özetlerden belirledi. Aynı somut gelişme olumlu, başka gelişme olumsuz kabul edildi. İlk grupta dört, kontrolde üç belirsiz çift dışarıda bırakıldı. Önem ölçeği gündelik 1, bağlamsal 2, izlenmesi gereken 3, stratejik 4, acil 5. Değerlendirme tek değerlendiriciye dayanır. Arşiv grupları örnek seçiminde kullanıldığı ve IDF diğer arşiv metinlerinden hesaplandığı için tam bağımsız bir saha testi değildir.

## 7.11.2–3 — Başlık ve özetle TF-IDF eşleştirme

| Küme | Doğru birleşme | Yanlış birleşme | Kaçan | Doğru ayrım |
|---|---:|---:|---:|---:|
| İlk örnek, önce | 25 | 3 | 0 | 4 |
| İlk örnek, sonra | 25 | 2 | 0 | 5 |
| Kontrol, sonra | 14 | 1 | 0 | 2 |
| Kayıtlı arşiv, ilk örnek | 23 | 2 | 2 | 5 |
| Kayıtlı arşiv, kontrol | 14 | 1 | 0 | 2 |

Kontrol doğruluğu %94,1, kesinlik %93,3, duyarlılık %100. Farklı üç olaydan biri yanlış birleşti. Ayrı blog yazıları 8574 ve 8775 ortak seri adı ve kişi yüzünden benzer bulundu. İlk örnekte 2742–3145 ve 2264–1190 farklı gelişmeleri birleştirdi. Arşivde 4870–4196 ve 4454–3295 ayrı kalmıştı. Bu karşılaştırma izole çiftlerden oluşur. Canlı embedding ve dil modeli zinciri yeniden çalıştırılmadı. Ortak İngilizce kategori sayfası eki artık eşleşme kanıtı sayılmıyor.

## 7.11.4 — Puanlama

Silah satışı, askeri üs, balistik füze ve hipersonik sistem ifadelerinin kapsamı genişletildi. İlk grupta tam eşleşme 15/36'dan 18/36'ya çıktı, ortalama mutlak hata 0,778'den 0,611'e düştü. Kontrol sonuçları değişmedi (7/20, 1,05 puan). Otomatik bildirim eşikleri korunuyor.

## 7.11.5 — Performans

Tam dışa aktarım 5,22 saniye, dosyalar toplam 12,46 MiB. Ayrı geçişte tracemalloc tepe değeri 152,81 MiB. Bu değer Python tahsislerini kapsar. Toplam süreç belleği, ağ ve model maliyeti ölçülmedi. Tek koşum referans değeridir.

Proje kökünde aynı arşiv ile yeniden çalıştırma

```powershell
.\.venv\Scripts\python.exe -X utf8 -m tests.degerlendirme --performans
```

## 7.11.6 — Kapanış

82 birim testi ve 8 kalite kontrolü geçti. 7.1–7.6 kaynak, tekrar, konum ve zaman denetimleri ile 7.7 özet kontrolleri otomatik test kapsamındadır. 7.8 öncelik ve eşleştirme örnekleri ayrıca değerlendirildi. 7.9 bağlantı önerileri, 7.10 stratejik göstergeler ve canlı özetlerin içerik doğruluğu için bağımsız uzman doğrulaması açık kalıyor. Arşiv salt okunur kullanıldı.
