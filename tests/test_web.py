"""Site üreticisinin ağsız testi: küçük bir events.json'dan site üretir ve sayfaları kontrol eder.

Çalıştırma:  python3 -m tests.test_web
Olaylar test için uydurulmuştur.
"""
import json
import tempfile
from pathlib import Path

from web.build import olay_sayfasi, olustur

OLAYLAR = [
    {"id": 1, "baslik": "İran ile UAEA Viyana'da nükleer denetimleri görüştü", "ozet": "Taraflar denetimlerin yeniden başlaması için görüştü.",
     "turkce_ozet_var": True, "bolge": "orta_dogu", "ulkeler": ["İran"], "etiketler": ["nükleer"], "onem": 3,
     "ilk_haber": "2026-10-06T21:30:00+00:00", "son_haber": "2026-10-07T09:00:00+00:00", "kaynak_sayisi": 2,
     "kaynaklar": [
         {"kaynak": "BBC World", "baslik": "Iran and IAEA hold talks", "link": "https://ornek.test/bbc/1", "dil": "en", "yayin": "2026-10-06T21:30:00+00:00"},
         {"kaynak": "Anadolu Ajansı", "baslik": "İran ile UAEA görüştü", "link": "https://ornek.test/aa/1", "dil": "tr", "yayin": "2026-10-07T09:00:00+00:00"},
     ]},
    {"id": 2, "baslik": "<script>alert(1)</script> başlık", "ozet": None, "turkce_ozet_var": False, "bolge": "afrika",
     "ulkeler": [], "etiketler": [], "onem": None,
     "ilk_haber": "2026-10-05T10:00:00+00:00", "son_haber": "2026-10-05T10:00:00+00:00", "kaynak_sayisi": 1,
     "kaynaklar": [{"kaynak": "X", "baslik": "kötü link", "link": "javascript:alert(1)", "dil": "en", "yayin": "2026-10-05T10:00:00+00:00"}]},
]


def calistir():
    tmp = Path(tempfile.mkdtemp())
    girdi = tmp / "events.json"
    girdi.write_text(json.dumps({"olusturulma": "2026-10-07T10:00:00+00:00", "olaylar": OLAYLAR}, ensure_ascii=False), encoding="utf-8")
    cikti = tmp / "public"
    (cikti / "olay").mkdir(parents=True)
    (cikti / "olay" / "999.html").write_text("eski")  # süresi dolmuş olay sayfası silinmeli

    assert olustur(girdi, cikti) == 2
    index = (cikti / "index.html").read_text(encoding="utf-8")
    # olay 1 (2 kaynaklı) ana sayfada; olay 2 (tek kaynaklı) performans için arşive taşınır
    assert 'href="olay/1.html"' in index and "7 Ekim 2026, Çarşamba" in index
    assert 'href="olay/2.html"' not in index and "5 Ekim 2026, Pazartesi" not in index
    merkez = (cikti / "arastirma.html").read_text(encoding="utf-8")
    assert 'href="arastirma.html"' in index and 'data-veri="' in index
    from datetime import datetime, timezone, timedelta
    from web.yayin import denetle, gecikme
    an = datetime.now(timezone.utc)
    assert gecikme(None, an) and not gecikme(an.isoformat(), an)
    assert gecikme((an-timedelta(hours=3)).isoformat(), an)
    veri = {"olusturulma": an.isoformat(), "olaylar": [
        {"son_haber": (an-timedelta(hours=2)).isoformat()},
        {"son_haber": (an+timedelta(hours=1)).isoformat()}]}
    son, uyarilar = denetle(veri, cikti, an)
    assert son == an-timedelta(hours=2) and len(uyarilar) == 2
    for liste in ([], veri["olaylar"][1:]):
        try:
            denetle(dict(veri, olaylar=liste), cikti, an)
        except ValueError:
            pass
        else:
            raise AssertionError("Geçerli olay olmadan yayın kabul edildi")
    assert 'id="akis-uyari"' in index and 'id="akis-uyari"' in merkez
    assert 'id="brifing"' in merkez and 'src="brifing.js"' in merkez
    assert (cikti / "brifing.js").is_file() and 'id="haftalik"' in merkez
    assert 'id="bilgi"' in merkez and 'src="ag.js"' in merkez
    assert (cikti / "ag.js").exists() and 'id="bag-form"' in merkez
    assert 'id="katalog"' in merkez and "ornek.test/bbc/1" in merkez
    assert "javascript:" not in merkez and "<script>alert" not in merkez
    assert (cikti / "arsiv.js").is_file() and 'src="arsiv.js"' in merkez
    assert "Günlük brifing" in index and 'id="dosya"' in index
    assert 'data-tr="bilinmiyor"' in index and 'data-puan="3"' in index
    assert 'data-filtre="kayit"' in index and 'class="kaydet"' in index
    assert not (cikti / "olay" / "999.html").exists()
    # teknoloji.json yokken de teknoloji sayfası oluşur, menüdeki link kırılmaz (bkz. tests/test_teknoloji.py)
    assert (cikti / "teknoloji.html").exists() and 'href="teknoloji.html"' in index

    tek = (cikti / "tek-kaynakli.html").read_text(encoding="utf-8")
    assert 'href="olay/2.html"' in tek and "5 Ekim 2026, Pazartesi" in tek and 'href="olay/1.html"' not in tek
    assert "<script>alert" not in tek, "başlık kaçışlanmamış"

    orta = (cikti / "bolge" / "orta_dogu.html").read_text(encoding="utf-8")
    assert "olay/1.html" in orta and "olay/2.html" not in orta
    assert (cikti / "bolge" / "turkiye.html").exists()  # boş bölgenin de sayfası olur
    assert (cikti / "bolge" / "turkiye-tek.html").exists()
    afrika_tek = (cikti / "bolge" / "afrika-tek.html").read_text(encoding="utf-8")
    assert "olay/2.html" in afrika_tek

    olay = (cikti / "olay" / "1.html").read_text(encoding="utf-8")
    assert 'id="zaman"' in olay and 'id="yayinlar"' in olay
    assert "Taraflar denetimlerin" in olay and "Zaman çizelgesi" in olay
    # başa dön düğmesi her sayfada, JS'siz de çalışan düz bir link olarak
    assert all('class="basa-don" href="#"' in s for s in (index, orta, olay))
    assert olay.index("ornek.test/bbc/1") < olay.index("ornek.test/aa/1")  # zaman sırası
    assert "7 Ekim 00:30" in olay, "İstanbul saatine çevrilmemiş"  # 21:30 UTC = 00:30 TSİ
    assert 'href="../stil.css"' in olay

    assert 'href="../arastirma.html"' in olay and 'data-veri="' in olay
    assert "Grup bilgisi yok" in olay and "Öncelik hesabı bu kayıtta bulunmuyor" in olay
    assert 'href="#gecmis"' not in olay
    detay = olay_sayfasi(dict(
        OLAYLAR[0],
        kaynaklar=[dict(k, izlenebilirlik=100) for k in reversed(OLAYLAR[0]["kaynaklar"])],
        dogrulama={"grup_sayisi": 1, "olasi_celiskiler": [
            {"tur": "<örnek>", "kaynak_indeksleri": [0, 1]},
            {"tur": "hatalı", "kaynak_indeksleri": [-1, 9]}]},
        oncelik={"puan": 2, "kritik_aday": False, "turkiye": True, "konular": ["diplomatik"],
                 "katkilar": {"taban": 1, "konu": 1, "Türkiye": 1, "düzeltme": -1}},
        gecmis=[dict(OLAYLAR[0]["kaynaklar"][0], aktor="IAEA", konu="denetim", dayanak="<deneme>")]))
    assert "1 kaynak grubu" in detay and "İzlenebilirlik 100/100" in detay
    assert "Türkiye müzakerelerde" in detay and "Puan düzeltmesi</dt><dd>-1" in detay
    assert 'href="#gecmis"' in detay and 'id="gecmis"' in detay and "&lt;deneme&gt;" in detay
    assert "Olası çelişki · &lt;örnek&gt;" in detay and "hatalı" not in detay
    assert detay.index("ornek.test/aa/1") < detay.index("ornek.test/bbc/1")

    kotu = (cikti / "olay" / "2.html").read_text(encoding="utf-8")
    assert "javascript:" not in kotu and "henüz Türkçe özet yok" in kotu
    print(f"TAMAM · çıktı: {cikti}")


if __name__ == "__main__":
    calistir()
