# TubeCMD Architecture

## Overview

TubeCMD follows a thin-client / authoritative-backend architecture using Django 5.2 LTS and Vanilla ES6+ JavaScript.

1. **Django Backend (`config/`, `generator/`)**
   - `config/settings.py`: Environment-based configuration, WhiteNoise static serving, security headers, 1 MB upload limit.
   - `generator/constants.py`: Single source of truth for all allowlists, mappings, and limits.
   - `generator/validators.py`: Reusable Django validators (`YouTubeURLValidator`, `OutputPathValidator`, `FilenameTemplateValidator`, `PlaylistItemsValidator`, `SizeValidator`, `NonNegativeIntegerValidator`).
   - `generator/forms.py`: `TubeCMDForm` binding and validating JSON payloads.
   - `generator/services/command_builder.py`: Deterministic yt-dlp Windows CMD command builder and `.bat` escaper.
   - `generator/services/filename_builder.py`: Safe `-o` output template composer.
   - `generator/views.py`: Serves HTML (`/`), allowlists (`/api/options/`), command generation (`/api/generate/`), and health check (`/health/`).

2. **Frontend (`templates/`, `static/`)**
   - `static/js/api.js`: Debounced (`300ms`) Fetch client with CSRF header and sequence-number race prevention so stale responses never overwrite newer previews.
   - `static/js/app.js`: Form state management, dynamic visibility, presets, quick tools, modals, and history rendering.
   - `static/js/preferences.js`: `localStorage` theme and history-enabled preferences.
   - `static/js/history.js`: `localStorage` command history (max 50 entries).
   - `static/js/clipboard.js`: Clipboard API with `execCommand` fallback.
