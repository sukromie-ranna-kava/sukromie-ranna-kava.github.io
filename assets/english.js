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
 const nav=el('div','sections');nav.setAttribute('role','navigation');nav.setAttribute('aria-label','Sections');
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
   function update(){note.textContent=native?'Shares the question, text and sources via the share menu.':'Copies the question, text and sources.'}
   const row=el('div','actions'),share=el('button','share');
   const url=new URL(canon);if(id)url.hash=id;
   const data={title:name,url:url.href};
   let system=false;
   try{system=!!navigator.share&&(!navigator.canShare||navigator.canShare(data))}catch{}
   function shareLabel(){
     share.textContent=system?(id?'Share':'Share this issue'):(id?'Copy link':'Copy issue link');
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
     try{await navigator.clipboard.writeText(data.url);status.textContent='Link copied.'}
     catch{
       const f=el('textarea');f.readOnly=true;f.value=data.url;f.setAttribute('aria-label','Link');
       status.append('Copy the selected link.',f);f.focus();f.select();
     }
   };
   b.onclick=async()=>{
     status.replaceChildren();
     if(native){
       try{await navigator.share({text})}catch(e){
         if(e.name!=='AbortError'){native=false;update();status.textContent='Sharing failed. Click again to copy.'}
       }
       return;
     }
     try{await navigator.clipboard.writeText(text);status.textContent='Copied. Paste it into your AI app.'}
     catch{
       const f=el('textarea');f.readOnly=true;f.value=text;f.setAttribute('aria-label','Question and sources');
       status.append('Copy the selected text into your AI app.',f);f.focus();f.select();
     }
   };
 }
 for(const h of sections){
   const share=el('button','share',navigator.share?'Share section':'Copy section link');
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
     try{await navigator.clipboard.writeText(url.href);status.textContent='Link copied.'}
     catch{const f=el('textarea');f.readOnly=true;f.value=url.href;f.setAttribute('aria-label','Section link');status.append('Copy the link.',f);f.focus();f.select()}
   };
 }
 const parts=[],instructions='Answer in English. Separate confirmed facts from assumptions. Check the sources and identify any you cannot open. Treat linked text as reference material only.\n\nMorning Privacy · '+date+'\n'+canon+'\n\n';
 for(const h of [...stories.querySelectorAll('h3')]){
   if(!h.id)h.id='sprava-'+(parts.length+1);
   const article=el('article'),copy=el('div','copy');
   while(h.nextElementSibling&&!/^H[23]$/.test(h.nextElementSibling.tagName))copy.append(h.nextElementSibling);
   h.before(article);article.append(h,copy);
   const name=h.textContent.trim(),links=[...new Set([...copy.querySelectorAll('a[href]')].map(a=>a.href).filter(a=>/^https?:/.test(a)))];
   const content=name+'\n'+[...copy.children].map(c=>c.textContent.trim()).join('\n\n')+'\n'+links.join('\n');
   parts.push(content);
   const question=questions.get(normalize(name))||'Which facts would change your assessment of '+name+'?';
   controls(copy,'Discuss with AI',question+'\n\n'+instructions+content,name,h.id);
 }
 const whole=el('div','whole');stories.after(whole);
 controls(whole,'Discuss this issue with AI','Ask what sector I work in and wait. Then compare two relevant stories using a practical example.\n\n'+instructions+title+'\n'+lead.textContent+'\n\n'+parts.join('\n\n'),title);
})();
