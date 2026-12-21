import sqlite3
import unittest
from unittest.mock import patch

from collector import cluster, config, db, fetch


class OlayAyrimi(unittest.TestCase):
    def setUp(self):
        self.con = sqlite3.connect(":memory:")
        self.addCleanup(self.con.close)
        self.con.row_factory = sqlite3.Row
        self.con.executescript(db.SEMA)
        self.con.execute("INSERT INTO haber(baslik, ozet, yayin) VALUES ('sports', '', '2099-01-01')")
        self.g = cluster.Gruplayici(self.con, config.Ayarlar(benzerlik_esigi=0.01))

    def ata(self, baslik, tarih="2026-10-01T00:00:00Z"):
        return self.g.ata(dict(baslik=baslik, ozet="", yayin=tarih))[1]

    def test_tek_ulke_ve_takvim_yetmez(self):
        self.ata("Tanzania banking regulations October 2026")
        self.assertTrue(self.ata("Tanzania deadly bus crash October 2026"))

    def test_zaman_siniri(self):
        baslik = "Iran nuclear talks resume in Vienna"
        self.ata(baslik)
        self.assertFalse(self.ata(baslik, "2026-10-02T12:00:00Z"))
        self.assertTrue(self.ata(baslik, "2026-10-04T00:00:01Z"))

    def test_eylem_ve_odul(self):
        self.ata("Iran nuclear sanctions announced in Vienna")
        self.assertTrue(self.ata("Iran nuclear talks announced in Vienna"))
        self.ata("Nobel Peace Prize winner announced")
        self.assertTrue(self.ata("Nobel Physics Prize winner announced"))

    def test_diller_arasi_birlesim(self):
        for i, baslik in enumerate(["Iran nuclear talks", "İran yaptırımları", "İran müzakereleri"], 1):
            self.con.execute("INSERT INTO olay(id) VALUES (?)", (i,))
            self.con.execute("INSERT INTO haber(olay_id, baslik, yayin) VALUES (?, ?, ?)",
                             (i, baslik, "2026-10-01"))
        self.assertFalse(cluster.birlestir(self.con, 1, 2))
        self.assertTrue(cluster.birlestir(self.con, 1, 3))
        self.assertFalse(cluster.birlestir(self.con, 2, 3))
        self.assertEqual(cluster.kok_olay(self.con, 3), 1)
        self.assertFalse(cluster.birlestir(self.con, 99, 1))

    def test_reuters_fiyat_sayfasi(self):
        rss = b"""<rss version="2.0"><channel>
        <item><link>https://example.org/a</link><title>Acme | Stock Price &amp; Latest News</title></item>
        <item><link>https://example.org/b</link><title>Acme stock price climbs after merger</title></item>
        </channel></rss>"""
        with patch.object(fetch, "_indir", return_value=rss):
            _, haberler, hata = fetch._besleme_cek(config.Kaynak("Reuters", "", ""), "", 1)
        self.assertIsNone(hata)
        self.assertEqual([h["baslik"] for h in haberler], ["Acme stock price climbs after merger"])
