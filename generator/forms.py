"""
Django form validating the structured settings submitted to /api/generate/.
"""
from django import forms
from django.core.exceptions import ValidationError

from . import constants
from .validators import (
    YouTubeURLValidator,
    OutputPathValidator,
    FilenameTemplateValidator,
    PlaylistItemsValidator,
    NonNegativeIntegerValidator,
    SafeKeywordValidator,
    validate_download_sections,
    validate_batch_urls,
)


class TubeCMDForm(forms.Form):
    url = forms.CharField(required=False, max_length=2048)
    scope = forms.ChoiceField(required=False,
                              choices=[(s, s) for s in sorted(constants.SCOPES)],
                              initial=constants.SCOPE_SINGLE)
    download_type = forms.ChoiceField(required=False,
                                      choices=[(t, t) for t in sorted(constants.DOWNLOAD_TYPES)],
                                      initial=constants.TYPE_VIDEO_AUDIO)
    container = forms.ChoiceField(required=False,
                                  choices=[(c, c.upper()) for c in sorted(constants.CONTAINERS)])
    resolution = forms.ChoiceField(required=False,
                                   choices=[(k, k) for k in sorted(constants.RESOLUTIONS)],
                                   initial="best")
    output_handling = forms.ChoiceField(required=False,
                                        choices=[("preserve", "Preserve"), ("convert", "Convert")],
                                        initial="preserve")
    video_codec = forms.ChoiceField(required=False,
                                    choices=[(c, c) for c in sorted(constants.VIDEO_CODECS)],
                                    initial=constants.CODEC_AUTOMATIC)
    frame_rate = forms.ChoiceField(required=False,
                                   choices=[(k, k) for k in sorted(constants.FRAME_RATES)],
                                   initial="automatic")
    audio_format = forms.ChoiceField(required=False,
                                     choices=[(a, a.upper()) for a in sorted(constants.AUDIO_FORMATS)],
                                     initial="mp3")
    audio_quality = forms.ChoiceField(required=False,
                                      choices=[(k, k) for k in sorted(constants.AUDIO_QUALITIES)],
                                      initial="best")
    output_directory = forms.CharField(required=False, max_length=260,
                                       validators=[OutputPathValidator()])
    playlist_selection = forms.ChoiceField(required=False,
                                           choices=[(p, p) for p in sorted(constants.PLAYLIST_SELECTIONS)],
                                           initial="all")
    playlist_items = forms.CharField(required=False, max_length=100,
                                     validators=[PlaylistItemsValidator()])
    playlist_reverse = forms.BooleanField(required=False, initial=False)
    playlist_random = forms.BooleanField(required=False, initial=False)
    playlist_folder = forms.BooleanField(required=False, initial=False)
    playlist_number = forms.BooleanField(required=False, initial=False)
    playlist_include_id = forms.BooleanField(required=False, initial=False)
    filename_template = forms.ChoiceField(required=False,
                                          choices=[(k, k) for k in sorted(constants.FILENAME_TEMPLATES)],
                                          initial="title")
    custom_template = forms.CharField(required=False, max_length=200,
                                      validators=[FilenameTemplateValidator()])
    download_subtitles = forms.BooleanField(required=False, initial=False)
    auto_subtitles = forms.BooleanField(required=False, initial=False)
    embed_subtitles = forms.BooleanField(required=False, initial=False)
    subtitle_languages = forms.MultipleChoiceField(required=False,
                                                   choices=sorted(constants.SUBTITLE_LANGUAGES.items()))
    subtitle_format = forms.ChoiceField(required=False,
                                        choices=[(f, f) for f in sorted(constants.SUBTITLE_FORMATS)],
                                        initial="original")
    write_thumbnail = forms.BooleanField(required=False, initial=False)
    embed_thumbnail = forms.BooleanField(required=False, initial=False)
    convert_thumbnail = forms.ChoiceField(required=False,
                                          choices=[("", "None")] + [(t, t.upper()) for t in sorted(constants.THUMBNAIL_CONVERT)])
    embed_metadata = forms.BooleanField(required=False, initial=False)
    embed_chapters = forms.BooleanField(required=False, initial=False)
    save_description = forms.BooleanField(required=False, initial=False)
    save_info_json = forms.BooleanField(required=False, initial=False)
    resume = forms.BooleanField(required=False, initial=False)
    skip_existing = forms.BooleanField(required=False, initial=False)
    overwrite = forms.BooleanField(required=False, initial=False)
    ignore_errors = forms.BooleanField(required=False, initial=False)
    skip_download = forms.BooleanField(required=False, initial=False)
    retries = forms.IntegerField(required=False, min_value=0, max_value=constants.MAX_RETRIES)
    fragment_retries = forms.IntegerField(required=False, min_value=0, max_value=constants.MAX_FRAGMENT_RETRIES)
    concurrent_fragments = forms.IntegerField(required=False, min_value=1, max_value=constants.MAX_CONCURRENT_FRAGMENTS)
    max_downloads = forms.IntegerField(required=False, min_value=1, max_value=constants.MAX_DOWNLOADS)
    speed_limit = forms.CharField(required=False, max_length=20)
    min_filesize = forms.CharField(required=False, max_length=20)
    max_filesize = forms.CharField(required=False, max_length=20)
    download_archive = forms.CharField(required=False, max_length=260)
    target_shell = forms.ChoiceField(required=False,
                                     choices=[(c, c.upper()) for c in sorted(constants.TARGET_SHELLS)],
                                     initial=constants.TARGET_SHELL_CMD)

    # Feature 1: Independent source audio quality
    source_audio_bitrate = forms.ChoiceField(
        required=False,
        choices=[(k, k) for k in sorted(constants.SOURCE_AUDIO_BITRATES)],
        initial="best",
    )
    source_audio_policy = forms.ChoiceField(
        required=False,
        choices=[(p, p) for p in sorted(constants.SOURCE_AUDIO_POLICIES)],
        initial="fallback",
    )

    # Feature 2: Timestamp-based section downloading
    range_mode = forms.ChoiceField(
        required=False,
        choices=[(r, r) for r in sorted(constants.RANGE_MODES)],
        initial="entire",
    )
    download_sections = forms.JSONField(required=False)
    precise_cutting = forms.BooleanField(required=False, initial=False)

    # Feature 3: Multiple YouTube URL batch downloading
    batch_urls = forms.JSONField(required=False)
    batch_mode = forms.ChoiceField(
        required=False,
        choices=[(b, b) for b in sorted(constants.BATCH_MODES)],
        initial="direct",
    )
    batch_file_path = forms.CharField(
        required=False,
        max_length=260,
        validators=[OutputPathValidator()],
    )

    # Feature 4: Audio language selection
    audio_language = forms.ChoiceField(
        required=False,
        choices=sorted(constants.AUDIO_LANGUAGES.items()),
        initial="automatic",
    )
    audio_language_policy = forms.ChoiceField(
        required=False,
        choices=[(p, p) for p in sorted(constants.AUDIO_LANGUAGE_POLICIES)],
        initial="prefer",
    )

    # Feature 5: Advanced playlist filtering
    pl_min_duration = forms.IntegerField(required=False, min_value=0, max_value=864000)
    pl_max_duration = forms.IntegerField(required=False, min_value=0, max_value=864000)
    pl_duration_unit = forms.ChoiceField(
        required=False,
        choices=[(u, u) for u in sorted(constants.DURATION_UNITS)],
        initial="seconds",
    )
    pl_date_after = forms.DateField(required=False, input_formats=["%Y-%m-%d", "%Y%m%d"])
    pl_date_before = forms.DateField(required=False, input_formats=["%Y-%m-%d", "%Y%m%d"])
    pl_title_include = forms.CharField(
        required=False, max_length=100, validators=[SafeKeywordValidator()]
    )
    pl_title_exclude = forms.CharField(
        required=False, max_length=100, validators=[SafeKeywordValidator()]
    )
    pl_min_views = forms.IntegerField(required=False, min_value=0, max_value=10_000_000_000)
    pl_max_views = forms.IntegerField(required=False, min_value=0, max_value=10_000_000_000)
    pl_live_status = forms.ChoiceField(
        required=False,
        choices=[(s, s) for s in sorted(constants.LIVE_STATUS_FILTERS)],
        initial="all",
    )

    def clean_speed_limit(self):
        return self._clean_size(self.cleaned_data.get("speed_limit"))

    def clean_min_filesize(self):
        return self._clean_size(self.cleaned_data.get("min_filesize"))

    def clean_max_filesize(self):
        return self._clean_size(self.cleaned_data.get("max_filesize"))

    @staticmethod
    def _clean_size(value):
        if not value:
            return ""
        value = str(value).strip()
        # Allow a number with an optional K/M/G suffix (e.g. 500K, 1M).
        import re
        if not re.match(r"^\d+(\.\d+)?[KMG]?$", value, re.IGNORECASE):
            raise ValidationError("Use a number with optional K/M/G suffix (e.g. 500K).")
        return value

    def clean_download_archive(self):
        return OutputPathValidator()(self.cleaned_data.get("download_archive") or "")

    def clean(self):
        cleaned = super().clean()
        scope = cleaned.get("scope") or constants.SCOPE_SINGLE

        # URL vs Batch URLs
        if scope == constants.SCOPE_BATCH:
            raw_batch = cleaned.get("batch_urls")
            if raw_batch is None:
                raw_batch = []
            try:
                cleaned["batch_urls"] = validate_batch_urls(raw_batch)
            except ValidationError as exc:
                self.add_error("batch_urls", exc)
        else:
            raw_url = (cleaned.get("url") or "").strip()
            if not raw_url:
                self.add_error("url", ValidationError("A YouTube URL is required.", code="required"))
            else:
                try:
                    cleaned["url"] = YouTubeURLValidator()(raw_url)
                except ValidationError as exc:
                    self.add_error("url", exc)

        # Download sections (only active in single-video scope)
        range_mode = cleaned.get("range_mode") or "entire"
        if scope == constants.SCOPE_SINGLE and range_mode != "entire":
            try:
                cleaned["download_sections"] = validate_download_sections(
                    cleaned.get("download_sections"), range_mode
                )
            except ValidationError as exc:
                self.add_error("download_sections", exc)
        else:
            cleaned["download_sections"] = []

        # Playlist filters cross-field validation
        if scope == constants.SCOPE_PLAYLIST:
            min_d = cleaned.get("pl_min_duration")
            max_d = cleaned.get("pl_max_duration")
            if min_d is not None and max_d is not None and min_d > max_d:
                self.add_error("pl_min_duration", "Minimum duration cannot exceed maximum duration.")

            min_v = cleaned.get("pl_min_views")
            max_v = cleaned.get("pl_max_views")
            if min_v is not None and max_v is not None and min_v > max_v:
                self.add_error("pl_min_views", "Minimum views cannot exceed maximum views.")

            d_after = cleaned.get("pl_date_after")
            d_before = cleaned.get("pl_date_before")
            if d_after and d_before and d_after > d_before:
                self.add_error("pl_date_after", "Start date cannot be after end date.")

        return cleaned
