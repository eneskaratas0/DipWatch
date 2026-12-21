import unittest
from datetime import datetime, timedelta, timezone

from collector import dogrulama, oncelik, telegram

SIMDI = datetime(2026, 10, 11, 12, tzinfo=timezone.utc)


def haber(ad, baslik, saat=0):
    return dict(kaynak=ad, baslik=baslik, yayin=(SIMDI - timedelta(hours=saat)).isoformat())


def puan(*h, model=None):
    return oncelik.hesapla(h, dogrulama.degerlendir(h), model, SIMDI)


class Oncelik(unittest.TestCase):
    def test_konular(self):
        p = puan(haber("A", "Türkiye NATO zirvesinde yeni yaptırımları görüştü"))
        self.assertEqual(set(p["konular"]), {"askeri", "diplomatik", "ekonomik"})
        self.assertTrue(p["turkiye"])
        self.assertEqual(p["puan"], sum(p["katkilar"].values()))
        self.assertEqual(puan(haber("A", "Ankara hava durumu"))["puan"], 1)

    def test_kritik(self):
        a = haber("A", "Missile attack hits border town")
        b = haber("B", "Sınır bölgesinde füze saldırısı", 6)
        self.assertTrue(puan(a, b)["kritik_aday"])
        for h in (haber("A", b["baslik"]), haber("B", b["baslik"], 7),
                  haber("B", b["baslik"], -1), haber("B", "Could a missile attack follow?"),
                  dict(b, icerik_turu="analiz")):
            self.assertFalse(puan(a, h)["kritik_aday"])

    def test_ortak_yayinci(self):
        self.assertFalse(puan(haber("BBC World", "Airstrike hits city"),
                              haber("BBC Asia", "Missile strike hits city"))["kritik_aday"])

    def test_celiski(self):
        p = puan(haber("A", "Airstrike in Riyadh airport 300 injured"),
                 haber("B", "Airstrike in Riyadh airport 309 injured"), model=5)
        self.assertFalse(p["kritik_aday"])
        self.assertEqual(p["puan"], 3)

    def test_filtre(self):
        p = puan(haber("A", "Daily briefing on NATO"))
        o = dict(kaynak_sayisi=2, onem=None, oncelik=p)
        self.assertTrue(telegram.uyuyor_mu(o, telegram.Kurallar()))
        for k in (telegram.Kurallar(rutinleri_ele=True), telegram.Kurallar(min_oncelik=3),
                  telegram.Kurallar(min_onem=1)):
            self.assertFalse(telegram.uyuyor_mu(o, k))

    def test_model(self):
        self.assertEqual(puan(haber("A", "Özel gelişme"), model=4)["puan"], 4)
