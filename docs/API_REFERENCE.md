# TubeCMD API Reference

## Endpoints

### `GET /`
Renders the TubeCMD generator web interface and sets the `csrftoken` cookie.

### `GET /health/`
Returns `200 OK`: `{"status": "ok"}`.

### `GET /api/options/`
Returns `200 OK` with all backend allowlists, including `source_audio_bitrates`, `source_audio_policies`, `audio_languages`, `audio_language_policies`, `range_modes`, `max_download_sections`, `batch_modes`, `max_batch_urls`, `duration_units`, and `live_status_filters`.

### `POST /api/generate/`
Requires `X-CSRFToken` header and `Content-Type: application/json`.

**Backward-Compatible Optional Fields Added:**
- `source_audio_bitrate` (`"best"`, `"256"`, `"192"`, `"160"`, `"128"`, `"96"`, `"64"`, `"48"`, `"32"`)
- `source_audio_policy` (`"fallback"` | `"strict"`)
- `range_mode` (`"entire"` | `"single"` | `"multiple"` | `"from_start"`)
- `download_sections` (list of `{start_h, start_m, start_s, end_h, end_m, end_s}`)
- `precise_cutting` (boolean)
- `batch_urls` (list of YouTube video URLs when `scope == "batch"`)
- `batch_mode` (`"direct"` | `"file"`)
- `batch_file_path` (string, default `"urls.txt"`)
- `audio_language` (`"automatic"`, `"en"`, `"hi"`, `"mr"`, `"ja"`, `"ko"`, `"zh"`, `"es"`, `"fr"`, `"de"`, `"ta"`, `"te"`, `"bn"`, `"pt"`, `"ar"`)
- `audio_language_policy` (`"prefer"` | `"strict"`)
- `pl_min_duration`, `pl_max_duration`, `pl_duration_unit`, `pl_date_after`, `pl_date_before`, `pl_title_include`, `pl_title_exclude`, `pl_min_views`, `pl_max_views`, `pl_live_status`

**Success (`200 OK`):**
```json
{
  "success": true,
  "command": "yt-dlp --no-playlist ...",
  "normalized_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "normalized_urls": ["https://www.youtube.com/watch?v=dQw4w9WgXcQ"],
  "warnings": [],
  "summary": {},
  "arguments": []
}
```
