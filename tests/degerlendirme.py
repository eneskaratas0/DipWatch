"""Sabit 7.11 örneklemiyle çevrimdışı değerlendirme."""
import argparse
import hashlib
import json
import sqlite3
import tempfile
import time
import tracemalloc
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace

from collector import cluster, config, db, dogrulama, export, oncelik
from collector.zaman_konum import zaman


def iz(haberler):
    return hashlib.sha256(json.dumps(haberler, sort_keys=True).encode()).hexdigest()


def olc(c, ornek):
    rows = {r["id"]: dict(r) for r in c.execute(
        "SELECT id, olay_id, baslik, ozet, yayin, kaynak, icerik_turu FROM haber ORDER BY id")}
    secim = {i for a, b, _ in ornek["cift"] for i in (a, b)}
    secim.update(i for i, h in rows.items() if str(h["olay_id"]) in ornek["puan"])
    if iz([rows[i] for i in sorted(secim)]) != ornek["iz"]:
        raise ValueError("Arşiv, sabit değerlendirme örnekleminden farklı.")
    matris = {k: dict(tp=0, fp=0, fn=0, tn=0, hatalar=[]) for k in ("tfidf", "arsiv")}
    with closing(sqlite3.connect(":memory:")) as m:
        m.row_factory = sqlite3.Row
        m.executescript(db.SEMA)
        g = cluster.Gruplayici(m, config.Ayarlar(benzerlik_esigi=0.28, olay_penceresi_saat=36))
        for i, h in rows.items():
            if i not in secim:
                g._df_ekle(cluster.belge(h))
        df, n = g.df, g.n
        for a, b, etiket in ornek["cift"]:
            if etiket is None:
                continue
            g.df, g.n = df.copy(), n
            g.olaylar.clear()
            g._olay_tf.clear()
            x, y = sorted((rows[a], rows[b]), key=lambda h: h["yayin"])
            g.ata(x)
            _, yeni = g.ata(y)
            for k, sonuc in (("tfidf", not yeni), ("arsiv", x["olay_id"] == y["olay_id"])):
                tur = ("t" if sonuc == etiket else "f") + ("p" if sonuc else "n")
                matris[k][tur] += 1
                if sonuc != etiket:
                    matris[k]["hatalar"].append([tur, a, b])
    puan = []
    for oid, hedef in ornek["puan"].items():
        h = sorted((rows[i] for i in secim if rows[i]["olay_id"] == int(oid)), key=lambda x: (x["yayin"], x["id"]))
        model = c.execute("SELECT onem FROM olay WHERE id=?", (int(oid),)).fetchone()[0]
        p = oncelik.hesapla(h, dogrulama.degerlendir(h), model, zaman(h[-1]["yayin"]))
        puan.append([int(oid), hedef, p["puan"]])
    fark = [p - hedef for _, hedef, p in puan]
    return dict(matris=matris, puan=puan, tam=fark.count(0),
                mae=round(sum(map(abs, fark)) / len(fark), 3),
                eksik=sum(x < 0 for x in fark), fazla=sum(x > 0 for x in fark))


def kaynak(c):
    with tempfile.TemporaryDirectory() as klasor:
        ayar = SimpleNamespace(export_saat=200000, cikti_klasoru=Path(klasor))
        bas = time.perf_counter()
        n = export.yaz(c, ayar)
        sure = time.perf_counter() - bas
        boyut = sum(p.stat().st_size for p in Path(klasor).iterdir())
        tracemalloc.start()
        try:
            export.yaz(c, ayar)
            tepe = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
    return dict(olay=n, saniye=round(sure, 2), python_tepe_mib=round(tepe/1048576, 2),
                cikti_mib=round(boyut/1048576, 2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", type=Path, default=config.Ayarlar().veritabani)
    p.add_argument("--performans", action="store_true")
    args = p.parse_args()

    with closing(sqlite3.connect(args.db.resolve().as_uri()+"?mode=ro", uri=True)) as c:
        c.row_factory = sqlite3.Row
        sonuc = {}
        for ad in ("ornek", "kontrol"):
            ornek = json.loads(Path(__file__).with_name(ad + "_711.json").read_text("utf8"))
            sonuc[ad] = olc(c, ornek)
        if args.performans:
            sonuc["kaynak"] = kaynak(c)
        print(json.dumps(sonuc, ensure_ascii=False))
