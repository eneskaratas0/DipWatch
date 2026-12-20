# 7.1.2 · Kaynak çeşitliliği

20 Aralık 2026, 21.38 Türkiye saati. Yerel taramada 94 ana ve 6 teknoloji
beslemesinin tamamından kayıt geldi. 100 besleme 100 bağımsız yayıncı anlamına
gelmez. Son 72 saatte 96 beslemeden 2203 kayıt, tüm taramada 3184 kayıt alındı.

Yeni 20 beslemede 276 kayıt, son 72 saatte 93 kayıt ve besleme içinde bir tekrar
ölçüldü. Sayılar veritabanına kayıttan ve olay gruplamadan önceki değerlerdir.
Yalnızca WTO'nun en son kaydı 72 saat dışındaydı. Haftalık pencerede dört
kaydı olduğu için kaynak korundu.

| Yeni besleme | Yöntem | Kayıt | Son 72 saat | Son tarih (UTC) |
|---|---|---:|---:|---|
| Civil Georgia | RSS/Atom | 10 | 8 | 2026-12-20 |
| The Times of Central Asia | RSS/Atom | 10 | 10 | 2026-12-18 |
| The Africa Report | RSS/Atom | 10 | 10 | 2026-12-20 |
| African Arguments | RSS/Atom | 1 | 1 | 2026-12-19 |
| Buenos Aires Herald | RSS/Atom | 10 | 10 | 2026-12-20 |
| Colombia Reports | RSS/Atom | 6 | 1 | 2026-12-18 |
| ECFR | RSS/Atom | 13 | 4 | 2026-12-18 |
| Lowy Institute – The Interpreter | RSS/Atom | 21 | 3 | 2026-12-18 |
| War on the Rocks | RSS/Atom | 13 | 3 | 2026-12-18 |
| SIPRI | Google News | 9 | 1 | 2026-12-18 |
| T.C. Dışişleri Bakanlığı | Google News | 7 | 2 | 2026-12-19 |
| UK FCDO | RSS/Atom | 20 | 2 | 2026-12-18 |
| Japan MOFA | Google News | 55 | 16 | 2026-12-20 |
| China MFA | Google News | 34 | 5 | 2026-12-19 |
| African Union | Google News | 5 | 1 | 2026-12-17 |
| ASEAN | Google News | 10 | 2 | 2026-12-20 |
| IMF | Google News | 16 | 8 | 2026-12-18 |
| World Bank | Google News | 14 | 4 | 2026-12-19 |
| WTO | RSS/Atom | 4 | 0 | 2026-12-17 |
| IAEA | RSS/Atom | 8 | 2 | 2026-12-20 |

## Kapsam ve sınırlar

- Yeni 20 beslemeye yedi günlük tarih sınırı uygulandı. Eski, ileri tarihli ve
  tarihsiz içerikler dışarıda tutuldu. Önceden tanımlı beslemeler bu sınıra tabi değil.
- Yeni Google News sorgularında kaynak etiketindeki alan adı tanımla birebir
  eşleşmelidir. Bu kontrol yayıncının kimliğini bağımsız olarak doğrulamaz.
  157 yeni kayıtta özet yok. Bunların 150’si Google News akışlarından geliyor.
- Resmî açıklamalar ilgili kurumun görüşünü yansıtır. Resmî yayınların sayısı
  bağımsız teyit sayısı olarak yorumlanmamalıdır. Mevcut olay puanlaması değişmedi.
- Ana beslemelerde İngilizce ağırlığı 61/74'ten 80/94'e yükseldi.
  Bölgesel çeşitlilik arttı, dil çeşitliliği sınırlı kaldı.
- İngiltere için genel kurum akışı yerine haber ve açıklama akışı seçildi.
  Arşiv, sınav ve seyahat başlıklarında kaynağa özel filtreler uygulandı.
- Tek tarama uzun dönem erişilebilirlik garantisi vermez. Yeniden ölçüm için
  depo kökünde `python -X utf8 kaynak_sagligi.py --kaydet data/saglik.json` çalıştırın.
