import sqlite3
import unittest
from contextlib import closing
from unittest.mock import patch

from collector import __main__ as ana
from collector import summarize
from tests.test_collector import ortam_kur, sahte_gomucu


def atamalar(yol):
    with closing(sqlite3.connect(yol)) as con:
        return con.execute("SELECT id, olay_id FROM haber ORDER BY id").fetchall()


class AltyapiTestleri(unittest.TestCase):
    def test_yeniden_gruplama_geri_alma_ve_yedek(self):
        tmp, ayar = ortam_kur()
        ayar.veritabani = tmp / "data" / "test.db"
        ana.tur(ayar, client=False, gom=False, bot=False)
        once = atamalar(ayar.veritabani)
        self.assertTrue(once)
        with patch("collector.embed.birlestirme_onerileri", side_effect=[[], RuntimeError("kesinti")]):
            with self.assertRaisesRegex(RuntimeError, "kesinti"):
                ana.yeniden_grupla(ayar, client=False, gom=sahte_gomucu)
        self.assertEqual(atamalar(ayar.veritabani), once)
        sonuc = ana.yeniden_grupla(ayar, client=False, gom=False)
        self.assertEqual(atamalar(sonuc["yedek"]), once)
        self.assertEqual(sonuc["haber"], len(once))
        self.assertTrue(all(oid for _, oid in atamalar(ayar.veritabani)))

    def test_eksik_ve_hatali_eslesme(self):
        _, ayar = ortam_kur()
        ana.tur(ayar, client=False, gom=False, bot=False)
        with closing(ana.db.baglan(ayar.veritabani)) as con:
            a, b = [r[0] for r in con.execute("SELECT id FROM olay LIMIT 2")]
            veri = {"eslesmeler": [{"yeni": a}, {"yeni": [], "mevcut": b}, {"yeni": a, "mevcut": b}]}
            with patch.object(summarize, "_json_iste", return_value=veri):
                self.assertEqual(summarize.birlestirme_onerileri(con, ayar, None, [a]), [(a, b)])

    def test_tekrar_turunda_gruplama_yok(self):
        _, ayar = ortam_kur()
        ana.tur(ayar, client=False, gom=False, bot=False)
        with patch.object(ana.cluster, "Gruplayici") as grup:
            ana.tur(ayar, client=False, gom=False, bot=False)
            grup.assert_not_called()

    def test_birlesme_ve_pencere_sonrasi_terimler(self):
        _, ayar = ortam_kur()
        with closing(ana.db.baglan(ayar.veritabani)) as con:
            g = ana.cluster.Gruplayici(con, ayar)
            def ekle(baslik):
                return g.ata(dict(baslik=baslik, ozet="", yayin="2026-10-01"))[0]

            hedef = ekle("Berlin conference")
            kaynak = ekle("Tokyo earthquake tsunami")
            g.birlestir_ici(hedef, kaynak)
            ayar.benzerlik_esigi = 0.01
            for _ in range(ana.cluster.PENCERE_N):
                self.assertEqual(ekle("Tokyo earthquake tsunami"), hedef)
            self.assertNotEqual(ekle("Berlin conference"), hedef)
