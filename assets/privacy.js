(async()=>{
 const en=document.documentElement.lang==='en',t=(a,b)=>en?b:a;
 const $=id=>document.getElementById(id),status=$('privacy-status'),on=$('offline-on'),off=$('offline-off'),clear=$('erase');
 const keys=['kava-mode','coffee:marks','coffee:prefs','coffee:seen','coffee:reader'];
 const available=!!navigator.serviceWorker&&!!window.caches;
 const ours=sw=>sw&&new URL(sw.scriptURL).pathname==='/sw.js';
 const workers=r=>[r?.active,r?.waiting,r?.installing].filter(Boolean);
 const reg=()=>navigator.serviceWorker.getRegistration('/');
 const names=async()=> (await caches.keys()).filter(k=>/^coffee-\d+$/.test(k));
 async function stop(){
  if(navigator.serviceWorker){
   const r=await reg();
   if(workers(r).some(ours)&&!await r.unregister())throw Error();
  }
  if(window.caches){await caches.delete("coffee-pinned");for(const k of await names())await caches.delete(k);if((await names()).length)throw Error()}
 }
 async function start(){
  const r=await reg();if(workers(r).some(x=>!ours(x)))throw Error();
  const registration=await navigator.serviceWorker.register('/sw.js?offline=1',{updateViaCache:'none'});
  const sw=registration.installing||registration.waiting||registration.active;
  await new Promise((resolve,reject)=>{
   const check=()=>{if(sw.state==='activated')resolve();else if(sw.state==='redundant')reject(Error())};
   sw.addEventListener('statechange',check);check()
  });
  if(!(await names()).length)throw Error()
 }
 async function reset(){
  if(!confirm(t('Odstrániť aj všetky záložky, zbierky a offline obsah v tomto prehliadači?','Delete all bookmarks, collections and offline content in this browser too?')))return;
  const result=await Promise.allSettled([stop(),Promise.resolve().then(()=>{
    for(const k of keys)localStorage.removeItem(k);
    delete document.documentElement.dataset.mode;$('theme').value='auto';
    if(keys.some(k=>localStorage.getItem(k)!==null))throw Error()
  })]);
  if(result.some(x=>x.status==='rejected'))throw Error();
  return t('Údaje webu boli odstránené. ','Site preferences, bookmarks and offline data cleared. ')
 }
 async function run(fn){
  on.disabled=off.disabled=clear.disabled=true;status.textContent=t('Kontrolujem…','Checking…');
  try{
   const msg=fn?await fn():'';
   const r=available?await reg():null;
   const active=ours(r?.active)&&new URL(r.active.scriptURL).searchParams.get('offline')==='1'&&(await names()).length;
   on.disabled=!available||!!active;off.disabled=!available||(!workers(r).some(ours)&&!(await names()).length);
   status.textContent=(msg||'')+(!available?t('Offline režim nie je dostupný.','Offline mode unavailable.'):active?t('Offline režim je zapnutý.','Offline mode is on.'):t('Offline režim je vypnutý.','Offline mode is off.'))
  }catch{status.textContent=t('Operáciu sa nepodarilo overiť. Skontroluj údaje webu v prehliadači.','Could not verify the operation. Check site data in your browser.');off.disabled=false;on.disabled=!available}
  finally{clear.disabled=false}
 }
 on.onclick=()=>run(start);off.onclick=()=>run(stop);clear.onclick=()=>run(reset);await run()
})();
