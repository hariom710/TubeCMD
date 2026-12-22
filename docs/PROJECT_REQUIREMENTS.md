# TubeCMD — Project Requirements Summary

TubeCMD is a YouTube-only Windows Command Prompt (`cmd.exe`) command generator for `yt-dlp` and `FFmpeg`.

## Functional Scope
- Validate and normalize YouTube URLs (`watch`, `youtu.be`, `shorts`, `live`, `music`, `playlist`, and video+playlist links) without contacting YouTube.
- Support Single Video (`--no-playlist`) and Playlist (`--yes-playlist`) scopes.
- Support Video + Audio, Audio Only, and Video Only download modes.
- Support resolutions from 144p to 8K (4320p), MP4/MKV/WEBM containers, Preserve vs. Convert handling, codec preferences (H.264, H.265, AV1, VP9), and max FPS limits (24–60).
- Support MP3, M4A, AAC, Opus, WAV, FLAC, and OGG Vorbis audio output with bitrate selection for lossy formats.
- Support playlist item selection, ordering, folder/numbering templates, Windows output directories (`-P`), custom safe filename templates, subtitles, thumbnails, metadata, and advanced options.
- Provide 12 quick presets, quick diagnostic/update tools, `.txt` / `.bat` export, and browser-local command history (max 50).

## Non-Functional Constraints
- Never execute generated commands or download media server-side.
- No YouTube API key, no authentication, no external tracking.
- Responsive (320px–1920px+), accessible, and privacy-preserving.
