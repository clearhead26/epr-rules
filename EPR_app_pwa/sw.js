const V='epr-v2';/* rev 2026-12-01: revalidate app shell + data on every load */const CORE=['./','./index.html','./data.json','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./pdf.min.js','./pdf.worker.min.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
const isPdf=/\.pdf$/i.test(new URL(r.url).pathname);
if(isPdf){e.respondWith(caches.match(r,{ignoreSearch:true}).then(m=>m||fetch(r).then(x=>{if(x.ok&&x.status===200){const y=x.clone();caches.open(V).then(c=>c.put(r,y))}return x})))}
else{e.respondWith(fetch(r,{cache:'no-cache'}).then(x=>{if(x.ok){const y=x.clone();caches.open(V).then(c=>c.put(r,y))}return x}).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('./index.html'))))}});
