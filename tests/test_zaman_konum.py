import unittest

from collector.cluster import _celiski, _etiketler
from collector.dogrulama import degerlendir
from collector.zaman_konum import konum, kronoloji, zaman


def haber(baslik, saat):
    return dict(baslik=baslik, yayin=f"2026-10-11T{saat}:00:00Z", kaynak=saat)


class ZamanKonum(unittest.TestCase):
    def test_sehir(self):
        a = _etiketler("Kayseri’de zincirleme trafik kazası")
        b = _etiketler("Burdur'da zincirleme trafik kazası")
        self.assertTrue(_celiski(a, b))
        self.assertFalse(_celiski(a, _etiketler("Crash in Kayseri")))
        self.assertFalse(_celiski(a, _etiketler("Trafik kazası")))
        self.assertFalse(_celiski(_etiketler("Ankara toplantısı"), _etiketler("İzmir toplantısı")))

    def test_kaza(self):
        self.assertTrue(_celiski(_etiketler("İETT otobüsü çukura düştü"),
                                 _etiketler("İETT otobüsü istinat duvarına çarptı")))

    def test_yer(self):
        self.assertEqual(konum("Riyadh airport"), konum("Riyad havalimanı"))
        self.assertEqual(konum("Van driver")["sehirler"], [])
        self.assertEqual(konum("Van’da kaza")["sehirler"], ["Van"])

    def test_kronoloji(self):
        h = [{"yayin": "bozuk"}, {"yayin": "2026-10-02T00:00:00Z"},
             {"yayin": "2026-10-02T02:00:00+03:00", "eklenme": "2026-10-05T00:00:00Z"}]
        k = kronoloji(h, zaman("2026-10-05T00:00:00Z"))
        self.assertEqual([r["kaynak_indeksi"] for r in k], [2, 1, 0])
        self.assertTrue(k[0]["gec_alindi"])
        self.assertFalse(k[1]["eski"])
        self.assertIsNone(k[2]["eski"])

    def test_ara_kanit(self):
        h = [haber("At least 139 dead after migrant boat capsizes off Djibouti", "15"),
             haber("109 dead after migrant boat capsizes off Djibouti", "09")]
        self.assertTrue(degerlendir(h)["olasi_celiskiler"])
        h.append(haber("Toll in Djibouti boat sinking rises to 139 dead", "13"))
        d = degerlendir(h)
        self.assertEqual(d["olasi_guncellemeler"][0]["kanit"], 2)
        self.assertFalse(d["olasi_celiskiler"])
        h[2]["baslik"] = "Toll in Riyadh rises to 139 dead"
        self.assertTrue(degerlendir(h)["olasi_celiskiler"])

    def test_azalis(self):
        h = [haber("309 injured in Riyadh airport attack", "09"),
             haber("300 injured in Riyadh airport attack", "11")]
        self.assertTrue(degerlendir(h)["olasi_celiskiler"])
