from django.test import SimpleTestCase

from generator import constants
from generator.services.command_builder import CommandBuildError, build, for_bat


VIDEO_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLrAXtmErZgOeiKm4sgNOknGvNjby9efdf"


class CommandBuilderTests(SimpleTestCase):
    def test_single_video_default_mp4(self):
        res = build({"url": VIDEO_URL})
        self.assertTrue(res["success"])
        self.assertIn("--no-playlist", res["command"])
        self.assertIn('-f "bv+ba/b"', res["command"])
        self.assertIn("--merge-output-format mp4", res["command"])
        self.assertIn("--remux-video mp4", res["command"])
        self.assertIn("--windows-filenames", res["command"])
        self.assertTrue(res["command"].endswith('"%s"' % VIDEO_URL))

    def test_all_resolutions(self):
        for key, height in constants.RESOLUTIONS.items():
            res = build({"url": VIDEO_URL, "resolution": key})
            if height is None:
                self.assertIn('-f "bv+ba/b"', res["command"])
            else:
                self.assertIn(f'-f "bv[height<={height}]+ba/b[height<={height}]"', res["command"])

    def test_all_containers_and_convert_mode(self):
        for c in constants.CONTAINERS:
            res = build({"url": VIDEO_URL, "container": c, "output_handling": "convert"})
            self.assertIn(f"--merge-output-format {c}", res["command"])
            self.assertIn(f"--recode-video {c}", res["command"])
            self.assertTrue(any("re-encode" in w.lower() for w in res["warnings"]))

    def test_video_only_silent_mp4(self):
        res = build({"url": VIDEO_URL, "download_type": "video_only", "container": "mp4"})
        self.assertIn('-f "bv"', res["command"])
        self.assertIn("--remux-video mp4", res["command"])
        self.assertNotIn("--merge-output-format", res["command"])

    def test_audio_only_formats_and_lossless_warning(self):
        for fmt in constants.AUDIO_FORMATS:
            res = build({"url": VIDEO_URL, "download_type": "audio_only", "audio_format": fmt, "audio_quality": "320"})
            expected_arg = constants.AUDIO_FORMAT_ARGS[fmt]
            self.assertIn(f"-x --audio-format {expected_arg}", res["command"])
            if fmt in constants.LOSSLESS_AUDIO:
                self.assertNotIn("--audio-quality", res["command"])
                self.assertTrue(len(res["warnings"]) > 0)
            else:
                self.assertIn("--audio-quality 320K", res["command"])

    def test_incompatible_codec_container_warns_and_ignores(self):
        res = build({"url": VIDEO_URL, "container": "webm", "video_codec": "h264"})
        self.assertNotIn("avc1", res["command"])
        self.assertTrue(any("WEBM" in w for w in res["warnings"]))

    def test_codec_and_framerate_with_best_resolution(self):
        res = build({"url": VIDEO_URL, "resolution": "best", "video_codec": "h264", "frame_rate": "60"})
        self.assertIn('-f "bv[vcodec^=avc1][fps<=60]+ba/b[fps<=60]"', res["command"])

    def test_playlist_selections_and_mutually_exclusive_order(self):
        res = build({
            "url": PLAYLIST_URL,
            "scope": "playlist",
            "playlist_selection": "multi",
            "playlist_items": "1:10,15,20:25",
            "playlist_reverse": True,
            "playlist_random": True,
            "playlist_folder": True,
            "playlist_number": True,
            "playlist_include_id": True,
        })
        self.assertIn("--yes-playlist", res["command"])
        self.assertIn("--playlist-items 1:10,15,20:25", res["command"])
        self.assertIn("--playlist-reverse", res["command"])
        self.assertNotIn("--playlist-random", res["command"])
        self.assertTrue(any("mutually exclusive" in w.lower() for w in res["warnings"]))
        self.assertIn("%(playlist_title)s/%(playlist_index)03d - %(title)s [%(id)s].%(ext)s", res["command"])

    def test_playlist_first_and_last(self):
        r1 = build({"url": PLAYLIST_URL, "scope": "playlist", "playlist_selection": "first", "playlist_items": "5"})
        self.assertIn("--playlist-items 1:5", r1["command"])
        r2 = build({"url": PLAYLIST_URL, "scope": "playlist", "playlist_selection": "last", "playlist_items": "5"})
        self.assertIn("--playlist-items -5:-1", r2["command"])

    def test_subtitles_thumbnails_metadata_and_directory(self):
        res = build({
            "url": VIDEO_URL,
            "output_directory": r"D:\My Videos",
            "download_subtitles": True,
            "auto_subtitles": True,
            "embed_subtitles": True,
            "subtitle_languages": ["en", "ja"],
            "subtitle_format": "srt",
            "write_thumbnail": True,
            "convert_thumbnail": "jpg",
            "embed_thumbnail": True,
            "embed_metadata": True,
            "embed_chapters": True,
            "save_description": True,
            "save_info_json": True,
        })
        cmd = res["command"]
        self.assertIn('-P "D:\\My Videos"', cmd)
        self.assertIn("--write-sub", cmd)
        self.assertIn("--write-auto-sub", cmd)
        self.assertIn("--sub-lang en,ja", cmd)
        self.assertIn("--sub-format srt", cmd)
        self.assertIn("--embed-subs", cmd)
        self.assertIn("--write-thumbnail", cmd)
        self.assertIn("--convert-thumbnail jpg", cmd)
        self.assertIn("--embed-thumbnail", cmd)
        self.assertIn("--embed-metadata", cmd)
        self.assertIn("--embed-chapters", cmd)
        self.assertIn("--write-description", cmd)
        self.assertIn("--write-info-json", cmd)

    def test_advanced_options_and_bat_escaping(self):
        res = build({
            "url": VIDEO_URL,
            "resume": True,
            "skip_existing": True,
            "ignore_errors": True,
            "retries": 5,
            "fragment_retries": 3,
            "concurrent_fragments": 4,
            "speed_limit": "2M",
            "min_filesize": "5M",
            "max_filesize": "500M",
            "max_downloads": 10,
            "download_archive": r"D:\TubeCMD\archive.txt",
            "skip_download": True,
        })
        cmd = res["command"]
        self.assertIn("--continue", cmd)
        self.assertIn("--no-overwrites", cmd)
        self.assertIn("--ignore-errors", cmd)
        self.assertIn("--retries 5", cmd)
        self.assertIn("--fragment-retries 3", cmd)
        self.assertIn("--concurrent-fragments 4", cmd)
        self.assertIn("--limit-rate 2M", cmd)
        self.assertIn("--min-filesize 5M", cmd)
        self.assertIn("--max-filesize 500M", cmd)
        self.assertIn("--max-downloads 10", cmd)
        self.assertIn('--download-archive "D:\\TubeCMD\\archive.txt"', cmd)
        self.assertIn("--skip-download", cmd)

        bat = for_bat(cmd)
        self.assertIn("%%(title)s.%%(ext)s", bat)

    def test_invalid_resolution_raises(self):
        with self.assertRaises(CommandBuildError):
            build({"url": VIDEO_URL, "resolution": "99999"})
