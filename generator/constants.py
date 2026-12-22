"""
Allowlists and constants used by the TubeCMD command-generation engine.

Every value a user may submit is validated against these explicit allowlists.
Nothing outside these lists ever reaches the generated command.
"""

# ---------------------------------------------------------------------------
# YouTube
# ---------------------------------------------------------------------------
YOUTUBE_HOSTNAMES = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}

VIDEO_ID_REGEX = r"^[A-Za-z0-9_-]{11}$"
PLAYLIST_ID_REGEX = r"^[A-Za-z0-9_-]{10,}$"

# Tracking / referral parameters stripped during normalization.
TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "igsc",
    "igshid",
    "si",
    "feature",
    "app",
    "desktop",
    "has_verified",
}

# ---------------------------------------------------------------------------
# Download scope
# ---------------------------------------------------------------------------
SCOPE_SINGLE = "single"
SCOPE_PLAYLIST = "playlist"
SCOPE_BATCH = "batch"
SCOPES = {SCOPE_SINGLE, SCOPE_PLAYLIST, SCOPE_BATCH}

# ---------------------------------------------------------------------------
# Download types
# ---------------------------------------------------------------------------
TYPE_VIDEO_AUDIO = "video_audio"
TYPE_AUDIO_ONLY = "audio_only"
TYPE_VIDEO_ONLY = "video_only"
DOWNLOAD_TYPES = {TYPE_VIDEO_AUDIO, TYPE_AUDIO_ONLY, TYPE_VIDEO_ONLY}

# ---------------------------------------------------------------------------
# Containers
# ---------------------------------------------------------------------------
CONTAINER_MP4 = "mp4"
CONTAINER_MKV = "mkv"
CONTAINER_WEBM = "webm"
CONTAINERS = {CONTAINER_MP4, CONTAINER_MKV, CONTAINER_WEBM}

DEFAULT_CONTAINER = {
    TYPE_VIDEO_AUDIO: CONTAINER_MP4,
    TYPE_AUDIO_ONLY: "mp3",
    TYPE_VIDEO_ONLY: CONTAINER_MP4,
}

# ---------------------------------------------------------------------------
# Resolutions (max height in pixels; None = best available)
# ---------------------------------------------------------------------------
RESOLUTIONS = {
    "best": None,
    "4320": 4320,
    "2160": 2160,
    "1440": 1440,
    "1080": 1080,
    "720": 720,
    "480": 480,
    "360": 360,
    "240": 240,
    "144": 144,
}

# ---------------------------------------------------------------------------
# Video codecs
# ---------------------------------------------------------------------------
CODEC_AUTOMATIC = "automatic"
CODEC_H264 = "h264"
CODEC_H265 = "h265"
CODEC_AV1 = "av1"
CODEC_VP9 = "vp9"
VIDEO_CODECS = {
    CODEC_AUTOMATIC,
    CODEC_H264,
    CODEC_H265,
    CODEC_AV1,
    CODEC_VP9,
}

# yt-dlp video codec substring matches (codecs are like avc1.64001E, vp9.0, ...)
CODEC_MATCH = {
    CODEC_H264: "[vcodec^=avc1]",
    CODEC_H265: "[vcodec^=hevc]",
    CODEC_AV1: "[vcodec^=av01]",
    CODEC_VP9: "[vcodec^=vp9]",
}

# Container / codec combinations that yt-dlp / FFmpeg cannot produce.
INCOMPATIBLE_CODEC_CONTAINER = {
    (CONTAINER_WEBM, CODEC_H264),
    (CONTAINER_WEBM, CODEC_H265),
}

# ---------------------------------------------------------------------------
# Frame rates (max fps; None = automatic)
# ---------------------------------------------------------------------------
FRAME_RATES = {
    "automatic": None,
    "24": 24,
    "25": 25,
    "30": 30,
    "50": 50,
    "60": 60,
}

# ---------------------------------------------------------------------------
# Source audio quality (for Video + Audio mode)
# ---------------------------------------------------------------------------
SOURCE_AUDIO_BITRATES = {
    "best": None,
    "256": 256,
    "192": 192,
    "160": 160,
    "128": 128,
    "96": 96,
    "64": 64,
    "48": 48,
    "32": 32,
}
SOURCE_AUDIO_POLICIES = {"fallback", "strict"}

# ---------------------------------------------------------------------------
# Audio languages (dubbed / multi-track audio selection)
# ---------------------------------------------------------------------------
AUDIO_LANGUAGES = {
    "automatic": "Automatic",
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "ja": "Japanese",
    "ko": "Korean",
    "zh": "Chinese",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "ta": "Tamil",
    "te": "Telugu",
    "bn": "Bengali",
    "pt": "Portuguese",
    "ar": "Arabic",
}
AUDIO_LANGUAGE_POLICIES = {"prefer", "strict"}

# ---------------------------------------------------------------------------
# Timestamp-based download sections
# ---------------------------------------------------------------------------
RANGE_MODES = {"entire", "single", "multiple", "from_start"}
MAX_DOWNLOAD_SECTIONS = 20

# ---------------------------------------------------------------------------
# Batch URLs
# ---------------------------------------------------------------------------
BATCH_MODES = {"direct", "file"}
MAX_BATCH_URLS = 100
WINDOWS_CMD_WARN_LEN = 7500
WINDOWS_CMD_MAX_LEN = 8191

# ---------------------------------------------------------------------------
# Playlist filtering
# ---------------------------------------------------------------------------
DURATION_UNITS = {"seconds": 1, "minutes": 60, "hours": 3600}
LIVE_STATUS_FILTERS = {"all", "exclude_live", "recorded_only"}

# ---------------------------------------------------------------------------
# Audio
# ---------------------------------------------------------------------------
AUDIO_FORMATS = {"mp3", "m4a", "aac", "opus", "wav", "flac", "ogg"}
AUDIO_FORMAT_ARGS = {
    "mp3": "mp3",
    "m4a": "m4a",
    "aac": "aac",
    "opus": "opus",
    "wav": "wav",
    "flac": "flac",
    "ogg": "vorbis",
}
LOSSLESS_AUDIO = {"wav", "flac"}

DEFAULT_AUDIO_FORMAT = {
    TYPE_AUDIO_ONLY: "mp3",
}

AUDIO_QUALITIES = {
    "best": "0",
    "320": "320K",
    "256": "256K",
    "192": "192K",
    "160": "160K",
    "128": "128K",
    "96": "96K",
    "64": "64K",
}

# ---------------------------------------------------------------------------
# Playlist
# ---------------------------------------------------------------------------
PLAYLIST_SELECTIONS = {
    "all",
    "first",
    "last",
    "single",
    "custom",
    "range",
    "multi",
}

PLAYLIST_FOLDER_OPTIONS = {
    "folder",
    "directory",
    "number",
    "title",
    "id",
}

# ---------------------------------------------------------------------------
# Filename templates
# ---------------------------------------------------------------------------
FILENAME_TEMPLATES = {
    "title": "%(title)s.%(ext)s",
    "id": "%(id)s.%(ext)s",
    "title_id": "%(title)s - %(id)s.%(ext)s",
    "uploader_title": "%(uploader)s - %(title)s.%(ext)s",
    "date_title": "%(upload_date)s - %(title)s.%(ext)s",
    "playlist_title": "%(playlist_index)03d - %(title)s.%(ext)s",
    "custom": "custom",
}

# Template fields permitted in a custom filename pattern.
ALLOWED_TEMPLATE_FIELDS = {
    "title",
    "id",
    "uploader",
    "upload_date",
    "playlist_index",
    "playlist_title",
    "ext",
    "autonumber",
    "section_number",
    "section_start",
    "section_end",
    "section_title",
}

# Safe literal characters allowed inside a custom template (besides fields).
SAFE_LITERAL_CHARS = set(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .-_()[]'"
)

# ---------------------------------------------------------------------------
# Subtitles
# ---------------------------------------------------------------------------
SUBTITLE_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "ja": "Japanese",
    "ko": "Korean",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "all": "All available languages",
}

SUBTITLE_FORMATS = {"original", "srt", "vtt"}

# ---------------------------------------------------------------------------
# Thumbnails
# ---------------------------------------------------------------------------
THUMBNAIL_CONVERT = {"jpg", "png"}

# ---------------------------------------------------------------------------
# Advanced options: numeric limits
# ---------------------------------------------------------------------------
MAX_RETRIES = 100
MAX_FRAGMENT_RETRIES = 100
MAX_CONCURRENT_FRAGMENTS = 32
MAX_DOWNLOADS = 10000

# ---------------------------------------------------------------------------
# Target shell
# ---------------------------------------------------------------------------
TARGET_SHELL_CMD = "cmd"
TARGET_SHELL_BAT = "bat"
TARGET_SHELLS = {TARGET_SHELL_CMD, TARGET_SHELL_BAT}

# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------
MAX_HISTORY_ENTRIES = 50

# ---------------------------------------------------------------------------
# Shell metacharacters / control characters that must never reach a command
# ---------------------------------------------------------------------------
SHELL_METACHARS = set("&|<>();`*?[]{}!=,~%^\"'$")
CONTROL_CHARS = set(chr(i) for i in range(0, 32)) | {chr(127)}
