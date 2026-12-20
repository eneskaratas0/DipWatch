"""DipWatch komutları için ortak günlük ve tur yönetimi."""
import logging
import time
import uuid
from logging.handlers import RotatingFileHandler
from pathlib import Path
from urllib.error import HTTPError, URLError

log = logging.getLogger("dipwatch")


def hata_turu(exc):
    """İstek adresini, yanıt gövdesini veya anahtarı kaydetme."""
    if isinstance(exc, HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, URLError):
        return f"URLError/{type(exc.reason).__name__}"
    return type(exc).__name__


class Bicim(logging.Formatter):
    converter = time.gmtime

    def format(self, record):
        return super().format(record).replace("\r", " ").replace("\n", " ")


def kur(modul, klasor=None):
    klasor = klasor or Path(__file__).resolve().parents[1] / "logs"
    for h in list(log.handlers):
        if getattr(h, "dipwatch", False):
            log.removeHandler(h)
            h.close()
    log.setLevel(logging.INFO)
    log.propagate = False
    bicim = Bicim("%(asctime)sZ %(levelname)s %(name)s tur=%(tur)s %(message)s",
                  datefmt="%Y-%m-%dT%H:%M:%S", defaults={"tur": "-"})

    def ekle(h):
        h.dipwatch = True
        h.setFormatter(bicim)
        log.addHandler(h)

    ekle(logging.StreamHandler())
    try:
        klasor.mkdir(parents=True, exist_ok=True)
        ekle(RotatingFileHandler(klasor / f"{modul}.log", maxBytes=5 * 1024**2,
                                 backupCount=3, encoding="utf-8"))
    except OSError as exc:
        log.warning("Günlük dosyası açılamadı, konsola devam ediliyor (%s)", hata_turu(exc))


def calistir(ad, islem, aralik=None):
    """Tek komut hatada 1 ile çıkar. Döngüde sonraki turu bekler."""
    if aralik is not None and aralik <= 0:
        raise SystemExit("--aralik pozitif olmalı")
    while True:
        kimlik = uuid.uuid4().hex[:12]
        baslangic = time.perf_counter()
        uyari = 0

        def etiketle(record):
            nonlocal uyari
            if getattr(record, "tur", None) != kimlik:
                record.tur = kimlik
                if record.levelno >= logging.WARNING:
                    uyari += 1
            return True

        hedefler = tuple(log.handlers)
        for h in hedefler:
            h.addFilter(etiketle)
        try:
            log.info("%s başladı", ad)
            sonuc = islem()
            log.info("%s durum=%s süre=%.3fs uyarı_ve_hata=%d", ad,
                     "uyarılı" if uyari else "tamam", time.perf_counter() - baslangic, uyari)
            if aralik is None:
                return sonuc
        except Exception as exc:
            tb = exc.__traceback__
            konum = ad
            while tb:
                modul = tb.tb_frame.f_globals.get("__name__", "")
                if modul.split(".")[0] in {"collector", "web", "teknoloji", "__main__"}:
                    konum = f"{modul}:{tb.tb_lineno}"
                tb = tb.tb_next
            log.error("%s durum=hata süre=%.3fs tür=%s konum=%s", ad,
                      time.perf_counter() - baslangic, hata_turu(exc), konum)
            if aralik is None:
                raise SystemExit(1) from None
        finally:
            for h in hedefler:
                h.removeFilter(etiketle)
        time.sleep(aralik)
