(async()=>{
'use strict';
const en=+(document.documentElement.lang==='en'),t=(a,b)=>en?b:a;
const el=(tag,value='')=>{const x=document.createElement(tag);x.textContent=value;return x};
const main=document.getElementById('agenda'),home=!main;
const day=d=>new Date(d+'T12:00Z').toLocaleDateString(t('sk-SK','en-GB'),{dateStyle:'long',timeZone:'UTC'});
const now=()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Madrid',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
const plus=(date,n)=>new Date(Date.parse(date)+n*86400000).toISOString().slice(0,10);
const types={application:['Začiatok uplatňovania','Application date'],effect:['Účinnosť','Effective date'],consultation:['Koniec konzultácie','Consultation closes'],meeting:['Zasadnutie','Meeting'],opinion:['Návrhy generálneho advokáta','Advocate General’s opinion'],judgment:['Rozsudok','Judgment'],deadline:['Lehota','Deadline'],milestone:['Míľnik','Milestone'],reminder:['Plánovacia pripomienka','Planning reminder']};
const groups={eu:['EÚ · pre prax','EU · key dates'],meetings:['EÚ · zasadnutia','EU · meetings'],home:['Slovensko a Česko','Slovakia and Czechia'],other:['Ďalšie krajiny','Other countries']};
const get=async name=>{const r=await fetch('/assets/'+name+'.json');if(!r.ok)throw Error();return r.json()};
const escapeICS=s=>s.replace(/\\/g,'\\\\').replace(/\r\n?|\n/g,'\\n').replace(/[;,]/g,'\\$&');
function fold(s){
 let result='',n=0;const enc=new TextEncoder();
 for(const char of s){const size=enc.encode(char).length;if(n+size>75){result+='\r\n ';n=1}result+=char;n+=size}
 return result
}
function download(e){
 const date=e.day.replaceAll('-',''),text=e.text[en],stamp=new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z';
 const id=Array.from(e.src+e.day+e.kind+e.text[0]).reduce((h,c)=>Math.imul(h^c.codePointAt(0),16777619)>>>0,2166136261);
 const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Morning Privacy//Calendar//EN','BEGIN:VEVENT','UID:'+id+'@sukromie-ranna-kava.github.io','DTSTAMP:'+stamp,'DTSTART;VALUE=DATE:'+date,'DTEND;VALUE=DATE:'+plus(e.end||e.day,1).replaceAll('-',''),'SUMMARY:'+escapeICS(types[e.kind][en]+' · '+text.split(' · ')[0]+(e.kind==='meeting'?' · '+e.day:'')),'DESCRIPTION:'+escapeICS(text+'\n'+e.src),'TRANSP:TRANSPARENT','END:VEVENT','END:VCALENDAR'];
 const a=el('a');a.href=URL.createObjectURL(new Blob([lines.map(fold).join('\r\n')+'\r\n'],{type:'text/calendar;charset=utf-8'}));a.download='privacy-'+e.day+'-'+id+'.ics';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
try{
 const [seed,data]=await Promise.all([get('calendar-seed'),get('deadlines')]);
 const all=seed.slice();
 for(const x of Object.values(data).flat())for(const [date,kind,sk,english,j,how] of x.deadlines||[]){
  all.push({day:date,kind,text:[sk,english],scope:x.scope||'other',src:x.src[j-1],how,checked:x.day})
 }
 const seen=new Set(),rows=all.filter(x=>{
  const id=[x.day,x.kind,x.src,x.text[0]].join('|');
  if(seen.has(id)||!types[x.kind]||!/^https:\/\//.test(x.src))return false;
  seen.add(id);return true
 }).sort((a,b)=>a.day.localeCompare(b.day));
 let target=main;
 const select=el('select'),period=el('select');
 if(home){
  target=el('section');target.className='dates upcoming';
  const insert=()=>{const m=document.querySelector('.minute');if(m)m.after(target);else document.querySelector('.feature')?.after(target)};
  insert();document.addEventListener('coffee-home',insert,{once:true})
 }else{
  select.setAttribute('aria-label',t('Oblasť','Region'));select.add(new Option(t('Všetky oblasti','All regions'),''));
  for(const [k,v] of Object.entries(groups))select.add(new Option(v[en],k));
  select.value='eu';
  period.setAttribute('aria-label',t('Obdobie','Period'));
  for(const [k,v] of [['next',t('Najbližších 180 dní','Next 180 days')],['all',t('Všetky budúce','All upcoming')],['past',t('Uplynulé','Past')]])period.add(new Option(v,k));
  select.onchange=period.onchange=render
 }
 function render(){
  const today=now(),end=plus(today,180),past=period.value==='past';
  const region=home?'eu':select.value;
  const filtered=rows.filter(x=>!region||region===(x.scope==='eu'&&x.kind==='meeting'?'meetings':x.scope));
  const items=filtered.filter(x=>x.day&&(past?(x.end||x.day)<today:(x.end||x.day)>=today&&(period.value==='all'||x.day<end)));
  if(past)items.reverse();
  target.replaceChildren();
  if(home){target.hidden=!items.length;if(!items.length)return;target.append(el('h2',t('Najbližšie termíny EÚ','Upcoming EU dates')))}
  else{const bar=el('div');bar.className='bar';bar.append(select,period);target.append(bar)}
  const list=home?items.slice(0,3):items;
  if(!list.length)target.append(el('p',t('Pre tento výber nemáme overený termín.','No verified dates for this selection.')));
  if(!home&&!past){
   const open=filtered.filter(x=>!x.day);
   if(open.length)list.push(...open)
  }
  for(const e of list){
   if(!e.day&&e===list.find(x=>!x.day))target.append(el('h2',t('Bez overeného dátumu','Dates to be confirmed')));
   const box=el('div'),when=el('strong',e.day?day(e.day)+(e.end?' – '+day(e.end):''):t('Dátum neoverený','Date unconfirmed'));box.className='dateRow';
   const label=el('span',types[e.kind][en]+(e.how==='computed'?t(' · vypočítané',' · calculated'):''));label.className='eyebrow';
   const link=el('a',t('Zdroj ↗','Source ↗'));link.href=e.src;link.rel='noreferrer noopener';
   box.append(when,label,el('p',e.text[en]),link);
   if(!home){
    if(e.day&&!past){const save=el('button',t('Pridať do kalendára (.ics)','Add to calendar (.ics)'));save.className='outline';save.onclick=()=>download(e);box.append(save)}
    box.append(el('small',t('Podklad k ','As of ')+day(e.checked)))
   }
   target.append(box)
  }
  if(home){const link=el('a',t('Celý kalendár →','Full calendar →'));link.href=t('/kalendar/','/en/calendar/');target.append(link)}
 }
 render();addEventListener('pageshow',render);document.addEventListener('visibilitychange',()=>{if(!document.hidden)render()})
}catch{if(main)main.textContent=t('Termíny sa nepodarilo načítať.','Could not load dates.')}
})();
