"""Başlıktaki yer adları ve yayın zamanları. Olayın gerçekleşme anı bilinmeyebilir."""
import re
from datetime import datetime, timedelta, timezone

_ILLER = """Adana Adıyaman Afyonkarahisar Ağrı Amasya Ankara Antalya Artvin Aydın Balıkesir
Bilecik Bingöl Bitlis Bolu Burdur Bursa Çanakkale Çankırı Çorum Denizli Diyarbakır Edirne
Elazığ Erzincan Erzurum Eskişehir Gaziantep Giresun Gümüşhane Hakkari Hatay Isparta Mersin
İstanbul İzmir Kars Kastamonu Kayseri Kırklareli Kırşehir Kocaeli Konya Kütahya Malatya
Manisa Kahramanmaraş Mardin Muğla Muş Nevşehir Niğde Ordu Rize Sakarya Samsun Siirt Sinop
Sivas Tekirdağ Tokat Trabzon Tunceli Şanlıurfa Uşak Van Yozgat Zonguldak Aksaray Bayburt
Karaman Kırıkkale Batman Şırnak Bartın Ardahan Iğdır Yalova Karabük Kilis Osmaniye Düzce""".split()
_YER = {il: (il, "Türkiye") for il in _ILLER}
_YER.update({"Istanbul": ("İstanbul", "Türkiye"), "Izmir": ("İzmir", "Türkiye"),
             "Riyadh": ("Riyad", "Suudi Arabistan"), "Riyad": ("Riyad", "Suudi Arabistan"),
             "Djibouti": (None, "Cibuti"), "Cibuti": (None, "Cibuti"),
             "Saudi Arabia": (None, "Suudi Arabistan"), "Suudi Arabistan": (None, "Suudi Arabistan"),
             "Turkey": (None, "Türkiye"), "Türkiye": (None, "Türkiye")})
_AD = re.compile(r"\b(?:" + "|".join(_YER) + r")\b")
_KAZA = re.compile(r"\b(?:kaza(?:sı|da|sında)?|çarptı|crash|collision|accident|çukura düştü)\b", re.I)


def konum(baslik):
    sehirler, ulkeler = set(), set()
    for m in _AD.finditer(baslik):
        ad = m[0]
        if ad in {"Van", "Ağrı", "Ordu", "Batman", "Tokat", "Aydın"} and not (
                re.match(r"['’][dt][ae]\b", baslik[m.end():], re.I)
                or baslik[:m.start()].lower().endswith("in ")):
            continue
        sehir, ulke = _YER[ad]
        if sehir:
            sehirler.add(sehir)
        ulkeler.add(ulke)
    return {"sehirler": sorted(sehirler), "ulkeler": sorted(ulkeler)}


def kaza_etiketleri(baslik):
    sonuc = set()
    if _KAZA.search(baslik):
        yer = konum(baslik)
        for alan, adlar in yer.items():
            if len(adlar) == 1:
                sonuc.add(("kaza_" + alan, adlar[0]))
        if re.search(r"çukura düştü", baslik, re.I):
            sonuc.add(("kaza_biçimi", "çukur"))
        if re.search(r"duvar(?:a|ına) çarptı", baslik, re.I):
            sonuc.add(("kaza_biçimi", "duvar"))
    return sonuc


def zaman(deger):
    try:
        t = datetime.fromisoformat(deger)
        return t.astimezone(timezone.utc) if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None


def kronoloji(haberler, simdi, saat=72):
    satirlar = []
    for i, h in enumerate(haberler):
        t = zaman(h.get("yayin"))
        ek = zaman(h.get("eklenme"))
        satirlar.append({"kaynak_indeksi": i, "yayin": t.isoformat() if t else None,
                         "eski": simdi - t > timedelta(hours=saat) if t else None,
                         "gec_alindi": ek - t > timedelta(hours=saat) if ek and t else None,
                         **konum(h.get("baslik") or "")})
    return sorted(satirlar, key=lambda r: r["yayin"] or "Z")
