const C='fiel-no-pouco-v5';
const F=['./','index.html','devocional.json','logo-rd.png','selo-rd.png','jspdf.umd.min.js','lora.ttf','lora-b.ttf','lora-i.ttf','inter-b.ttf','capa.jpg','manifest.json','icone-branco-180.png','icone-branco-192.png','icone-branco-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('index.html'))));
});
