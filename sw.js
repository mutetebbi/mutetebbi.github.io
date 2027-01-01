// Sayfalar: önce internet, olmazsa son kopya. Afişler: bir kez indirilen saklanır (en çok 400).
const S = 'sayfa-2', A = 'afis-1', ILK = ['./', 'arsiv.html', 'analiz.html', 'istatistik.html', 'izleme.html', 'oneriler.html', 'veri/izleme.js', 'veri/eklenen.json', 'veri/analizler.json', 'uygulama.js', 'uygulama.css', 'son.json', 'afisler.json'];
self.addEventListener('install', e => e.waitUntil(caches.open(S).then(c => Promise.allSettled(ILK.map(u => c.add(u)))).then(() => skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== S && x !== A).map(x => caches.delete(x)))).then(() => clients.claim())));
const sayfa = async r => {
  const c = await caches.open(S), u = new URL(r.url), k = u.origin + u.pathname.replace(/index\.html$/, '');
  try {
    const y = await fetch(r, { signal: AbortSignal.timeout(6000) });
    if (y.ok) c.put(k, y.clone());
    return y;
  } catch (h) { return (await c.match(k)) || Promise.reject(h); }
};
const afis = async r => {
  const c = await caches.open(A), v = await c.match(r.url);
  if (v) return v;
  const y = await fetch(r.url, { mode: 'cors', credentials: 'omit' }).catch(() => fetch(r));
  if (y.ok) { await c.put(r.url, y.clone()); const k = await c.keys(); if (k.length > 400) await c.delete(k[0]); }
  return y;
};
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  if (u.origin === location.origin) e.respondWith(sayfa(e.request));
  else if (/^(image\.tmdb\.org|fonts\.(googleapis|gstatic)\.com)$/.test(u.hostname)) e.respondWith(afis(e.request));
});
