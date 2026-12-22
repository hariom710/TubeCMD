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
)


class TubeCMDForm(forms.Form):
    url = forms.CharField(required=True, max_length=2048,
                          validators=[YouTubeURLValidator()])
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
        # Contradictory options: skip_existing vs overwrite -> non-field warning handled in engine.
        return cleaned
