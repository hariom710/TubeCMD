# TubeCMD Security Architecture

## Threat Model & Controls

1. **No Server-Side Execution**
   - TubeCMD never executes `yt-dlp`, `ffmpeg`, or any shell command. `os.system`, `subprocess`, `shell=True`, `eval`, and `exec` are prohibited and verified absent by `generator/tests/test_security.py`.

2. **YouTube URL Allowlisting & Normalization**
   - `YouTubeURLValidator` restricts schemes to `http`/`https`, rejects credentials (`@`) and ports, enforces an explicit hostname allowlist (`youtube.com`, `www.youtube.com`, `m.youtube.com`, `music.youtube.com`, `youtu.be`), validates video IDs (`^[A-Za-z0-9_-]{11}$`) and playlist IDs (`^[A-Za-z0-9_-]{10,}$`), and reconstructs a canonical URL without tracking parameters.

3. **Windows CMD Injection Prevention**
   - All paths, URLs, format selectors, batch file paths, playlist title keywords, and output templates are validated against strict allowlists and character rules, rejecting `&`, `|`, `<`, `>`, `;`, `` ` ``, `%`, `^`, `!`, `"`, `'`, `$`, and control characters (`\r`, `\n`, `\0`).
   - Playlist title keywords are validated by `SafeKeywordValidator` and escaped with `re.escape()` inside `--match-filters`; unrestricted user-written filter expressions are never accepted.
   - Batch commands exceeding Windows CMD's 8191-character limit are blocked with a prompt to switch to `-a "urls.txt"` mode.
   - `.bat` export doubles `%` to `%%` to prevent CMD variable expansion.

4. **API & HTTP Hardening**
   - Django CSRF protection enforced on `POST /api/generate/`.
   - Unknown/unsupported JSON fields are rejected with HTTP `400`.
   - `DATA_UPLOAD_MAX_MEMORY_SIZE` capped at 1 MB; all text/numeric inputs have explicit max lengths and bounds.
   - Production security headers: `X_FRAME_OPTIONS = "DENY"`, `SECURE_CONTENT_TYPE_NOSNIFF = True`, `REFERRER_POLICY = "no-referrer"`, optional HSTS/SSL redirect via env vars.

5. **Privacy**
   - Zero server-side storage of URLs or commands. History and preferences stay in browser `localStorage`.
