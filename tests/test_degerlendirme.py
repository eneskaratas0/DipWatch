import json
import unittest
from pathlib import Path

from collector import cluster, oncelik
from collector.zaman_konum import zaman


class Denetim(unittest.TestCase):
    def test_kumeler(self):
        ids, olaylar = set(), set()
        for ad in ("ornek", "kontrol"):
            veri = json.loads(Path(__file__).with_name(ad + "_711.json").read_text("utf8"))
            for a, b, etiket in veri["cift"]:
                self.assertIn(etiket, (True, False, None))
                self.assertNotEqual(a, b)
                self.assertFalse({a, b} & ids)
                ids.update([a, b])
            self.assertFalse(olaylar.intersection(veri["puan"]))
            olaylar.update(veri["puan"])
            self.assertTrue(all(1 <= p <= 5 for p in veri["puan"].values()))

    def test_sayfa(self):
        h = dict(baslik="Canada - Latest news, videos and opinion", yayin="2026-10-01")
        self.assertEqual(cluster._kanit(h)[0], cluster._kanit(dict(h, baslik="Canada"))[0])

    def test_oncelik(self):
        for b in ("Arms sales discussed", "New hypersonic systems", "Balistik füze denemesi"):
            p = oncelik.hesapla([{"baslik": b}], {"grup_sayisi": 1, "olasi_celiskiler": []},
                                None, zaman("2026-10-01"))
            self.assertGreaterEqual(p["puan"], 3)
            self.assertFalse(p["kritik_aday"])
