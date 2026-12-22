import json
from pathlib import Path

from django.conf import settings
from django.test import Client, TestCase


class SecurityTests(TestCase):
    def setUp(self):
        self.client = Client()

    def _post(self, payload):
        return self.client.post(
            "/api/generate/",
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_reject_cmd_injection_in_url(self):
        injections = [
            'https://www.youtube.com/watch?v=dQw4w9WgXcQ" & calc.exe',
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ | notepad",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ%PATH%",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ!OS!",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ\ncalc.exe",
        ]
        for url in injections:
            resp = self._post({"url": url})
            self.assertEqual(resp.status_code, 400, f"Failed to reject {url!r}")

    def test_reject_unsafe_output_paths(self):
        base = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        for bad_path in [
            r'D:\Downloads" & calc.exe',
            r"D:\Downloads | whoami",
            r"D:\Downloads\%USERNAME%",
            r"D:\Downloads\!SECRET!",
            "D:\\Downloads\ncalc",
        ]:
            resp = self._post({"url": base, "output_directory": bad_path})
            self.assertEqual(resp.status_code, 400, f"Failed to reject {bad_path!r}")

    def test_reject_malicious_custom_filenames(self):
        base = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        for bad_tpl in [
            "%(title)s & calc.exe",
            "%COMSPEC%",
            "!DELAYED!.%(ext)s",
            "%(exec)s.%(ext)s",
            "$(whoami).%(ext)s",
        ]:
            resp = self._post({
                "url": base,
                "filename_template": "custom",
                "custom_template": bad_tpl,
            })
            self.assertEqual(resp.status_code, 400, f"Failed to reject {bad_tpl!r}")

    def test_reject_unsupported_api_fields(self):
        resp = self._post({
            "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "extra_exec": "calc.exe",
        })
        self.assertEqual(resp.status_code, 400)
        self.assertFalse(resp.json()["success"])

    def test_reject_oversized_input(self):
        resp = self._post({
            "url": "https://www.youtube.com/watch?v=" + ("a" * 3000),
        })
        self.assertEqual(resp.status_code, 400)

    def test_no_server_side_command_execution_calls(self):
        base_dir = Path(settings.BASE_DIR)
        forbidden = ["os.system", "subprocess.", "shell=True", "eval(", "exec("]
        for folder in ["config", "generator"]:
            for py_file in (base_dir / folder).rglob("*.py"):
                if "tests" in py_file.parts:
                    continue
                content = py_file.read_text(encoding="utf-8")
                for token in forbidden:
                    self.assertNotIn(
                        token,
                        content,
                        f"Forbidden token {token!r} found in {py_file}",
                    )
