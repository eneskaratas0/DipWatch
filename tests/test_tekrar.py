import sqlite3
import unittest

from collector import db, fetch, summarize, tekrar


def haber(baslik, link, kaynak="DW English"):
    return dict(baslik=baslik, link=link, kaynak=kaynak)


class TekrarTestleri(unittest.TestCase):
    def setUp(self):
        self.con = sqlite3.connect(":memory:")
        self.addCleanup(self.con.close)
        self.con.row_factory = sqlite3.Row
        self.con.executescript(db.SEMA)
        self.f = tekrar.Ayiklayici(self.con, "2026-12-01")

    def test_makale_kimligi_ve_dil(self):
        for yol in ("en/first/a-123", "tr/haber/a-123", "en/third/a-124"):
            self.assertTrue(self.f.kabul(haber(yol, "https://www.dw.com/" + yol)))
        self.assertFalse(self.f.kabul(haber("Revised title", "https://www.dw.com/en/second/a-123")))
        self.assertEqual(self.f.sayilar["makale"], 1)

    def test_kimlikler_yayinciya_ozel(self):
        for desen in ("www.trthaber.com/haber/dunya/{}-188.html",
                      "www.thehindu.com/news/world/{}/article100.ece",
                      "www.scmp.com/news/asia/article/123/{}"):
            for i, ad in enumerate(("first", "second")):
                h = haber(ad + desen, "https://" + desen.format(ad))
                self.assertEqual(self.f.kabul(h), i == 0)
        for ad in ("first", "second"):
            self.assertTrue(self.f.kabul(haber(ad, f"https://example.org/en/{ad}/a-123")))

    def test_veritabaninda_kayitli_makale(self):
        self.con.execute("INSERT INTO haber(kaynak,baslik,link,yayin) VALUES(?,?,?,?)",
                         ("DW English", "Old", "https://www.dw.com/en/old/a-123", "2026-12-02"))
        self.assertFalse(self.f.kabul(haber("New", "https://www.dw.com/en/new/a-123")))
        self.assertTrue(tekrar.Ayiklayici(self.con, "2026-12-18").kabul(
            haber("Old", "https://www.dw.com/en/new/a-123")))

    def test_baslik_farklari(self):
        temel = "Iran and IAEA hold talks in Vienna"
        self.assertTrue(self.f.kabul(haber(temel, "1")))
        self.assertFalse(self.f.kabul(haber("Breaking: " + temel, "2")))
        self.assertTrue(self.f.kabul(haber(temel, "3", "BBC")))
        self.assertFalse(self.f.kabul(haber("New title", "3")))
        for i, baslik in enumerate(["Rate +2", "Rate -2", "Rate 2.5", "Rate 2-5",
                                    "東京", "大阪", "Iran and IAEA cancel talks in Vienna"]):
            self.assertTrue(self.f.kabul(haber(baslik, str(i + 10))))

    def test_izleme_parametreleri(self):
        link = "https://example.org/news?id=7&UTM_SOURCE=test&msclkid=1&ocidentity=42"
        self.assertEqual(fetch.link_normalle(link), "https://example.org/news?id=7&ocidentity=42")

    def test_ortak_baslik_atiflari(self):
        haberler = [dict(kaynak=k, baslik="Shared headline", ozet=s)
                    for k, s in [("A", "Details"), ("B", "Details"), ("C", "Other")]]
        for h in haberler:
            h["yayin"] = "2026-10-01"
        metin = summarize._paket(haberler)[0]
        self.assertEqual(metin.count("Shared headline"), 1)
        self.assertEqual(metin.count("Details"), 1)
        self.assertIn("[A, B]", metin)
        self.assertIn("[C]", metin)
        self.assertIn("Other", metin)
