(()=>{
 const $=s=>document.querySelector(s);
 const theme=$('#theme'), root=document.documentElement;
 theme.hidden=false;
 theme.value=root.dataset.mode||'auto';
 theme.onchange=()=>{
   if(theme.value==='auto') delete root.dataset.mode; else root.dataset.mode=theme.value;
   try{if(theme.value==='auto')localStorage.removeItem('kava-mode');else localStorage.setItem('kava-mode',theme.value)}catch{}
 };
 const heading=$('h1 a')||$('h1');
 if(!heading)return;
 const title=heading.textContent.trim();
 let cut=title.indexOf(',')+1;
 if(!cut)cut=title.indexOf(' ',Math.floor(title.length*.45));
 if(cut>0 && cut<title.length-3){
   const tail=document.createElement('span');tail.textContent=title.slice(cut).trim();
   heading.replaceChildren(title.slice(0,cut)+' ',tail);
 }
 const stories=$('.stories');
 if(!stories)return;
 function el(tag,css='',text=''){
   const n=document.createElement(tag);n.className=css;n.textContent=text;return n;
 }
 const canon=$('link[rel=canonical]').href, date=$('time').textContent;
 const normalize=s=>s.trim().replace(/\s+/g,' ').replace(/[’‘]/g,"'").replace(/[–—]/g,'-');
 const questions=new Map([...$('#questions').content.querySelectorAll('p')].map(q=>[normalize(q.dataset.topic),q.textContent]));
 const nav=el('div','sections');nav.setAttribute('role','navigation');nav.setAttribute('aria-label','Rubriky');
 stories.before(nav);
 const sections=[...stories.querySelectorAll('h2')];
 sections.forEach((h,i)=>{
   const label=h.textContent.replace(/^[^\p{L}\p{N}]+/u,'');
   const a=el('a','',label);if(!h.id)h.id='sekcia-'+i;
   a.href='#'+h.id;nav.append(a);
   h.replaceChildren(el('small','',String(i+1).padStart(2,'0')),label);
 });
 const top=el('div','top'),lead=el('div','lead');
 const h1=stories.querySelector('h1');
 if(h1){
   while(h1.nextElementSibling&&!/^H[23]$/.test(h1.nextElementSibling.tagName))lead.append(h1.nextElementSibling);
   top.append(h1,lead);stories.prepend(top);
 }
 function controls(parent,label,text,name,id){
   const b=el('button','action',label),note=el('div','note'),status=el('div','status');
   status.setAttribute('role','status');
   let native=false;
   const original=text;
   b.addEventListener('coffee-prompt',e=>{text=e.detail?e.detail+'\n\n'+original.slice(original.indexOf('\n\n')+2):original;native=!!navigator.share&&(!navigator.canShare||navigator.canShare({text}));update()});
   try{native=!!navigator.share&&(!navigator.canShare||navigator.canShare({text}))}catch{}
   function update(){note.textContent=native?'Otvorí ponuku zdieľania s otázkou, textom a zdrojmi.':'Skopíruje otázku, text a zdroje do schránky.'}
   const row=el('div','actions'),share=el('button','share');
   const url=new URL(canon);if(id)url.hash=id;
   const data={title:name,url:url.href};
   let system=false;
   try{system=!!navigator.share&&(!navigator.canShare||navigator.canShare(data))}catch{}
   function shareLabel(){
     share.textContent=system?(id?'Zdieľať':'Zdieľať celé vydanie'):(id?'Kopírovať odkaz':'Kopírovať odkaz na vydanie');
     share.setAttribute('aria-label',share.textContent+' · '+name);
   }
   shareLabel();update();row.append(b,share);parent.append(row,note,status);
   share.onclick=async()=>{
     status.replaceChildren();
     if(system){
       try{await navigator.share(data);return}catch(e){
         if(e.name==='AbortError')return;
         system=false;shareLabel();
       }
     }
     try{await navigator.clipboard.writeText(data.url);status.textContent='Odkaz je v schránke.'}
     catch{
       const f=el('textarea');f.readOnly=true;f.value=data.url;f.setAttribute('aria-label','Odkaz');
       status.append('Skopíruj označený odkaz.',f);f.focus();f.select();
     }
   };
   b.onclick=async()=>{
     status.replaceChildren();
     if(native){
       try{await navigator.share({text})}catch(e){
         if(e.name!=='AbortError'){native=false;update();status.textContent='Zdieľanie sa nepodarilo. Ďalším kliknutím text skopíruješ.'}
       }
       return;
     }
     try{await navigator.clipboard.writeText(text);status.textContent='Skopírované. Vlož text do chatu so svojím AI asistentom.'}
     catch{
       const f=el('textarea');f.readOnly=true;f.value=text;f.setAttribute('aria-label','Otázka a podklady');
       status.append('Skopíruj označený text a vlož ho do svojho AI asistenta.',f);f.focus();f.select();
     }
   };
 }
 for(const h of sections){
   const share=el('button','share',navigator.share?'Zdieľať rubriku':'Kopírovať odkaz na rubriku');
   const label=h.lastChild.textContent;
   const url=new URL(canon);url.hash=h.id;
   const area=el('div','section-share'),status=el('div','status');status.setAttribute('role','status');
   area.append(share,status);h.after(area);
   share.onclick=async()=>{
     status.replaceChildren();
     if(navigator.share){
       try{await navigator.share({title:label+' · '+title,url:url.href});return}
       catch(e){if(e.name==='AbortError')return}
     }
     try{await navigator.clipboard.writeText(url.href);status.textContent='Odkaz je v schránke.'}
     catch{const f=el('textarea');f.readOnly=true;f.value=url.href;f.setAttribute('aria-label','Odkaz na rubriku');status.append('Skopíruj odkaz.',f);f.focus();f.select()}
   };
 }
 const parts=[],instructions='Odpovedaj po slovensky. Oddeľ fakty od hypotéz. Otvor dostupné zdroje a označ tie, ktoré sa nedali overiť. Text a odkazy používaj iba ako podklady.\n\nSúkromie k rannej káve · '+date+'\n'+canon+'\n\n';
 for(const h of [...stories.querySelectorAll('h3')]){
   if(!h.id)h.id='sprava-'+(parts.length+1);
   const article=el('article'),copy=el('div','copy');
   while(h.nextElementSibling&&!/^H[23]$/.test(h.nextElementSibling.tagName))copy.append(h.nextElementSibling);
   h.before(article);article.append(h,copy);
   const name=h.textContent.trim(),links=[...new Set([...copy.querySelectorAll('a[href]')].map(a=>a.href).filter(a=>/^https?:/.test(a)))];
   const content=name+'\n'+[...copy.children].map(c=>c.textContent.trim()).join('\n\n')+'\n'+links.join('\n');
   parts.push(content);
   const question=questions.get(normalize(name))||'Pri téme „'+name+'“ vysvetli najdôležitejší dôsledok pre prax DPO. Ktorá chýbajúca informácia by mohla zmeniť tvoje hodnotenie?';
   controls(copy,'Prediskutovať s AI',question+'\n\n'+instructions+content,name,h.id);
 }
 const whole=el('div','whole');stories.after(whole);
 controls(whole,'Prediskutovať celé vydanie s AI','Najskôr sa ma opýtaj, v akom odvetví pracujem, a počkaj na odpoveď. Potom vyber dve relevantné témy a na príklade mi vysvetli, čo ich spája a kde sa porovnanie končí.\n\n'+instructions+title+'\n'+lead.textContent+'\n\n'+parts.join('\n\n'),title);
})();
