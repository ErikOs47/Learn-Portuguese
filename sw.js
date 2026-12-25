const C="pt-v18";
self.addEventListener("install",e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(["./","index.html","manifest.json","apple-touch-icon.png","inhalte.js","audio/liste.js"])).catch(()=>{}));self.skipWaiting()});
/* Nur eigene, ältere App-Caches löschen: "pt-tts" (geladene Stimmen) und Caches anderer Seiten derselben Domain bleiben */
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>/^pt-v\d+$/.test(x)&&x!==C).map(x=>caches.delete(x)))));self.clients.claim()});
/* Netz zuerst. Nur erfolgreiche Antworten speichern; index.html ist nur Ersatz für Seitenaufrufe, nie für Skripte oder Bilder */
self.addEventListener("fetch",e=>{const q=e.request;if(q.method!=="GET"||new URL(q.url).origin!==self.location.origin)return;
/* Tondateien ändern sich nie (neue Fassung = neuer Ordner): erst Gerätespeicher, dann Netz. Eigener Cache, der Updates übersteht */
if(/\/audio\/[^/]+\/[^/]+\.mp3$/.test(q.url)){e.respondWith(caches.open("pt-audio").then(c=>c.match(q.url).then(m=>m||fetch(q.url).then(r=>{if(r.status===200)c.put(q.url,r.clone());return r}))));return}
e.respondWith(fetch(q,{cache:"no-cache"}).then(r=>{if(r.ok){const c=r.clone();caches.open(C).then(x=>x.put(q,c))}return r}).catch(()=>caches.match(q).then(m=>m||(q.mode==="navigate"?caches.match("index.html"):Response.error()))))});
