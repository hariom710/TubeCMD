# AGENTS.md — TubeCMD Development & Design Rules

These rules are permanent for all contributors and AI coding agents working on TubeCMD.

## 1. Core Security & Privacy Invariants

1. **Never execute generated commands server-side.** TubeCMD must never call `os.system`, `subprocess` with user-supplied input, `shell=True`, `eval`, or `exec`.
2. **Never download, stream, or transcode media server-side.** All downloading happens locally on the user's Windows PC via `yt-dlp` and `FFmpeg`.
3. **Never contact YouTube or arbitrary user-supplied URLs from the backend.**
4. **Never introduce external tracking, analytics, telemetry, or third-party ad scripts.**
5. **Never require user authentication or YouTube API keys.**
6. **Never store secrets in source control.** Use environment variables (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`).
7. **Always validate inputs against explicit allowlists** (`generator/constants.py`, `generator/validators.py`, `generator/forms.py`). Reject unknown API fields and shell metacharacters.

## 2. Architecture & Compatibility

1. **Single authoritative command engine:** `generator/services/command_builder.py` is the sole command generator. Do not duplicate command-building logic in JavaScript.
2. **Preserve all implemented features and API contracts:** `GET /`, `GET /api/options/`, `POST /api/generate/`, `GET /health/`.
3. **Avoid unnecessary dependencies:** Stick to Python 3.12+, Django 5.2 LTS, WhiteNoise, Gunicorn, HTML5, CSS3, and Vanilla ES6+ JavaScript. Do not add React, Vue, Angular, Tailwind, GSAP, Three.js, or external font/animation libraries.
4. **Test changes before completion:** Run `python manage.py check`, `python manage.py test`, and `node --test static/js/tests/frontend.test.mjs`.
5. **Keep documentation synchronized** with any code, API, or UI changes.

## 3. Design Preservation Rules (`docs/DESIGN_SYSTEM.md`)

1. **Apple-inspired neutral design:** Clean white (`#FFFFFF`) and neutral grey (`#F5F5F7`) surfaces in light mode (default), neutral dark surfaces (`#111111`, `#1C1C1E`, `#242426`) in dark mode, with refined blue accents (`#0071E3` light / `#0A84FF` dark).
2. **No neon/cyberpunk styling:** Do not reintroduce neon-green accents, glowing terminal effects, or heavy glassmorphism.
3. **CSS-only subtle transitions:** Keep normal transitions to `150–200ms` and respect `prefers-reduced-motion`.
4. **Responsive & accessible:** Support `320px` through `1920px+` without horizontal overflow, maintain semantic HTML, keyboard navigation, ARIA live regions, and visible focus indicators.
