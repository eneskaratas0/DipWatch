"""Arşivin son veri zamanına göre olası bölünmeleri salt okunur JSON satırlarıyla göster."""
import argparse
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from .config import Ayarlar
from .embed import eslesmeler


def tara(con, ayar):
    son = con.execute("SELECT MAX(yayin) FROM haber WHERE vektor IS NOT NULL").fetchone()[0]
    if not son:
        return
    adaylar = eslesmeler(con, ayar, inceleme=True, simdi=datetime.fromisoformat(son))
    for r in sorted(adaylar, key=lambda a: -a["puan"]):
        r["basliklar"] = [con.execute(
            "SELECT baslik FROM haber WHERE olay_id=? AND vektor IS NOT NULL ORDER BY id DESC LIMIT 1",
            (r[k],)).fetchone()[0] for k in ("kaynak", "hedef")]
        yield r


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("veritabani", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.veritabani.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        con.row_factory = sqlite3.Row
        for satir in tara(con, Ayarlar()):
            print(json.dumps(satir, ensure_ascii=False))
