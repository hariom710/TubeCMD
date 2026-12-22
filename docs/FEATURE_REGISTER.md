# TubeCMD Feature Register

| Feature | Status | Location |
|---|---|---|
| YouTube URL validation & normalization | Implemented | `generator/validators.py` |
| Single / Playlist scope & dynamic UI | Implemented | `generator/services/command_builder.py`, `static/js/app.js` |
| Video + Audio / Audio Only / Video Only | Implemented | `generator/services/command_builder.py` |
| Resolutions (144p–8K) & FPS (24–60) | Implemented | `generator/constants.py`, `command_builder.py` |
| Containers (MP4/MKV/WEBM) & Preserve/Convert | Implemented | `command_builder.py` |
| Video codecs & compatibility warnings | Implemented | `command_builder.py` |
| Audio formats (MP3/M4A/AAC/Opus/WAV/FLAC/OGG) | Implemented | `command_builder.py` |
| Playlist selection, ordering, folder/numbering | Implemented | `command_builder.py`, `filename_builder.py` |
| Windows output directory (`-P`) & templates (`-o`) | Implemented | `validators.py`, `filename_builder.py` |
| Subtitles, thumbnails, metadata & chapters | Implemented | `command_builder.py`, `file_settings.html` |
| Advanced options (retries, limits, archive, skip) | Implemented | `forms.py`, `command_builder.py` |
| 12 Quick Presets & Quick Command Tools | Implemented | `presets.html`, `command_preview.html`, `app.js` |
| Copy, TXT export, BAT export (`%%` escaped) | Implemented | `clipboard.js`, `app.js`, `command_builder.py` |
| Searchable browser-local History (max 50) | Implemented | `history.js`, `app.js` |
| Light / Dark / System Apple-inspired UI | Implemented | `themes.css`, `main.css`, `components.css`, `responsive.css` |
