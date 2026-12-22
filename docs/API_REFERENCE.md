# TubeCMD API Reference

## Endpoints

### `GET /`
Renders the TubeCMD generator web interface and sets the `csrftoken` cookie.

### `GET /health/`
Returns `200 OK`:
```json
{"status": "ok"}
```

### `GET /api/options/`
Returns `200 OK` with all backend allowlists (`scopes`, `download_types`, `containers`, `resolutions`, `video_codecs`, `frame_rates`, `audio_formats`, `audio_qualities`, `playlist_selections`, `filename_templates`, `subtitle_languages`, `subtitle_formats`, `thumbnail_convert`, `target_shells`, `notice`).

### `POST /api/generate/`
Requires `X-CSRFToken` header and `Content-Type: application/json`.

**Success (`200 OK`):**
```json
{
  "success": true,
  "command": "yt-dlp --no-playlist ...",
  "normalized_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "warnings": [],
  "summary": {},
  "arguments": []
}
```

**Validation Error (`400 Bad Request`):**
```json
{
  "success": false,
  "errors": {
    "url": [{"message": "Hostname is not a supported YouTube domain.", "code": "url_hostname"}]
  }
}
```
Unknown/unsupported JSON keys are rejected with `400 Bad Request`.
