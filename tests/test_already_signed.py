"""Verify silent-skip behavior when today already has sign-in records."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch


with patch.dict(sys.modules, {"ddddocr": Mock(), "dotenv": Mock()}):
    spec = importlib.util.spec_from_file_location(
        "signin_under_test", Path(__file__).resolve().parents[1] / "signin.py"
    )
    signin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(signin)


class AlreadySignedTests(unittest.TestCase):
    def setUp(self):
        self.cfg = {
            "username": "student",
            "password": "password",
            "notify_success": True,
            "notify_failure": True,
            "mail_enabled": False,
            "pc_enabled": False,
            "request_timeout": 15,
            "captcha_retries": 6,
        }
        self.record = {
            "id": 1001,
            "lng": 125.28,
            "lat": 43.82,
            "address": "测试地点",
            "createdAt": "2026-12-14 04:20:00",
            "isWarning": 0,
        }

    def test_already_signed_skips_silently_without_notification(self):
        with patch.object(signin, "load_config", return_value=self.cfg), \
                patch.object(signin, "login", return_value="token"), \
                patch.object(signin, "fetch_records", return_value=[self.record]), \
                patch.object(signin, "do_signin") as do_signin, \
                patch.object(signin, "notify") as notify, \
                patch.object(signin, "log"), \
                patch.object(sys, "argv", ["signin.py"]):
            self.assertEqual(signin.main(), 0)
            do_signin.assert_not_called()
            notify.assert_not_called()

    def test_force_submits_even_when_already_signed(self):
        with patch.object(signin, "load_config", return_value=self.cfg), \
                patch.object(signin, "login", return_value="token"), \
                patch.object(signin, "fetch_records", return_value=[self.record]), \
                patch.object(signin, "resolve_coords", return_value=(125.28, 43.82)), \
                patch.object(signin, "do_signin", return_value=True) as do_signin, \
                patch.object(signin, "notify", return_value=0) as notify, \
                patch.object(signin, "log"), \
                patch.object(sys, "argv", ["signin.py", "--force"]):
            self.assertEqual(signin.main(), 0)
            do_signin.assert_called_once()
            notify.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
