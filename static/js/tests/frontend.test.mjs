import test from "node:test";
import assert from "node:assert/strict";

import History from "../history.js";

// Minimal localStorage polyfill for Node.js
const store = new Map();
globalThis.localStorage = {
  getItem: (k) => (store.has(k) ? store.get(k) : null),
  setItem: (k, v) => store.set(k, String(v)),
  removeItem: (k) => store.delete(k),
  clear: () => store.clear(),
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
