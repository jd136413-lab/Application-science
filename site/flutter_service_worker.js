// L'ancienne version web de l'appli installait un « service worker » qui gardait l'ancienne page
// en mémoire. Ce fichier le remplace : il vide cette mémoire, se désinstalle et recharge la page,
// pour que tout le monde voie le nouveau site.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) await caches.delete(k);
    await self.registration.unregister();
    for (const c of await self.clients.matchAll({ type: "window" })) c.navigate(c.url);
  })());
});
