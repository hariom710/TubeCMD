from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from generator.validators import (
    FilenameTemplateValidator,
    OutputPathValidator,
    PlaylistItemsValidator,
    SizeValidator,
    YouTubeURLValidator,
)


class YouTubeURLValidatorTests(SimpleTestCase):
    def setUp(self):
        self.v = YouTubeURLValidator()

    def test_valid_watch_url_strips_tracking(self):
        out = self.v("https://www.youtube.com/watch?v=dQw4w9WgXcQ&si=abc123&utm_source=x")
        self.assertEqual(out, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    def test_valid_youtu_be(self):
        out = self.v("https://youtu.be/dQw4w9WgXcQ?t=42")
        self.assertEqual(out, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    def test_valid_shorts(self):
        out = self.v("https://www.youtube.com/shorts/dQw4w9WgXcQ")
        self.assertEqual(out, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    def test_valid_live(self):
        out = self.v("https://www.youtube.com/live/dQw4w9WgXcQ")
        self.assertEqual(out, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    def test_valid_music(self):
        out = self.v("https://music.youtube.com/watch?v=dQw4w9WgXcQ")
        self.assertEqual(out, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    def test_valid_playlist(self):
        out = self.v("https://www.youtube.com/playlist?list=PLrAXtmErZgOeiKm4sgNOknGvNjby9efdf")
        self.assertEqual(
            out,
            "https://www.youtube.com/playlist?list=PLrAXtmErZgOeiKm4sgNOknGvNjby9efdf",
        )

    def test_video_with_playlist_param(self):
        out = self.v(
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PLrAXtmErZgOeiKm4sgNOknGvNjby9efdf"
        )
        self.assertEqual(
            out,
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PLrAXtmErZgOeiKm4sgNOknGvNjby9efdf",
        )

    def test_reject_non_youtube_domain(self):
        with self.assertRaises(ValidationError):
            self.v("https://vimeo.com/123456")

    def test_reject_fake_youtube_domain(self):
        for url in [
            "https://youtube.com.evil.com/watch?v=dQw4w9WgXcQ",
            "https://notyoutube.com/watch?v=dQw4w9WgXcQ",
            "https://myyoutube.com/watch?v=dQw4w9WgXcQ",
        ]:
            with self.assertRaises(ValidationError):
                self.v(url)

    def test_reject_invalid_video_id(self):
        with self.assertRaises(ValidationError):
            self.v("https://www.youtube.com/watch?v=short")

    def test_reject_credentials_and_ports(self):
        with self.assertRaises(ValidationError):
            self.v("https://user:pass@www.youtube.com/watch?v=dQw4w9WgXcQ")
        with self.assertRaises(ValidationError):
            self.v("https://www.youtube.com:8443/watch?v=dQw4w9WgXcQ")

    def test_reject_shell_injection_and_malformed(self):
        for bad in [
            'https://www.youtube.com/watch?v=dQw4w9WgXcQ" & calc.exe',
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ|whoami",
            "javascript:alert(1)",
            "not a url",
        ]:
            with self.assertRaises(ValidationError):
                self.v(bad)


class OtherValidatorsTests(SimpleTestCase):
    def test_output_path_valid_and_invalid(self):
        v = OutputPathValidator()
        self.assertEqual(v(r"D:\YouTube\My Videos"), r"D:\YouTube\My Videos")
        for bad in [r"D:\YT & calc", r"D:\YT%PATH%", r"D:\YT!VAR!", "D:\\YT\ncalc"]:
            with self.assertRaises(ValidationError):
                v(bad)

    def test_filename_template_validator(self):
        v = FilenameTemplateValidator()
        self.assertEqual(v("%(title)s - %(id)s.%(ext)s"), "%(title)s - %(id)s.%(ext)s")
        self.assertEqual(v("%(playlist_index)03d - %(title)s.%(ext)s"), "%(playlist_index)03d - %(title)s.%(ext)s")
        for bad in ["%(unknown_field)s.%(ext)s", "%PATH%", "$(whoami).%(ext)s", "a&b.%(ext)s"]:
            with self.assertRaises(ValidationError):
                v(bad)

    def test_playlist_items_validator(self):
        v = PlaylistItemsValidator()
        self.assertEqual(v("1:10,15,20:25"), "1:10,15,20:25")
        for bad in ["0", "10:5", "1,,3", "abc"]:
            with self.assertRaises(ValidationError):
                v(bad)

    def test_size_validator(self):
        v = SizeValidator()
        self.assertEqual(v("500K"), "500K")
        self.assertEqual(v("1.5G"), "1.5G")
        with self.assertRaises(ValidationError):
            v("500KB;calc")
