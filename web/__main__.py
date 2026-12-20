"""DipWatch sitesi: data/events.json dosyasından statik HTML üretir.

Kullanım:
  python -m web                          # data/events.json -> public/
  python -m web --girdi x.json --cikti y/
Sonra public/index.html tarayıcıda açılabilir ya da herhangi bir statik sunucuya (GitHub Pages vb.) konabilir.
"""
import argparse
from pathlib import Path

from collector import gunluk

from .build import KOK, olustur


def main():
    p = argparse.ArgumentParser(prog="web")
    p.add_argument("--girdi", type=Path, default=KOK / "data" / "events.json")
    p.add_argument("--cikti", type=Path, default=KOK / "public")
    a = p.parse_args()
    gunluk.kur("web")
    gunluk.calistir("web", lambda: olustur(a.girdi, a.cikti))


if __name__ == "__main__":
    main()
