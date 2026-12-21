"""İki 24 saatlik dönemde başlıklardaki stratejik göstergeler."""
import argparse
import json
import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timedelta, timezone
from itertools import combinations
from pathlib import Path

from . import dogrulama, hafiza
from .config import Ayarlar
from .zaman_konum import zaman


def _kalip(s):
    return re.compile(r"\b(?:" + s + r")\b", re.I)


_G = _kalip(r"(?:imposes?|imposed|new|tightens?|expands?) (?:\w+ ){0,2}sanctions|yeni yaptırım\w*|yaptırım uyguladı|expels?|expelled|recalls? ambassador|cuts ties|missile strikes?|air[ -]?strikes?|füze saldırı\w*|hava saldırı\w*|ceasefire collapses|ateşkes bozuldu|threatens? (?:war|retaliation|military action)|askeri tehdit")
_D = _kalip(r"peace talks|negotiations?|müzakere\w*|diplomatic talks|barış görüşme\w*|ceasefire agreement|agree to ceasefire|ateşkes anlaşma\w*|normalization|normalleşme\w*")
_K = _kalip(r"(?:lifts?|paused|suspends?) (?:\w+ ){0,2}sanctions|yaptırımlar kaldırıldı|sanctions? (?:waiver|relief)|(?:waives?|waiver of) (?:\w+ ){0,3}sanctions?|yaptırım muafiyeti")
_F = _kalip(r"trade deal|investment agreement|cooperation agreement|ticaret anlaşma\w*|yatırım anlaşma\w*|iş birliği anlaşma\w*")
_R = _kalip(r"tariffs?|embargo|ambargo\w*|supply disruption|arz kesintisi")
_SUPHE = _kalip(r"denies|denied|not|no|may|possible|weigh|assess|on hold|unlikely|might|could|if|would|rejects?|fails?|collapse|reddetti|yalanla\w*|olası|iddia\w*|olabilir|başarısız|iptal\w*")
_TR = _kalip(r"Türkiye|Turkiye|Turkey|Turkish|Ankara|Türk|Erdoğan|Erdogan|TBMM")
_ULKE = {"Türkiye", "ABD", "İran", "Rusya", "Çin", "Ukrayna", "Güney Kore",
         "İsrail", "Filistin", "Suudi Arabistan", "Suriye", "Lübnan"}
_ALAN = ("Gerilim", "Diyalog", "Türkiye risk adayı", "Türkiye fırsat adayı", "Belirsiz", "Yaptırım gevşemesi")


def sinyal(b):
    adlar, _ = hafiza.etiket(b)
    ulkeler = adlar & _ULKE
    tr = bool(_TR.search(b))
    if tr:
        ulkeler.add("Türkiye")
    etiket = set()
    d = _D.search(b)
    if _K.search(b):
        etiket.add(_ALAN[5])
    g = _G.search(_K.sub("", b))
    if g:
        etiket.add(_ALAN[0])
    if d:
        etiket.add(_ALAN[1])
    if tr and (g or _R.search(b)):
        etiket.add(_ALAN[2])
    if tr and (d or _F.search(b)):
        etiket.add(_ALAN[3])
    if (etiket or re.search(r"\b(?:sanctions?|yaptırım\w*)\b", b, re.I)) and ("?" in b or _SUPHE.search(b)):
        etiket = {_ALAN[4]}
    return etiket, sorted(ulkeler)


def _oran(kumeler, taban):
    adet = list(map(len, kumeler))
    pay = [round(100 * a / n, 2) if n else None for a, n in zip(adet, taban)]
    fark = None if None in pay else round(pay[1] - pay[0], 2)
    return dict(adet=adet, yuzde=pay, puan_farki=fark)


def incele(con, son):
    ara = son - timedelta(days=1)
    toplam = [set(), set()]
    alan = {k: [set(), set()] for k in _ALAN}
    cift = defaultdict(lambda: [set(), set()])
    baglam = defaultdict(lambda: defaultdict(lambda: [set(), set()]))
    kanit = defaultdict(list)
    guncel = defaultdict(list)
    for t, h in sorted(hafiza.kayitlar(con, son, 2), key=lambda x: x[0]):
        i, oid = int(t > ara), h["id"]
        toplam[i].add(oid)
        etiket, ulkeler = sinyal(h["baslik"])
        for ikili in combinations(ulkeler, 2):
            cift[ikili][i].add(oid)
            for k in sorted(etiket):
                baglam[ikili][k][i].add(oid)
        if i:
            guncel[oid].append(h)
        for k in sorted(etiket):
            alan[k][i].add(oid)
            if i:
                kanit[k, oid].append(h)
    taban = list(map(len, toplam))
    deliller = []
    for (k, oid), haberler in kanit.items():
        d = dogrulama.degerlendir(haberler)
        risk = bool(dogrulama.degerlendir(guncel[oid])["olasi_celiskiler"])
        deliller.append(dict(alan=k, olay=oid, grup=d["grup_sayisi"], inceleme=risk,
                             haberler=haberler))
    deliller.sort(key=lambda r: r["haberler"][-1]["yayin"], reverse=True)
    return dict(son=son.isoformat(), ara=ara.isoformat(), baslangic=(ara-timedelta(days=1)).isoformat(),
                toplam=taban, gostergeler={k: _oran(v, taban) for k, v in alan.items()},
                ulke_ciftleri=[dict(ulkeler=k, **_oran(v, taban),
                                   baglam={ad: list(map(len, sets)) for ad, sets in baglam[k].items()}) for k, v in
                               sorted(cift.items(), key=lambda x: (-len(x[1][1]), x[0]))],
                kanit=deliller)


def _metin(s):
    return re.sub(r"([\\\x60*_{}\[\]()<>|!#])", r"\\\1", " ".join((s or "").split()))


def markdown(r):
    satir = ["# DipWatch günlük stratejik değerlendirme", "",
             f"UTC dönem sınırları · {r['baslangic']} → {r['ara']} → {r['son']}", "",
             f"Önceki ve son 24 saatte {r['toplam'][0]} ve {r['toplam'][1]} farklı olay yer aldı.",
             "Başlıklardaki ifadeler ölçülür. Haber yoğunluğu ve kaynak kapsamı sonucu etkiler.",
             "Türkiye için adaylar inceleme gerektirir. Birlikte anılma ilişki yönünü göstermez.",
             "Her olay bir göstergede dönem başına bir kez sayılır. Kategoriler örtüşebilir.", ""]
    for baslik, veriler in [("Göstergeler", r["gostergeler"].items()),
                            ("Birlikte anılan ülkeler", [(" – ".join(x["ulkeler"]), x)
                                                       for x in r["ulke_ciftleri"][:10]])]:
        satir += ["## " + baslik, "", "| Alan | Önceki | Son | Pay farkı (puan) |",
                  "|---|---:|---:|---:|"]
        for k, d in veriler:
            deger = [f"{a} (%{p:.2f})" if p is not None else "Veri yok"
                     for a, p in zip(d["adet"], d["yuzde"])]
            fark = d["puan_farki"]
            delta = f"{fark:+.2f}" if fark is not None else "—"
            satir.append(f"| {k} | {deger[0]} | {deger[1]} | {delta} |")
        satir.append("")
    for k in _ALAN:
        satir += ["## " + k, ""]
        liste = [x for x in r["kanit"] if x["alan"] == k]
        if not liste:
            satir.append("Bu dönemde eşleşme yok.")
        for x in liste[:5]:
            h = x["haberler"][-1]
            uyari = " · olası çelişki" if x["inceleme"] else ""
            satir.append(f"- Olay {x['olay']} · {x['grup']} kaynak grubu{uyari} · "
                         f"{_metin(h['kaynak'])} · {_metin(h['baslik'])}")
        satir.append("")
    satir.append("Her başlık altında en yeni beş örnek gösterilir. Güncel gösterge kaynakları strateji.json içindedir.")
    return "\n".join(satir) + "\n"


def yaz(con, klasor, son):
    r = incele(con, son)
    (klasor / "strateji.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf8")
    (klasor / "strateji.md").write_text(markdown(r), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Ayarlar().veritabani)
    parser.add_argument("--son", help="ISO 8601, varsayılan şu an")
    args = parser.parse_args()
    son = zaman(args.son) if args.son is not None else datetime.now(timezone.utc)
    if not son:
        parser.error("Geçerli bir ISO 8601 tarihi gerekli")
    with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        print(markdown(incele(con, son)))
