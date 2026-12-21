import sqlite3
import unittest

from collector import db, hafiza
from collector.zaman_konum import zaman


class Hafiza(unittest.TestCase):
    def setUp(self):
        self.con = sqlite3.connect(":memory:")
        self.addCleanup(self.con.close)
        self.con.executescript(db.SEMA)

    def ekle(self, oid, gun, baslik):
        t = f"2026-10-{gun:02d}T12:00:00Z"
        self.con.execute("INSERT OR IGNORE INTO olay(id) VALUES (?)", (oid,))
        self.con.execute("INSERT INTO haber(olay_id,yayin,baslik) VALUES (?,?,?)", (oid, t, baslik))
        return dict(yayin=t, baslik=baslik)

    def test_bag(self):
        self.ekle(1, 1, "Iran nuclear policy")
        self.ekle(1, 2, "Iran nuclear talks")
        self.ekle(2, 3, "Iran oil prices")
        self.ekle(3, 4, "Russia nuclear policy")
        h = self.ekle(4, 5, "İran nükleer programı")
        self.ekle(5, 6, "Iran nuclear talks")
        o = dict(id=4, ilk_haber=h["yayin"], kaynaklar=[h])
        hafiza.bagla(self.con, [o])
        r, = o["gecmis"]
        self.assertEqual((r["id"], r["konu"], r["aktor"]), (1, "nükleer", "İran"))
        self.assertIn("10-02", r["yayin"])

    def test_donemler(self):
        for gun in [1, 8, 9, 10]:
            self.ekle(1, gun, "US Iran sanctions")
        self.ekle(2, 15, "ABD ve İran yaptırımları")
        self.ekle(3, 16, "US Iran sanctions")
        self.con.execute("PRAGMA query_only=ON")
        r = hafiza.sorgula(self.con, ["İran", "ABD"], 7, zaman("2026-10-15T12:00:00Z"))
        self.assertEqual((r["onceki"], r["son_donem"], r["iki_donemde"]), (1, 2, [1]))
        self.assertEqual(r["konular"]["yaptırım"], [1, 2])
        self.assertEqual(r["birlikte_anilma"][0]["olay"], 2)

    def test_farkli_basliklar(self):
        self.ekle(1, 1, "US sanctions")
        self.ekle(1, 2, "Iran nuclear talks")
        self.assertFalse(hafiza.sorgula(self.con, ["ABD", "İran"])["zincir"])

    def test_birlesen(self):
        self.ekle(1, 2, "Iran sanctions")
        self.ekle(2, 3, "Iran talks")
        self.con.execute("UPDATE olay SET birlesti=1 WHERE id=2")
        r = hafiza.sorgula(self.con, ["İran"])
        self.assertEqual([x["id"] for x in r["zincir"]], [1])

    def test_bos(self):
        self.assertEqual(hafiza.sorgula(self.con, ["İran"])["zincir"], [])
