"""Olay düzeyinde kaynak çeşitliliği ve inceleme sinyalleri."""
import re
from collections import defaultdict
from datetime import datetime, timezone
from urllib.parse import urlsplit

from .tekrar import baslik_anahtari
from .zaman_konum import zaman, konum, kaza_etiketleri


def yayinci(ad):
    ad = " ".join((ad or "").split()).casefold()
    for grup in ("bbc", "dw", "trt haber", "euronews", "anadolu ajansı"):
        if ad.startswith(grup + " "):
            return grup
    return ad


def izlenebilirlik(h):
    try:
        url = urlsplit(h.get("link") or "")
        adres = url.scheme in ("http", "https") and bool(url.hostname)
    except ValueError:
        adres = False
    try:
        datetime.fromisoformat(h.get("yayin") or "")
        tarih = True
    except ValueError:
        tarih = False
    return 25 * sum((adres, tarih, bool(yayinci(h.get("kaynak"))),
                     bool((h.get("baslik") or "").strip())))


_AJANSLAR = {
    "reuters": r"Reuters",
    "associated press": r"Associated Press|AP",
    "afp": r"AFP|Agence France.Presse",
    "anadolu ajansı": r"Anadolu Ajansı|Anadolu Agency|AA",
}
_ATIF = {ad: re.compile(
    rf"(?:\baccording to (?:the )?|\bvia |\bkaynak:\s*|\()(?:{desen})\b"
    rf"|\b(?:{desen})(?:['’](?:ye|ya|nin|nın|ın|in) göre| reports?\b| reported\b|['’](?:nin|nın|ın|in) haberine)",
    re.I) for ad, desen in _AJANSLAR.items()}

_SAYI = re.compile(r"(?<![\w.,])(\d{1,6})\s+(?:people |kişi )?(killed|dead|injured|wounded|öldü|yaralandı|ölü|yaralı|hayatını kaybetti)\b", re.I)
_TUTUM = re.compile(r"\b(confirms?|confirmed|denies|denied|doğruladı|yalanladı|reddetti)\b", re.I)


def _iddialar(baslik):
    for m in _SAYI.finditer(baslik):
        tur = "yaralı" if m[2].lower() in ("injured", "wounded", "yaralı", "yaralandı") else "ölü"
        alt = re.search(r"\b(at least|more than|over|en az)\s*$", baslik[:m.start()], re.I)
        sayi = int(m[1])
        if alt and alt[1].lower() in ("over", "more than"):
            sayi += 1
        yield tur, (sayi, None if alt else sayi), baslik[:m.start()] + " " + baslik[m.end():]
    m = _TUTUM.search(baslik)
    if m and not re.search(r"\b(?:not|never|cannot)\b", baslik, re.I):
        yield "tutum", m[1].lower().startswith(("confirm", "doğrula")), _TUTUM.sub(" ", baslik)


def _uyusmaz(a, b):
    if isinstance(a, bool):
        return a != b
    return (a[1] is not None and a[1] < b[0]) or (b[1] is not None and b[1] < a[0])


def _guncelleme(haberler, j, i, tur, onceki, deger):
    if tur == "tutum" or onceki[1] is None or deger[0] <= onceki[1]:
        return None
    bas = zaman(haberler[j].get("yayin"))
    son = zaman(haberler[i].get("yayin"))
    if not bas or not son or not bas < son:
        return None
    ortak = set(konum(haberler[j]["baslik"])["ulkeler"]) & set(konum(haberler[i]["baslik"])["ulkeler"])
    for k, h in enumerate(haberler):
        t = zaman(h.get("yayin"))
        b = h.get("baslik") or ""
        if not t or not bas < t <= son:
            continue
        if k != i and not ortak.intersection(konum(b)["ulkeler"]):
            continue
        if re.search(r"\b(?:rises? to|rose to|yükseldi|çıktı)\b", b, re.I) and any(
                tip == tur and sayi[0] == deger[0] for tip, sayi, _ in _iddialar(b)):
            return k
    return None


def degerlendir(haberler):
    # Ortak yayıncı, açık ajans atfı veya aynı metinle bağlı kayıtlar tek gruptur.
    gruplar = {}
    nedenler = set()
    iddialar = defaultdict(list)
    uyarilar = []
    guncellemeler = []
    sira = sorted(range(len(haberler)), key=lambda n: zaman(haberler[n].get("yayin")) or
                  datetime.max.replace(tzinfo=timezone.utc))
    for i in sira:
        h = haberler[i]
        ad = yayinci(h.get("kaynak"))
        if not ad:
            continue
        baslik = h.get("baslik") or ""
        ozet = h.get("ozet") or ""
        anahtarlar = {("yayıncı", ad)}
        for ajans, desen in _ATIF.items():
            if desen.search(baslik + " " + ozet):
                anahtarlar.add(("yayıncı", ajans))
                nedenler.add("ajans atfı")
        for tur, metin, alt in (("başlık", baslik, 6), ("özet", ozet, 15)):
            sade = baslik_anahtari(metin)
            if len(sade.split()) >= alt:
                anahtarlar.add((tur, sade))
        baglar = {gruplar[k] for k in anahtarlar if k in gruplar}
        nedenler.update(k[0] for k in anahtarlar if k in gruplar)
        grup = min(baglar, default=i)
        if len(baglar) > 1:
            for k, eski in gruplar.items():
                if eski in baglar:
                    gruplar[k] = grup
        for k in anahtarlar:
            gruplar[k] = grup
        for tur, deger, konu in _iddialar(baslik):
            kelime = {w for w in baslik_anahtari(konu).split() if len(w) >= 4}
            for j, onceki, diger in iddialar[tur]:
                if (i != j and _uyusmaz(deger, onceki) and len(kelime & diger) >= 2
                        and len(kelime & diger) >= 0.5 * len(kelime | diger)):
                    a = kaza_etiketleri(haberler[j]["baslik"])
                    b = kaza_etiketleri(baslik)
                    if any(t == u and x != y for t, x in a for u, y in b):
                        uyarilar.append({"tur": "farklı kaza", "kaynak_indeksleri": [j, i]})
                        break
                    kanit = _guncelleme(haberler, j, i, tur, onceki, deger)
                    if kanit is not None:
                        guncellemeler.append({"tur": tur, "kaynak_indeksleri": [j, i], "kanit": kanit})
                    else:
                        uyarilar.append({"tur": tur, "kaynak_indeksleri": [j, i]})
                    break
            iddialar[tur].append((i, deger, kelime))
    n = len(set(gruplar.values()))
    durum = ("İnceleme gerekli" if uyarilar else "Kaynak belirsiz" if not n else
             "Tek kaynak grubu" if n == 1 else "İki kaynak grubu" if n == 2 else
             "En az üç kaynak grubu")
    if guncellemeler and not uyarilar:
        durum += " · Olası güncelleme"
    return {"durum": durum, "grup_sayisi": n, "tek_kaynak": n == 1,
            "olasi_guncellemeler": guncellemeler, "baglantilar": sorted(nedenler), "olasi_celiskiler": uyarilar}


def kaynak_profilleri(olaylar):
    """Dışa aktarılan dönemde başka bir kaynak grubunun da yer verdiği olayların payı."""
    sayac = defaultdict(lambda: [0, 0])
    for olay in olaylar:
        d = olay["dogrulama"]
        for ad in {yayinci(h["kaynak"]) for h in olay["kaynaklar"]} - {""}:
            sayac[ad][0] += 1
            if d["grup_sayisi"] > 1 and not d["olasi_celiskiler"]:
                sayac[ad][1] += 1
    return {ad: {"olay": n, "ortak_olay": k,
                 "ortak_yayin_puani": round(100 * k / n, 1) if n >= 10 else None}
            for ad, (n, k) in sorted(sayac.items())}
