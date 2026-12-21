"""RSS/Atom beslemelerini paralel çeker, haberleri normalleştirir."""
import concurrent.futures as cf
import html
import logging
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import feedparser

from .config import Kaynak
from .gunluk import hata_turu

UA = "Mozilla/5.0 (compatible; DipWatch/0.2; +haber-izleme)"
_ETIKET = re.compile(r"<[^>]+>")
GN_MIN_KELIME = 4
_IZLEME = re.compile(r"^(utm_|at_|(?:fbclid|gclid|cmpid|ocid|msclkid|dclid|igshid|mc_cid|mc_eid)$)", re.I)

# Haber değil: kariyer/hakkımızda/abonelik/ekip gibi kurumsal sayfalar (başlık başıyla eşleşir,
# "jobs at risk..." ya da "AB üyelik müzakereleri" gibi gerçek haberleri yanlışlıkla elemesin diye
# hepsi ^ ile başa sabitlenmiş). TR kaynaklar da olduğu için Türkçe kalıpları da içerir.
_KURUMSAL = re.compile(
    r"^(careers?|jobs) at\b|^about us\b|^contact us\b|^advertise with us\b|"
    r"^subscri(be|ption)s?\b|^newsletter\b|^privacy policy\b|"
    r"^terms (of|and) (service|use)\b|^cookie policy\b|^site ?map\b|"
    r"^meet the team\b|^our team\b|"
    r"^abone ol|^bize ulaşın\b|^hakkımızda\b|^ileti[sş]im$|^gizlilik politikası\b|"
    r"^kullanım şartları\b|^reklam ver|^kariyer(imiz)?\b|^bizi takip edin\b",
    re.IGNORECASE)

# "JEDDAH/RIYADH: ARAB NEWS TEAM" gibi kısa, tamamen büyük harfli künye/dateline başlıkları.
_TUR_CANLI = re.compile(r"-\s*live\b|^live[\s:]", re.IGNORECASE)
_TUR_ANALIZ = re.compile(r"^(explainer|analysis|opinion|editorial)\b[\s:-]", re.IGNORECASE)
_NORM_TEMIZ = re.compile(r"[^a-zçğıöşü0-9 ]+")


def temizle(metin: str, uzunluk: int = 600) -> str:
    metin = html.unescape(_ETIKET.sub(" ", metin or ""))
    return re.sub(r"\s+", " ", metin).strip()[:uzunluk]


def gecersiz_baslik_mi(baslik: str) -> bool:
    """Haber değil: kariyer/hakkımızda/abonelik sayfaları ya da kısa, tamamen büyük harfli künye
    başlıkları ("JEDDAH/RIYADH: ARAB NEWS TEAM" gibi; Google News bu tür kurumsal sayfaları da
    site: sorgusuyla haber zannedip döndürebiliyor)."""
    if _KURUMSAL.search(baslik):
        return True
    harfler = [c for c in baslik if c.isalpha()]
    return bool(harfler) and len(baslik) < 60 and all(c.isupper() for c in harfler)


def baslik_normalle(baslik: str) -> str:
    """Aynı kaynaktan gelen yinelenen haberleri (ör. Google News'in aynı haberi farklı yönlendirme
    kimlikleriyle iki kez döndürmesi) yakalamak için küçük harf + noktalama arındırılmış başlık."""
    t = baslik.replace("İ", "i").lower().replace("ı", "i")
    return re.sub(r"\s+", " ", _NORM_TEMIZ.sub(" ", t)).strip()


def icerik_turu(baslik: str) -> str:
    """Başlık kalıbından içerik türü: 'canli' (live blog), 'analiz' (explainer/analysis/opinion/
    editorial) ya da düz 'haber'. Küme kaymasını önlemek için bu tür başlıklar tek başına yeni bir
    olay açmasın diye cluster.py'de daha gevşek bir eşikle mevcut olaya bağlanmaya çalışılır."""
    b = baslik.strip()
    if _TUR_CANLI.search(b):
        return "canli"
    if _TUR_ANALIZ.match(b):
        return "analiz"
    return "haber"


def link_normalle(link: str) -> str:
    p = urlsplit(link.strip())
    q = [(k, v) for k, v in parse_qsl(p.query) if not _IZLEME.match(k)]
    return urlunsplit((p.scheme, p.netloc.lower(), p.path.rstrip("/"), urlencode(q), ""))


# İşletim sisteminin dilinden bağımsız, RSS'te gözlenen ay adları.
_AYLAR = {}
for _dil in ("January February March April May June July August September October November December",
             "Enero Febrero Marzo Abril Mayo Junio Julio Agosto Septiembre Octubre Noviembre Diciembre"):
    for _no, _ad in enumerate(_dil.lower().split(), 1):
        _AYLAR[_ad] = _AYLAR[_ad[:3]] = _no

_YAZILI_TARIH = re.compile(
    r"(?:[^,]+,\s*)?([a-zA-Z]+)\s+(\d{1,2}),\s+(\d{4})(?:\s+-\s+(\d{1,2}):(\d{2}))?"
)


def kaynak_tarihi(e) -> str | None:
    for alan in ("published", "updated"):
        # FeedParserDict güncelleme alanı yokken yayın alanına geri düşebilir.
        t = dict.get(e, alan + "_parsed")
        try:
            if t:
                tarih = datetime(*t[:6], tzinfo=timezone.utc)
            else:
                m = _YAZILI_TARIH.fullmatch((dict.get(e, alan) or "").strip())
                if not m:
                    continue
                # Saat verilmeyen günler için 00:00, saat dilimi olmayanlar için UTC varsayılır.
                ay, gun, yil, saat, dakika = m.groups()
                tarih = datetime(int(yil), _AYLAR[ay.lower()], int(gun),
                                 int(saat or 0), int(dakika or 0), tzinfo=timezone.utc)
            return tarih.isoformat(timespec="seconds")
        except (ValueError, KeyError, OverflowError):
            continue
    return None


def _indir(url: str, zaman_asimi: int, deneme: int = 2) -> bytes:
    """Bağlantı sıfırlanması gibi geçici hatalarda bir kez daha dener (ör. aa.com.tr)."""
    for i in range(deneme):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=zaman_asimi) as r:
                return r.read(3_000_000)
        except urllib.error.HTTPError:
            raise  # 403/404 tekrar denemekle düzelmez
        except OSError:
            if i == deneme - 1:
                raise
            time.sleep(2)


def cek(k: Kaynak, zaman_asimi: int = 20):
    """(kaynak, haberler, hata) döndürür."""
    sonuc = _besleme_cek(k, k.url, zaman_asimi)
    if k.yontem != "rss" or not k.yedek_rss or sonuc[1]:
        return sonuc
    neden = sonuc[2] or "boş"
    logging.getLogger("dipwatch.rss").warning("%s: ana RSS %s, yedek deneniyor", k.ad, neden)
    _, haberler, hata = _besleme_cek(k, k.yedek_rss, zaman_asimi)
    if not haberler and (hata or sonuc[2]):
        return k, [], f"ana: {neden}, yedek: {hata or 'boş'}"
    for h in haberler:
        h["yedek_rss"] = True
    return k, haberler, None


def _besleme_cek(k, url, zaman_asimi):
    try:
        f = feedparser.parse(_indir(url, zaman_asimi))
        if not f.entries and f.bozo:
            return k, [], f"ayrıştırılamadı: {hata_turu(f.bozo_exception)}"
    except Exception as ex:  # ağ, 403, zaman aşımı...
        if isinstance(ex, urllib.error.HTTPError):
            ex.close()
        return k, [], hata_turu(ex)

    haric_desen = re.compile("|".join(k.haric), re.IGNORECASE) if k.haric else None
    simdi = datetime.now(timezone.utc)
    sinir = simdi - timedelta(days=k.en_eski_gun) if k.en_eski_gun else None
    haberler = []
    for e in f.entries:
        link, baslik = e.get("link"), temizle(e.get("title", ""), 300)
        if not link or not baslik:
            continue
        kaynak_adi = k.ad
        if k.yontem == "google_news":
            # Google News başlıkları "Başlık - Yayın" biçiminde gelir
            kaynak = e.get("source") or {}
            if k.yayinci_alan:
                try:
                    alan = urlsplit(kaynak.get("href") or "").hostname
                except ValueError:
                    continue
                if alan != k.yayinci_alan:
                    continue
            yayin = kaynak.get("title")
            # etiket sayfalarında ek iki kez gelebilir: "decentralization - Daily Sabah - Daily Sabah"
            # başlıksız sayfalar yalnızca "- Yayın" olarak gelir; baştaki boşluk onu da yakalar
            baslik = " " + baslik
            while yayin and baslik.endswith(" - " + yayin):
                baslik = baslik[: -len(yayin) - 3]
            baslik = baslik.strip()
            # site: sorgusu yazar, etiket ve bölüm sayfalarını da döndürür ("Energy", "Haaretz Cartoon")
            if len(baslik.split()) < GN_MIN_KELIME:
                continue
            ozet = ""  # GN açıklaması yalnızca başlığın tekrarı
        else:
            ozet = temizle(e.get("summary", ""))
        if k.ad == "Reuters" and re.search(r"\|\s*Stock Price & Latest News\s*$", baslik, re.I):
            continue
        if gecersiz_baslik_mi(baslik) or (haric_desen and haric_desen.search(baslik)):
            continue
        tarih = kaynak_tarihi(e)
        if sinir and (not tarih or not sinir <= datetime.fromisoformat(tarih) <= simdi):
            continue
        haberler.append(dict(link=link_normalle(link), kaynak=kaynak_adi, bolge=k.bolge,
                             dil=k.dil, tur=k.tur, baslik=baslik, ozet=ozet, kaynak_tarihi=tarih,
                             yayin=tarih or datetime.now(timezone.utc).isoformat(timespec="seconds"),
                             baslik_norm=baslik_normalle(baslik), icerik_turu=icerik_turu(baslik)))
    return k, haberler, None


def hepsini_cek(kaynaklar, paralel=16, zaman_asimi=20):
    with cf.ThreadPoolExecutor(paralel) as ex:
        return list(ex.map(lambda k: cek(k, zaman_asimi), kaynaklar))
