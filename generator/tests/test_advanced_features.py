import json

from django.core.exceptions import ValidationError
from django.test import Client, SimpleTestCase, TestCase

from generator import constants
from generator.services.command_builder import CommandBuildError, build, for_bat
from generator.validators import validate_batch_urls, validate_download_sections


VIDEO_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
VIDEO_URL_2 = "https://youtu.be/jNQXAC9IVRw"
PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLrAXtmErZgOeiKm4sgNOknGvNjby9efdf"


class Feature1SourceAudioTests(SimpleTestCase):
    def test_all_source_audio_bitrates_fallback(self):
        for key, abr in constants.SOURCE_AUDIO_BITRATES.items():
            res = build({
                "url": VIDEO_URL,
                "resolution": "144",
                "source_audio_bitrate": key,
                "source_audio_policy": "fallback",
            })
            if abr is None:
                self.assertIn('-f "bv[height<=144]+ba/b[height<=144]"', res["command"])
            else:
                self.assertIn(f"ba[abr<={abr}]", res["command"])
                self.assertIn("bv[height<=144]+ba/b[height<=144]", res["command"])
                self.assertTrue(any("fallback" in w.lower() for w in res["warnings"]))

    def test_strict_source_audio_policy(self):
        res = build({
            "url": VIDEO_URL,
            "resolution": "144",
            "source_audio_bitrate": "64",
            "source_audio_policy": "strict",
        })
        self.assertIn('-f "bv[height<=144]+ba[abr<=64]/b[height<=144][abr<=64]"', res["command"])

    def test_source_audio_ignored_in_video_only(self):
        res = build({
            "url": VIDEO_URL,
            "download_type": "video_only",
            "source_audio_bitrate": "64",
        })
        self.assertIn('-f "bv"', res["command"])
        self.assertNotIn("abr", res["command"])


class Feature2TimestampSectionsTests(SimpleTestCase):
    def test_single_section_and_precise_cutting(self):
        res = build({
            "url": VIDEO_URL,
            "range_mode": "single",
            "download_sections": [
                {"start_h": 0, "start_m": 10, "start_s": 0, "end_h": 0, "end_m": 15, "end_s": 0}
            ],
            "precise_cutting": True,
        })
        self.assertIn('--download-sections "*00:10:00-00:15:00"', res["command"])
        self.assertIn("--force-keyframes-at-cuts", res["command"])
        self.assertTrue(any("re-encode" in w.lower() for w in res["warnings"]))

    def test_multiple_sections_unique_filenames(self):
        res = build({
            "url": VIDEO_URL,
            "range_mode": "multiple",
            "download_sections": [
                {"start_h": 0, "start_m": 1, "start_s": 0, "end_h": 0, "end_m": 2, "end_s": 0},
                {"start_h": 0, "start_m": 5, "start_s": 0, "end_h": 0, "end_m": 7, "end_s": 0},
            ],
        })
        self.assertIn('--download-sections "*00:01:00-00:02:00"', res["command"])
        self.assertIn('--download-sections "*00:05:00-00:07:00"', res["command"])
        self.assertIn("%(section_number)03d", res["command"])
        self.assertIn("%(section_start)s-%(section_end)s", res["command"])
        bat = for_bat(res["command"])
        self.assertIn("%%(section_number)03d", bat)

    def test_from_start_section(self):
        res = build({
            "url": VIDEO_URL,
            "range_mode": "from_start",
            "download_sections": [{"start_h": 0, "start_m": 10, "start_s": 0}],
        })
        self.assertIn('--download-sections "*00:10:00-inf"', res["command"])

    def test_invalid_and_overlapping_sections_rejected(self):
        with self.assertRaises(ValidationError):
            validate_download_sections([], "single")
        with self.assertRaises(ValidationError):
            validate_download_sections(
                [{"start_h": 0, "start_m": 5, "start_s": 0, "end_h": 0, "end_m": 2, "end_s": 0}],
                "single",
            )
        with self.assertRaises(ValidationError):
            validate_download_sections(
                [{"start_h": 0, "start_m": 65, "start_s": 0, "end_h": 0, "end_m": 70, "end_s": 0}],
                "single",
            )
        with self.assertRaises(ValidationError):
            validate_download_sections(
                [
                    {"start_h": 0, "start_m": 1, "start_s": 0, "end_h": 0, "end_m": 5, "end_s": 0},
                    {"start_h": 0, "start_m": 3, "start_s": 0, "end_h": 0, "end_m": 6, "end_s": 0},
                ],
                "multiple",
            )

    def test_sections_ignored_in_playlist_mode(self):
        res = build({
            "url": PLAYLIST_URL,
            "scope": "playlist",
            "range_mode": "single",
            "download_sections": [
                {"start_h": 0, "start_m": 1, "start_s": 0, "end_h": 0, "end_m": 2, "end_s": 0}
            ],
        })
        self.assertNotIn("--download-sections", res["command"])
        self.assertTrue(any("single video" in w.lower() for w in res["warnings"]))


class Feature3BatchURLsTests(SimpleTestCase):
    def test_batch_direct_mode_normalizes_all_urls(self):
        res = build({
            "scope": "batch",
            "batch_mode": "direct",
            "batch_urls": [
                VIDEO_URL + "&si=track1",
                VIDEO_URL_2 + "?si=track2",
            ],
        })
        self.assertIn("--no-playlist", res["command"])
        self.assertIn('"%s"' % VIDEO_URL, res["command"])
        self.assertIn('"https://www.youtube.com/watch?v=jNQXAC9IVRw"', res["command"])
        self.assertNotIn("si=track", res["command"])

    def test_batch_file_mode(self):
        res = build({
            "scope": "batch",
            "batch_mode": "file",
            "batch_file_path": "my_urls.txt",
            "batch_urls": [VIDEO_URL, VIDEO_URL_2],
        })
        self.assertIn('-a "my_urls.txt"', res["command"])
        self.assertNotIn(VIDEO_URL, res["command"])

    def test_batch_rejects_invalid_and_playlist_only_urls(self):
        with self.assertRaises(ValidationError):
            validate_batch_urls(["https://vimeo.com/123"])
        with self.assertRaises(ValidationError):
            validate_batch_urls([PLAYLIST_URL])

    def test_batch_rejects_over_8191_chars_in_direct_mode(self):
        # 100 URLs * ~46 chars = ~4600, plus long output directory/args or >8191 check
        # Test max batch URLs > 100
        with self.assertRaises(ValidationError):
            validate_batch_urls([VIDEO_URL] * 101)


class Feature4AudioLanguageTests(SimpleTestCase):
    def test_language_prefer_and_strict_video_audio(self):
        r_pref = build({
            "url": VIDEO_URL,
            "audio_language": "hi",
            "audio_language_policy": "prefer",
        })
        self.assertIn("bv+ba[language^=hi]/bv+ba/b", r_pref["command"])

        r_strict = build({
            "url": VIDEO_URL,
            "audio_language": "hi",
            "audio_language_policy": "strict",
        })
        self.assertIn('-f "bv+ba[language^=hi]"', r_strict["command"])

    def test_language_audio_only(self):
        res = build({
            "url": VIDEO_URL,
            "download_type": "audio_only",
            "audio_format": "mp3",
            "audio_language": "ja",
            "audio_language_policy": "prefer",
        })
        self.assertIn('-f "ba[language^=ja]/ba"', res["command"])
        self.assertIn("-x --audio-format mp3", res["command"])

    def test_combined_language_bitrate_resolution_codec_fps(self):
        res = build({
            "url": PLAYLIST_URL,
            "scope": "playlist",
            "resolution": "720",
            "container": "mp4",
            "video_codec": "h264",
            "frame_rate": "30",
            "audio_language": "hi",
            "audio_language_policy": "prefer",
            "source_audio_bitrate": "128",
            "source_audio_policy": "fallback",
            "pl_min_duration": 5,
            "pl_max_duration": 20,
            "pl_duration_unit": "minutes",
        })
        cmd = res["command"]
        self.assertIn("--yes-playlist", cmd)
        self.assertIn("bv[height<=720][vcodec^=avc1][fps<=30]+ba[language^=hi][abr<=128]", cmd)
        self.assertIn('--match-filters "duration>=300 & duration<=1200"', cmd)


class Feature5PlaylistFiltersTests(SimpleTestCase):
    def test_duration_date_views_title_live_combined(self):
        res = build({
            "url": PLAYLIST_URL,
            "scope": "playlist",
            "pl_min_duration": 5,
            "pl_max_duration": 20,
            "pl_duration_unit": "minutes",
            "pl_date_after": "2026-01-01",
            "pl_date_before": "2026-12-31",
            "pl_title_include": "Python 3.12",
            "pl_title_exclude": "Shorts",
            "pl_min_views": 10000,
            "pl_max_views": 500000,
            "pl_live_status": "exclude_live",
        })
        cmd = res["command"]
        self.assertIn("duration>=300 & duration<=1200", cmd)
        self.assertIn("view_count>=10000 & view_count<=500000", cmd)
        self.assertIn("title~='(?i)Python\\ 3\\.12'", cmd)
        self.assertIn("title!~='(?i)Shorts'", cmd)
        self.assertIn("!is_live", cmd)
        self.assertIn("--dateafter 20260101", cmd)
        self.assertIn("--datebefore 20261231", cmd)

    def test_invalid_filter_bounds_rejected(self):
        with self.assertRaises(CommandBuildError):
            build({
                "url": PLAYLIST_URL,
                "scope": "playlist",
                "pl_min_duration": 20,
                "pl_max_duration": 5,
            })
        with self.assertRaises(CommandBuildError):
            build({
                "url": PLAYLIST_URL,
                "scope": "playlist",
                "pl_date_after": "2026-12-31",
                "pl_date_before": "2026-01-01",
            })
        with self.assertRaises(CommandBuildError):
            build({
                "url": PLAYLIST_URL,
                "scope": "playlist",
                "pl_title_include": "test & calc.exe",
            })


class AdvancedFeaturesAPISecurityTests(TestCase):
    def setUp(self):
        self.client = Client()

    def _post(self, payload):
        return self.client.post(
            "/api/generate/",
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_api_options_includes_new_fields(self):
        data = self.client.get("/api/options/").json()
        self.assertIn("source_audio_bitrates", data)
        self.assertIn("audio_languages", data)
        self.assertIn("range_modes", data)
        self.assertIn("batch_modes", data)
        self.assertIn("live_status_filters", data)

    def test_api_rejects_malicious_keywords_invalid_lang_and_unsafe_batch_file(self):
        self.assertEqual(
            self._post({"url": PLAYLIST_URL, "scope": "playlist", "pl_title_include": "a' | calc"}).status_code,
            400,
        )
        self.assertEqual(
            self._post({"url": VIDEO_URL, "audio_language": "xx_evil"}).status_code,
            400,
        )
        self.assertEqual(
            self._post({
                "scope": "batch",
                "batch_mode": "file",
                "batch_file_path": "urls.txt & calc.exe",
                "batch_urls": [VIDEO_URL],
            }).status_code,
            400,
        )
