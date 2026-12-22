import json
from django.test import Client, TestCase


VIDEO_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"


class ViewsTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)

    def test_index_renders_and_sets_csrf_cookie(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "TubeCMD")
        self.assertIn("csrftoken", resp.cookies)

    def test_health_endpoint(self):
        resp = self.client.get("/health/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "ok"})

    def test_api_options(self):
        resp = self.client.get("/api/options/")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("mp4", data["containers"])
        self.assertIn("1080", data["resolutions"])
        self.assertIn("mp3", data["audio_formats"])

    def test_api_generate_requires_csrf(self):
        resp = self.client.post(
            "/api/generate/",
            data=json.dumps({"url": VIDEO_URL}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 403)

    def test_api_generate_valid_cmd_and_bat(self):
        self.client.get("/")
        csrf = self.client.cookies["csrftoken"].value

        resp = self.client.post(
            "/api/generate/",
            data=json.dumps({
                "url": VIDEO_URL,
                "scope": "single",
                "download_type": "video_audio",
                "container": "mp4",
                "resolution": "1080",
                "target_shell": "cmd",
            }),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf,
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body["success"])
        self.assertIn("bv[height<=1080]+ba/b[height<=1080]", body["command"])

        resp_bat = self.client.post(
            "/api/generate/",
            data=json.dumps({"url": VIDEO_URL, "target_shell": "bat"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf,
        )
        self.assertEqual(resp_bat.status_code, 200)
        self.assertIn("%%(title)s.%%(ext)s", resp_bat.json()["command"])

    def test_api_generate_invalid_url_returns_400(self):
        self.client.get("/")
        csrf = self.client.cookies["csrftoken"].value
        resp = self.client.post(
            "/api/generate/",
            data=json.dumps({"url": "https://evil.example.com/watch?v=123"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf,
        )
        self.assertEqual(resp.status_code, 400)
        body = resp.json()
        self.assertFalse(body["success"])
        self.assertIn("url", body["errors"])
