import sqlite3
import unittest
import tempfile
import json
from pathlib import Path
from collector import db, strateji as s


class Strateji(unittest.TestCase):
    def setUp(self):
        self.c = sqlite3.connect(":memory:")
        self.addCleanup(self.c.close)
        self.c.executescript(db.SEMA)
        self.son = s.zaman("2026-10-18T12:00:00Z")

    def ekle(self, oid, gun, b, kaynak="A"):
        self.c.execute("INSERT OR IGNORE INTO olay(id) VALUES (?)", (oid,))
        self.c.execute("INSERT INTO haber(olay_id,yayin,baslik,kaynak) VALUES (?,?,?,?)",
                       (oid, f"2026-10-{gun}T12:00:00Z", b, kaynak))

    def test_zaman(self):
        for gun in (16, 17, 18, 19):
            self.ekle(gun, gun, "US imposes sanctions against Iran")
        self.ekle(18, 18, "ABD İran için yeni yaptırımlar", "B")
        self.c.execute("PRAGMA query_only=ON")
        r = s.incele(self.c, self.son)
        self.assertEqual(r["toplam"], [1, 1])
        self.assertEqual(r["ulke_ciftleri"][0]["baglam"]["Gerilim"], [1, 1])
        self.assertEqual(r["kanit"][0]["grup"], 2)

    def test_azalma(self):
        self.assertEqual(s.sinyal("US lifts sanctions on Iran")[0], {"Yaptırım gevşemesi"})
        self.assertNotIn("Gerilim", s.sinyal("Russia sanctions waiver")[0])
        self.assertNotIn("Gerilim", s.sinyal("Waiver of Russia sanctions")[0])
        self.assertFalse(s.sinyal("Hurricane threatens Mexican coast")[0])

    def test_tr(self):
        self.assertIn("Türkiye risk adayı", s.sinyal("Türkiye için yeni yaptırımlar")[0])
        self.assertIn("Türkiye fırsat adayı", s.sinyal("Turkey signs trade deal")[0])
        self.assertEqual(s.sinyal("Could Turkey face sanctions?")[0], {"Belirsiz"})

    def test_bos(self):
        r = s.incele(self.c, self.son)
        self.assertIsNone(r["gostergeler"]["Diyalog"]["puan_farki"])
        self.assertIn("Veri yok", s.markdown(r))

    def test_pay(self):
        self.ekle(1, 17, "Peace talks")
        self.ekle(2, 18, "Peace talks")
        self.ekle(3, 18, "Sports")
        self.assertEqual(s.incele(self.c, self.son)["gostergeler"]["Diyalog"]["puan_farki"], -50)

    def test_dosya(self):
        self.ekle(1, 18, "Peace talks <script>")
        with tempfile.TemporaryDirectory() as d:
            s.yaz(self.c, Path(d), self.son)
            self.assertNotIn("<script>", Path(d, "strateji.md").read_text("utf8"))
            self.assertEqual(json.loads(Path(d, "strateji.json").read_text("utf8"))["toplam"], [0, 1])
