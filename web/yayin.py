"""Yayın öncesi doğrulama ve gizli değer içermeyen çalışma özeti."""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from web.build import zaman


def gecikme(onceki_haber, simdi):
    onceki = zaman(onceki_haber)
    if onceki is None:
        return ["Önceki haber zamanı bulunamadı. İlk turu veya veritabanı önbelleğini kontrol et."]
    dakika = int((simdi - onceki).total_seconds() // 60)
    if dakika > 90:
        return [f"Tur öncesindeki son haber kaydı {dakika} dakika önce eklenmiş. Zamanlamayı ve kaynakları kontrol et."]
    return []


def denetle(veri, site, simdi):
    uretim = zaman(veri.get("olusturulma"))
    if not uretim or abs(simdi - uretim) > timedelta(minutes=45):
        raise ValueError("Site verisi bu tura ait değil.")
    for ad in ("index.html", "arastirma.html", "brifing.js", "arsiv.js", "ag.js",
               "anlam.js", "filtre.js", "stil.css"):
        if not (site / ad).is_file() or not (site / ad).stat().st_size:
            raise ValueError(f"Yayın dosyası eksik veya boş • {ad}")
    if 'id="brifing"' not in (site / "arastirma.html").read_text("utf8"):
        raise ValueError("Brifing bölümü üretilemedi.")
    tarihler = [zaman(o.get("son_haber")) for o in veri["olaylar"]]
    gecerli = [t for t in tarihler if t and t <= uretim]
    if not gecerli:
        raise ValueError("Geçerli olay yok. Önceki yayın korunuyor.")
    son = max(gecerli)
    uyarilar = []
    if uretim - son > timedelta(minutes=90):
        uyarilar.append("En son geçerli haber 90 dakikadan eski.")
    if len(gecerli) < len(tarihler):
        uyarilar.append(f"{len(tarihler) - len(gecerli)} olayın tarihi geçersiz veya ileride.")
    return son, uyarilar


def ozet(satir, uyarilar):
    dosya = os.environ.get("GITHUB_STEP_SUMMARY")
    if dosya:
        with Path(dosya).open("a", encoding="utf8") as f:
            f.write(satir + "\n\n")
    for uyari in uyarilar:
        print("::warning::" + uyari if dosya else uyari)


if __name__ == "__main__":
    veri = json.loads(Path("data/events.json").read_text("utf8"))
    son, uyarilar = denetle(veri, Path("public"), datetime.now(timezone.utc))
    ozet(f"Brifing hazır · {len(veri['olaylar'])} olay · son geçerli haber {son:%d.%m.%Y %H:%M} İstanbul",
         uyarilar)
