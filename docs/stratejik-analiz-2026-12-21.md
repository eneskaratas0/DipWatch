# Aşama 7.10 — Arşiv denemesi

Bu rapor 18 Ekim 2026 tarihli arşiv kesitini kullanır. Güncel siyasi değerlendirme içermez. Gerilim payı 0,54 yüzde puan düştü. Bu değişim gerçek dünyada bir krizin yatıştığını kanıtlamaz. Son dönemin 14 gösterge kaydından 10'u tek kaynak grubuna dayandı. Türkiye için eşleşme olmaması risk veya fırsat bulunmadığı anlamına gelmez.

Her dışa aktarımda strateji.md ve strateji.json son 48 saati kapsayacak şekilde yenilenir. Ek zamanlayıcı kurulmadı. JSON içinde ülke çiftlerinin gösterge dağılımları ve son dönem gösterge kaynaklarının bağlantıları bulunur. Karşılaştırma yalnızca tanınan Türkçe ve İngilizce başlık ifadelerine dayalıdır. Dönemlerin başlangıcı hariç, bitişi dahildir.

Arşiv denemesini proje klasöründe yeniden çalıştırmak için:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m collector.strateji --son 2026-10-18T16:22:51Z
```

## DipWatch günlük stratejik değerlendirme

UTC dönem sınırları · 2026-10-16T16:22:51+00:00 → 2026-10-17T16:22:51+00:00 → 2026-10-18T16:22:51+00:00

Önceki ve son 24 saatte 227 ve 887 farklı olay yer aldı.
Başlıklardaki ifadeler ölçülür. Haber yoğunluğu ve kaynak kapsamı sonucu etkiler.
Türkiye için adaylar inceleme gerektirir. Birlikte anılma ilişki yönünü göstermez.
Her olay bir göstergede dönem başına bir kez sayılır. Kategoriler örtüşebilir.

## Göstergeler

| Alan | Önceki | Son | Pay farkı (puan) |
|---|---:|---:|---:|
| Gerilim | 2 (%0.88) | 3 (%0.34) | -0.54 |
| Diyalog | 0 (%0.00) | 2 (%0.23) | +0.23 |
| Türkiye risk adayı | 0 (%0.00) | 0 (%0.00) | +0.00 |
| Türkiye fırsat adayı | 0 (%0.00) | 0 (%0.00) | +0.00 |
| Belirsiz | 1 (%0.44) | 4 (%0.45) | +0.01 |
| Yaptırım gevşemesi | 0 (%0.00) | 5 (%0.56) | +0.56 |

## Birlikte anılan ülkeler

| Alan | Önceki | Son | Pay farkı (puan) |
|---|---:|---:|---:|
| ABD – Çin | 0 (%0.00) | 8 (%0.90) | +0.90 |
| ABD – İran | 1 (%0.44) | 8 (%0.90) | +0.46 |
| Rusya – Ukrayna | 7 (%3.08) | 7 (%0.79) | -2.29 |
| ABD – Rusya | 1 (%0.44) | 5 (%0.56) | +0.12 |
| ABD – İsrail | 0 (%0.00) | 5 (%0.56) | +0.56 |
| ABD – Ukrayna | 0 (%0.00) | 4 (%0.45) | +0.45 |
| ABD – Türkiye | 1 (%0.44) | 3 (%0.34) | -0.10 |
| Lübnan – İsrail | 0 (%0.00) | 2 (%0.23) | +0.23 |
| Rusya – Suudi Arabistan | 0 (%0.00) | 2 (%0.23) | +0.23 |
| Türkiye – İsrail | 0 (%0.00) | 2 (%0.23) | +0.23 |

## Gerilim

- Olay 8664 · 1 kaynak grubu · International Crisis Group · Myanmar Military Steps Up Airstrikes in Rakhine as Ground Offensive Stalls
- Olay 8410 · 1 kaynak grubu · Ukrainska Pravda · Russian airstrikes on Sloviansk kill six, injure 15, people trapped under rubble – photos
- Olay 8345 · 1 kaynak grubu · Africanews · Sudanese gold miners describe deadly airstrike that killed 72

## Diyalog

- Olay 8501 · 1 kaynak grubu · TASS · Gulf countries call on Russia to support their participation in negotiations on Iran
- Olay 8398 · 1 kaynak grubu · Haaretz · Forgotten Lebanon Jews Reemerge in Israel-Hezbollah Negotiations

## Türkiye risk adayı

Bu dönemde eşleşme yok.

## Türkiye fırsat adayı

Bu dönemde eşleşme yok.

## Belirsiz

- Olay 8116 · 6 kaynak grubu · Daily Sabah · Trump to assess Russia sanctions waiver within 60 days
- Olay 8108 · 1 kaynak grubu · Middle East Eye · US sanctions relief unlikely to ease tanker crisis, Kpler says
- Olay 7886 · 1 kaynak grubu · Associated Press · Trump’s decision to waive Russian sanctions outrages Congress, but no quick counter seen
- Olay 7870 · 1 kaynak grubu · Associated Press · Zelenskyy urges support for new US sanctions on Russia put on hold by Trump

## Yaptırım gevşemesi

- Olay 8449 · 1 kaynak grubu · RFE/RL · Ukrainian Officials Slam Trump's Waiver Of Russia Sanctions As Rubio Defends Move
- Olay 8116 · 2 kaynak grubu · Asharq Al-Awsat English · Trump Paused Russia Sanctions to ‘Analyze’ Impact on Global Economy, Says Rubio
- Olay 7886 · 2 kaynak grubu · The Hindu International · Many don’t know what my decision is: Donald Trump on sanctions waiver to Russia
- Olay 8002 · 1 kaynak grubu · The Hindu International · Trump waives sanction threat over Russian oil purchases
- Olay 7870 · 3 kaynak grubu · The Japan Times · Trump’s Russia sanctions waiver called mistake by GOP allies

Her başlık altında en yeni beş örnek gösterilir. Bu örnekte kaynak adları ve olay kimlikleri yer alır.
