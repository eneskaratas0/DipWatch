import unittest

from collector.summarize import _paket, _denetle


def haber(i, b):
    return dict(kaynak=f"Ajans {i}", baslik=b, ozet="", yayin=f"2026-10-{i:02d}T03:00:00Z")


def yanit(metin, *kod):
    return dict(baslik="Son durum", cumleler=[dict(metin=metin, kaynaklar=list(kod))],
                bolge="afrika", ulkeler=[], etiketler=[], onem=3)


class OzetDenetimi(unittest.TestCase):
    def test_sinir(self):
        p = _paket([haber(i, f"Başlık {i}") for i in range(1, 31)])
        self.assertEqual(len(p[1]), 12)
        self.assertIn("K30", p[1])

    def test_atif(self):
        p = _paket([haber(1, "12 dead"), haber(2, "20 injured")])
        self.assertIn("[Ajans 1]", _denetle(yanit("12 kişi öldü.", "K1"), p))
        for kod in ["K2", "K5", ""]:
            self.assertIsNone(_denetle(yanit("12 kişi öldü.", kod), p))

    def test_sahte_sayi(self):
        p = _paket([haber(1, "Airport closed")])
        self.assertIsNone(_denetle(yanit("2026 uçuş iptal.", "K1"), p))
        v = yanit("Kapandı.", "K1")
        v["baslik"] = "100 uçuş"
        self.assertIsNone(_denetle(v, p))

    def test_celiski(self):
        p = _paket([haber(1, "309 injured in Riyadh airport attack"),
                    haber(2, "300 injured in Riyadh airport attack")])
        self.assertIsNone(_denetle(yanit("309 yaralı.", "K1"), p))
        self.assertIsNone(_denetle(yanit("309 yaralı.", "K1", "K2"), p))
        v = yanit("309 yaralı bildirildi.", "K1")
        v["cumleler"].append(dict(metin="Diğer bildirimde 300 yaralı var.", kaynaklar=["K2"]))
        self.assertIn("uyuşmazlık", _denetle(v, p))

    def test_kaza(self):
        self.assertIsNone(_paket([haber(1, "Kayseri'de zincirleme trafik kazası 15 yaralı"),
                                  haber(2, "Burdur'da zincirleme trafik kazası 4 yaralı")]))

    def test_gecersiz(self):
        p = _paket([haber(1, "Airport closed")])
        for veri in [None, {}, dict(yanit("Kapandı.", "K1"), onem=True),
                     dict(yanit("Kapandı.", "K1"), cumleler=[None])]:
            self.assertIsNone(_denetle(veri, p))
