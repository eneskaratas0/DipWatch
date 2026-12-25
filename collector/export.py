"""Olayları 3. adımdaki site için JSON'a ve okunabilir bir Markdown özetine yazar."""
import base64
import json
import re
from datetime import datetime, timedelta, timezone

from . import bolge, dogrulama, zaman_konum, oncelik, hafiza, strateji

try:
    import numpy as np
except ImportError:
    np = None

# Başlık olarak seçilmesin: bunlar olaya bağlı kalır (ve tür etiketi taşır) ama kalıp/özet niteliğinde,
# gerçek gelişmeyi anlatmaz (bkz. fetch.icerik_turu).
_TUR_CANLI = re.compile(r"-\s*live\b|^live[\s:]", re.IGNORECASE)
_TUR_ANALIZ = re.compile(r"^(explainer|analysis|opinion|editorial)\b[\s:-]", re.IGNORECASE)


def _duz_haber(h) -> bool:
    b = h["baslik"].strip()
    return not (_TUR_CANLI.search(b) or _TUR_ANALIZ.match(b))


def _baslik_sec(haberler):
    """Claude özeti yoksa: kümenin merkez (gömme) vektörüne en yakın başlık seçilir -- "Explainer",
    "... - live", "analysis" gibi kalıp başlıklar elenerek. Vektör yoksa (fastembed hiç çalışmadıysa)
    en son Türkçe başlığa, o da yoksa ilk haberin başlığına düşülür. Eşitlikte/yakınlıkta Türkçe tercih edilir."""
    adaylar = [h for h in haberler if _duz_haber(h)] or list(haberler)
    vektorlu = [h for h in adaylar if h.get("vektor")] if np is not None else []
    if len(vektorlu) >= 2:
        vs = np.stack([np.frombuffer(h["vektor"], dtype=np.float32) for h in vektorlu])
        merkez = vs.mean(axis=0)
        benzerlik = vs @ merkez
        en_yuksek = benzerlik.max()
        en_yakinlar = [h for h, b in zip(vektorlu, benzerlik) if b >= en_yuksek - 1e-4]
        turkce = [h for h in en_yakinlar if h["dil"] == "tr"]
        return (turkce or en_yakinlar)[0]["baslik"]
    turkce = [h for h in adaylar if h["dil"] == "tr"]
    return turkce[-1]["baslik"] if turkce else adaylar[0]["baslik"]


def anlam_ozeti(haberler, model):
    """Olay merkezini işaretli 8 bit ile sakla. Ham haber vektörleri dışarı çıkmaz."""
    if not model or np is None:
        return None
    ham = [h["vektor"] for h in haberler if h.get("vektor")]
    if not ham or len({len(v) for v in ham}) != 1 or len(ham[0]) % 4:
        return None
    matris = np.stack([np.frombuffer(v, dtype=np.float32) for v in ham])
    if not np.isfinite(matris).all():
        return None
    merkez = matris.mean(axis=0, dtype=np.float64)
    tepe = np.abs(merkez).max()
    if tepe < 1e-9:
        return None
    kod = np.rint(merkez / tepe * 127).astype(np.int8)
    return {"model": model, "kod": base64.b64encode(kod.tobytes()).decode("ascii")}


def olaylari_getir(con, saat: int, model=None, *, simdi=None, haric=()):
    simdi = simdi or datetime.now(timezone.utc)
    sinir = (simdi - timedelta(hours=saat)).isoformat()
    sonuc = []
    for o in con.execute(
            """SELECT * FROM olay WHERE birlesti IS NULL AND haber_sayisi > 0 AND guncelleme >= ?
               ORDER BY COALESCE(onem, 0) DESC, kaynak_sayisi DESC, guncelleme DESC""", (sinir,)):
        if o["id"] in haric:
            continue
        haberler = [dict(r) for r in con.execute(
            """SELECT kaynak, bolge, dil, baslik, ozet, link, yayin, eklenme, icerik_turu, vektor
               FROM haber WHERE olay_id=? ORDER BY yayin, id""", (o["id"],))]
        durum = dogrulama.degerlendir(haberler)
        anlam = anlam_ozeti(haberler, model)
        sonuc.append({
            "id": o["id"],
            **({"anlam": anlam} if anlam else {}),
            "baslik": o["tr_baslik"] or _baslik_sec(haberler),
            "ozet": o["tr_ozet"],
            "turkce_ozet_var": bool(o["tr_ozet"]),
            "makine_cevirisi": o["ozet_turu"] == "ceviri",  # LLM özeti değil, temsilci haberin çevirisi
            "bolge": o["bolge"] or bolge.tahmin_et(haberler),
            "ulkeler": json.loads(o["ulkeler"]) if o["ulkeler"] else [],
            "etiketler": json.loads(o["etiketler"]) if o["etiketler"] else [],
            "onem": o["onem"],
            "ilk_haber": o["olusma"], "son_haber": o["guncelleme"],
            "kaynak_sayisi": o["kaynak_sayisi"],
            "kronoloji": zaman_konum.kronoloji(haberler, simdi),
            "dogrulama": durum,
            "oncelik": oncelik.hesapla(haberler, durum, o["onem"], simdi),
            "kaynaklar": [{"yayinci": dogrulama.yayinci(h["kaynak"]),
                           "izlenebilirlik": dogrulama.izlenebilirlik(h),
                           "kaynak": h["kaynak"], "baslik": h["baslik"], "link": h["link"],
                           "dil": h["dil"], "yayin": h["yayin"], "tur": h["icerik_turu"]} for h in haberler],
        })
    sonuc.sort(key=lambda o: (o["oncelik"]["kritik_aday"], o["oncelik"]["puan"]), reverse=True)
    return sonuc


def yaz(con, ayar):
    an = datetime.now(timezone.utc)
    model = getattr(ayar, "gomme_modeli", None)
    olaylar = olaylari_getir(con, ayar.export_saat, model, simdi=an)
    # Ana akışın süresini değiştirmeden yedi takvim gününün kalanını tamamla.
    ek = olaylari_getir(con, 168, model, simdi=an, haric={o["id"] for o in olaylar}) if ayar.export_saat < 168 else []
    for o in ek:
        o["kaynaklar"] = o["kaynaklar"][-1:]
        o.pop("kronoloji", None)
        o.pop("dogrulama", None)
    hafiza.bagla(con, olaylar)
    ayar.cikti_klasoru.mkdir(parents=True, exist_ok=True)
    simdi = an.isoformat(timespec="seconds")
    (ayar.cikti_klasoru / "events.json").write_text(
        json.dumps({"olusturulma": simdi, "olaylar": olaylar, "brifing_ek": ek,
                    "kaynak_profilleri": dogrulama.kaynak_profilleri(olaylar)}, ensure_ascii=False, indent=1),
        encoding="utf-8")

    md = [f"# DipWatch: son {ayar.export_saat} saat", f"_Güncelleme: {simdi} UTC_", ""]
    for o in olaylar:
        if o["kaynak_sayisi"] < 2 and not o["ozet"]:
            continue  # tek kaynaklı, özetsiz olaylar yalnızca JSON'da
        yildiz = "★" * (o["onem"] or 0)
        md.append(f"## {o['baslik']} {yildiz}".rstrip())
        md.append(f"*{o['bolge']} · {o['kaynak_sayisi']} kaynak · son: {o['son_haber'][:16].replace('T', ' ')}*")
        md.append(f"Kaynak değerlendirmesi · {o['dogrulama']['durum']}")
        bilgi = o["oncelik"]
        md.append(f"Öncelik {bilgi['puan']}/5" + (" · Kritik aday" if bilgi["kritik_aday"] else ""))
        if o["ozet"]:
            md += ["", o["ozet"]]
        md.append("")
        for k in o["kaynaklar"]:
            md.append(f"- [{k['kaynak']}: {k['baslik']}]({k['link']})")
        md.append("")
    (ayar.cikti_klasoru / "son_olaylar.md").write_text("\n".join(md), encoding="utf-8")
    strateji.yaz(con, ayar.cikti_klasoru, datetime.fromisoformat(simdi))
    return len(olaylar)
