/**
 * TubeCMD API layer.
 * POSTs settings to /api/generate/ and fetches allowlists from /api/options/.
 * Handles CSRF, debouncing and out-of-order response race prevention.
 */

const API = (() => {
  let seq = 0;
  let pendingSeq = 0;
  let timer = null;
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

  function generate(settings, onResult) {
    const mySeq = ++seq;
    pendingSeq = mySeq;
    clearTimeout(timer);
    timer = setTimeout(() => {
      if (pendingSeq !== mySeq) return;
      fetch("/api/generate/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(),
          "X-Requested-With": "XMLHttpRequest",
        },
        credentials: "same-origin",
        body: JSON.stringify(settings),
      })
        .then(async (r) => {
          const body = await r.json();
          if (!r.ok) return { ok: false, body };
          return { ok: true, body };
        })
        .then(({ ok, body }) => {
          if (pendingSeq !== mySeq) return; // stale response, ignore
          if (onResult) onResult(ok, body);
        })
        .catch((err) => {
          if (pendingSeq !== mySeq) return;
          if (onResult) onResult(false, { success: false, errors: { __all__: [err.message || "Request failed"] } });
        });
    }, DEBOUNCE_MS);
  }

  function cancel() {
    clearTimeout(timer);
    pendingSeq = ++seq;
  }

  return { fetchOptions, generate, cancel };
})();

export default API;

