from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class ModelDownloadTests(unittest.TestCase):
    def run_app(self, fake_run):
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as directory:
            for name in ("app.py", "classifier.py"):
                shutil.copy(root / name, directory)
            with patch("subprocess.run", fake_run):
                return AppTest.from_file(
                    str(Path(directory) / "app.py"), default_timeout=60
                ).run()

    def test_missing_model_is_downloaded_automatically(self):
        def fake_run(command, **kwargs):
            target = Path(command[command.index("--path") + 1])
            (target / "best_model.keras").write_bytes(b"model")
            return subprocess.CompletedProcess(command, 0)

        app = self.run_app(fake_run)
        self.assertFalse(app.exception)
        self.assertEqual([b.label for b in app.button], ["Analyze image"])

    def test_failed_download_offers_retry(self):
        app = self.run_app(lambda command, **kwargs: subprocess.CompletedProcess(command, 1))
        self.assertIn("Could not download the model", app.error[0].value)
        self.assertEqual([b.label for b in app.button], ["Try again"])


if __name__ == "__main__":
    unittest.main()
