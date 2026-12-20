import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from collector import config, fetch
from kaynak_sagligi import olc
from teknoloji import toplayici

SIMDI = datetime(2026, 12, 20, tzinfo=timezone.utc)


def haber(saat, ad="a", link="1"):
    tarih = (SIMDI - timedelta(hours=saat)).isoformat() if saat is not None else None
    return dict(kaynak_tarihi=tarih, baslik_norm=ad, link=link, ozet="")


class KaynakTestleri(unittest.TestCase):
    def test_hata_bos_ve_eski(self):
        self.assertEqual(olc([], SIMDI, "HTTP 403")["durum"], "hata")
        self.assertEqual(olc([], SIMDI)["durum"], "boş")
        self.assertEqual(olc([haber(73)], SIMDI)["durum"], "eski")
        self.assertEqual(olc([haber(72)], SIMDI)["durum"], "güncel")

    def test_tarihsiz_ve_ileri(self):
        sonuc = olc([haber(None), haber(-1)], SIMDI)
        self.assertEqual(sonuc["durum"], "belirsiz")
        self.assertEqual((sonuc["son_72s"], sonuc["tarihsiz"], sonuc["ileri"]), (0, 1, 1))

    def test_tekrar_bir_kez_sayilir(self):
        sonuc = olc([haber(1), haber(1), haber(2, link="2"), haber(3, ad="b")], SIMDI)
        self.assertEqual(sonuc["tekrar"], 3)

    def test_beslemede_tarih_yoksa(self):
        xml = b"<rss version='2.0'><channel><item><title>Test haber basligi</title><link>https://example.org/1</link></item></channel></rss>"
        with patch.object(fetch, "_indir", return_value=xml):
            _, ana, _ = fetch.cek(config.Kaynak("test", "test", "https://example.org"))
            k = toplayici.TeknoKaynak("test", "teknoloji", "https://example.org")
            _, tekno, _, _ = toplayici.cek(k, toplayici.Ayar())
        for grup in (ana, tekno):
            self.assertTrue(grup[0]["yayin"])
            self.assertIsNone(grup[0]["kaynak_tarihi"])


class KaynakOnarimTestleri(unittest.TestCase):
    xml = (b'<rss version="2.0"><channel><item><title>Global news report</title>'
           b'<link>https://example.org/1</link><pubDate>Dec 18, 2026</pubDate>'
           b'</item></channel></rss>')

    def setUp(self):
        self.k = config.Kaynak("test", "test", "ana", yedek_rss="yedek")

    def test_yazili_tarihler(self):
        for ham, beklenen in [
            ("Dec 18, 2026", "2026-12-18T00:00:00+00:00"),
            ("Friday, December 11, 2026 - 20:44", "2026-12-11T20:44:00+00:00"),
            ("Jueves, Diciembre 3, 2026 - 15:58", "2026-12-03T15:58:00+00:00"),
            ("Feb 30, 2026", None), ("Unknown 1, 2026", None),
        ]:
            with self.subTest(ham=ham):
                self.assertEqual(fetch.kaynak_tarihi({"published": ham}), beklenen)

    def test_standart_tarih_ve_guncelleme(self):
        veri = dict(published="Dec 18, 2026", published_parsed=(2026, 12, 18, 12, 30, 0))
        self.assertEqual(fetch.kaynak_tarihi(veri), "2026-12-18T12:30:00+00:00")
        self.assertEqual(fetch.kaynak_tarihi(dict(published="?", updated="Dec 10, 2026")),
                         "2026-12-10T00:00:00+00:00")

    def test_ana_doluysa_yedek_yok(self):
        with patch.object(fetch, "_indir", return_value=self.xml) as indir:
            _, grup, hata = fetch.cek(self.k)
        indir.assert_called_once_with("ana", 20)
        self.assertIsNone(hata)
        self.assertEqual(grup[0]["yayin"], "2026-12-18T00:00:00+00:00")

    def test_yedek_bos_ve_hata(self):
        for ilk in (b'<rss version="2.0"><channel/></rss>', TimeoutError()):
            with self.assertLogs("dipwatch.rss"), patch.object(fetch, "_indir", side_effect=[ilk, self.xml]) as indir:
                k, grup, hata = fetch.cek(self.k)
            self.assertIsNone(hata)
            self.assertEqual(indir.call_args.args[0], "yedek")
            self.assertIs(k, self.k)
            self.assertTrue(grup[0]["yedek_rss"])

    def test_iki_besleme_de_hata_verirse(self):
        with self.assertLogs("dipwatch.rss"), patch.object(fetch, "_indir", side_effect=TimeoutError("private")):
            _, grup, hata = fetch.cek(self.k)
        self.assertEqual(grup, [])
        self.assertEqual(hata, "ana: TimeoutError, yedek: TimeoutError")


class CesitlilikTestleri(unittest.TestCase):
    def test_yayinci_alani(self):
        k = config.Kaynak("Kurum", "test", "test", yontem="google_news",
                          yayinci_alan="kurum.example")
        for alan, beklenen in [("kurum.example", 1), ("kurum.example.org", 0),
                               ("diger.example", 0), ("", 0)]:
            xml = (f'<rss version="2.0"><channel><item><title>Regional trade talks resume - Kurum</title>'
                   f'<source url="https://{alan}">Kurum</source><link>https://example.org/1</link>'
                   '</item></channel></rss>').encode()
            with self.subTest(alan=alan), patch.object(fetch, "_indir", return_value=xml):
                self.assertEqual(len(fetch.cek(k)[1]), beklenen)

    def test_yedi_gun_penceresi(self):
        from email.utils import format_datetime
        simdi = datetime.now(timezone.utc)
        k = config.Kaynak("Kurum", "test", "test", en_eski_gun=7)
        for gun, adet in [(1, 1), (8, 0), (-1, 0), (None, 0)]:
            tarih = format_datetime(simdi - timedelta(days=gun)) if gun is not None else ""
            xml = (f'<rss version="2.0"><channel><item><title>Regional trade talks resume</title>'
                   f'<pubDate>{tarih}</pubDate><link>https://example.org/1</link></item></channel></rss>').encode()
            with self.subTest(gun=gun), patch.object(fetch, "_indir", return_value=xml):
                self.assertEqual(len(fetch.cek(k)[1]), adet)

    def test_kaynak_tanimlari(self):
        liste = config.kaynaklari_yukle(config.KOK / "sources.yaml")
        self.assertEqual(len({k.ad for k in liste}), len(liste))
        self.assertEqual(len({k.url for k in liste}), len(liste))
        for k in liste:
            if k.yayinci_alan:
                self.assertEqual(k.yontem, "google_news")
            if k.en_eski_gun is not None:
                self.assertGreater(k.en_eski_gun, 0)
