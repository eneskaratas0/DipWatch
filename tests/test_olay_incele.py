import sqlite3
import unittest
from datetime import datetime, timezone

import numpy as np

from collector import cluster, config, db, embed
from collector.olay_incele import tara


class Inceleme(unittest.TestCase):
    def setUp(self):
        self.con = sqlite3.connect(":memory:")
        self.addCleanup(self.con.close)
        self.con.row_factory = sqlite3.Row
        self.con.executescript(db.SEMA)
        self.ayar = config.Ayarlar(gomme_esigi=0.85)

    def ekle(self, oid, baslik, dil, x):
        tarih = datetime.now(timezone.utc).isoformat()
        v = np.array([x, (1-x*x)**0.5], dtype=np.float32)
        self.con.execute("INSERT INTO olay(id,guncelleme,kaynak_sayisi) VALUES (?,?,1)", (oid, tarih))
        self.con.execute("INSERT INTO haber(olay_id,baslik,dil,yayin,vektor) VALUES (?,?,?,?,?)",
                         (oid, baslik, dil, tarih, v.tobytes()))

    def test_adlar(self):
        self.assertEqual(cluster.varliklar("Erdoğan AB ve ABD ile görüştü"),
                         cluster.varliklar("Erdogan met EU and US"))
        self.assertEqual(len(cluster.varliklar("Erdoğan AB ve ABD ile görüştü")), 3)
        self.assertFalse(cluster.varliklar("tell us about özel anket"))

    def test_celiski(self):
        for a, b in [("Özel’den Erdoğan’a tepki", "Erdoğan için özel anket"),
                     ("US in Central Asia", "Güney Kore Orta Asya planı")]:
            self.assertTrue(cluster._celiski(cluster._etiketler(a), cluster._etiketler(b)))

    def test_yakin_aday_salt_okunur(self):
        self.ekle(1, "EU talks", "en", 1)
        self.ekle(2, "AB görüşmeleri", "tr", .83)
        self.con.execute("PRAGMA query_only=ON")
        self.assertEqual(embed.birlestirme_onerileri(self.con, self.ayar), [])
        r, = tara(self.con, self.ayar)
        self.assertEqual(r["puan"], 83)
        self.assertEqual(r["ortak"], [("kurum", "AB")])
        self.assertTrue(r["diller_arasi"])
        self.assertFalse(r["esik_ustu"])

    def test_celiski_sonrasi_ikinci_aday(self):
        self.ekle(1, "Iran talks", "en", 1)
        self.ekle(2, "İran yaptırımları", "tr", .99)
        self.ekle(3, "İran müzakereleri", "tr", .9)
        self.assertEqual(embed.birlestirme_onerileri(self.con, self.ayar, [1]), [(3, 1)])

    def test_ortak_ad_yoksa_dusuk_puan_yetmez(self):
        self.ekle(1, "EU talks", "en", 1)
        self.ekle(2, "BM görüşmeleri", "tr", .83)
        self.assertEqual(list(tara(self.con, self.ayar)), [])
