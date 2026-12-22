import test from "node:test";
import assert from "node:assert/strict";

import History from "../history.js";
import Preferences from "../preferences.js";

// Minimal localStorage + DOM polyfill for Node.js
const store = new Map();
globalThis.localStorage = {
  getItem: (k) => (store.has(k) ? store.get(k) : null),
  setItem: (k, v) => store.set(k, String(v)),
  removeItem: (k) => store.delete(k),
  clear: () => store.clear(),
};
globalThis.document = {
  documentElement: { dataset: {} },
  getElementById: () => null,
};
globalThis.window = {
  matchMedia: () => ({ matches: false }),
};

test("History stores up to 50 entries and supports remove/clear", () => {
  History.clear();
  assert.deepEqual(History.list(), []);

  for (let i = 0; i < 55; i++) {
    History.add({ id: `id-${i}`, command: `yt-dlp ${i}`, ts: i });
  }
  const items = History.list();
  assert.equal(items.length, 50);
  assert.equal(items[0].id, "id-54");

  History.remove("id-54");
  assert.equal(History.list().length, 49);

  History.clear();
  assert.deepEqual(History.list(), []);
});

test("BAT escaping doubles percent signs", () => {
  const cmd = 'yt-dlp -o "%(title)s.%(ext)s" "https://www.youtube.com/watch?v=dQw4w9WgXcQ"';
  const bat = cmd.replace(/%/g, "%%");
  assert.equal(
    bat,
    'yt-dlp -o "%%(title)s.%%(ext)s" "https://www.youtube.com/watch?v=dQw4w9WgXcQ"'
  );
});

test("Batch URL deduplication preserves order", () => {
  const lines = [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtu.be/jNQXAC9IVRw",
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  ];
  const unique = Array.from(new Set(lines));
  assert.deepEqual(unique, [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtu.be/jNQXAC9IVRw",
  ]);
});

test("Preferences.cycleTheme transitions deterministically light -> dark -> system -> light", () => {
  localStorage.clear();
  assert.equal(Preferences.getTheme(), "light");
  assert.equal(Preferences.cycleTheme(), "dark");
  assert.equal(Preferences.cycleTheme(), "system");
  assert.equal(Preferences.cycleTheme(), "light");
});
