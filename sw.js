// Keeps the app on the phone: serve from cache, refresh the cache in the background.
const C = 'lychgate-2dd73bafd2', FILES = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || e.request.url.includes('/apps/')) return; // the phone apps are big and change: never cached
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(r => r || fetch(e.request).then(n => { if (n.ok && new URL(e.request.url).origin === location.origin) { const k = n.clone(); caches.open(C).then(c => c.put(e.request, k)); } return n; })));
});
