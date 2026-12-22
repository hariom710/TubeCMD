/**
 * Theme + persistent UI preferences (localStorage only).
 */

const Preferences = (() => {
  const THEME_KEY = "tubecmd_theme";
  const HISTORY_ENABLED_KEY = "tubecmd_history_enabled";
  const themes = ["light", "dark", "system"];
  const labels = { light: "Light", dark: "Dark", system: "System" };

  function getTheme() {
    try {
      const stored = localStorage.getItem(THEME_KEY);
      return themes.includes(stored) ? stored : "light";
    } catch (e) {
      return "light";
    }
  }

  function setTheme(theme) {
    if (!themes.includes(theme)) theme = "light";
    try {
      localStorage.setItem(THEME_KEY, theme);
    } catch (e) {
      // ignore storage errors
    }
    applyTheme(theme);
  }

  function applyTheme(theme) {
    const root = document.documentElement;
    root.dataset.theme = theme;
    if (theme === "system") {
      const mql = window.matchMedia("(prefers-color-scheme: dark)");
      root.dataset.colorScheme = mql.matches ? "dark" : "light";
    } else {
      root.dataset.colorScheme = theme;
    }

    const label = document.getElementById("theme-label");
    if (label) {
      label.textContent = labels[theme] || "Light";
    }
    const toggle = document.getElementById("theme-toggle");
    if (toggle) {
      toggle.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    }
  }

  function historyEnabled() {
    try {
      return localStorage.getItem(HISTORY_ENABLED_KEY) !== "false";
    } catch (e) {
      return true;
    }
  }

  function setHistoryEnabled(v) {
    try {
      localStorage.setItem(HISTORY_ENABLED_KEY, v ? "true" : "false");
    } catch (e) {
      // ignore
    }
  }

  return { getTheme, setTheme, applyTheme, historyEnabled, setHistoryEnabled };
})();

export default Preferences;
