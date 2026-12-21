"""Başlıklardan açıklanabilir gündem sıralaması. Modelin önem alanını değiştirmez."""
import re
from datetime import timedelta

from .dogrulama import degerlendir
from .zaman_konum import zaman


def desen(s):
    return re.compile(r"\b(?:" + s + r")\b", re.I)


_KONU = {
    "diplomatik": desen(r"diploma(?:si|tik|cy|tic)|summit|zirve\w*|müzakere\w*|negotiations?|peace talks|antlaşma\w*|treaty|ateşkes\w*|ceasefire|sanctions?|yaptırım\w*"),
    "askeri": desen(r"arms sales?|arms exports?|silah satışı|hypersonic|hipersonik|military|asker[iî]|ordu|army|missiles?|füze\w*|air[ -]?strikes?|hava saldırı\w*|invasion|işgal\w*|war|savaş\w*|NATO|troops|drone strikes?"),
    "ekonomik": desen(r"econom\w*|ekonomi\w*|tariffs?|gümrük\w*|inflation|enflasyon\w*|central bank|merkez bankası|oil prices?|petrol fiyat\w*|sanctions?|yaptırım\w*|interest rates?|faiz\w*"),
}
_TR = desen(r"Türkiye|Turkiye|Turkey|Turkish|Türk|Ankara|Erdoğan|Erdogan|TBMM|TSK|TCMB")
_ETKI = desen(r"arms sales?|silah satışı|military base|askeri üs|ballistic missiles?|balistik füze|hypersonic|hipersonik|NATO|UN Security Council|BM Güvenlik Konseyi|border\w*|sınır\w*|Strait of Hormuz|Hürmüz|Black Sea|Karadeniz|nuclear|nükleer|ceasefire|ateşkes\w*|sanctions?|yaptırım\w*")
_ACIL = desen(r"missile attacks?|missile strikes?|ballistic missile launch|cross-border attack|nuclear strike|balistik füze fırlatıldı|air[ -]?strikes?|invasion|declares war|ceasefire collapses|füze saldırı\w*|hava saldırı\w*|işgal başladı|savaş ilan etti|ateşkes bozuldu")
_BELIRSIZ = desen(r"could|may|might|would|if|denies|denied|no|not|fears?|threatens?|planned|possible|olası|iddia\w*|yalanla\w*|tehdit\w*|olabilir|planlı\w*|önledi|önlendi")
_RUTIN = desen(r"daily briefing|morning briefing|weekend edition|photos of the day|day in pictures|günün fotoğrafları|günün özeti|gazete manşetleri")


def hesapla(haberler, durum, model, simdi):
    konular, acil = set(), []
    tr = etki = False
    rutin = bool(haberler)
    for h in haberler:
        b = h.get("baslik") or ""
        if _RUTIN.search(b):
            continue
        rutin = False
        konular.update(k for k, p in _KONU.items() if p.search(b))
        tr |= bool(_TR.search(b))
        etki |= bool(_ETKI.search(b))
        t = zaman(h.get("yayin"))
        if (t and timedelta() <= simdi - t <= timedelta(hours=6)
                and h.get("icerik_turu", "haber") == "haber"
                and _ACIL.search(b) and not _BELIRSIZ.search(b) and "?" not in b):
            acil.append(h)
    grup = durum["grup_sayisi"]
    risk = bool(durum["olasi_celiskiler"])
    kritik = (not risk and grup >= 2 and len(acil) >= 2
              and degerlendir(acil)["grup_sayisi"] >= 2)
    neden = {"taban": 1}
    if konular:
        neden["konu"] = 1
    if etki:
        neden["jeopolitik"] = 1
    if tr and konular:
        neden["Türkiye"] = 1
    if grup >= 2 and konular:
        neden["çeşitlilik"] = 1
    if model:
        neden["model"] = max(0, min(5, model) - sum(neden.values()))
    tekrar = rutin or (len(haberler) > 1 and grup == 1 and "başlık" in durum["baglantilar"])
    puan = min(5, sum(neden.values()))
    if tekrar and not kritik:
        puan = max(1, puan - 1)
    if risk:
        puan = min(puan, 3)
    if kritik:
        puan = 5
    neden["düzeltme"] = puan - sum(neden.values())
    return {"puan": puan, "kritik_aday": kritik, "konular": sorted(konular),
            "turkiye": tr, "tekrar_rutin": tekrar, "katkilar": neden, "inceleme": risk}
