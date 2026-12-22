/**
 * TubeCMD API layer.
 * POSTs settings to /api/generate/ and fetches allowlists from /api/options/.
 * Uses AbortController + sequence tracking to prevent stale responses.
 */

const API = (() => {
  let seq = 0;
  let pendingSeq = 0;
  let timer = null;
  let activeController = null;
  const DEBOUNCE_MS = 300;

  function getCsrfToken() {
    const match = document.cookie.match(/(?:^|; )\s*csrftoken=([^;]+)/);
    return match ? match[1] : "";
  }

  function fetchOptions() {
    return fetch("/api/options/", { credentials: "same-origin" })
      .then((r) => {
        if (!r.ok) throw new Error("Failed to load options");
        return r.json();
      });
  }

  function abortInFlight() {
    if (activeController) {
      activeController.abort();
      activeController = null;
    }
  }

  function generate(settings, onResult, onStateChange) {
    const mySeq = ++seq;
    pendingSeq = mySeq;
    clearTimeout(timer);
    abortInFlight();

    if (onStateChange) onStateChange("debouncing");

    timer = setTimeout(() => {
      if (pendingSeq !== mySeq) return;
      activeController = new AbortController();
      if (onStateChange) onStateChange("loading");

      fetch("/api/generate/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(),
          "X-Requested-With": "XMLHttpRequest",
        },
        credentials: "same-origin",
        signal: activeController.signal,
        body: JSON.stringify(settings),
      })
        .then(async (r) => {
          const body = await r.json();
          return { ok: r.ok, body };
        })
        .then(({ ok, body }) => {
          if (pendingSeq !== mySeq) return;
          activeController = null;
          if (onResult) onResult(ok, body);
        })
        .catch((err) => {
          if (err && err.name === "AbortError") return;
          if (pendingSeq !== mySeq) return;
          activeController = null;
          if (onResult) {
            onResult(false, {
              success: false,
              errors: { __all__: [err.message || "Request failed"] },
            });
          }
        });
    }, DEBOUNCE_MS);
  }

  function cancel() {
    clearTimeout(timer);
    pendingSeq = ++seq;
    abortInFlight();
  }

  return { fetchOptions, generate, cancel };
})();

export default API;
