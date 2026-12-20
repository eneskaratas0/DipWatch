import io
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError

from collector import ceviri, summarize, telegram


class GunlukTestleri(unittest.TestCase):
    def test_ozet_hata_govdesi(self):
        hata = HTTPError("https://example.test", 403, "", {}, io.BytesIO(b"test-private"))
        istemci = summarize.UcretsizIstemci([("groq", summarize.UCRETSIZ["groq"], "test")])
        with patch("urllib.request.urlopen", side_effect=hata), self.assertLogs(summarize.log) as kayit:
            self.assertIsNone(istemci.json_iste("", "", {}, 10))
        self.assertIn("403", str(kayit.output))
        self.assertNotIn("test-private", str(kayit.output))

    def test_ceviri_hata_detayi(self):
        servis = Mock(side_effect=URLError("test-private"))
        with patch.object(ceviri, "SERVISLER", [("test", servis)]), self.assertLogs(ceviri.log) as kayit:
            self.assertIsNone(ceviri.cevir("test", "en"))
        self.assertNotIn("test-private", str(kayit.output))

    def test_telegram_hata_detayi(self):
        bot = telegram.Bot("test", "test")
        for hata in (URLError("test-private"), HTTPError("https://example.test", 403, "", {},
                     io.BytesIO(b'{"description":"test-private"}'))):
            with patch("urllib.request.urlopen", side_effect=hata), self.assertRaises(RuntimeError) as sonuc:
                bot.cagir("getUpdates")
            self.assertNotIn("test-private", str(sonuc.exception))

    def test_telegram_bekleme(self):
        bot = telegram.Bot("test", "test")
        for saniye in (2, 61):
            hata = HTTPError("https://example.test", 429, "", {},
                             io.BytesIO(b'{"parameters":{"retry_after":%d}}' % saniye))
            with patch("urllib.request.urlopen", side_effect=[hata, io.BytesIO(b'{"result":[]}')]), \
                    patch("time.sleep") as bekle:
                if saniye == 2:
                    self.assertEqual(bot.cagir("getUpdates"), [])
                    bekle.assert_called_once_with(3)
                else:
                    with self.assertRaises(RuntimeError):
                        bot.cagir("getUpdates")
                    bekle.assert_not_called()
