import io
import logging
import re
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from collector import fetch, gunluk


class GunlukTestleri(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dizin = Path(tmp.name)
        self.dosya = self.dizin / "test.log"
        self.konsol = io.StringIO()
        self.enterContext(redirect_stderr(self.konsol))
        self.enterContext(patch.object(gunluk, "log", logging.Logger("test")))
        gunluk.kur("test", self.dizin)
        self.addCleanup(self.kapat)

    def kapat(self):
        for h in gunluk.log.handlers:
            h.close()

    def test_kimlik_ve_uyari(self):
        gunluk.kur("test", self.dizin)
        gunluk.calistir("tur", lambda: gunluk.log.warning("bir\niki"))
        metin = self.dosya.read_text("utf8")
        self.assertEqual(metin, self.konsol.getvalue())
        self.assertEqual(len(metin.splitlines()), 3)
        self.assertEqual(len(set(re.findall(r"tur=([0-9a-f]{12})", metin))), 1)
        self.assertIn("durum=uyarılı", metin)
        self.assertIn("uyarı_ve_hata=1", metin)

    def test_hata_ve_cikis(self):
        with self.assertRaises(SystemExit) as sonuc:
            gunluk.calistir("tur", Mock(side_effect=ValueError("test-private")))
        self.assertEqual(sonuc.exception.code, 1)
        metin = self.dosya.read_text("utf8")
        self.assertIn("tür=ValueError", metin)
        self.assertNotIn("test-private", metin)

    def test_dongu_devam_eder(self):
        islem = Mock(side_effect=[TimeoutError(), None])
        with patch.object(gunluk.time, "sleep", side_effect=[None, KeyboardInterrupt]), self.assertRaises(KeyboardInterrupt):
            gunluk.calistir("tur", islem, 10)
        metin = self.dosya.read_text("utf8")
        self.assertIn("durum=hata", metin)
        self.assertIn("durum=tamam", metin)
        self.assertEqual(len(set(re.findall(r"tur=([0-9a-f]{12})", metin))), 2)

    def test_konsola_donus(self):
        gunluk.kur("test", self.dosya)
        gunluk.calistir("tur", lambda: None)
        self.assertIn("durum=tamam", self.konsol.getvalue())

    def test_dosya_rotasyonu(self):
        for h in gunluk.log.handlers:
            if hasattr(h, "maxBytes"):
                h.maxBytes = 100
        for i in range(10):
            gunluk.log.info("deneme %d", i)
        self.assertEqual(len(list(self.dizin.glob("test.log*"))), 4)

    def test_http_hatasi(self):
        hata = HTTPError("https://example.test", 403, "test-private", {}, None)
        with patch.object(fetch, "_indir", side_effect=hata):
            self.assertEqual(fetch.cek(Mock())[2], "HTTP 403")
