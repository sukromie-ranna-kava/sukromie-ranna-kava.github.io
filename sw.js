---
layout: null
permalink: /sw.js
---
const version='coffee-{{ site.time | date: "%s" }}';
const opted=new URL(self.location.href).searchParams.get('offline')==='1';
const shell=['/kalendar/','/en/calendar/','/assets/calendar-seed.json','/assets/calendar.js','/o-projekte/','/en/about/','/assets/theme.js','/assets/privacy.js','/radar/','/ulozene/','/kviz/','/en/radar/','/en/saved/','/en/quiz/','/assets/club.css','/assets/club.js','/assets/europe.json','/','/archiv/','/uniky/','/rozhodnutia/','/tyzden/','/sukromie/','/en/','/en/archive/','/en/breaches/','/en/decisions/','/en/week/','/en/privacy/','/assets/style.css','/assets/kava.js','/assets/english.js','/assets/app.js','/assets/search.js','/assets/labels.json','/assets/catalog.json','/assets/navigation.json','/assets/overview.json','/assets/deadlines.json','/assets/icon-192.png','/assets/icon-512.png','/app.webmanifest','/en/app.webmanifest',...['BarlowCondensed_700Bold','DMSans_400Regular','DMSans_700Bold','SpaceGrotesk_700Bold'].map(x=>'/assets/fonts/'+x+'.ttf')];
self.addEventListener('install',e=>e.waitUntil((async()=>{
 if(!opted)return self.skipWaiting();
 const cache=await caches.open(version);
 try{
 await cache.addAll(shell.map(p=>new Request(p,{cache:'reload'})));
 const items=await (await cache.match('/assets/navigation.json')).json();
 const days=Object.keys(items).sort().reverse().slice(0,10);
 await Promise.all(days.flatMap(d=>['/vydania/','/en/issues/'].map(p=>cache.add(p+d+'/'))));
 await self.skipWaiting()
 }catch(error){await caches.delete(version);throw error}
})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 for(const k of await caches.keys())if(/^coffee-\d+$/.test(k)&&(!opted||k!==version))await caches.delete(k);
 if(!opted){await caches.delete('coffee-pinned');return self.registration.unregister()}
 await self.clients.claim()
})()));
self.addEventListener('fetch',e=>{
 const r=e.request,u=new URL(r.url);
 if(!opted||r.method!=='GET'||u.origin!==location.origin||u.search||r.headers.has('range'))return;
 e.respondWith((async()=>{
 try{return await fetch(r)}
 catch{
  const old=await caches.match(r,{cacheName:version});if(old)return old;
  const pin=await caches.match(r,{cacheName:'coffee-pinned'});if(pin)return pin;
  if(r.mode==='navigate')return new Response('<meta charset=utf-8><meta name="viewport" content="width=device-width"><h1>Offline</h1><p>'+(u.pathname.startsWith('/en/')?'This page is not saved. <a href="/en/">Home</a>':'Stránka nie je uložená. <a href="/">Domov</a>')+'</p>',{headers:{'Content-Type':'text/html; charset=UTF-8'},status:503});
  return Response.error()
 }
 })())
});
