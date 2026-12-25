"""Yerel ve GitHub Actions kontrolleri: python -X utf8 -m tests.kalite"""
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]


def main():
    if not __debug__:
        raise SystemExit("Testler için Python optimizasyonunu (-O) kapatın.")
    python = [sys.executable, "-X", "utf8", "-m"]
    kontroller = [
        ("Paket uyumu", [*python, "pip", "check"]),
        ("Python sözdizimi", [*python, "compileall", "-q", "-f", "collector", "teknoloji",
                              "web", "tests", "test_feeds.py", "veri_kalite.py", "kaynak_sagligi.py"]),
        *((f"JavaScript {js.name}", ["node", "--check", str(js)]) for js in sorted((KOK / "web/statik").glob("*.js"))),
        ("Araştırma merkezi", ["node", "--test", "tests/arsiv.test.cjs"]),
        ("Birim testleri", [*python, "unittest", "discover", "-s", "tests", "-t", ".", "-v"]),
    ]
    # calistir() ve işlev tabanlı testler unittest keşfine dahil değildir.
    for ad in ("collector", "web", "telegram", "teknoloji"):
        kontroller.append((ad, [*python, f"tests.test_{ad}"]))

    for ad, komut in kontroller:
        print(f"== {ad} ==", flush=True)
        try:
            subprocess.run(komut, cwd=KOK, check=True, timeout=300)
        except (OSError, subprocess.SubprocessError) as hata:
            raise SystemExit(f"{ad} başarısız ({hata})") from None
    print(f"{len(kontroller)} kontrol başarılı.")


if __name__ == "__main__":
    main()
