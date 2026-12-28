// Busca sempre a versão nova; sem internet, usa a última guardada no celular.
const COFRE = "simulador-1";
const ARQUIVOS = ["./", "taxas.json", "manifest.webmanifest", "dente.png", "icone-192.png", "icone-512.png"];
self.addEventListener("install", e => { self.skipWaiting(); e.waitUntil(caches.open(COFRE).then(c => c.addAll(ARQUIVOS))); });
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.registration.scope)) return;
  e.respondWith((async () => {
    const cofre = await caches.open(COFRE);
    try {
      const r = await fetch(e.request);
      if (r.ok) await cofre.put(e.request, r.clone());
      return r;
    } catch (erro) {
      const guardado = await cofre.match(e.request, { ignoreSearch: true });
      if (guardado) return guardado;
      throw erro;
    }
  })());
});
