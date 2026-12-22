# TubeCMD Testing Guide

## Backend Tests (Django)

Run Django system checks and all 40 backend tests:

```cmd
python manage.py check
python manage.py test
```

### Test Suites
- `generator/tests/test_validators.py`: YouTube URL allowlist, normalization, Shorts/Live/Music/Playlist, invalid domains/IDs, output path, filename template, playlist items, and size validators.
- `generator/tests/test_commands.py`: Download modes, resolutions, containers, preserve vs. convert, audio formats & lossless warnings, codec/container compatibility, playlist selections & mutual exclusion, subtitles, metadata, advanced options, and `.bat` escaping.
- `generator/tests/test_views.py`: HTML index + CSRF cookie, `/health/`, `/api/options/`, `/api/generate/` (CMD & BAT, CSRF enforcement, 400 error handling).
- `generator/tests/test_security.py`: Shell injection (`"`, `&`, `|`, `%`, `!`, `\n`), unsafe paths, malicious custom templates, unsupported API fields, oversized input, and static check ensuring no `os.system`/`subprocess`/`eval`/`exec` exists in `config/` or `generator/`.

## Frontend Tests (Node.js Built-in Test Runner)

```cmd
node --test static/js/tests/frontend.test.mjs
```
