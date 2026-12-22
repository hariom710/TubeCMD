# TubeCMD Testing Guide

## Backend Tests (Django)

```cmd
python manage.py check
python manage.py test
```

### Test Suites (59 Tests)
- `generator/tests/test_validators.py`: YouTube URL allowlist, normalization, output path, filename template, playlist items, and size validators.
- `generator/tests/test_commands.py`: Core download modes, resolutions, containers, audio formats, playlist options, subtitles, metadata, advanced options, and `.bat` escaping.
- `generator/tests/test_views.py`: HTML index + CSRF cookie, `/health/`, `/api/options/`, `/api/generate/`.
- `generator/tests/test_security.py`: Shell injection, unsafe paths, malicious templates, unsupported API fields, oversized inputs, and static check forbidding `os.system`/`subprocess`/`eval`/`exec`.
- `generator/tests/test_advanced_features.py`: Source audio bitrates & strict/fallback policies, timestamp sections & overlap/duplicate validation, batch URLs & 8191-char limit, audio language selection & combined selectors, playlist duration/date/views/title/live filters, and API security checks.

## Frontend Tests (Node.js Built-in Test Runner)

```cmd
node --test static/js/tests/frontend.test.mjs
```
