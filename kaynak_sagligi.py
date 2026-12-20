"""Etkin beslemeleri tek turda ölçer. Veritabanına ve bildirimlere dokunmaz."""
import argparse
import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from collector import config, fetch
from collector.gunluk import hata_turu
from teknoloji import toplayici


def olc(haberler, simdi, hata=None):
    tarihler = [datetime.fromisoformat(h["kaynak_tarihi"])
                for h in haberler if h.get("kaynak_tarihi")]
    gecerli = [t for t in tarihler if t <= simdi]
    son = max(gecerli, default=None)
    if hata:
        durum = "hata"
    elif not haberler:
        durum = "boş"
    elif not son:
        durum = "belirsiz"
    elif son < simdi - timedelta(hours=72):
        durum = "eski"
    else:
        durum = "güncel"
    basliklar, linkler = set(), set()
    tekrar = 0
    for h in haberler:
        baslik, link = h["baslik_norm"], h["link"]
        if link in linkler or (baslik and baslik in basliklar):
            tekrar += 1
        linkler.add(link)
        if baslik:
            basliklar.add(baslik)
    return dict(durum=durum, hata=hata, adet=len(haberler), tekrar=tekrar,
                ozetsiz=sum(not h["ozet"].strip() for h in haberler),
                tarihsiz=len(haberler) - len(tarihler), ileri=len(tarihler) - len(gecerli),
                son=son.isoformat() if son else None,
                son_24s=sum(t >= simdi - timedelta(hours=24) for t in gecerli),
                son_72s=sum(t >= simdi - timedelta(hours=72) for t in gecerli))


def denetle(k):
    basla = time.monotonic()
    ana = isinstance(k, config.Kaynak)
    yontem = k.yontem if ana else None
    try:
        if ana:
            _, haberler, hata = fetch.cek(k)
            if haberler and haberler[0].get("yedek_rss"):
                yontem = "yedek_rss"
        else:
            _, haberler, yontem, hata = toplayici.cek(k, toplayici.Ayar())
    except Exception as exc:
        haberler, hata = [], hata_turu(exc)
    simdi = datetime.now(timezone.utc)
    return dict(ad=k.ad, modul="ana" if ana else "teknoloji", yontem=yontem,
                bolge=k.bolge if ana else k.kategori, zaman=simdi.isoformat(),
                saniye=round(time.monotonic() - basla, 2), **olc(haberler, simdi, hata))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kaydet", type=Path)
    a = p.parse_args()
    kaynaklar = config.kaynaklari_yukle(config.KOK / "sources.yaml")
    kaynaklar += toplayici.kaynaklari_yukle(toplayici.Ayar().kaynak_dosyasi)
    with ThreadPoolExecutor(max_workers=8) as havuz:
        satirlar = list(havuz.map(denetle, kaynaklar))
    for r in satirlar:
        print(r["ad"], r["durum"], r["adet"], r["hata"] or "")
    print(dict(Counter(r["durum"] for r in satirlar)))
    if a.kaydet:
        a.kaydet.parent.mkdir(parents=True, exist_ok=True)
        a.kaydet.write_text(json.dumps(satirlar, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
