import io
import subprocess
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import yaml

from tests import kalite


class KaliteTestleri(unittest.TestCase):
    def test_hata_sonraki_kontrolu_durdurur(self):
        hata = subprocess.CalledProcessError(1, ["test"])
        with patch.object(kalite.subprocess, "run", side_effect=hata) as komut:
            with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as sonuc:
                kalite.main()
        self.assertNotEqual(sonuc.exception.code, 0)
        komut.assert_called_once()
        self.assertTrue(komut.call_args.kwargs["check"])

    def test_yayin_kaliteye_bagli(self):
        yol = kalite.KOK / ".github/workflows/yayin.yml"
        akis = yaml.load(yol.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        self.assertIn("gh-pages", akis["on"]["push"]["branches-ignore"])
        self.assertEqual(akis["permissions"]["contents"], "read")
        kontrol = akis["jobs"]["kalite"]
        self.assertNotIn("secrets.", str(kontrol))
        self.assertTrue(any("tests.kalite" in adim.get("run", "") for adim in kontrol["steps"]))
        for adim in [kontrol, *kontrol["steps"]]:
            self.assertEqual(adim.get("continue-on-error", "false"), "false")
        yayin = akis["jobs"]["tur"]
        self.assertEqual(yayin["needs"], "kalite")
        self.assertEqual(yayin["if"], "github.ref == 'refs/heads/main' && github.event_name != 'pull_request'")
