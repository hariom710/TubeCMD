"""
TubeCMD command-generation engine.

Receives structured settings, validates them against explicit allowlists,
normalizes the YouTube URL, builds yt-dlp arguments in a deterministic order,
and produces a human-readable Windows CMD command.

The engine never executes the command it builds.
"""

from . import youtube_validator
from . import filename_builder

from .. import constants
from ..validators import (
    OutputPathValidator,
    PlaylistItemsValidator,
    NonNegativeIntegerValidator,
    FilenameTemplateValidator,
    SizeValidator,
)

# yt-dlp arguments that must never be emitted because they bypass platform
# controls or execute code.
FORBIDDEN_ARGS = {
    "--username",
    "--password",
    "--netrc",
    "--cookies",
    "--cookies-from-browser",
    "--proxy",
    "--sponsorblock",
    "--compat-options",
}

REQUIRED_NOTICE = (
    "Only download content you own or have permission to download. "
    "TubeCMD generates commands for you to run locally; it never downloads "
    "or executes anything on your behalf."
)


class CommandBuildError(Exception):
    """Raised when settings cannot be turned into a valid command."""


def _get(settings, name, default=None):
    val = settings.get(name, default)
    return default if val in (None, "") else val


def _require_allowlist(value, allowed, field):
    if value not in allowed:
        raise CommandBuildError("Invalid value for %s: %r" % (field, value))


def _quote_windows(value):
    """Quote a Windows path / URL for CMD, escaping embedded double quotes."""
    return '"%s"' % str(value).replace('"', '""')


def _bat_escape(command):
    """Escape a command for storage in a .bat file (double all percent signs)."""
    return command.replace("%", "%%")


def build(settings):
    """
    Build a yt-dlp Windows CMD command from structured settings.

    Returns a dict:
        {
            "success": True,
            "command": str,
            "normalized_url": str,
            "warnings": [str],
            "summary": {...},
            "arguments": [str],
        }
    """
    warnings = []
    arguments = []

    # ------------------------------------------------------------------
    # 1. Validate & normalize URL
    # ------------------------------------------------------------------
    raw_url = _get(settings, "url", "")
    if not raw_url:
        raise CommandBuildError("A YouTube URL is required.")

    try:
        normalized_url = youtube_validator.YouTubeURLValidator()(raw_url)
    except Exception as exc:
        raise CommandBuildError(str(exc))

    # ------------------------------------------------------------------
    # 2. Validate scalar settings against allowlists
    # ------------------------------------------------------------------
    scope = _get(settings, "scope", constants.SCOPE_SINGLE)
    _require_allowlist(scope, constants.SCOPES, "scope")

    download_type = _get(settings, "download_type", constants.TYPE_VIDEO_AUDIO)
    _require_allowlist(download_type, constants.DOWNLOAD_TYPES, "download_type")

    container = _get(settings, "container", None) or ""
    if download_type != constants.TYPE_AUDIO_ONLY:
        if not container:
            container = constants.DEFAULT_CONTAINER[download_type]
        _require_allowlist(container, constants.CONTAINERS, "container")
    else:
        # Audio-only has no video container; the audio format is the target.
        container = container or constants.DEFAULT_CONTAINER[download_type]

    resolution = _get(settings, "resolution", "best")
    _require_allowlist(resolution, constants.RESOLUTIONS, "resolution")
    max_height = constants.RESOLUTIONS[resolution]

    video_codec = _get(settings, "video_codec", constants.CODEC_AUTOMATIC)
    _require_allowlist(video_codec, constants.VIDEO_CODECS, "video_codec")

    frame_rate = _get(settings, "frame_rate", "automatic")
    _require_allowlist(frame_rate, constants.FRAME_RATES, "frame_rate")
    max_fps = constants.FRAME_RATES[frame_rate]

    audio_format = _get(settings, "audio_format", "mp3")
    _require_allowlist(audio_format, constants.AUDIO_FORMATS, "audio_format")

    audio_quality = _get(settings, "audio_quality", "best")
    _require_allowlist(audio_quality, constants.AUDIO_QUALITIES, "audio_quality")

    output_handling = _get(settings, "output_handling", "preserve")
    _require_allowlist(output_handling, {"preserve", "convert"}, "output_handling")

    output_directory = _get(settings, "output_directory", "") or ""
    try:
        output_directory = OutputPathValidator()(output_directory)
    except Exception as exc:
        raise CommandBuildError(str(exc))

    playlist_selection = _get(settings, "playlist_selection", "all")
    _require_allowlist(playlist_selection, constants.PLAYLIST_SELECTIONS, "playlist_selection")

    playlist_items_raw = _get(settings, "playlist_items", "") or ""
    try:
        playlist_items = PlaylistItemsValidator()(playlist_items_raw)
    except Exception as exc:
        raise CommandBuildError(str(exc))

    playlist_reverse = bool(_get(settings, "playlist_reverse", False))
    playlist_random = bool(_get(settings, "playlist_random", False))

    filename_template = _get(settings, "filename_template", "title")
    _require_allowlist(filename_template, constants.FILENAME_TEMPLATES, "filename_template")

    custom_template = _get(settings, "custom_template", "") or ""
    try:
        custom_template = FilenameTemplateValidator()(custom_template)
    except Exception as exc:
        raise CommandBuildError(str(exc))

    subtitle_languages = _get(settings, "subtitle_languages", []) or []
    if not isinstance(subtitle_languages, list):
        raise CommandBuildError("subtitle_languages must be a list.")
    for lang in subtitle_languages:
        if lang not in constants.SUBTITLE_LANGUAGES:
            raise CommandBuildError("Invalid subtitle language: %r" % lang)

    subtitle_format = _get(settings, "subtitle_format", "original")
    _require_allowlist(subtitle_format, constants.SUBTITLE_FORMATS, "subtitle_format")

    target_shell = _get(settings, "target_shell", constants.TARGET_SHELL_CMD)
    _require_allowlist(target_shell, constants.TARGET_SHELLS, "target_shell")

    # ------------------------------------------------------------------
    # Boolean flags
    # ------------------------------------------------------------------
    def flag(name):
        return bool(_get(settings, name, False))

    embed_metadata = flag("embed_metadata")
    embed_chapters = flag("embed_chapters")
    save_description = flag("save_description")
    save_info_json = flag("save_info_json")
    write_thumbnail = flag("write_thumbnail")
    embed_thumbnail = flag("embed_thumbnail")
    convert_thumbnail = _get(settings, "convert_thumbnail", "") or ""
    embed_subtitles = flag("embed_subtitles")
    download_subs = flag("download_subtitles")
    auto_subs = flag("auto_subtitles")
    resume = flag("resume")
    skip_existing = flag("skip_existing")
    overwrite = flag("overwrite")
    ignore_errors = flag("ignore_errors")
    skip_download = flag("skip_download")
    playlist_folder = flag("playlist_folder")
    playlist_number = flag("playlist_number")
    playlist_include_id = flag("playlist_include_id")

    # ------------------------------------------------------------------
    # Numeric advanced options
    # ------------------------------------------------------------------
    retries = NonNegativeIntegerValidator(0, constants.MAX_RETRIES)(_get(settings, "retries"))
    fragment_retries = NonNegativeIntegerValidator(0, constants.MAX_FRAGMENT_RETRIES)(
        _get(settings, "fragment_retries")
    )
    concurrent_fragments = NonNegativeIntegerValidator(1, constants.MAX_CONCURRENT_FRAGMENTS)(
        _get(settings, "concurrent_fragments")
    )
    max_downloads = NonNegativeIntegerValidator(1, constants.MAX_DOWNLOADS)(
        _get(settings, "max_downloads")
    )

    try:
        size_validator = SizeValidator()
        speed_limit = size_validator(_get(settings, "speed_limit", "") or "")
        min_filesize = size_validator(_get(settings, "min_filesize", "") or "")
        max_filesize = size_validator(_get(settings, "max_filesize", "") or "")
        download_archive = OutputPathValidator()(_get(settings, "download_archive", "") or "")
    except Exception as exc:
        raise CommandBuildError(str(exc))

    # ------------------------------------------------------------------
    # 3. Build arguments in deterministic order
    # ------------------------------------------------------------------

    # --- scope & playlist selection ------------------------------------
    if scope == constants.SCOPE_SINGLE:
        arguments.append("--no-playlist")
    else:
        arguments.append("--yes-playlist")
        if playlist_selection != "all":
            if not playlist_items:
                warnings.append("Specify playlist items or count to filter the playlist.")
            elif playlist_selection == "first":
                if not playlist_items.isdigit():
                    raise CommandBuildError("First N videos requires a single positive integer.")
                arguments.extend(["--playlist-items", "1:%s" % playlist_items])
            elif playlist_selection == "last":
                if not playlist_items.isdigit():
                    raise CommandBuildError("Last N videos requires a single positive integer.")
                arguments.extend(["--playlist-items", "-%s:-1" % playlist_items])
            elif playlist_selection == "single":
                if not playlist_items.isdigit():
                    raise CommandBuildError("Single playlist item requires a single positive integer.")
                arguments.extend(["--playlist-items", playlist_items])
            else:
                arguments.extend(["--playlist-items", playlist_items])

        if playlist_reverse and playlist_random:
            warnings.append("Reverse and random playlist ordering are mutually exclusive; reverse order applied.")
            arguments.append("--playlist-reverse")
        elif playlist_reverse:
            arguments.append("--playlist-reverse")
        elif playlist_random:
            arguments.append("--playlist-random")

    # --- download type / format selector -------------------------------
    if download_type == constants.TYPE_AUDIO_ONLY:
        ytdlp_audio_fmt = constants.AUDIO_FORMAT_ARGS[audio_format]
        arguments.append("-x")
        arguments.append("--audio-format")
        arguments.append(ytdlp_audio_fmt)
        if audio_format in constants.LOSSLESS_AUDIO:
            warnings.append(
                "Converting compressed YouTube audio to %s does not improve original quality."
                % audio_format.upper()
            )
        else:
            arguments.append("--audio-quality")
            arguments.append(constants.AUDIO_QUALITIES[audio_quality])
    elif download_type == constants.TYPE_VIDEO_ONLY:
        selector = _video_selector(download_type, max_height, video_codec, max_fps, container, warnings)
        arguments.append("-f")
        arguments.append(_quote_windows(selector))
        if output_handling == "preserve":
            arguments.append("--remux-video")
            arguments.append(container)
        else:
            arguments.append("--recode-video")
            arguments.append(container)
            warnings.append("Convert mode may re-encode video, increasing processing time and risking quality loss.")
    else:
        selector = _video_selector(download_type, max_height, video_codec, max_fps, container, warnings)
        arguments.append("-f")
        arguments.append(_quote_windows(selector))
        arguments.append("--merge-output-format")
        arguments.append(container)
        if output_handling == "preserve":
            arguments.append("--remux-video")
            arguments.append(container)
        else:
            arguments.append("--recode-video")
            arguments.append(container)
            warnings.append("Convert mode may re-encode video, increasing processing time and risking quality loss.")

    # --- output template -----------------------------------------------
    output_template = filename_builder.build_template(
        download_type=download_type,
        scope=scope,
        template=filename_template,
        custom_template=custom_template,
        playlist_folder=playlist_folder,
        playlist_number=playlist_number,
        playlist_include_id=playlist_include_id,
        container=container,
    )
    arguments.append("-o")
    arguments.append(_quote_windows(output_template))

    if output_directory:
        arguments.append("-P")
        arguments.append(_quote_windows(output_directory))

    arguments.append("--windows-filenames")

    # --- subtitles -----------------------------------------------------
    if download_type in (constants.TYPE_VIDEO_AUDIO, constants.TYPE_VIDEO_ONLY):
        if download_subs:
            arguments.append("--write-sub")
        if auto_subs:
            arguments.append("--write-auto-sub")
        if subtitle_languages:
            arguments.append("--sub-lang")
            arguments.append(",".join(subtitle_languages))
        if subtitle_format != "original":
            arguments.append("--sub-format")
            arguments.append(subtitle_format)
        if embed_subtitles and download_type != constants.TYPE_AUDIO_ONLY:
            arguments.append("--embed-subs")
        elif embed_subtitles:
            warnings.append("Embedded subtitles are only meaningful for video downloads.")

    # --- thumbnails ----------------------------------------------------
    if write_thumbnail:
        arguments.append("--write-thumbnail")
        if convert_thumbnail in constants.THUMBNAIL_CONVERT:
            arguments.append("--convert-thumbnail")
            arguments.append(convert_thumbnail)
    if embed_thumbnail:
        if download_type == constants.TYPE_AUDIO_ONLY and audio_format == "wav":
            warnings.append("WAV files do not support embedded thumbnails; --embed-thumbnail omitted.")
        else:
            arguments.append("--embed-thumbnail")

    # --- metadata / info -----------------------------------------------
    if embed_metadata:
        arguments.append("--embed-metadata")
    if embed_chapters and download_type != constants.TYPE_AUDIO_ONLY:
        arguments.append("--embed-chapters")
    if save_description:
        arguments.append("--write-description")
    if save_info_json:
        arguments.append("--write-info-json")

    # --- advanced ------------------------------------------------------
    if resume:
        arguments.append("--continue")
    if skip_existing and overwrite:
        warnings.append("Skip existing and overwrite are contradictory; overwrite takes precedence.")
    if skip_existing and not overwrite:
        arguments.append("--no-overwrites")
    if ignore_errors:
        arguments.append("--ignore-errors")
    if download_archive:
        arguments.append("--download-archive")
        arguments.append(_quote_windows(download_archive))
    if retries is not None:
        arguments.append("--retries")
        arguments.append(str(retries))
    if fragment_retries is not None:
        arguments.append("--fragment-retries")
        arguments.append(str(fragment_retries))
    if concurrent_fragments is not None:
        arguments.append("--concurrent-fragments")
        arguments.append(str(concurrent_fragments))
    if speed_limit:
        arguments.append("--limit-rate")
        arguments.append(speed_limit)
    if min_filesize:
        arguments.append("--min-filesize")
        arguments.append(min_filesize)
    if max_filesize:
        arguments.append("--max-filesize")
        arguments.append(max_filesize)
    if max_downloads is not None:
        arguments.append("--max-downloads")
        arguments.append(str(max_downloads))
    if skip_download:
        arguments.append("--skip-download")

    # --- URL last ------------------------------------------------------
    arguments.append(_quote_windows(normalized_url))

    command = "yt-dlp " + " ".join(arguments)

    # ------------------------------------------------------------------
    # 4. Summary
    # ------------------------------------------------------------------
    summary = {
        "scope": scope,
        "download_type": download_type,
        "container": container,
        "resolution": resolution,
        "max_height": max_height,
        "video_codec": video_codec,
        "frame_rate": frame_rate,
        "audio_format": audio_format,
        "audio_quality": audio_quality,
        "output_directory": output_directory or "(current directory)",
        "filename_template": output_template,
        "target_shell": target_shell,
    }

    return {
        "success": True,
        "command": command,
        "normalized_url": normalized_url,
        "warnings": warnings,
        "summary": summary,
        "arguments": arguments,
        "target_shell": target_shell,
    }


def _video_selector(download_type, max_height, video_codec, max_fps, container, warnings):
    """Build the -f format selector string."""
    codec_constraint = ""
    if video_codec != constants.CODEC_AUTOMATIC:
        if (container, video_codec) in constants.INCOMPATIBLE_CODEC_CONTAINER:
            warnings.append(
                "%s does not support the %s codec; codec constraint ignored." % (container.upper(), video_codec.upper())
            )
        else:
            codec_constraint = constants.CODEC_MATCH[video_codec]

    fps_constraint = "[fps<=%d]" % max_fps if max_fps else ""
    height_constraint = "[height<=%d]" % max_height if max_height else ""

    video_filters = "".join([height_constraint, codec_constraint, fps_constraint])
    fallback_filters = "".join([height_constraint, fps_constraint])

    if download_type == constants.TYPE_VIDEO_ONLY:
        return "bv" + video_filters

    if not video_filters:
        return "bv+ba/b"

    return "bv%s+ba/b%s" % (video_filters, fallback_filters)


def for_bat(command):
    """Return the command escaped for a Windows batch file."""
    return _bat_escape(command)


NOTICE = REQUIRED_NOTICE
