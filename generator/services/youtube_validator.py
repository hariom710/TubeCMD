"""
Thin wrapper exposing the YouTube URL validator as a service function.
"""
from ..validators import YouTubeURLValidator


def validate_and_normalize(url):
    return YouTubeURLValidator()(url)


def normalize(url):
    return YouTubeURLValidator.normalize(url)
