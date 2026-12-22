"""
Django views for TubeCMD: the generator page, JSON API endpoints and health check.
"""
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods

from .forms import TubeCMDForm
from .services.command_builder import build, for_bat, NOTICE


@ensure_csrf_cookie
def index(request):
    """Render the main generator page (sets the CSRF cookie)."""
    return render(request, "index.html", {"notice": NOTICE})


def _parse_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, AttributeError):
        return None


@require_http_methods(["GET"])
def api_options(request):
    """Return all allowlists so the frontend can populate controls from one source of truth."""
    from . import constants
    return JsonResponse({
        "scopes": sorted(constants.SCOPES),
        "download_types": sorted(constants.DOWNLOAD_TYPES),
        "containers": sorted(constants.CONTAINERS),
        "default_container": constants.DEFAULT_CONTAINER,
        "resolutions": constants.RESOLUTIONS,
        "video_codecs": sorted(constants.VIDEO_CODECS),
        "frame_rates": constants.FRAME_RATES,
        "audio_formats": sorted(constants.AUDIO_FORMATS),
        "audio_qualities": constants.AUDIO_QUALITIES,
        "playlist_selections": sorted(constants.PLAYLIST_SELECTIONS),
        "filename_templates": constants.FILENAME_TEMPLATES,
        "subtitle_languages": constants.SUBTITLE_LANGUAGES,
        "subtitle_formats": sorted(constants.SUBTITLE_FORMATS),
        "thumbnail_convert": sorted(constants.THUMBNAIL_CONVERT),
        "target_shells": sorted(constants.TARGET_SHELLS),
        "source_audio_bitrates": constants.SOURCE_AUDIO_BITRATES,
        "source_audio_policies": sorted(constants.SOURCE_AUDIO_POLICIES),
        "audio_languages": constants.AUDIO_LANGUAGES,
        "audio_language_policies": sorted(constants.AUDIO_LANGUAGE_POLICIES),
        "range_modes": sorted(constants.RANGE_MODES),
        "max_download_sections": constants.MAX_DOWNLOAD_SECTIONS,
        "batch_modes": sorted(constants.BATCH_MODES),
        "max_batch_urls": constants.MAX_BATCH_URLS,
        "duration_units": sorted(constants.DURATION_UNITS),
        "live_status_filters": sorted(constants.LIVE_STATUS_FILTERS),
        "notice": NOTICE,
    })


@require_http_methods(["POST"])
def api_generate(request):
    """Generate a yt-dlp Windows CMD command from submitted settings."""
    body = _parse_body(request)
    if not isinstance(body, dict):
        return JsonResponse({
            "success": False,
            "errors": {"__all__": ["Invalid JSON request body."]},
        }, status=400)

    unknown_fields = sorted(set(body.keys()) - set(TubeCMDForm.base_fields.keys()))
    if unknown_fields:
        return JsonResponse({
            "success": False,
            "errors": {"__all__": ["Unsupported field(s): %s" % ", ".join(unknown_fields)]},
        }, status=400)

    form = TubeCMDForm(body)
    if not form.is_valid():
        return JsonResponse({
            "success": False,
            "errors": form.errors.get_json_data(escape_html=True),
        }, status=400)

    try:
        result = build(form.cleaned_data)
    except Exception as exc:  # noqa: BLE001 - surface builder errors as validation errors
        return JsonResponse({
            "success": False,
            "errors": {"__all__": [str(exc)]},
        }, status=400)

    command = result["command"]
    if result.get("target_shell") == "bat":
        command = for_bat(command)

    return JsonResponse({
        "success": True,
        "command": command,
        "normalized_url": result["normalized_url"],
        "normalized_urls": result.get("normalized_urls", []),
        "warnings": result["warnings"],
        "summary": result["summary"],
        "arguments": result["arguments"],
    })


@require_http_methods(["GET"])
def health(request):
    """Simple health check."""
    return JsonResponse({"status": "ok"})
