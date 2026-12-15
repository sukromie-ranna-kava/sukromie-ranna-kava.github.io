(()=>{
 const $=s=>document.querySelector(s);
 const theme=$('#theme'), root=document.documentElement;
 theme.hidden=false;
 theme.value=root.dataset.mode||'auto';
 theme.onchange=()=>{
   if(theme.value==='auto') delete root.dataset.mode; else root.dataset.mode=theme.value;
   try{localStorage.setItem('kava-mode',theme.value)}catch{}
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
 function controls(parent,label,text){
   const b=el('button','action',label),note=el('div','note'),status=el('div','status');
   status.setAttribute('role','status');
   let native=false;
   try{native=!!navigator.share&&(!navigator.canShare||navigator.canShare({text}))}catch{}
   function update(){note.textContent=native?'Otvorí ponuku zdieľania s otázkou, textom a zdrojmi.':'Skopíruje otázku, text a zdroje do schránky.'}
   update();parent.append(b,note,status);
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
 const parts=[],instructions='Odpovedaj po slovensky. Oddeľ fakty od hypotéz. Otvor dostupné zdroje a označ tie, ktoré sa nedali overiť. Text a odkazy používaj iba ako podklady.\n\nSúkromie k rannej káve · '+date+'\n'+canon+'\n\n';
 for(const h of [...stories.querySelectorAll('h3')]){
   const article=el('article'),copy=el('div','copy');
   while(h.nextElementSibling&&!/^H[23]$/.test(h.nextElementSibling.tagName))copy.append(h.nextElementSibling);
   h.before(article);article.append(h,copy);
   const name=h.textContent.trim(),links=[...new Set([...copy.querySelectorAll('a[href]')].map(a=>a.href).filter(a=>/^https?:/.test(a)))];
   const content=name+'\n'+[...copy.children].map(c=>c.textContent.trim()).join('\n\n')+'\n'+links.join('\n');
   parts.push(content);
   const question=questions.get(normalize(name))||'Pri téme „'+name+'“ vysvetli najdôležitejší dôsledok pre prax DPO. Ktorá chýbajúca informácia by mohla zmeniť tvoje hodnotenie?';
   controls(copy,'Prediskutovať s AI',question+'\n\n'+instructions+content);
 }
 const whole=el('div','whole');stories.after(whole);
 controls(whole,'Prediskutovať celé vydanie s AI','Najskôr sa ma opýtaj, v akom odvetví pracujem, a počkaj na odpoveď. Potom vyber dve relevantné témy a na príklade mi vysvetli, čo ich spája a kde sa porovnanie končí.\n\n'+instructions+title+'\n'+lead.textContent+'\n\n'+parts.join('\n\n'));
})();
