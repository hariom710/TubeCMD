# TubeCMD — YouTube Download Command Generator

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&height=220&section=header&text=TubeCMD&fontSize=44&fontAlignY=35&desc=YouTube%20Download%20Command%20Generator%20%7C%20Windows%20CMD&descAlignY=58&color=gradient&fontColor=ffffff" alt="animated header" />
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=24&pause=1000&color=0071E3&center=true&vCenter=true&width=900&lines=yt-dlp+Command+Generator;Windows+CMD+%26+.BAT+Ready;Zero+Server-Side+Downloads;Privacy-First+%26+Security-Hardened" alt="animated typing" />
</p>

<p align="center">
  A YouTube-only Windows Command Prompt (<code>cmd.exe</code>) command generator for users who have <strong>yt-dlp</strong> and <strong>FFmpeg</strong> installed locally, built with Django 5.2 LTS, HTML5, CSS3, and Vanilla ES6+ JavaScript.
</p>

<p align="center">
  <a href="https://github.com/hariom710/TubeCMD">
    <img src="https://img.shields.io/badge/Source%20Code-181717?style=for-the-badge&logo=github&logoColor=white" alt="source code" />
  </a>
  <a href="https://github.com/hariom710">
    <img src="https://img.shields.io/badge/GitHub-hariom710-0A66C2?style=for-the-badge&logo=github" alt="github profile" />
  </a>
  <a href="https://www.linkedin.com/in/hariombalang/">
    <img src="https://img.shields.io/badge/LinkedIn-Hariom%20Balang-0077B5?style=for-the-badge&logo=linkedin&logoColor=white" alt="linkedin" />
  </a>
</p>

> **Notice:** Only download content you own or have permission to download. TubeCMD generates Windows CMD commands for you to run locally with `yt-dlp` and `FFmpeg`—it never downloads videos, never executes shell commands, and never contacts YouTube.

## 🌟 Overview

TubeCMD is a security-hardened, privacy-first web application that turns complex `yt-dlp` and `FFmpeg` options into clean, validated Windows Command Prompt commands. It pairs an authoritative Django backend command engine with a minimal, Apple-inspired responsive interface featuring Light, Dark, and System themes.

## 🚀 What The App Includes

- 🔗 **YouTube URL Validation & Normalization** — Supports standard `watch`, `youtu.be`, `shorts`, `live`, `music.youtube.com`, and `playlist` URLs while stripping tracking parameters.
- 🎯 **Dynamic Scope & Output Modes** — Automatically reveals relevant options for Single Video (`--no-playlist`) vs. Playlist (`--yes-playlist`) and Video + Audio, Audio Only, or Video Only.
- 🎬 **Video Quality & Container Controls** — 144p to 8K UHD (4320p), MP4/MKV/WEBM containers, Preserve (remux) vs. Convert (re-encode) modes, codec preferences (H.264, H.265, AV1, VP9), and max FPS filters (24–60).
- 🎵 **Audio Extraction** — MP3, M4A, AAC, Opus, WAV, FLAC, and OGG Vorbis with bitrate selection for lossy formats and lossless quality warnings.
- 📋 **Playlist & File Organization** — First/Last N, single item, custom lists/ranges, reverse/random ordering, playlist folder creation, item numbering, Windows output directory (`-P`), and safe filename templates (`-o`, `--windows-filenames`).
- 💬 **Subtitles, Thumbnails & Metadata** — Download/auto-generate/embed subtitles, save/convert/embed thumbnails, embed metadata/chapters, and save descriptions or `.info.json`.
- ⚙️ **Advanced Options** — Collapsible controls for resume (`--continue`), skip/overwrite, `--ignore-errors`, retries, concurrent fragments, speed limits, file size filters, download archive, and `--skip-download`.
- ⚡ **12 Quick Presets & Diagnostic Tools** — One-click presets plus copyable `yt-dlp` / `ffmpeg` version, update, format-listing (`-F`), subtitle-listing (`--list-subs`), and `--simulate` commands.
- 💾 **Export & Browser-Local History** — One-click Copy, `.txt` export, `.bat` export (with `%%` escaping), and searchable `localStorage` history (up to 50 entries).

## ✨ Highlights

- 🏛️ Authoritative Python command-generation engine (`generator/services/command_builder.py`)
- 🛡️ Strict allowlists, Windows CMD injection prevention, and CSRF protection
- 🎨 Apple-inspired neutral UI with Light (default), Dark, and System themes
- 📱 Responsive two-column desktop workspace & single-column mobile layout (`320px`–`1920px+`)
- ♿ Accessible semantic HTML, `<dialog>` modals, ARIA live regions, and `prefers-reduced-motion` support
- 🧪 40 Django backend/security tests + Node.js frontend unit tests
- 🚀 Production-ready with Gunicorn, WhiteNoise, Docker, and Render configuration

## 🛠️ Tech Stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,django,html,css,js,sqlite,docker,github,git" alt="tech icons" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/Django-5.2%20LTS-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django 5.2 LTS" />
  <img src="https://img.shields.io/badge/WhiteNoise-Static%20Files-4B5563?style=for-the-badge" alt="WhiteNoise" />
  <img src="https://img.shields.io/badge/Gunicorn-WSGI-499848?style=for-the-badge&logo=gunicorn&logoColor=white" alt="Gunicorn" />
</p>

## 📡 API Endpoints

- `GET /` — Renders the TubeCMD generator interface and sets the CSRF cookie.
- `GET /api/options/` — Returns all validated backend allowlists.
- `POST /api/generate/` — Validates settings, normalizes the YouTube URL, and returns the generated command, warnings, summary, and arguments.
- `GET /health/` — Health check endpoint (`{"status": "ok"}`).

## 📁 Project Structure

```text
TubeCMD/
├── manage.py
├── AGENTS.md
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── Dockerfile
├── render.yaml
├── LICENSE
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── generator/
│   ├── constants.py
│   ├── forms.py
│   ├── validators.py
│   ├── views.py
│   ├── services/
│   │   ├── command_builder.py
│   │   ├── filename_builder.py
│   │   └── youtube_validator.py
│   └── tests/
│       ├── test_commands.py
│       ├── test_security.py
│       ├── test_validators.py
│       └── test_views.py
├── templates/
│   ├── base.html
│   ├── index.html
│   └── components/
├── static/
│   ├── css/          # themes.css, main.css, components.css, responsive.css
│   ├── js/           # app.js, api.js, clipboard.js, history.js, preferences.js
│   │   └── tests/    # frontend.test.mjs
│   └── images/       # favicon.svg
└── docs/
    ├── API_REFERENCE.md
    ├── ARCHITECTURE.md
    ├── COMMAND_REFERENCE.md
    ├── DESIGN_SYSTEM.md
    ├── FEATURE_REGISTER.md
    ├── PROJECT_REQUIREMENTS.md
    ├── SECURITY.md
    └── TESTING.md
```

## 💻 Setup (Windows CMD)

### Prerequisites

- Python 3.12+
- Node.js 20+ (for running frontend unit tests)
- `yt-dlp` and `FFmpeg` installed on your Windows PC to execute generated commands locally

### Install & Run Locally

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

### Run Tests

```cmd
python manage.py check
python manage.py test
node --test static/js/tests/frontend.test.mjs
```

## 🔒 Security & Privacy Notes

- Never executes `os.system`, `subprocess` on user input, `shell=True`, `eval`, or `exec`.
- Never contacts YouTube or arbitrary user-supplied URLs from the backend.
- Rejects unknown API fields, oversized payloads, shell metacharacters, and unsafe filename templates.
- Requires no user accounts, no YouTube API keys, and stores no URLs or command history on the server.

## 📚 Documentation

- [Project Requirements](docs/PROJECT_REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Design System](docs/DESIGN_SYSTEM.md)
- [Command Reference](docs/COMMAND_REFERENCE.md)
- [API Reference](docs/API_REFERENCE.md)
- [Feature Register](docs/FEATURE_REGISTER.md)
- [Security](docs/SECURITY.md)
- [Testing](docs/TESTING.md)

## 📬 Contact

- GitHub: https://github.com/hariom710
- LinkedIn: https://www.linkedin.com/in/hariombalang/

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&height=150&section=footer&color=gradient" alt="animated footer" />
</p>
