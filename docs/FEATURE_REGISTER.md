# TubeCMD Feature Register

| Feature | Status | Location |
|---|---|---|
| YouTube URL validation & normalization | Implemented | `generator/validators.py` |
| Single / Playlist / Multiple URLs (Batch) scope | Implemented | `source_settings.html`, `command_builder.py` |
| Video + Audio / Audio Only / Video Only | Implemented | `command_builder.py` |
| Independent source audio bitrate & fallback/strict policy | Implemented | `video_settings.html`, `command_builder.py` |
| Audio language selection (15 languages, prefer/strict) | Implemented | `video_settings.html`, `command_builder.py` |
| Timestamp-based section downloading & `--force-keyframes-at-cuts` | Implemented | `range_settings.html`, `validators.py`, `command_builder.py` |
| Batch URL list import, dedupe, export (`urls.txt`), `-a` mode & 8191-char check | Implemented | `source_settings.html`, `app.js`, `command_builder.py` |
| Advanced playlist filtering (duration, date, title, views, live status) | Implemented | `playlist_settings.html`, `command_builder.py` |
| Resolutions (144p–8K), FPS (24–60), Codecs, Containers | Implemented | `constants.py`, `command_builder.py` |
| Audio formats (MP3/M4A/AAC/Opus/WAV/FLAC/OGG) | Implemented | `command_builder.py` |
| Subtitles, thumbnails, metadata & chapters | Implemented | `command_builder.py`, `file_settings.html` |
| Advanced options (retries, limits, archive, skip) | Implemented | `forms.py`, `command_builder.py` |
| 12 Quick Presets & Quick Command Tools | Implemented | `presets.html`, `command_preview.html`, `app.js` |
| Copy, TXT export, BAT export (`%%` escaped) | Implemented | `clipboard.js`, `app.js`, `command_builder.py` |
| Searchable browser-local History (max 50) | Implemented | `history.js`, `app.js` |
| Light / Dark / System Apple-inspired UI | Implemented | `themes.css`, `main.css`, `components.css`, `responsive.css` |
