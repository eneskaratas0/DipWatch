# DipWatch kaynak sağlığı · 20 Aralık 2026

Yerel tarama 21.11–21.12 (Türkiye saati). 80 etkin beslemenin 76'sından kayıt alındı.
72 besleme son 72 saatte en az bir geçerli tarihli haber verdi. Dört besleme
filtrelerden sonra boştu. İki beslemede son tarih 72 saatin dışındaydı, ikisinde
tarihler otomatik okunamadı. Sonuçlar erişim anını gösterir. Yayın doğruluğu,
tarafsızlık veya uzun dönem kesintisiz çalışma ölçülmedi.

| Grup | Besleme | Güncel | Kayıt | Son 24 saat | Son 72 saat | Tekrar |
|---|---:|---:|---:|---:|---:|---:|
| Ana RSS | 50 | 47 | 1901 | 719 | 1295 | 5 |
| Ana Google News | 24 | 20 | 812 | 724 | 739 | 25 |
| Teknoloji RSS | 6 | 5 | 119 | 5 | 57 | 1 |
| Toplam | 80 | 72 | 2832 | 1448 | 2091 | 31 |

## Öncelikler

1. **Tarih işleme.** Eurasianet (en yeni 18 Aralık) ve International Crisis Group
   (11 Aralık) onar yayına tarih yazmış. Okuyucu bu biçimleri tanımıyor.
   Toplayıcı yedek olarak indirme saatini kullanıyor. Bu yüzden eski içerik yeni görünebilir.
   Saat dilimi ve saat bilgisi eksik olduğunda zaman hassasiyetini ayrıca kaydetmek gerekir.
   CISA'da bir ek kaydın tarihi okunamadı.
2. **Kapsama.** Analiz ve resmî kaynaklar grubunda 7 beslemeden 3'ü son 72 saat
   ölçütünü karşıladı. Bir günlük Google News aralığı yerine yedi günle yapılan
   ek denemede Council on Foreign Relations 33, Carnegie Endowment 24 ve
   The East African 5 kayıt verdi. Bu 62 kayıt ana tabloya dahil değildir.
   İlk iki kaynak bir günlük sorguda boştu. The East African'ın tek sonucu kısa
   başlık filtresine takıldı. Yedi günlük aralığı denerken arşiv tekrarlarını izleyin.
3. **OC Media.** Doğrudan RSS iki kontrolde de boştu. Ekim arşivinde 50 kaydı var.
   Bir sonraki gün farklı saatlerde tekrar kontrol edin. SETA ve Krebs on Security
   16 Aralık tarihli içerik döndürdü. Seyrek yayın tek başına arıza göstergesi değildir.
4. **Tekrarlar.** NPR World 12/76 ve Middle East Eye 10/50 ile toplam 31 tekrarın
   22'sini oluşturdu. Aşama 7.2 için öncelikli iki besleme bunlar.
5. **Özetler.** 818 kaydın açıklaması boştu. Bunların 812'si Google News
   işleme kuralından kaynaklanıyor. Bu kanalda açıklamayı uygulama boş bırakıyor.

## Yöntem ve ayrıntılar

Güncellik için kaynakta okunabilen yayın veya güncelleme zamanı kullanıldı.
İndirme saatini yedek olarak kullanmadık. Toplamlar uygulamanın filtrelerinden
sonra, veritabanına eklemeden önce ölçüldü. Tekrar, aynı beslemede daha önce
görülen bağlantı veya normalize başlıkla eşleşen satırdır. Her satır en fazla
bir kez sayılır. Aynı olayı anlatan farklı yayınlar bu ölçüme dahil değildir.
Yerel arşiv 7–18 Ekim 2026 döneminden 9655 haber içeriyor. Ekim'deki son
turda art arda dört hata görülen UN News bu taramada 30 kayıt verdi.

Güncel kontrol için depo kökünde `python -X utf8 kaynak_sagligi.py --kaydet data/saglik.json`
çalıştırılabilir. Bu komut canlı istekte bulunur, veritabanına yazmaz ve bildirim göndermez.
Tablodaki son tarih UTC cinsindendir. Sütunlar kayıt sayısını gösterir.

| Kaynak | Kanal | Durum | Kayıt | 24 sa. | 72 sa. | Tekrar | Özetsiz | Tarih okunamadı | Son tarih |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| BBC World | RSS | güncel | 22 | 16 | 21 | 0 | 0 | 0 | 2026-12-20 |
| Reuters | Google News | güncel | 99 | 98 | 99 | 2 | 99 | 0 | 2026-12-20 |
| Associated Press | Google News | güncel | 71 | 71 | 71 | 0 | 71 | 0 | 2026-12-20 |
| Al Jazeera English | RSS | güncel | 25 | 25 | 25 | 0 | 0 | 0 | 2026-12-20 |
| The Guardian World | RSS | güncel | 45 | 25 | 39 | 0 | 0 | 0 | 2026-12-20 |
| France 24 | RSS | güncel | 24 | 24 | 24 | 1 | 1 | 0 | 2026-12-20 |
| DW English | RSS | güncel | 135 | 13 | 25 | 0 | 0 | 0 | 2026-12-20 |
| New York Times World | RSS | güncel | 57 | 15 | 45 | 0 | 0 | 0 | 2026-12-20 |
| NPR World | Google News | güncel | 76 | 74 | 74 | 12 | 76 | 0 | 2026-12-20 |
| BBC Middle East | RSS | güncel | 29 | 3 | 4 | 0 | 0 | 0 | 2026-12-20 |
| Al-Monitor | Google News | güncel | 24 | 20 | 20 | 1 | 24 | 0 | 2026-12-20 |
| Middle East Eye | Google News | güncel | 50 | 50 | 50 | 10 | 50 | 0 | 2026-12-20 |
| Times of Israel | Google News | güncel | 90 | 87 | 87 | 0 | 90 | 0 | 2026-12-20 |
| Haaretz | Google News | güncel | 29 | 29 | 29 | 0 | 29 | 0 | 2026-12-20 |
| Jerusalem Post | RSS | güncel | 25 | 19 | 19 | 0 | 0 | 0 | 2026-12-20 |
| Arab News | Google News | güncel | 52 | 49 | 49 | 0 | 52 | 0 | 2026-12-20 |
| Asharq Al-Awsat English | Google News | güncel | 100 | 43 | 56 | 0 | 100 | 0 | 2026-12-20 |
| Al Arabiya English | Google News | güncel | 17 | 17 | 17 | 0 | 17 | 0 | 2026-12-20 |
| The National | Google News | güncel | 33 | 33 | 33 | 0 | 33 | 0 | 2026-12-20 |
| Tehran Times | Google News | güncel | 50 | 46 | 46 | 0 | 50 | 0 | 2026-12-20 |
| Iran International | Google News | güncel | 13 | 13 | 13 | 0 | 13 | 0 | 2026-12-20 |
| L'Orient Today | Google News | güncel | 4 | 4 | 4 | 0 | 4 | 0 | 2026-12-20 |
| Rudaw | Google News | güncel | 10 | 10 | 10 | 0 | 10 | 0 | 2026-12-20 |
| Kyiv Independent | RSS | güncel | 15 | 12 | 15 | 0 | 0 | 0 | 2026-12-20 |
| Ukrainska Pravda | RSS | güncel | 20 | 20 | 20 | 0 | 0 | 0 | 2026-12-20 |
| TASS | RSS | güncel | 55 | 55 | 55 | 0 | 0 | 0 | 2026-12-20 |
| Meduza | RSS | güncel | 30 | 0 | 30 | 0 | 0 | 0 | 2026-12-18 |
| The Moscow Times | RSS | güncel | 50 | 3 | 17 | 0 | 0 | 0 | 2026-12-20 |
| RFE/RL | Google News | güncel | 5 | 5 | 5 | 0 | 5 | 0 | 2026-12-20 |
| OC Media | RSS | boş | 0 | 0 | 0 | 0 | 0 | 0 | — |
| Eurasianet | RSS | belirsiz | 10 | 0 | 0 | 0 | 0 | 10 | — |
| Politico Europe | RSS | güncel | 10 | 3 | 10 | 0 | 0 | 0 | 2026-12-20 |
| Euronews | RSS | güncel | 50 | 29 | 50 | 0 | 0 | 0 | 2026-12-20 |
| EUobserver | RSS | güncel | 20 | 1 | 10 | 0 | 0 | 0 | 2026-12-20 |
| Balkan Insight | RSS | güncel | 90 | 0 | 8 | 0 | 0 | 0 | 2026-12-18 |
| BBC Europe | RSS | güncel | 22 | 1 | 8 | 0 | 0 | 0 | 2026-12-20 |
| South China Morning Post | RSS | güncel | 50 | 45 | 50 | 0 | 0 | 0 | 2026-12-20 |
| Global Times | Google News | güncel | 40 | 40 | 40 | 0 | 40 | 0 | 2026-12-20 |
| Nikkei Asia | Google News | güncel | 14 | 14 | 14 | 0 | 14 | 0 | 2026-12-20 |
| The Japan Times | RSS | güncel | 30 | 30 | 30 | 0 | 0 | 0 | 2026-12-20 |
| Yonhap | RSS | güncel | 102 | 19 | 102 | 3 | 0 | 0 | 2026-12-20 |
| The Diplomat | RSS | güncel | 96 | 0 | 22 | 0 | 0 | 0 | 2026-12-18 |
| The Hindu International | RSS | güncel | 60 | 32 | 60 | 1 | 2 | 0 | 2026-12-20 |
| Dawn | RSS | güncel | 29 | 28 | 29 | 0 | 0 | 0 | 2026-12-20 |
| BBC Asia | RSS | güncel | 18 | 1 | 7 | 0 | 0 | 0 | 2026-12-19 |
| BBC Africa | RSS | güncel | 29 | 1 | 7 | 0 | 0 | 0 | 2026-12-20 |
| AllAfrica | RSS | güncel | 30 | 1 | 29 | 0 | 0 | 0 | 2026-12-20 |
| Africanews | RSS | güncel | 50 | 7 | 42 | 0 | 0 | 0 | 2026-12-20 |
| Premium Times | RSS | güncel | 15 | 15 | 15 | 0 | 0 | 0 | 2026-12-20 |
| The East African | Google News | boş | 0 | 0 | 0 | 0 | 0 | 0 | — |
| BBC US & Canada | RSS | güncel | 27 | 1 | 19 | 0 | 0 | 0 | 2026-12-19 |
| BBC Latin America | RSS | güncel | 17 | 1 | 3 | 0 | 0 | 0 | 2026-12-19 |
| MercoPress | RSS | güncel | 10 | 1 | 10 | 0 | 0 | 0 | 2026-12-20 |
| Daily Sabah | RSS | güncel | 47 | 42 | 47 | 0 | 0 | 0 | 2026-12-20 |
| Hürriyet Daily News | RSS | güncel | 100 | 9 | 31 | 0 | 0 | 0 | 2026-12-20 |
| Bianet English | RSS | güncel | 50 | 3 | 6 | 0 | 0 | 0 | 2026-12-20 |
| TRT Haber Türkiye | RSS | güncel | 60 | 26 | 60 | 0 | 0 | 0 | 2026-12-20 |
| Anadolu Ajansı Güncel | RSS | güncel | 30 | 30 | 30 | 0 | 0 | 0 | 2026-12-20 |
| NTV Gündem | RSS | güncel | 20 | 20 | 20 | 0 | 0 | 0 | 2026-12-20 |
| Sözcü Gündem | RSS | güncel | 50 | 50 | 50 | 0 | 1 | 0 | 2026-12-20 |
| Anadolu Ajansı Dünya | RSS | güncel | 30 | 30 | 30 | 0 | 0 | 0 | 2026-12-20 |
| TRT Haber Dünya | RSS | güncel | 60 | 17 | 60 | 0 | 0 | 0 | 2026-12-20 |
| BBC Türkçe | RSS | güncel | 15 | 9 | 15 | 0 | 0 | 0 | 2026-12-20 |
| DW Türkçe | RSS | güncel | 15 | 6 | 15 | 0 | 0 | 0 | 2026-12-20 |
| Euronews Türkçe | RSS | güncel | 50 | 18 | 50 | 0 | 0 | 0 | 2026-12-20 |
| Independent Türkçe | Google News | güncel | 21 | 21 | 21 | 0 | 21 | 0 | 2026-12-20 |
| Medyascope | RSS | güncel | 12 | 12 | 12 | 0 | 0 | 0 | 2026-12-20 |
| International Crisis Group | RSS | belirsiz | 10 | 0 | 0 | 0 | 1 | 10 | — |
| Foreign Policy | RSS | güncel | 25 | 0 | 11 | 0 | 0 | 0 | 2026-12-18 |
| Council on Foreign Relations | Google News | boş | 0 | 0 | 0 | 0 | 0 | 0 | — |
| Carnegie Endowment | Google News | boş | 0 | 0 | 0 | 0 | 0 | 0 | — |
| SETA | Google News | eski | 3 | 0 | 0 | 0 | 3 | 0 | 2026-12-16 |
| ORSAM | Google News | güncel | 11 | 0 | 1 | 0 | 11 | 0 | 2026-12-18 |
| UN News | RSS | güncel | 30 | 1 | 8 | 0 | 0 | 0 | 2026-12-20 |
| The Hacker News | Teknoloji RSS | güncel | 50 | 0 | 17 | 0 | 0 | 0 | 2026-12-19 |
| BleepingComputer | Teknoloji RSS | güncel | 15 | 1 | 14 | 0 | 0 | 0 | 2026-12-20 |
| Krebs on Security | Teknoloji RSS | eski | 5 | 0 | 0 | 0 | 0 | 0 | 2026-12-16 |
| The Record | Teknoloji RSS | güncel | 5 | 2 | 5 | 0 | 0 | 0 | 2026-12-20 |
| CISA | Teknoloji RSS | güncel | 24 | 0 | 1 | 1 | 1 | 1 | 2026-12-18 |
| Ars Technica | Teknoloji RSS | güncel | 20 | 2 | 20 | 0 | 0 | 0 | 2026-12-20 |

## 7.1.1 · Onarım sonrası kontrol

20 Aralık 2026, 21.20 Türkiye saati. Yukarıdaki ilk ölçüm karşılaştırma için korundu.
İkinci yerel taramada 80/80 beslemeden 2912 kayıt geldi. Son 72 saatte 77 kaynak
2110 kayıt verdi. Bir kayıtta tarih yoktu (CISA). Aynı besleme içindeki tekrar
sayısı 32 oldu. İki tarama farklı anlarda yapıldı, farkın tamamı koddan kaynaklanmaz.

| Kaynak | Değişiklik | Kayıt | Son 72 saat |
|---|---|---:|---:|
| The East African | Google News 7 gün | 5 | 1 |
| Council on Foreign Relations | Google News 7 gün | 33 | 7 |
| Carnegie Endowment | Google News 7 gün | 24 | 7 |
| OC Media | Ana RSS yeniden veri verdi, ikinci RSS yedek | 16 | 8 |
| Eurasianet | Kısa ay adı ve gün | 10 | 2 |
| International Crisis Group | İngilizce ve İspanyolca tarih | 10 | 0 |

Yedi günlük üç sorgunun 62 kaydı arasında bir başlık veya bağlantı tekrarı var.
OC Media'nın ana akışı boşsa veya hata verirse aynı yayıncının /rss/ adresi
denenir. Bu ikinci adres bağımsız denemede 15 öğe verdi. İki akış toplanmaz.

Saat dilimi belirtilmeyen yazılı tarihler UTC kabul edilir. Yalnızca gün varsa
00.00 UTC kullanılır. Bunlar yaklaşık zamanlardır. Önceden saklanan haberler
değiştirilmedi. Tarih alanı hiç yoksa sağlık raporu bunu eksik saymaya devam eder.
International Crisis Group (11 Aralık), SETA ve Krebs on Security (16 Aralık)
72 saat dışında kaldı. Bu ölçüm tek başına bir kesinti göstermez.
