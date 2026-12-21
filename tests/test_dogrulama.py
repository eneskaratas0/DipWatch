import unittest

from collector.dogrulama import degerlendir, izlenebilirlik, kaynak_profilleri


def haber(ad, baslik="", ozet=""):
    return dict(kaynak=ad, baslik=baslik, ozet=ozet)


class Dogrulama(unittest.TestCase):
    def test_ortak_yayinci(self):
        self.assertTrue(degerlendir([haber("BBC Africa"), haber("BBC World")])["tek_kaynak"])
        self.assertEqual(degerlendir([haber("")])["grup_sayisi"], 0)

    def test_ajans(self):
        h = [haber("A", ozet="According to Reuters, talks began"),
             haber("B", "Reuters reported talks"), haber("Reuters")]
        self.assertEqual(degerlendir(h)["grup_sayisi"], 1)
        self.assertEqual(degerlendir([haber("Reuters"), haber("B", "Reuters office opened")])["grup_sayisi"], 2)

    def test_zincir(self):
        b = "Avrupa ülkeleri yeni ticaret anlaşmasına imza attı"
        h = [haber("A", b), haber("B", b, "According to Reuters"), haber("Reuters")]
        for sira in (h, h[::-1], [h[0], h[2], h[1]]):
            self.assertTrue(degerlendir(sira)["tek_kaynak"])

    def test_celiski(self):
        h = [haber("A", "Bakanlık anlaşma haberini doğruladı"), haber("B", "Bakanlık anlaşma haberini yalanladı")]
        self.assertEqual(degerlendir(h)["olasi_celiskiler"][0]["kaynak_indeksleri"], [0, 1])

    def test_sinir(self):
        h = [haber("A", "More than 300 wounded in Riyadh airport attack")]
        for n, uyari in ((309, False), (300, True)):
            d = degerlendir(h + [haber("B", f"{n} wounded in Riyadh airport attack")])
            self.assertEqual(bool(d["olasi_celiskiler"]), uyari)

    def test_puan(self):
        self.assertEqual(izlenebilirlik(haber("A", "Haber")), 50)
        h = [haber("A"), haber("B")]
        o = dict(kaynaklar=h, dogrulama=degerlendir(h))
        self.assertIsNone(kaynak_profilleri([o])["a"]["ortak_yayin_puani"])
        self.assertEqual(kaynak_profilleri([o]*10)["a"]["ortak_yayin_puani"], 100)
