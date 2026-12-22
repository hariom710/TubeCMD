import API from "./api.js";
import Preferences from "./preferences.js";
import Clipboard from "./clipboard.js";
import History from "./history.js";

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

const form = $("#settings-form");
const urlInput = $("#url");
let lastResult = null;

// ------------------------------------------------------------------ theme
Preferences.applyTheme(Preferences.getTheme());
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
  if (Preferences.getTheme() === "system") {
    Preferences.applyTheme("system");
  }
});

$("#theme-toggle").addEventListener("click", () => {
  const t = Preferences.getTheme();
  const next = t === "light" ? "dark" : t === "dark" ? "system" : "light";
  Preferences.setTheme(next);
});

// ------------------------------------------------------------------ mobile nav & dialogs
const mobileToggle = $("#mobile-menu-toggle");
const mainNav = $("#main-nav");
if (mobileToggle && mainNav) {
  mobileToggle.addEventListener("click", () => {
    const open = mainNav.classList.toggle("is-open");
    mobileToggle.setAttribute("aria-expanded", open ? "true" : "false");
  });
  mainNav.querySelectorAll("a, button").forEach((el) => {
    el.addEventListener("click", () => {
      mainNav.classList.remove("is-open");
      mobileToggle.setAttribute("aria-expanded", "false");
    });
  });
}

const helpDialog = $("#help-dialog");
if (helpDialog) {
  $("#btn-help-open")?.addEventListener("click", () => helpDialog.showModal());
  $("#btn-help-close")?.addEventListener("click", () => helpDialog.close());
  $("#btn-help-done")?.addEventListener("click", () => helpDialog.close());
}

const advTrigger = $("#btn-toggle-advanced");
const advPanel = $("#panel-advanced");
if (advTrigger && advPanel) {
  advTrigger.addEventListener("click", () => {
    const expanded = advTrigger.getAttribute("aria-expanded") === "true";
    advTrigger.setAttribute("aria-expanded", expanded ? "false" : "true");
    advPanel.style.display = expanded ? "none" : "";
  });
}

// ------------------------------------------------------------------ helpers
function val(id) {
  const el = $(id);
  return el ? el.value : "";
}
function checked(name) {
  const el = document.querySelector(`input[name="${name}"]:checked`);
  return el ? el.value : "";
}
function boolAny(name) {
  return !!document.querySelector(`input[name="${name}"]:checked`);
}
function setRadio(name, value) {
  $$(`input[name="${name}"]`).forEach((el) => {
    el.checked = el.value === String(value);
  });
}
function setCheckbox(name, value) {
  const el = document.querySelector(`input[name="${name}"]`);
  if (el) el.checked = Boolean(value);
}
function multi(id) {
  const el = $(id);
  if (!el) return [];
  return Array.from(el.selectedOptions).map((o) => o.value);
}
function num(id) {
  const el = $(id);
  if (!el || el.value === "") return undefined;
  const n = parseInt(el.value, 10);
  return Number.isNaN(n) ? undefined : n;
}

const DEFAULT_SETTINGS = {
  scope: "single",
  download_type: "video_audio",
  container: "mp4",
  resolution: "best",
  output_handling: "preserve",
  video_codec: "automatic",
  frame_rate: "automatic",
  audio_format: "mp3",
  audio_quality: "best",
  playlist_selection: "all",
  playlist_items: "",
  playlist_reverse: false,
  playlist_random: false,
  playlist_folder: true,
  playlist_number: true,
  playlist_include_id: false,
  filename_template: "title",
  custom_template: "",
  download_subtitles: false,
  auto_subtitles: false,
  embed_subtitles: false,
  subtitle_languages: [],
  subtitle_format: "original",
  write_thumbnail: false,
  embed_thumbnail: false,
  convert_thumbnail: "",
  embed_metadata: false,
  embed_chapters: false,
  save_description: false,
  save_info_json: false,
  resume: false,
  skip_existing: false,
  overwrite: false,
  ignore_errors: false,
  skip_download: false,
  retries: "",
  fragment_retries: "",
  concurrent_fragments: "",
  max_downloads: "",
  speed_limit: "",
  min_filesize: "",
  max_filesize: "",
  download_archive: "",
  target_shell: "cmd",
};

function gatherSettings() {
  return {
    url: val("#url"),
    scope: checked("scope") || "single",
    download_type: checked("download_type") || "video_audio",
    container: val("#container") || "mp4",
    resolution: val("#resolution") || "best",
    output_handling: checked("output_handling") || "preserve",
    video_codec: val("#video_codec") || "automatic",
    frame_rate: val("#frame_rate") || "automatic",
    audio_format: val("#audio_format") || "mp3",
    audio_quality: val("#audio_quality") || "best",
    output_directory: val("#output_directory"),
    playlist_selection: val("#playlist_selection") || "all",
    playlist_items: val("#playlist_items"),
    playlist_reverse: boolAny("playlist_reverse"),
    playlist_random: boolAny("playlist_random"),
    playlist_folder: boolAny("playlist_folder"),
    playlist_number: boolAny("playlist_number"),
    playlist_include_id: boolAny("playlist_include_id"),
    filename_template: val("#filename_template") || "title",
    custom_template: val("#custom_template"),
    download_subtitles: boolAny("download_subtitles"),
    auto_subtitles: boolAny("auto_subtitles"),
    embed_subtitles: boolAny("embed_subtitles"),
    subtitle_languages: multi("#subtitle_languages"),
    subtitle_format: val("#subtitle_format") || "original",
    write_thumbnail: boolAny("write_thumbnail"),
    embed_thumbnail: boolAny("embed_thumbnail"),
    convert_thumbnail: val("#convert_thumbnail"),
    embed_metadata: boolAny("embed_metadata"),
    embed_chapters: boolAny("embed_chapters"),
    save_description: boolAny("save_description"),
    save_info_json: boolAny("save_info_json"),
    resume: boolAny("resume"),
    skip_existing: boolAny("skip_existing"),
    overwrite: boolAny("overwrite"),
    ignore_errors: boolAny("ignore_errors"),
    skip_download: boolAny("skip_download"),
    retries: num("#retries"),
    fragment_retries: num("#fragment_retries"),
    concurrent_fragments: num("#concurrent_fragments"),
    max_downloads: num("#max_downloads"),
    speed_limit: val("#speed_limit"),
    min_filesize: val("#min_filesize"),
    max_filesize: val("#max_filesize"),
    download_archive: val("#download_archive"),
    target_shell: "cmd",
  };
}

function applySettings(settings) {
  const set = (id, v) => {
    const el = $(id);
    if (el) el.value = v === undefined || v === null ? "" : v;
  };
  if (settings.url !== undefined) set("#url", settings.url);
  if (settings.output_directory !== undefined) set("#output_directory", settings.output_directory);

  setRadio("scope", settings.scope || "single");
  setRadio("download_type", settings.download_type || "video_audio");
  setRadio("output_handling", settings.output_handling || "preserve");

  set("#container", settings.container || "mp4");
  set("#resolution", settings.resolution || "best");
  set("#video_codec", settings.video_codec || "automatic");
  set("#frame_rate", settings.frame_rate || "automatic");
  set("#audio_format", settings.audio_format || "mp3");
  set("#audio_quality", settings.audio_quality || "best");
  set("#playlist_selection", settings.playlist_selection || "all");
  set("#playlist_items", settings.playlist_items || "");

  setCheckbox("playlist_reverse", settings.playlist_reverse);
  setCheckbox("playlist_random", settings.playlist_random);
  setCheckbox("playlist_folder", settings.playlist_folder);
  setCheckbox("playlist_number", settings.playlist_number);
  setCheckbox("playlist_include_id", settings.playlist_include_id);

  set("#filename_template", settings.filename_template || "title");
  set("#custom_template", settings.custom_template || "");
  setCheckbox("download_subtitles", settings.download_subtitles);
  setCheckbox("auto_subtitles", settings.auto_subtitles);
  setCheckbox("embed_subtitles", settings.embed_subtitles);

  const langs = settings.subtitle_languages || [];
  $$("#subtitle_languages option").forEach((o) => {
    o.selected = langs.includes(o.value);
  });
  set("#subtitle_format", settings.subtitle_format || "original");

  setCheckbox("write_thumbnail", settings.write_thumbnail);
  setCheckbox("embed_thumbnail", settings.embed_thumbnail);
  set("#convert_thumbnail", settings.convert_thumbnail || "");
  setCheckbox("embed_metadata", settings.embed_metadata);
  setCheckbox("embed_chapters", settings.embed_chapters);
  setCheckbox("save_description", settings.save_description);
  setCheckbox("save_info_json", settings.save_info_json);

  setCheckbox("resume", settings.resume);
  setCheckbox("skip_existing", settings.skip_existing);
  setCheckbox("overwrite", settings.overwrite);
  setCheckbox("ignore_errors", settings.ignore_errors);
  setCheckbox("skip_download", settings.skip_download);

  set("#retries", settings.retries);
  set("#fragment_retries", settings.fragment_retries);
  set("#concurrent_fragments", settings.concurrent_fragments);
  set("#max_downloads", settings.max_downloads);
  set("#speed_limit", settings.speed_limit);
  set("#min_filesize", settings.min_filesize);
  set("#max_filesize", settings.max_filesize);
  set("#download_archive", settings.download_archive);
}

// ------------------------------------------------------------------ dynamic visibility
function updateVisibility(s) {
  const isPlaylist = s.scope === "playlist";
  const isVideo = s.download_type !== "audio_only";
  const isAudio = s.download_type === "audio_only";

  $("#section-playlist").style.display = isPlaylist ? "" : "none";
  $("#section-audio").style.display = isAudio ? "" : "none";

  for (const id of ["group-resolution", "group-container", "group-output-handling", "group-codec", "group-fps"]) {
    const el = document.getElementById(id);
    if (el) el.style.display = isVideo ? "" : "none";
  }

  const lossless = s.audio_format === "wav" || s.audio_format === "flac";
  const audioQualityGroup = $("#group-audio-quality");
  if (audioQualityGroup) audioQualityGroup.style.display = lossless ? "none" : "";
  if (lossless) {
    const aq = $("#audio_quality");
    if (aq) aq.value = "best";
  }

  const customGroup = $("#group-custom-template");
  if (customGroup) customGroup.style.display = s.filename_template === "custom" ? "" : "none";

  const plItemsGroup = $("#group-playlist-items");
  if (plItemsGroup) plItemsGroup.style.display = (isPlaylist && s.playlist_selection !== "all") ? "" : "none";

  const setDisabled = (inputId, disabled) => {
    const cb = document.getElementById(inputId);
    if (!cb) return;
    cb.disabled = disabled;
    const box = cb.closest(".checkbox");
    if (box) box.style.opacity = disabled ? "0.45" : "1";
  };

  setDisabled("embed_subtitles", isAudio);
  setDisabled("embed_chapters", isAudio);
  setDisabled("embed_thumbnail", isAudio && s.audio_format === "wav");
}

// ------------------------------------------------------------------ errors
const errorMap = {
  url: "#url-error",
  output_directory: "#output-dir-error",
  playlist_items: "#playlist-items-error",
  custom_template: "#custom-template-error",
};

function clearErrors() {
  $$(".field-error").forEach((el) => { el.textContent = ""; });
  $$(".input[aria-invalid='true']").forEach((el) => el.removeAttribute("aria-invalid"));
}

function showErrors(errors) {
  if (!errors) return;
  for (const [field, list] of Object.entries(errors)) {
    const msg = list && list[0] ? (list[0].message || list[0]) : "";
    const sel = errorMap[field];
    const target = sel ? $(sel) : null;
    if (target && msg) {
      target.textContent = msg;
      const input = document.getElementById(field);
      if (input) input.setAttribute("aria-invalid", "true");
    }
  }
}

// ------------------------------------------------------------------ rendering
function escapeHtml(text) {
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function highlight(cmd) {
  let out = "";
  let i = 0;
  const re = /("(?:[^"\\]|\\.)*")|(--[A-Za-z0-9-]+)|(-[A-Za-z])/g;
  let m;
  while ((m = re.exec(cmd)) !== null) {
    out += escapeHtml(cmd.slice(i, m.index));
    const token = m[0];
    if (token.startsWith('"')) {
      out += '<span class="syntax-string">' + escapeHtml(token) + "</span>";
    } else {
      out += '<span class="syntax-flag">' + escapeHtml(token) + "</span>";
    }
    i = m.index + token.length;
  }
  out += escapeHtml(cmd.slice(i));
  return out;
}

function setActionButtonsEnabled(enabled) {
  for (const id of ["#btn-copy", "#btn-save-history", "#btn-download-txt", "#btn-download-bat"]) {
    const btn = $(id);
    if (btn) btn.disabled = !enabled;
  }
}

function renderSummary(summary) {
  const bar = $("#cmd-summary");
  if (!bar) return;
  bar.innerHTML = "";
  if (!summary) return;

  const pills = [];
  if (summary.scope) pills.push(summary.scope === "playlist" ? "Playlist" : "Single video");
  if (summary.download_type) pills.push(summary.download_type.replace("_", " + "));
  if (summary.download_type === "audio_only" && summary.audio_format) {
    pills.push(summary.audio_format.toUpperCase());
  } else if (summary.container) {
    pills.push(summary.container.toUpperCase());
  }
  if (summary.download_type !== "audio_only" && summary.resolution) {
    pills.push(summary.resolution === "best" ? "Best resolution" : summary.resolution + "p max");
  }
  if (summary.output_directory && summary.output_directory !== "(current directory)") {
    pills.push(summary.output_directory);
  }

  pills.forEach((text) => {
    const span = document.createElement("span");
    span.className = "summary-pill";
    span.textContent = text;
    bar.appendChild(span);
  });
}

function renderExplanation(body) {
  const box = $("#explanation-body");
  if (!box) return;
  const lines = [];
  if (body.normalized_url) {
    lines.push("<strong>Normalized URL:</strong> " + escapeHtml(body.normalized_url));
  }
  if (body.warnings && body.warnings.length) {
    lines.push("<strong>Warnings:</strong> " + body.warnings.map(escapeHtml).join("; "));
  }
  lines.push("<strong>Target shell:</strong> Windows Command Prompt (<code>cmd.exe</code>). Never executed on the server.");
  box.innerHTML = lines.map((l) => "<p>" + l + "</p>").join("");
}

function renderResult(ok, body) {
  clearErrors();
  const cmdText = $("#command-text");
  const statusBadge = $("#status-badge");
  const statusText = $("#status-text");
  const copyNotice = $("#copy-notice");
  if (copyNotice) copyNotice.style.display = "none";

  const currentUrl = val("#url").trim();
  if (!currentUrl) {
    statusBadge.className = "badge badge-ok";
    statusBadge.textContent = "Ready";
    statusText.textContent = "Enter a YouTube URL to generate a command.";
    cmdText.innerHTML = '<code class="lang-cmd">Paste a YouTube URL to generate your command...</code>';
    renderSummary(null);
    setActionButtonsEnabled(false);
    lastResult = null;
    return;
  }

  if (!ok) {
    statusBadge.className = "badge badge-err";
    statusBadge.textContent = "Invalid";
    const all = body.errors && body.errors.__all__ ? body.errors.__all__[0] : null;
    const firstField = body.errors ? Object.values(body.errors)[0]?.[0] : null;
    const msg = all ? (all.message || all) : firstField ? (firstField.message || firstField) : "Validation failed";
    statusText.textContent = msg;
    cmdText.innerHTML = '<code class="lang-cmd">—</code>';
    showErrors(body.errors);
    renderSummary(null);
    setActionButtonsEnabled(false);
    lastResult = null;
    return;
  }

  lastResult = body;
  cmdText.innerHTML = '<code class="lang-cmd">' + highlight(body.command) + "</code>";
  const hasWarnings = body.warnings && body.warnings.length > 0;
  statusBadge.className = hasWarnings ? "badge badge-warn" : "badge badge-ok";
  statusBadge.textContent = hasWarnings ? "Warning" : "Valid";
  statusText.textContent = hasWarnings ? body.warnings.join(" ") : "Ready to copy.";
  renderSummary(body.summary);
  renderExplanation(body);
  setActionButtonsEnabled(true);
}

function triggerGenerate() {
  const s = gatherSettings();
  if (!s.url.trim()) {
    API.cancel();
    renderResult(false, { errors: {} });
    return;
  }
  API.generate(s, renderResult);
}

// ------------------------------------------------------------------ paste / copy / export / reset
$("#btn-paste-url")?.addEventListener("click", async () => {
  try {
    if (navigator.clipboard && navigator.clipboard.readText) {
      const text = await navigator.clipboard.readText();
      if (text) {
        urlInput.value = text.trim();
        updateUrlTools();
        triggerGenerate();
      }
    }
  } catch (e) {
    urlInput.focus();
  }
});

$("#btn-copy")?.addEventListener("click", async () => {
  if (!lastResult) return;
  const ok = await Clipboard.copy(lastResult.command);
  const notice = $("#copy-notice");
  notice.className = ok ? "notice-banner notice-success" : "notice-banner notice-warning";
  notice.textContent = ok ? "Command copied to clipboard." : "Copy failed — select the command text manually.";
  notice.style.display = "";
  setTimeout(() => { notice.style.display = "none"; }, 2200);
});

$("#btn-download-txt")?.addEventListener("click", () => {
  if (!lastResult) return;
  const blob = new Blob([lastResult.command + "\r\n"], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "yt-dlp-command.txt";
  a.click();
  URL.revokeObjectURL(url);
});

$("#btn-download-bat")?.addEventListener("click", () => {
  if (!lastResult) return;
  const bat = lastResult.command.replace(/%/g, "%%");
  const blob = new Blob(["@echo off\r\n" + bat + "\r\n"], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "yt-dlp-command.bat";
  a.click();
  URL.revokeObjectURL(url);
});

$("#btn-reset")?.addEventListener("click", () => {
  form.reset();
  applySettings({ ...DEFAULT_SETTINGS, url: "", output_directory: "" });
  $$(".preset-chip").forEach((c) => c.classList.remove("is-active"));
  updateVisibility(gatherSettings());
  updateUrlTools();
  triggerGenerate();
});

// ------------------------------------------------------------------ presets
const PRESETS = {
  best_mp4: { download_type: "video_audio", container: "mp4", resolution: "best", video_codec: "automatic", output_handling: "preserve", frame_rate: "automatic", scope: "single" },
  mp4_4k: { download_type: "video_audio", container: "mp4", resolution: "2160", scope: "single" },
  mp4_1080: { download_type: "video_audio", container: "mp4", resolution: "1080", scope: "single" },
  mp4_720: { download_type: "video_audio", container: "mp4", resolution: "720", scope: "single" },
  mobile_mp4: { download_type: "video_audio", container: "mp4", resolution: "720", video_codec: "h264", frame_rate: "30", scope: "single" },
  small_video: { download_type: "video_audio", container: "mp4", resolution: "480", scope: "single" },
  best_mp3: { download_type: "audio_only", audio_format: "mp3", audio_quality: "best", scope: "single" },
  mp3_320: { download_type: "audio_only", audio_format: "mp3", audio_quality: "320", scope: "single" },
  playlist_mp4: { scope: "playlist", download_type: "video_audio", container: "mp4", resolution: "1080", playlist_folder: true, playlist_number: true },
  playlist_mp3: { scope: "playlist", download_type: "audio_only", audio_format: "mp3", playlist_folder: true, playlist_number: true },
  silent_video: { download_type: "video_only", container: "mp4", scope: "single" },
  subs_en: { download_type: "video_audio", container: "mp4", resolution: "1080", download_subtitles: true, subtitle_languages: ["en"], scope: "single" },
};

$$(".preset-chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    const p = PRESETS[btn.dataset.preset];
    if (!p) return;
    $$(".preset-chip").forEach((c) => c.classList.remove("is-active"));
    btn.classList.add("is-active");
    const next = {
      ...DEFAULT_SETTINGS,
      url: val("#url"),
      output_directory: val("#output_directory"),
      ...p,
    };
    applySettings(next);
    updateVisibility(next);
    triggerGenerate();
  });
});

// ------------------------------------------------------------------ quick command tools
$$("#quick-tools .tool-copy").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const cmd = btn.dataset.cmd;
    if (!cmd) return;
    await Clipboard.copy(cmd);
    const orig = btn.textContent;
    btn.textContent = "Copied!";
    setTimeout(() => { btn.textContent = orig; }, 1200);
  });
});

function updateUrlTools() {
  const container = $("#url-subtools");
  if (!container) return;
  const rawUrl = val("#url").trim();
  if (!rawUrl) {
    container.style.display = "none";
    container.innerHTML = "";
    return;
  }

  const tools = [
    { label: "List available formats", cmd: `yt-dlp -F "${rawUrl}"` },
    { label: "List available subtitles", cmd: `yt-dlp --list-subs "${rawUrl}"` },
    { label: "Inspect info (no download)", cmd: `yt-dlp --simulate "${rawUrl}"` },
  ];

  container.style.display = "";
  container.innerHTML = "";

  tools.forEach((t) => {
    const row = document.createElement("div");
    row.className = "tool-item";

    const info = document.createElement("div");
    info.className = "tool-info";
    const strong = document.createElement("strong");
    strong.textContent = t.label;
    const span = document.createElement("span");
    const code = document.createElement("code");
    code.textContent = t.cmd;
    span.appendChild(code);
    info.appendChild(strong);
    info.appendChild(span);

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn btn-small btn-secondary tool-copy";
    btn.textContent = "Copy";
    btn.addEventListener("click", async () => {
      await Clipboard.copy(t.cmd);
      btn.textContent = "Copied!";
      setTimeout(() => { btn.textContent = "Copy"; }, 1200);
    });

    row.appendChild(info);
    row.appendChild(btn);
    container.appendChild(row);
  });
}

// ------------------------------------------------------------------ history
const historyEnabledToggle = $("#history-enabled-toggle");
const historySearch = $("#history-search");
const clearDialog = $("#clear-history-dialog");

if (historyEnabledToggle) {
  historyEnabledToggle.checked = Preferences.historyEnabled();
  historyEnabledToggle.addEventListener("change", () => {
    Preferences.setHistoryEnabled(historyEnabledToggle.checked);
    renderHistory();
  });
}

if (historySearch) {
  historySearch.addEventListener("input", renderHistory);
}

if (clearDialog) {
  $("#btn-history-clear")?.addEventListener("click", () => {
    if (History.list().length === 0) return;
    clearDialog.showModal();
  });
  $("#btn-clear-cancel")?.addEventListener("click", () => clearDialog.close());
  $("#btn-clear-cancel-x")?.addEventListener("click", () => clearDialog.close());
  $("#btn-clear-confirm")?.addEventListener("click", () => {
    History.clear();
    clearDialog.close();
    renderHistory();
  });
}

function renderHistory() {
  const listEl = $("#history-list");
  const emptyEl = $("#history-empty");
  if (!listEl) return;

  if (!Preferences.historyEnabled()) {
    listEl.innerHTML = "";
    if (emptyEl) {
      emptyEl.style.display = "";
      emptyEl.textContent = "History is disabled in this browser.";
    }
    return;
  }

  const query = (historySearch?.value || "").trim().toLowerCase();
  let entries = History.list();
  if (query) {
    entries = entries.filter((e) =>
      (e.command || "").toLowerCase().includes(query) ||
      (e.url || "").toLowerCase().includes(query)
    );
  }

  if (entries.length === 0) {
    listEl.innerHTML = "";
    if (emptyEl) {
      emptyEl.style.display = "";
      emptyEl.textContent = query ? "No matching commands found." : "No saved commands yet.";
    }
    return;
  }

  if (emptyEl) emptyEl.style.display = "none";
  listEl.innerHTML = "";

  entries.forEach((e) => {
    const card = document.createElement("div");
    card.className = "history-item";

    const meta = document.createElement("div");
    meta.className = "history-item-meta";
    const title = document.createElement("strong");
    const dtype = e.summary?.download_type ? e.summary.download_type.replace("_", " + ") : "command";
    const fmt = e.summary?.audio_format && e.summary?.download_type === "audio_only"
      ? e.summary.audio_format.toUpperCase()
      : (e.summary?.container || "").toUpperCase();
    title.textContent = fmt ? `${dtype} (${fmt})` : dtype;
    const when = document.createElement("span");
    when.style.color = "var(--text-dim)";
    when.textContent = new Date(e.ts).toLocaleString();
    meta.appendChild(title);
    meta.appendChild(when);

    const cmdBox = document.createElement("div");
    cmdBox.className = "history-item-cmd";
    cmdBox.textContent = e.command;

    const actions = document.createElement("div");
    actions.className = "history-item-actions";

    const btnRestore = document.createElement("button");
    btnRestore.type = "button";
    btnRestore.className = "btn btn-small btn-secondary";
    btnRestore.textContent = "Restore";
    btnRestore.addEventListener("click", () => {
      applySettings(e.settings || {});
      updateVisibility(e.settings || {});
      updateUrlTools();
      triggerGenerate();
    });

    const btnCopy = document.createElement("button");
    btnCopy.type = "button";
    btnCopy.className = "btn btn-small btn-secondary";
    btnCopy.textContent = "Copy";
    btnCopy.addEventListener("click", async () => {
      await Clipboard.copy(e.command);
      btnCopy.textContent = "Copied!";
      setTimeout(() => { btnCopy.textContent = "Copy"; }, 1200);
    });

    const btnDel = document.createElement("button");
    btnDel.type = "button";
    btnDel.className = "btn btn-small btn-danger";
    btnDel.textContent = "Delete";
    btnDel.addEventListener("click", () => {
      History.remove(e.id);
      renderHistory();
    });

    actions.appendChild(btnRestore);
    actions.appendChild(btnCopy);
    actions.appendChild(btnDel);

    card.appendChild(meta);
    card.appendChild(cmdBox);
    card.appendChild(actions);
    listEl.appendChild(card);
  });
}

$("#btn-save-history")?.addEventListener("click", () => {
  if (!Preferences.historyEnabled()) {
    Preferences.setHistoryEnabled(true);
    if (historyEnabledToggle) historyEnabledToggle.checked = true;
  }
  if (!lastResult) return;
  History.add({
    id: History.uid(),
    ts: Date.now(),
    url: val("#url"),
    command: lastResult.command,
    normalized_url: lastResult.normalized_url,
    warnings: lastResult.warnings,
    summary: lastResult.summary,
    settings: gatherSettings(),
  });
  renderHistory();
  const b = $("#btn-save-history");
  const orig = b.textContent;
  b.textContent = "Saved!";
  setTimeout(() => { b.textContent = orig; }, 1200);
});

// ------------------------------------------------------------------ init
form.addEventListener("input", triggerGenerate);
form.addEventListener("change", (ev) => {
  if (ev.target.name === "skip_existing" && ev.target.checked) {
    setCheckbox("overwrite", false);
  } else if (ev.target.name === "overwrite" && ev.target.checked) {
    setCheckbox("skip_existing", false);
  }
  updateVisibility(gatherSettings());
  triggerGenerate();
});

urlInput.addEventListener("input", updateUrlTools);

API.fetchOptions().finally(() => {
  updateVisibility(gatherSettings());
  updateUrlTools();
  renderHistory();
  triggerGenerate();
});
