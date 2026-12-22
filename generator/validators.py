"""
Validators for TubeCMD inputs.

All validators raise django.core.exceptions.ValidationError on invalid input.
"""

import re
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible

from . import constants


@deconstructible
class YouTubeURLValidator:
    """Validate and normalize a YouTube URL against an explicit hostname allowlist."""

    message = "Invalid YouTube URL."
    code = "invalid_youtube_url"

    def __call__(self, value):
        if not value or not isinstance(value, str):
            raise ValidationError(self.message, code=self.code)

        value = value.strip()
        if len(value) > 2048:
            raise ValidationError("URL is too long.", code="url_too_long")

        # Reject credentials, ports, and shell metacharacters up front.
        if "@" in value:
            raise ValidationError("URL credentials are not allowed.", code="url_credentials")
        try:
            parsed = urlparse(value)
        except ValueError:
            raise ValidationError(self.message, code=self.code)

        if parsed.scheme not in ("http", "https"):
            raise ValidationError("URL must use http or https.", code="url_scheme")

        hostname = (parsed.hostname or "").lower()
        if hostname not in constants.YOUTUBE_HOSTNAMES:
            raise ValidationError("Hostname is not a supported YouTube domain.", code="url_hostname")

        if parsed.port is not None:
            raise ValidationError("URL ports are not allowed.", code="url_port")

        # Reject control characters, whitespace, and quotes/backticks/percent/caret.
        if any(ch in constants.CONTROL_CHARS for ch in value):
            raise ValidationError("URL contains control characters.", code="url_control")
        if any(ch in ('"', "'", "`", " ", "\t", "^", "%", "!", "|", "<", ">", ";") for ch in value):
            raise ValidationError("URL contains unsafe characters.", code="url_unsafe")

        self._validate_path(parsed)

        return self.normalize(value)

    # -- path / id validation ----------------------------------------------
    def _validate_path(self, parsed):
        path = parsed.path or ""
        query = parse_qs(parsed.query, keep_blank_values=True)

        if parsed.hostname and parsed.hostname.lower() == "youtu.be":
            segments = [s for s in path.split("/") if s]
            if not segments:
                raise ValidationError(self.message, code=self.code)
            video_id = segments[-1]
            self._validate_video_id(video_id)
            if "list" in query:
                self._validate_playlist_id(query["list"][0])
        else:
            if path == "/watch":
                v = query.get("v", [None])[0]
                if not v:
                    raise ValidationError("Missing video ID (v parameter).", code="url_missing_id")
                self._validate_video_id(v)
                if "list" in query:
                    self._validate_playlist_id(query["list"][0])
            elif path.startswith("/shorts/"):
                video_id = path.split("/shorts/", 1)[1].split("/", 1)[0].split("?")[0]
                self._validate_video_id(video_id)
            elif path.startswith("/live/"):
                video_id = path.split("/live/", 1)[1].split("/", 1)[0].split("?")[0]
                self._validate_video_id(video_id)
            elif path == "/playlist":
                pl = query.get("list", [None])[0]
                if not pl:
                    raise ValidationError(
                        "Missing playlist ID (list parameter).", code="url_missing_playlist"
                    )
                self._validate_playlist_id(pl)
            else:
                raise ValidationError(self.message, code=self.code)

    @staticmethod
    def _validate_video_id(value):
        if not value or not re.match(constants.VIDEO_ID_REGEX, value):
            raise ValidationError("Invalid YouTube video ID.", code="url_invalid_id")

    @staticmethod
    def _validate_playlist_id(value):
        if not value or not re.match(constants.PLAYLIST_ID_REGEX, value):
            raise ValidationError("Invalid YouTube playlist ID.", code="url_invalid_playlist")

    # -- normalization ------------------------------------------------------
    @classmethod
    def normalize(cls, value):
        """Return a canonical YouTube URL with tracking parameters removed."""
        parsed = urlparse(value.strip())
        query = parse_qs(parsed.query, keep_blank_values=True)

        hostname = parsed.hostname.lower() if parsed.hostname else ""
        path = parsed.path or ""

        keep = {}
        if hostname == "youtu.be":
            segments = [s for s in path.split("/") if s]
            video_id = segments[-1] if segments else ""
            keep["v"] = video_id
            if "list" in query:
                keep["list"] = query["list"][0]
        else:
            if path == "/watch":
                keep["v"] = query.get("v", [None])[0]
                if "list" in query:
                    keep["list"] = query["list"][0]
            elif path.startswith("/shorts/"):
                keep["v"] = path.split("/shorts/", 1)[1].split("/", 1)[0].split("?")[0]
            elif path.startswith("/live/"):
                keep["v"] = path.split("/live/", 1)[1].split("/", 1)[0].split("?")[0]
            elif path == "/playlist":
                keep["list"] = query.get("list", [None])[0]

        if "list" in keep:
            new_url = "https://www.youtube.com/playlist?list=" + keep["list"]
            if "v" in keep and keep["v"]:
                new_url = (
                    "https://www.youtube.com/watch?v=" + keep["v"] + "&list=" + keep["list"]
                )
        elif "v" in keep:
            new_url = "https://www.youtube.com/watch?v=" + keep["v"]
        else:
            new_url = value.strip()

        return new_url


@deconstructible
class OutputPathValidator:
    """Validate an optional Windows output directory path."""

    message = "Invalid output directory path."
    code = "invalid_output_path"

    def __call__(self, value):
        if value is None:
            return ""
        value = str(value).strip().strip('"')
        if not value:
            return ""

        if len(value) > 260:
            raise ValidationError("Path is too long.", code="path_too_long")

        if any(ch in constants.CONTROL_CHARS for ch in value):
            raise ValidationError("Path contains control characters.", code="path_control")

        # Shell metacharacters that could alter a CMD command are forbidden.
        forbidden = constants.SHELL_METACHARS - set(" .-_")
        if any(ch in forbidden for ch in value):
            raise ValidationError("Path contains shell metacharacters.", code="path_metachar")

        # Basic shape check: drive letter, UNC, or relative path.
        if not re.match(r"^(?:[A-Za-z]:[\\/]|\\\\[^\\\\]+|[.A-Za-z0-9 _\\-]+)", value):
            raise ValidationError(self.message, code=self.code)

        return value


@deconstructible
class FilenameTemplateValidator:
    """Validate a custom yt-dlp output template against an explicit field allowlist."""

    message = "Invalid filename template."
    code = "invalid_template"

    FIELD_RE = re.compile(r"%\(([a-z_]+)\)(?:0\d+d|s)")

    def __call__(self, value):
        if not value:
            return "%(title)s.%(ext)s"
        value = str(value).strip()
        if len(value) > 200:
            raise ValidationError("Template is too long.", code="template_too_long")

        # Every %(field)s must be in the allowlist.
        for field in self.FIELD_RE.findall(value):
            if field not in constants.ALLOWED_TEMPLATE_FIELDS:
                raise ValidationError(
                    f"Template field '%({field})s' is not allowed.", code="template_field"
                )

        # Literal characters must be safe.
        literals = self.FIELD_RE.sub("", value)
        for ch in literals:
            if ch not in constants.SAFE_LITERAL_CHARS:
                raise ValidationError(
                    "Unsafe character in template: %r" % ch, code="template_char"
                )

        # Reject bare percent signs not part of a field.
        if "%" in literals:
            raise ValidationError("Bare percent signs are not allowed.", code="template_percent")

        # Prevent environment-variable expansion style patterns.
        if re.match(r"^%[A-Za-z_]+%$", value.strip("%")):
            raise ValidationError(
                "Template must not be an environment variable.", code="template_envvar"
            )

        return value


@deconstructible
class PlaylistItemsValidator:
    """Validate playlist item selections such as 1:10, 1,3,5, 5:15."""

    message = "Invalid playlist item selection."
    code = "invalid_playlist_items"

    ITEM_RE = re.compile(r"^\d+$")
    RANGE_RE = re.compile(r"^(\d+):(\d+)$")

    def __call__(self, value):
        if not value:
            return ""
        value = str(value).strip()
        if len(value) > 100:
            raise ValidationError("Selection is too long.", code="selection_too_long")

        for part in value.split(","):
            part = part.strip()
            if not part:
                raise ValidationError("Empty playlist item.", code=self.code)
            m = self.RANGE_RE.match(part)
            if m:
                start, end = int(m.group(1)), int(m.group(2))
                if start < 1 or end < 1:
                    raise ValidationError("Playlist indices must be >= 1.", code=self.code)
                if start > end:
                    raise ValidationError(
                        "Playlist range start must be <= end.", code=self.code
                    )
            elif self.ITEM_RE.match(part):
                if int(part) < 1:
                    raise ValidationError("Playlist indices must be >= 1.", code=self.code)
            else:
                raise ValidationError("Invalid playlist item: %r" % part, code=self.code)
        return value


@deconstructible
class NonNegativeIntegerValidator:
    def __init__(self, minimum=0, maximum=None, message=None):
        self.minimum = minimum
        self.maximum = maximum
        self.message = message

    def __call__(self, value):
        if value in (None, ""):
            return None
        try:
            ivalue = int(value)
        except (TypeError, ValueError):
            raise ValidationError("Must be a whole number.", code="not_integer")
        if ivalue < self.minimum:
            raise ValidationError("Must be at least %d." % self.minimum, code="too_low")
        if self.maximum is not None and ivalue > self.maximum:
            raise ValidationError("Must be at most %d." % self.maximum, code="too_high")
        return ivalue


@deconstructible
class SizeValidator:
    """Validate a file size or speed limit such as 500K, 10M, 1.5G."""

    SIZE_RE = re.compile(r"^\d+(?:\.\d+)?[KMG]?$", re.IGNORECASE)

    def __call__(self, value):
        if not value:
            return ""
        value = str(value).strip()
        if len(value) > 20:
            raise ValidationError("Value is too long.", code="size_too_long")
        if not self.SIZE_RE.match(value):
            raise ValidationError(
                "Use a number with optional K/M/G suffix (e.g. 500K).",
                code="invalid_size",
            )
        return value


@deconstructible
class SafeKeywordValidator:
    """Validate a literal title filter keyword without shell metacharacters or quotes."""

    FORBIDDEN = constants.SHELL_METACHARS | constants.CONTROL_CHARS | {"'", '"', "\\"}

    def __call__(self, value):
        if not value:
            return ""
        value = str(value).strip()
        if len(value) > 100:
            raise ValidationError("Keyword is too long (max 100 characters).", code="keyword_too_long")
        if any(ch in self.FORBIDDEN for ch in value):
            raise ValidationError(
                "Keyword contains unsafe or unsupported characters.",
                code="keyword_unsafe",
            )
        return value


def validate_download_sections(sections, range_mode):
    """Validate timestamp sections and detect duplicates or overlaps."""
    if range_mode == "entire" or not sections:
        if range_mode != "entire" and not sections:
            raise ValidationError("At least one time range is required.", code="sections_empty")
        return []

    if not isinstance(sections, list):
        raise ValidationError("Download sections must be a list.", code="sections_type")

    if len(sections) > constants.MAX_DOWNLOAD_SECTIONS:
        raise ValidationError(
            f"Maximum {constants.MAX_DOWNLOAD_SECTIONS} time ranges allowed.",
            code="sections_too_many",
        )

    if range_mode in ("single", "from_start") and len(sections) > 1:
        sections = [sections[0]]

    def _to_int(val, field):
        if val in (None, ""):
            return 0
        try:
            iv = int(val)
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid {field} value.", code="invalid_timestamp")
        return iv

    parsed = []
    for idx, sec in enumerate(sections, start=1):
        if not isinstance(sec, dict):
            raise ValidationError(f"Range {idx}: invalid format.", code="invalid_timestamp")
        sh = _to_int(sec.get("start_h"), "start hours")
        sm = _to_int(sec.get("start_m"), "start minutes")
        ss = _to_int(sec.get("start_s"), "start seconds")
        if sh < 0 or sh > 99:
            raise ValidationError(f"Range {idx}: start hours must be between 0 and 99.", code="invalid_timestamp")
        if not (0 <= sm <= 59) or not (0 <= ss <= 59):
            raise ValidationError(f"Range {idx}: start minutes and seconds must be 0–59.", code="invalid_timestamp")
        start_sec = sh * 3600 + sm * 60 + ss
        start_str = f"{sh:02d}:{sm:02d}:{ss:02d}"

        if range_mode == "from_start":
            parsed.append({
                "start_sec": start_sec,
                "end_sec": None,
                "start_str": start_str,
                "end_str": "inf",
                "duration_sec": None,
            })
            continue

        eh = _to_int(sec.get("end_h"), "end hours")
        em = _to_int(sec.get("end_m"), "end minutes")
        es = _to_int(sec.get("end_s"), "end seconds")
        if eh < 0 or eh > 99:
            raise ValidationError(f"Range {idx}: end hours must be between 0 and 99.", code="invalid_timestamp")
        if not (0 <= em <= 59) or not (0 <= es <= 59):
            raise ValidationError(f"Range {idx}: end minutes and seconds must be 0–59.", code="invalid_timestamp")
        end_sec = eh * 3600 + em * 60 + es
        if end_sec <= start_sec:
            raise ValidationError(
                f"Range {idx}: end time must be greater than start time.",
                code="invalid_range_order",
            )
        end_str = f"{eh:02d}:{em:02d}:{es:02d}"
        parsed.append({
            "start_sec": start_sec,
            "end_sec": end_sec,
            "start_str": start_str,
            "end_str": end_str,
            "duration_sec": end_sec - start_sec,
        })

    # Detect duplicate or overlapping bounded ranges.
    if range_mode != "from_start" and len(parsed) > 1:
        ordered = sorted(parsed, key=lambda r: (r["start_sec"], r["end_sec"]))
        for i in range(1, len(ordered)):
            prev = ordered[i - 1]
            curr = ordered[i]
            if curr["start_sec"] == prev["start_sec"] and curr["end_sec"] == prev["end_sec"]:
                raise ValidationError("Duplicate time ranges are not allowed.", code="duplicate_range")
            if curr["start_sec"] < prev["end_sec"]:
                raise ValidationError(
                    f"Overlapping time ranges detected ({prev['start_str']}–{prev['end_str']} and {curr['start_str']}–{curr['end_str']}).",
                    code="overlapping_range",
                )

    return parsed


def validate_batch_urls(urls):
    """Validate and normalize a list of single-video YouTube URLs for batch mode."""
    if not isinstance(urls, list):
        raise ValidationError("batch_urls must be a list.", code="batch_type")
    cleaned = [str(u).strip() for u in urls if str(u).strip()]
    if not cleaned:
        raise ValidationError("Enter at least one YouTube URL for batch download.", code="batch_empty")
    if len(cleaned) > constants.MAX_BATCH_URLS:
        raise ValidationError(
            f"Maximum {constants.MAX_BATCH_URLS} URLs allowed per batch.",
            code="batch_too_many",
        )

    url_validator = YouTubeURLValidator()
    normalized = []
    errors = []
    for idx, raw in enumerate(cleaned, start=1):
        try:
            norm = url_validator(raw)
        except ValidationError as exc:
            errors.append(f"Line {idx}: {exc.message}")
            continue
        if norm.startswith("https://www.youtube.com/playlist?"):
            errors.append(f"Line {idx}: Playlist-only URLs are not supported in Multiple URLs mode.")
            continue
        normalized.append(norm)

    if errors:
        raise ValidationError(" ".join(errors), code="batch_invalid_urls")

    return normalized
