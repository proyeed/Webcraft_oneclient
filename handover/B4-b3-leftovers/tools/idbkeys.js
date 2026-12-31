async () => {
  // B4 test helper: the game's file store keys that are not mod jars or chunk data (names only), plus localStorage keys.
  const db = await new Promise((ok, bad) => { const r = indexedDB.open('minecraft_web263'); r.onsuccess = () => ok(r.result); r.onerror = () => bad(r.error); });
  if (!db.objectStoreNames.contains('files')) { db.close(); return JSON.stringify({ files: [] }); }
  const keys = await new Promise((ok, bad) => { const q = db.transaction('files').objectStore('files').getAllKeys(); q.onsuccess = () => ok(q.result); q.onerror = () => bad(q.error); });
  db.close();
  const ks = keys.map(String).filter(k => !k.startsWith('/config/mods/') && !k.includes('/region/'));
  return JSON.stringify({ files: ks.slice(0, 200), localStorage: Object.keys(localStorage).slice(0, 100) });
}
