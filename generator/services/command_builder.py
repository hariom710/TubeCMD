"""
TubeCMD command-generation engine.

Receives structured settings, validates them against explicit allowlists,
normalizes the YouTube URL, builds yt-dlp arguments in a deterministic order,
and produces a human-readable Windows CMD command.

The engine never executes the command it builds.
"""

import re
from datetime import datetime

from . import youtube_validator
from . import filename_builder

from .. import constants
from ..validators import (
    OutputPathValidator,
    PlaylistItemsValidator,
    NonNegativeIntegerValidator,
    FilenameTemplateValidator,
    SizeValidator,
    SafeKeywordValidator,
    validate_download_sections,
    validate_batch_urls,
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
    # 1. Validate scope & URL(s)
    # ------------------------------------------------------------------
    scope = _get(settings, "scope", constants.SCOPE_SINGLE)
    _require_allowlist(scope, constants.SCOPES, "scope")

    batch_urls = []
    batch_mode = _get(settings, "batch_mode", "direct")
    _require_allowlist(batch_mode, constants.BATCH_MODES, "batch_mode")
    batch_file_path = _get(settings, "batch_file_path", "urls.txt") or "urls.txt"
    try:
        batch_file_path = OutputPathValidator()(batch_file_path) or "urls.txt"
    except Exception as exc:
        raise CommandBuildError(str(exc))

    normalized_url = ""
    if scope == constants.SCOPE_BATCH:
        raw_batch = settings.get("batch_urls", []) or []
        try:
            batch_urls = validate_batch_urls(raw_batch)
        except Exception as exc:
            raise CommandBuildError(str(exc))
        normalized_url = batch_urls[0] if batch_urls else ""
    else:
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

    # Feature 1: Independent source audio quality
    source_audio_bitrate = _get(settings, "source_audio_bitrate", "best")
    _require_allowlist(source_audio_bitrate, constants.SOURCE_AUDIO_BITRATES, "source_audio_bitrate")
    source_audio_policy = _get(settings, "source_audio_policy", "fallback")
    _require_allowlist(source_audio_policy, constants.SOURCE_AUDIO_POLICIES, "source_audio_policy")

    # Feature 4: Audio language selection
    audio_language = _get(settings, "audio_language", "automatic")
    _require_allowlist(audio_language, constants.AUDIO_LANGUAGES, "audio_language")
    audio_language_policy = _get(settings, "audio_language_policy", "prefer")
    _require_allowlist(audio_language_policy, constants.AUDIO_LANGUAGE_POLICIES, "audio_language_policy")

    # Feature 2: Download range / sections (single-video scope only)
    range_mode = _get(settings, "range_mode", "entire")
    _require_allowlist(range_mode, constants.RANGE_MODES, "range_mode")
    precise_cutting = bool(_get(settings, "precise_cutting", False))
    parsed_sections = []
    if range_mode != "entire":
        if scope != constants.SCOPE_SINGLE:
            warnings.append("Timestamp section downloading applies to Single Video mode only and was ignored.")
            range_mode = "entire"
        else:
            raw_sections = settings.get("download_sections", []) or []
            if raw_sections and isinstance(raw_sections[0], dict) and "start_str" in raw_sections[0]:
                parsed_sections = raw_sections
            else:
                try:
                    parsed_sections = validate_download_sections(raw_sections, range_mode)
                except Exception as exc:
                    raise CommandBuildError(str(exc))

    # Feature 5: Playlist filters (playlist scope only)
    pl_duration_unit = _get(settings, "pl_duration_unit", "seconds")
    _require_allowlist(pl_duration_unit, constants.DURATION_UNITS, "pl_duration_unit")
    pl_live_status = _get(settings, "pl_live_status", "all")
    _require_allowlist(pl_live_status, constants.LIVE_STATUS_FILTERS, "pl_live_status")
    pl_min_duration = NonNegativeIntegerValidator(0, 864000)(_get(settings, "pl_min_duration"))
    pl_max_duration = NonNegativeIntegerValidator(0, 864000)(_get(settings, "pl_max_duration"))
    if pl_min_duration is not None and pl_max_duration is not None and pl_min_duration > pl_max_duration:
        raise CommandBuildError("Minimum duration cannot exceed maximum duration.")
    pl_min_views = NonNegativeIntegerValidator(0, 10_000_000_000)(_get(settings, "pl_min_views"))
    pl_max_views = NonNegativeIntegerValidator(0, 10_000_000_000)(_get(settings, "pl_max_views"))
    if pl_min_views is not None and pl_max_views is not None and pl_min_views > pl_max_views:
        raise CommandBuildError("Minimum views cannot exceed maximum views.")

    def _parse_date(val):
        if not val:
            return None
        if hasattr(val, "strftime"):
            return val
        s = str(val).strip()
        for fmt in ("%Y-%m-%d", "%Y%m%d"):
            try:
                return datetime.strptime(s, fmt).date()
            except ValueError:
                continue
        raise CommandBuildError("Invalid date format: %r (expected YYYY-MM-DD)." % s)

    pl_date_after = _parse_date(_get(settings, "pl_date_after"))
    pl_date_before = _parse_date(_get(settings, "pl_date_before"))
    if pl_date_after and pl_date_before and pl_date_after > pl_date_before:
        raise CommandBuildError("Start date cannot be after end date.")

    try:
        kw_validator = SafeKeywordValidator()
        pl_title_include = kw_validator(_get(settings, "pl_title_include", "") or "")
        pl_title_exclude = kw_validator(_get(settings, "pl_title_exclude", "") or "")
    except Exception as exc:
        raise CommandBuildError(str(exc))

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

    # --- scope & playlist selection / filters --------------------------
    playlist_filters_count = 0
    if scope in (constants.SCOPE_SINGLE, constants.SCOPE_BATCH):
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

        order_flag = _resolve_playlist_order(playlist_reverse, playlist_random, warnings)
        if order_flag:
            arguments.append(order_flag)

        # Feature 5: Playlist filters
        match_parts = []
        unit_mult = constants.DURATION_UNITS[pl_duration_unit]
        if pl_min_duration is not None:
            match_parts.append("duration>=%d" % (pl_min_duration * unit_mult))
        if pl_max_duration is not None:
            match_parts.append("duration<=%d" % (pl_max_duration * unit_mult))
        if pl_min_views is not None:
            match_parts.append("view_count>=%d" % pl_min_views)
        if pl_max_views is not None:
            match_parts.append("view_count<=%d" % pl_max_views)
        if pl_title_include:
            match_parts.append("title~='(?i)%s'" % re.escape(pl_title_include))
        if pl_title_exclude:
            match_parts.append("title!~='(?i)%s'" % re.escape(pl_title_exclude))
        if pl_live_status == "exclude_live":
            match_parts.append("!is_live")
        elif pl_live_status == "recorded_only":
            match_parts.append("!is_live & !was_live")

        if match_parts:
            playlist_filters_count += len(match_parts)
            arguments.extend(["--match-filters", _quote_windows(" & ".join(match_parts))])
        if pl_date_after:
            playlist_filters_count += 1
            arguments.extend(["--dateafter", pl_date_after.strftime("%Y%m%d")])
        if pl_date_before:
            playlist_filters_count += 1
            arguments.extend(["--datebefore", pl_date_before.strftime("%Y%m%d")])
        if playlist_filters_count > 0:
            warnings.append(
                "Playlist filters are evaluated locally by yt-dlp; videos with missing metadata may not match."
            )

    # --- download type / format selector -------------------------------
    max_abr = constants.SOURCE_AUDIO_BITRATES[source_audio_bitrate]
    if download_type == constants.TYPE_AUDIO_ONLY:
        if audio_language != "automatic":
            if audio_language_policy == "strict":
                audio_sel = "ba[language^=%s]" % audio_language
            else:
                audio_sel = "ba[language^=%s]/ba" % audio_language
                warnings.append(
                    "Preferred audio language (%s) falls back to available audio if unavailable; unknown metadata is not treated as a match."
                    % constants.AUDIO_LANGUAGES[audio_language]
                )
            arguments.extend(["-f", _quote_windows(audio_sel)])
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
        selector = _video_selector(
            download_type, max_height, video_codec, max_fps, container, warnings
        )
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
        selector = _video_selector(
            download_type,
            max_height,
            video_codec,
            max_fps,
            container,
            warnings,
            max_abr=max_abr,
            abr_policy=source_audio_policy,
            audio_lang=audio_language,
            lang_policy=audio_language_policy,
        )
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

    # --- Feature 2: timestamp sections ---------------------------------
    has_multiple_sections = len(parsed_sections) > 1
    if parsed_sections:
        for sec in parsed_sections:
            arguments.extend([
                "--download-sections",
                _quote_windows("*%s-%s" % (sec["start_str"], sec["end_str"])),
            ])
        if precise_cutting:
            arguments.append("--force-keyframes-at-cuts")
            warnings.append(
                "Precise cutting (--force-keyframes-at-cuts) may re-encode segments, increasing processing time and risking quality loss."
            )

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
        has_multiple_sections=has_multiple_sections,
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
        if embed_subtitles:
            arguments.append("--embed-subs")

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
    overwrite_mode = _resolve_overwrite_mode(skip_existing, overwrite, warnings)
    if overwrite_mode == "skip_existing":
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

    # --- URL(s) / Batch file last --------------------------------------
    if scope == constants.SCOPE_BATCH:
        if batch_mode == "file":
            arguments.extend(["-a", _quote_windows(batch_file_path)])
            warnings.append(
                "Ensure %s is saved in your CMD working directory (or update the -a path)." % batch_file_path
            )
        else:
            for u in batch_urls:
                arguments.append(_quote_windows(u))
    else:
        arguments.append(_quote_windows(normalized_url))

    command = "yt-dlp " + " ".join(arguments)

    if scope == constants.SCOPE_BATCH and batch_mode == "direct":
        if len(command) > constants.WINDOWS_CMD_MAX_LEN:
            raise CommandBuildError(
                "Generated command (%d chars) exceeds Windows CMD's 8191-character limit. Switch to URL text file (-a) mode or reduce URLs."
                % len(command)
            )
        if len(command) > constants.WINDOWS_CMD_WARN_LEN:
            warnings.append(
                "Command length (%d chars) is close to Windows CMD's 8191-character limit; consider URL text file (-a) mode."
                % len(command)
            )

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
        "source_audio_bitrate": source_audio_bitrate,
        "source_audio_policy": source_audio_policy,
        "audio_language": audio_language,
        "audio_language_policy": audio_language_policy,
        "range_mode": range_mode,
        "section_count": len(parsed_sections),
        "batch_count": len(batch_urls) if scope == constants.SCOPE_BATCH else 0,
        "batch_mode": batch_mode if scope == constants.SCOPE_BATCH else None,
        "playlist_filters_count": playlist_filters_count,
        "output_directory": output_directory or "(current directory)",
        "filename_template": output_template,
        "target_shell": target_shell,
    }

    return {
        "success": True,
        "command": command,
        "normalized_url": normalized_url,
        "normalized_urls": batch_urls if scope == constants.SCOPE_BATCH else ([normalized_url] if normalized_url else []),
        "warnings": warnings,
        "summary": summary,
        "arguments": arguments,
        "target_shell": target_shell,
    }


def _video_selector(
    download_type,
    max_height,
    video_codec,
    max_fps,
    container,
    warnings,
    max_abr=None,
    abr_policy="fallback",
    audio_lang="automatic",
    lang_policy="prefer",
):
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

    has_lang = audio_lang and audio_lang != "automatic"
    has_abr = max_abr is not None

    if not has_lang and not has_abr:
        if not video_filters:
            return "bv+ba/b"
        return "bv%s+ba/b%s" % (video_filters, fallback_filters)

    if has_abr and abr_policy == "fallback":
        warnings.append(
            "Fallback audio bitrate policy may select a higher bitrate stream if no source audio <= %d kbps is available."
            % max_abr
        )
    if has_lang and lang_policy == "prefer":
        warnings.append(
            "Preferred audio language (%s) falls back to available audio if unavailable; unknown metadata is not treated as a match."
            % constants.AUDIO_LANGUAGES[audio_lang]
        )

    lang_f = "[language^=%s]" % audio_lang if has_lang else ""
    abr_f = "[abr<=%d]" % max_abr if has_abr else ""
    bv = "bv" + video_filters
    b_fb = "b" + fallback_filters

    branches = []
    if has_lang and has_abr:
        branches.append(f"{bv}+ba{lang_f}{abr_f}")
        if abr_policy == "fallback":
            branches.append(f"{bv}+ba{lang_f}")
        if lang_policy == "prefer":
            branches.append(f"{bv}+ba{abr_f}")
            if abr_policy == "fallback":
                branches.append(f"{bv}+ba")
                branches.append(b_fb)
            else:
                branches.append(f"{b_fb}{abr_f}")
    elif has_abr:
        branches.append(f"{bv}+ba{abr_f}")
        if abr_policy == "fallback":
            branches.append(f"{bv}+ba")
            branches.append(b_fb)
        else:
            branches.append(f"{b_fb}{abr_f}")
    elif has_lang:
        branches.append(f"{bv}+ba{lang_f}")
        if lang_policy == "prefer":
            branches.append(f"{bv}+ba")
            branches.append(b_fb)

    return "/".join(branches)


def _resolve_playlist_order(playlist_reverse, playlist_random, warnings):
    """Resolve mutually exclusive playlist ordering into a single explicit state."""
    if playlist_reverse and playlist_random:
        warnings.append("Reverse and random playlist ordering are mutually exclusive; reverse order applied.")
        return "--playlist-reverse"
    if playlist_reverse:
        return "--playlist-reverse"
    if playlist_random:
        return "--playlist-random"
    return None


def _resolve_overwrite_mode(skip_existing, overwrite, warnings):
    """Resolve contradictory skip/overwrite flags into one explicit state."""
    if skip_existing and overwrite:
        warnings.append("Skip existing and overwrite are contradictory; overwrite takes precedence.")
        return "overwrite"
    if overwrite:
        return "overwrite"
    if skip_existing:
        return "skip_existing"
    return "default"


def for_bat(command):
    """Return the command escaped for a Windows batch file."""
    return _bat_escape(command)


NOTICE = REQUIRED_NOTICE
