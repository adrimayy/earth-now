// Two stores. The app itself (a few small files) is fetched fresh with every release. The pictures (19 MB) are kept
// from one release to the next: a release that changes a picture gives it a new name. Of the pictures, only the
// starter set is fetched on install; the rest are kept as the app first uses them.
const APP='earth-now-v42', PICS='earth-pics';
const CORE=['./','index.html','manifest.json','icon.png'];
const START=['tex/day2k.jpg','tex/lights2k.jpg','tex/dem2k.png','tex/clouds2k.jpg','tex/moon1k.jpg','tex/rug.png','tex/water.png','tex/milkyway.png','tex/seasons.jpg','tex/stars.txt'];
const LATER=['tex/day8k.jpg','tex/day4k.jpg','tex/lights8k.jpg','tex/lights4k.jpg','tex/dem8k.png','tex/clouds.jpg','tex/moon.jpg','tex/moon4k.jpg','tex/moonh.png','tex/moonb.png'];
const abs=f=>new URL(f,self.registration.scope).href;
self.addEventListener('install',e=>e.waitUntil((async()=>{
  const app=await caches.open(APP); await app.addAll(CORE.map(f=>new Request(f,{cache:'reload'})));
  const pics=await caches.open(PICS), old=(await caches.keys()).filter(k=>k.startsWith('earth-now-')&&k!==APP);
  for(const f of START.concat(LATER)){                      // (carried over from the store of an earlier release: not downloaded again)
    if(await pics.match(abs(f)))continue;
    let r=null; for(const k of old){ r=await (await caches.open(k)).match(abs(f)); if(r)break; }
    if(r) await pics.put(abs(f),r); else if(START.includes(f)) await pics.add(new Request(f,{cache:'reload'}));
  }
  await self.skipWaiting();
})()));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('earth-now-')&&x!==APP).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
// The app's own files come from the stores. Anything from elsewhere (tiles, the live cloud map, the aurora reading)
// is left to the network; the page keeps its own copies of what it needs offline.
self.addEventListener('fetch',e=>{ const u=new URL(e.request.url); if(u.origin!==self.location.origin||e.request.method!=='GET') return;
  if(u.pathname.includes('/tex/')) e.respondWith(caches.open(PICS).then(async c=>{ const k=u.origin+u.pathname, hit=await c.match(k); if(hit) return hit;
    const r=await fetch(e.request); if(r.ok&&r.status===200) c.put(k,r.clone()).catch(()=>{}); return r; }));
  else e.respondWith(caches.open(APP).then(c=>c.match(e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)));
});
