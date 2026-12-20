"""Kaynak içi tekrarları ayıkla, yayıncılar arası atıfları koru."""
import re
import unicodedata
from collections import Counter
from urllib.parse import urlsplit


_MAKALE = {
    "www.dw.com": re.compile(r"/([a-z-]+)/.+/(a-\d+)$"),
    "www.thehindu.com": re.compile(r"/(news)/.+/(article\d+)\.ece$"),
    "www.scmp.com": re.compile(r"/(news)/.+/article/(\d+)/.*"),
    "www.trthaber.com": re.compile(r"/(haber)/.+-(\d+)\.html$"),
}
_ETIKET = re.compile(r"^(?:breaking news|breaking|son dakika)\s*[:|–—-]\s*", re.I)


def baslik_anahtari(baslik):
    # Sayıların işaretlerini, ayraçlarını ve farklı alfabeleri koru.
    s = unicodedata.normalize("NFC", baslik).replace("İ", "i").casefold()
    s = re.sub(r"(?<!\w)([+−-])(?=\d)", lambda m: " artı " if m[1] == "+" else " eksi ", s)
    s = re.sub(r"(?<!\d)[^\w\s]|[^\w\s](?!\d)", " ", s)
    return " ".join(s.split())


def _makale(h):
    try:
        url = urlsplit(h["link"])
    except ValueError:
        return None
    desen = _MAKALE.get(url.hostname)
    if desen and (m := desen.fullmatch(url.path)):
        return (h["kaynak"], url.hostname, *m.groups())
    return None


def _baslik(h):
    metin = h["baslik"].strip()
    sade = _ETIKET.sub("", metin)
    if len(sade.split()) >= 6:
        metin = sade
    anahtar = baslik_anahtari(metin)
    return (h["kaynak"], anahtar) if anahtar else None


class Ayiklayici:
    def __init__(self, con, sinir):
        self.con = con
        self.sinir = sinir
        self.linkler = set()
        self.basliklar = set()
        self.makaleler = set()
        self.sayilar = Counter()
        self.hazir = False

    def _kaydet(self, baslik, makale):
        if baslik:
            self.basliklar.add(baslik)
        if makale:
            self.makaleler.add(makale)

    def kabul(self, h):
        link = h["link"]
        if link in self.linkler or self.con.execute(
                "SELECT 1 FROM haber WHERE link=?", (link,)).fetchone():
            self.sayilar["link"] += 1
            return False
        self.linkler.add(link)
        # Sadece bilinen bağlantılar geldiyse arşivi okumaya gerek yok.
        if not self.hazir:
            for r in self.con.execute(
                    "SELECT kaynak, link, baslik FROM haber WHERE yayin >= ?", (self.sinir,)):
                self._kaydet(_baslik(r), _makale(r))
            self.hazir = True
        makale = _makale(h)
        if makale and makale in self.makaleler:
            self.sayilar["makale"] += 1
            return False
        baslik = _baslik(h)
        if baslik and baslik in self.basliklar:
            self.sayilar["baslik"] += 1
            return False
        self._kaydet(baslik, makale)
        return True
