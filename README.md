# TubeCMD — YouTube Download Command Generator

TubeCMD is a YouTube-only Windows Command Prompt (`cmd.exe`) command generator for users who have **yt-dlp** and **FFmpeg** installed locally.

> **Notice:** Only download content you own or have permission to download. TubeCMD generates commands for you to run locally—it never downloads videos, never executes shell commands, and never contacts YouTube.

## Key Features

- **YouTube URL Validation & Normalization:** Supports standard watch links, `youtu.be`, Shorts, Live, Music, and playlist URLs while stripping tracking parameters.
- **Dynamic Settings UI:** Shows only relevant options for Single Video vs. Playlist and Video + Audio vs. Audio Only vs. Video Only.
- **Video & Audio Customization:** Resolutions from 144p to 8K UHD (4320p), MP4/MKV/WEBM containers, Preserve (remux) vs. Convert (re-encode) modes, codec & FPS filters, and MP3/M4A/AAC/Opus/WAV/FLAC/OGG Vorbis audio options.
- **Playlist, Subtitles, Thumbnails & Advanced Options:** Playlist range/item selectors, folder organization, subtitle languages & embedding, metadata/chapters, retries, rate limits, file size filters, and download archive.
- **Windows CMD & `.bat` Export:** Properly quotes Windows paths/filters, copies with one click, and exports `.txt` or `.bat` (with `%%` escaping).
- **Quick Presets & Tools:** 12 one-click presets, diagnostic/update command shortcuts, and browser-local command history (up to 50 entries, searchable).
- **Privacy & Security:** No accounts, no database storage of URLs, no tracking, strict allowlists, and CSRF protection.

## Windows Setup (CMD)

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Running Tests

```cmd
python manage.py check
python manage.py test
node --test static/js/tests/frontend.test.mjs
```

## Documentation

- [Project Requirements](docs/PROJECT_REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Design System](docs/DESIGN_SYSTEM.md)
- [Command Reference](docs/COMMAND_REFERENCE.md)
- [API Reference](docs/API_REFERENCE.md)
- [Feature Register](docs/FEATURE_REGISTER.md)
- [Security](docs/SECURITY.md)
- [Testing](docs/TESTING.md)
