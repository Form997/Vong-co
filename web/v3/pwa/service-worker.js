/* HAI ĐẤT: only the public, checked release. No third-party requests or media. */
"use strict";
const REVISION = "__HAI_DAT_REVISION__";
const PATHS = __HAI_DAT_PATHS__;
const SCOPE = self.registration.scope;
const PREFIX = "hai-dat-offline:" + SCOPE + ":";
const CACHE = PREFIX + REVISION;
const canonical = path => new URL(path.endsWith("index.html") ? path.slice(0,-10) : path, SCOPE).href;
const urls = new Map(PATHS.map(path => [canonical(path), path]));
function offlineKey(raw) {
  const u = new URL(raw);
  if (!u.href.startsWith(SCOPE)) return null;
  u.search = ""; u.hash = "";
  if (u.pathname.endsWith("/index.html")) u.pathname = u.pathname.slice(0,-10);
  return urls.has(u.href) ? u.href : null;
}
async function sha256(buffer) {
  return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", buffer)), x=>x.toString(16).padStart(2,"0")).join("");
}
async function installRelease() {
  const response = await fetch(new URL("pwa-precache.json", SCOPE), {cache:"no-store",redirect:"error",credentials:"omit"});
  if (!response.ok) throw new Error("Manifest unavailable");
  const manifest = await response.json();
  if (manifest.version !== REVISION || !manifest.files ||
      Object.keys(manifest.files).length !== PATHS.length ||
      PATHS.some(path=>!Object.prototype.hasOwnProperty.call(manifest.files,path)||! /^[a-f0-9]{64}$/.test(manifest.files[path]))) throw new Error("Incorrect offline manifest");
  // A failed install never displaces an existing active release.
  const cache = await caches.open(CACHE);
  try {
    for (let i=0;i<PATHS.length;i+=6) {
      const results=await Promise.allSettled(PATHS.slice(i,i+6).map(async path=>{
        const url=canonical(path);
        const item=await fetch(url,{cache:"no-store",redirect:"error",credentials:"omit"});
        if (!item.ok || item.type==="opaque" || await sha256(await item.clone().arrayBuffer())!==manifest.files[path]) throw new Error("Release bytes differ: "+path);
        await cache.put(url,item);
      }));
      if (results.some(r=>r.status==="rejected")) throw new Error("Incomplete public release");
    }
  } catch(error) {await caches.delete(CACHE);throw error;}
}
self.addEventListener("install", event => event.waitUntil(installRelease().then(()=>self.skipWaiting())));
self.addEventListener("activate", event => event.waitUntil((async()=>{
  for(const name of await caches.keys()) if(name.startsWith(PREFIX)&&name!==CACHE) await caches.delete(name);
  await self.clients.claim();
})()));
self.addEventListener("fetch", event => {
  if(event.request.method!=="GET") return;
  const key=offlineKey(event.request.url);
  if(!key) return; // No archive, video, third-party, personal data or version endpoint.
  event.respondWith((async()=>{
    try {
      const live=await fetch(event.request,{cache:"no-store"});
      if(live.status<500) return live; // do not mask real 404/403 or deleted pages
    } catch(_) {}
    const saved=await caches.match(key,{cacheName:CACHE});
    return saved||new Response("Bản ngoại tuyến chưa có trang này. Hãy kết nối Internet.",{status:503,headers:{"Content-Type":"text/plain; charset=utf-8"}});
  })());
});
self.addEventListener("message",event=>{
  if(event.data!=="HAI_DAT_OFFLINE_STATUS"||!event.ports[0])return;
  event.waitUntil((async()=>{
    const count=await caches.has(CACHE)?(await (await caches.open(CACHE)).keys()).length:0;
    event.ports[0].postMessage({revision:REVISION,ready:count===PATHS.length,count});
  })());
});
