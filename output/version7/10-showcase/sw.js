/* Offline cache for the showcase. VERSION is rewritten by build_showcase.py on every build. */
const VERSION='nhatamdan-3c1a31f1ee';
const CORE=["./", "index.html", "desktop.html", "m.html", "manifest.webmanifest", "icons/apple-touch-icon.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "img/cuoi-s01-facade.jpg", "img/cuoi-s02-entry.jpg", "img/cuoi-s03-living.jpg", "img/cuoi-s03b-living-out.jpg", "img/cuoi-s04-tv-dining.jpg", "img/cuoi-s04b-kitchen-dining.jpg", "img/cuoi-s05-passage.jpg", "img/cuoi-s06-bedroom.jpg", "img/cuoi-s07-corridor.jpg", "img/cuoi-s08-aerial.jpg", "img/cuoi-s09-overview-out.jpg", "img/cuoi-s10-passage-in.jpg", "img/cuoi-s11-sink-window.jpg", "img/cuoi-s12-desk-wardrobe.jpg", "img/cuoi-s13-wc.jpg", "img/goc-s01-facade.jpg", "img/goc-s02-entry.jpg", "img/goc-s03-living.jpg", "img/goc-s03b-living-out.jpg", "img/goc-s04-tv-dining.jpg", "img/goc-s04b-kitchen-dining.jpg", "img/goc-s05-passage.jpg", "img/goc-s06-bedroom.jpg", "img/goc-s07-corridor.jpg", "img/goc-s08-aerial.jpg", "img/goc-s09-overview-out.jpg", "img/goc-s10-passage-in.jpg", "img/goc-s11-sink-window.jpg", "img/goc-s12-desk-wardrobe.jpg", "img/goc-s13-wc.jpg", "img/khoi-aerial.jpg", "img/khoi-cutaway-F1.jpg", "img/khoi-front.jpg", "img/khoi-v00-exterior.jpg", "img/khoi-wc-tu.jpg", "img/mat-bang.jpg", "img/og-cover.jpg"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(CORE.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);if(u.origin!==location.origin)return;
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>{
    const net=fetch(r).then(res=>{if(res.ok){const c=res.clone();caches.open(VERSION).then(ca=>ca.put(r,c))}return res}).catch(()=>hit);
    return hit||net;
  }));
});
