(()=>{
 const en=document.documentElement.lang==='en';
 document.querySelectorAll('.menu a').forEach(a=>{if(a.pathname===location.pathname)a.setAttribute('aria-current','page')});
 const keys=['kava-mode','coffee:marks','coffee:prefs','coffee:seen','coffee:reader'];
 try{const old=localStorage.getItem('coffee:seen');if(old&&JSON.parse(old)?.enabled!==true)localStorage.removeItem('coffee:seen')}catch{}
 addEventListener('storage',e=>{if(e.key===null||keys.includes(e.key))location.reload()});
 addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
 const btn=document.getElementById('install');
 addEventListener('beforeinstallprompt',e=>{e.preventDefault();btn.hidden=false;btn.onclick=async()=>{btn.hidden=true;await e.prompt()}});
 addEventListener('appinstalled',()=>btn.hidden=true);
 const msg=document.createElement('div');msg.className='offline';msg.setAttribute('role','status');document.body.prepend(msg);
 function status(){msg.hidden=navigator.onLine;msg.textContent=en?'Offline · saved content only':'Offline · dostupný je uložený obsah'}
 status();addEventListener('online',status);addEventListener('offline',status);
 function go(){
   const m=location.hash.match(/^#story-(\d+)$/);
   if(!m)return;
   const h=document.querySelectorAll('.stories h3')[Number(m[1])-1];
   if(h&&h.id!==m[0].slice(1)){location.replace('#'+encodeURIComponent(h.id));h.scrollIntoView()}
 }
 addEventListener('load',go);addEventListener('hashchange',go);
})();
