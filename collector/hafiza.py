"""Salt okunur olay geçmişi ve başlık düzeyinde bağlam araması."""
import argparse
import json
import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import timedelta
from itertools import combinations, product
from pathlib import Path

from .cluster import varliklar
from .config import Ayarlar
from .zaman_konum import zaman


_KONULAR = {
    "nükleer": r"nuclear|nükleer|uranium|uranyum\w*|enrichment|zenginleştirme\w*",
    "yaptırım": r"sanctions?|yaptırım\w*|embargo\w*|ambargo\w*",
    "ateşkes": r"ceasefire\w*|ateşkes\w*|truce",
    "müzakere": r"negotiations?|peace talks|talks|müzakere\w*|görüşme\w*",
    "füze": r"missiles?|füze\w*",
    "hava saldırısı": r"air[ -]?strikes?|hava saldırı\w*",
    "ticaret": r"tariffs?|trade war|gümrük\w*|ticaret savaşı\w*",
    "enerji": r"oil prices?|petrol fiyat\w*|natural gas|doğal gaz\w*|gas pipeline\w*",
}
_KALIP = {k: re.compile(r"\b(?:" + v + r")\b", re.I) for k, v in _KONULAR.items()}
_EK = {"İsrail": r"Israel|İsrail", "Lübnan": r"Lebanon|Lübnan", "Suriye": r"Syria|Suriye",
       "Suudi Arabistan": r"Saudi Arabia|Suudi Arabistan", "Husiler": r"Houthis?|Husiler\w*",
       "Filistin": r"Palestine|Filistin", "Hamas": "Hamas", "UAEA": "IAEA|UAEA"}
_AKTOR = {k: re.compile(r"\b(?:" + v + r")\b", re.I) for k, v in _EK.items()}


def etiket(b):
    adlar = {ad for _, ad in varliklar(b)}
    adlar.update(k for k, p in _AKTOR.items() if p.search(b))
    return adlar, {k for k, p in _KALIP.items() if p.search(b)}


def kayitlar(con, son, gun):
    alt = son - timedelta(days=gun)
    # Saat dilimi farkları için SQL sınırını geniş tut, kesin karşılaştırmayı UTC ile yap.
    for r in con.execute("""SELECT h.olay_id,h.yayin,h.baslik,h.kaynak,h.link
        FROM haber h JOIN olay o ON o.id=h.olay_id
        WHERE o.birlesti IS NULL AND h.yayin >= ? AND h.yayin < ?
        ORDER BY h.yayin,h.id""", ((alt.date()-timedelta(days=1)).isoformat(),
                                   (son.date()+timedelta(days=2)).isoformat())):
        t = zaman(r[1])
        if t and alt < t <= son and r[2]:
            yield t, dict(id=r[0], yayin=t.isoformat(), baslik=r[2], kaynak=r[3], link=r[4])


def bagla(con, olaylar):
    """Her olaya ilk yayınından önceki 30 günden en çok üç farklı olay ekle."""
    hedef = {}
    for o in olaylar:
        o["gecmis"] = []
        t = zaman(o["ilk_haber"])
        if t:
            hedef[o["id"]] = (t, o)
    if not hedef:
        return
    son = max(t for t, _ in hedef.values())
    gun = (son - min(t for t, _ in hedef.values())).days + 31
    dizin = defaultdict(list)
    for t, h in kayitlar(con, son, gun):
        for anahtar in product(*etiket(h["baslik"])):
            dizin[anahtar].append((t, h))
    for oid, (t, o) in hedef.items():
        aday = {}
        for h in o["kaynaklar"]:
            if zaman(h["yayin"]) != t:
                continue
            for ad, konu in sorted(product(*etiket(h["baslik"]))):
                for once, eski in dizin[ad, konu]:
                    if eski["id"] == oid or not t - timedelta(days=30) <= once < t:
                        continue
                    if eski["id"] not in aday or aday[eski["id"]]["yayin"] < eski["yayin"]:
                        aday[eski["id"]] = dict(eski, aktor=ad, konu=konu,
                                                 dayanak=h["baslik"])
        o["gecmis"] = sorted(aday.values(), key=lambda x: x["yayin"], reverse=True)[:3]


def sorgula(con, terimler, gun=7, son=None):
    if son is None:
        son = zaman(con.execute("""SELECT MAX(h.yayin) FROM haber h JOIN olay o
                     ON h.olay_id=o.id WHERE o.birlesti IS NULL""").fetchone()[0])
    if not son:
        return {"zincir": [], "uyari": "Geçerli yayın tarihi bulunamadı"}
    sinir = son - timedelta(days=gun)
    donemler = [set(), set()]
    toplam = [set(), set()]
    iliskiler = defaultdict(set)
    konular = defaultdict(lambda: [set(), set()])
    zincir = {}
    desenler = [re.compile(r"(?<!\w)" + re.escape(s) + r"(?!\w)", re.I) for s in terimler]
    for t, h in sorted(kayitlar(con, son, 2 * gun), key=lambda r: r[0]):
        i = int(t > sinir)
        toplam[i].add(h["id"])
        adlar, konu = etiket(h["baslik"])
        metin = " ".join([h["baslik"], *sorted(adlar | konu)])
        if not all(p.search(metin) for p in desenler):
            continue
        oid = h["id"]
        donemler[i].add(oid)
        for k in konu:
            konular[k][i].add(oid)
        for cift in combinations(sorted(adlar), 2):
            iliskiler[cift].add(oid)
        zincir[oid] = h
    a, b = map(len, donemler)
    return dict(son=son.isoformat(), donem_gun=gun, onceki=a, son_donem=b, fark=b-a,
                toplam_olay=[len(d) for d in toplam],
                iki_donemde=sorted(donemler[0] & donemler[1]),
                konular={k: [len(x), len(y)] for k, (x, y) in sorted(konular.items())},
                birlikte_anilma=[dict(aktorler=k, olay=len(v)) for k, v in
                                 sorted(iliskiler.items(), key=lambda x: (-len(x[1]), x[0]))],
                zincir=sorted(zincir.values(), key=lambda h: h["yayin"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terimler", nargs="+")
    parser.add_argument("--gun", type=int, default=7)
    parser.add_argument("--son", help="ISO 8601, saat dilimi yoksa UTC")
    parser.add_argument("--db", type=Path, default=Ayarlar().veritabani)
    args = parser.parse_args()
    if not 1 <= args.gun <= 365 or (args.son is not None and not zaman(args.son)):
        parser.error("Dönem 1–365 gün olmalı ve bitiş tarihi geçerli olmalı.")
    with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        print(json.dumps(sorgula(con, args.terimler, args.gun, zaman(args.son)),
                         ensure_ascii=False, indent=2))
