import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class ModelDownloadTests(unittest.TestCase):
    def run_app(self, fake_run, token="test-token"):
        root = Path(__file__).resolve().parent
        # A stand-in classifier keeps TensorFlow out of these download tests.
        fake_classifier = SimpleNamespace(predict_image=None)
        with tempfile.TemporaryDirectory() as directory:
            shutil.copy(root / "app.py", directory)
            with patch("subprocess.run", fake_run), patch.dict(
                sys.modules, {"classifier": fake_classifier}
            ), patch.dict(os.environ, {"KAGGLE_API_TOKEN": token, "KAGGLE_KEY": ""}):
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

    def test_authentication_failure_says_whether_token_is_missing_or_rejected(self):
        def fake_run(command, **kwargs):
            return subprocess.CompletedProcess(command, 1, "Authentication required", "")

        self.assertIn("No Kaggle token", self.run_app(fake_run, token="").error[0].value)
        self.assertIn("rejected the token", self.run_app(fake_run).error[0].value)

    def test_other_failures_show_reason_without_the_token(self):
        def fake_run(command, **kwargs):
            return subprocess.CompletedProcess(command, 1, "", "403 for test-token")

        message = self.run_app(fake_run).error[0].value
        self.assertIn("403 for [hidden]", message)
        self.assertNotIn("test-token", message)


if __name__ == "__main__":
    unittest.main()
