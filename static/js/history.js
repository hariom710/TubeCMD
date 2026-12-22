/**
 * Browser-local command history (localStorage only, max 50 entries).
 * Never sent to the server.
 */

const History = (() => {
  const KEY = "tubecmd_history";
  const MAX = 50;

  function list() {
    try {
      const raw = localStorage.getItem(KEY);
      return raw ? JSON.parse(raw) : [];
    } catch (e) {
      return [];
    }
  }
  function save(entries) {
    try {
      localStorage.setItem(KEY, JSON.stringify(entries.slice(0, MAX)));
    } catch (e) {
      // storage disabled/quota: silently ignore
    }
  }
  function add(entry) {
    const entries = [entry, ...list()].slice(0, MAX);
    save(entries);
    return entries;
  }
  function remove(id) {
    const entries = list().filter((e) => e.id !== id);
    save(entries);
    return entries;
  }
  function clear() {
    save([]);
    return [];
  }
  function uid() {
    return Date.now().toString(36) + Math.random().toString(36).slice(2, 9);
  }

  return { list, add, remove, clear, uid };
})();

export default History;

