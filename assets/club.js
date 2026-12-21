(async()=>{
'use strict';
const $=s=>document.querySelector(s),L=+(document.documentElement.lang==='en'),T=(a,b)=>L?b:a;
const el=(tag,cls='',txt='')=>{const e=document.createElement(tag);if(cls)e.className=cls;e.textContent=txt;return e};
const button=(txt,fn,c='outline')=>{const b=el('button',c,txt);b.type='button';b.onclick=fn;return b};
const link=(txt,url,c='')=>{const a=el('a',c,txt);a.href=url;return a};
const fmt=d=>new Date(d+'T12:00Z').toLocaleDateString(T('sk-SK','en-GB'),{timeZone:'UTC'});
const url=x=>T('/vydania/','/en/issues/')+x.day+'/#story-'+x.n;
const key=x=>x.day+'#'+x.n;
const get=async n=>{const r=await fetch('/assets/'+n+'.json');if(!r.ok)throw Error(n);return r.json()};
const show=txt=>{const a=el('div','toast',txt);a.setAttribute('role','status');document.body.append(a);setTimeout(()=>a.remove(),3600)};
if($('.privacy'))return;
let data,labels,navIndex,detail,allCountries;
async function load(){
 const template=$('#edition-data');
 if(template){
  detail=JSON.parse(template.content.textContent);
  navIndex=await get('navigation');
  allCountries=Object.values(navIndex).flatMap(d=>d.countries);
  const day=detail.items[0].day;
  const cases=new Set(detail.items.map(x=>x.case).filter(Boolean));
  const later=Object.keys(navIndex).filter(d=>d>day).sort().reverse().flatMap(d=>navIndex[d].updates.filter(x=>cases.has(x.case)));
  return [...later,...detail.items,...detail.context].sort((a,b)=>b.day.localeCompare(a.day)||a.n-b.n)
 }
 if($('.feature')||$('#radar')){
  const index=await get('overview');
  return Object.values(index).flatMap(part=>{
   const extras=new Map(part.extra.map(x=>[x.n,x]));
   return part.items.map(x=>Object.assign(x,extras.get(x.n)))
  })
 }
 if($('#calendar')||$('.about')){const index=await get('navigation');allCountries=Object.values(index).flatMap(d=>d.countries);return []}
 return get('catalog')
}
try{[data,labels]=await Promise.all([load(),get('labels')])}catch{
 if($('.panel'))$('.panel').textContent=T('Načítanie zlyhalo. Obnov stránku online.','Could not load data. Refresh online.');return
}
if($(".hub .panel")){$(".hub .panel").replaceChildren();$(".hub .panel").removeAttribute("aria-live")}
const read=k=>{try{return JSON.parse(localStorage.getItem('coffee:'+k))||{}}catch{return {}}};
const write=(k,v)=>{try{if(Object.keys(v).length)localStorage.setItem('coffee:'+k,JSON.stringify(v));else localStorage.removeItem('coffee:'+k)}catch{show(T('Úložisko je nedostupné. Zmena platí iba na tejto stránke.','Storage unavailable. Changes only apply to this page.'))}};
let prefs=read('prefs'),marks=read('marks');
const has=x=>Object.hasOwn(marks,key(x));
const kind=x=>x.k===4?({breach:0,decision:1,reading:2})[x.type]:x.k;
const scope=x=>x.scope==='home'?T('Doma','Slovakia / Czechia'):x.scope==='eu'?T('EÚ','EU'):'';
const label=(type,k)=>labels[type][k]?.[L]||k;
function dialog(title){
 const d=el('dialog','dialog'),head=el('div','bar');
 head.append(el('h3','',title),button(T('Zavrieť','Close'),()=>d.close()));d.append(head);
 document.body.append(d);d.onclose=()=>d.remove();d.showModal();return d
}
function groups(){return [...new Set(Object.values(marks).flat())].sort()}
function save(x){
 const d=dialog(T('Uložiť správu','Save story')),f=el('form'),checks=el('div','chips');
 d.append(el('p','',x.h[L]),f);
 const general=T('Prečítať neskôr','Read later');
 for(const g of new Set([general,...groups()])){
  const v=el('label'),c=el('input');c.type='checkbox';c.value=g;c.checked=marks[key(x)]?.includes(g)??(g===general);v.append(c,document.createTextNode(g));checks.append(v)
 }
 const name=el('input');name.placeholder=T('Nová zbierka, napr. Školenie','New collection, e.g. Training');name.maxLength=60;name.setAttribute('aria-label',name.placeholder);
 const ok=el('button','',T('Uložiť','Save'));ok.type='submit';
 f.append(checks,name,ok);
 if(has(x))f.append(button(T('Odobrať zo všetkých','Remove from all'),()=>{delete marks[key(x)];done()}));
 function done(){write('marks',marks);d.close();refresh();if($('#saved'))saved()}
 f.onsubmit=e=>{e.preventDefault();const list=[...checks.querySelectorAll(':checked')].map(c=>c.value);
  if(name.value.trim())list.push(name.value.trim());
  if(!list.length){name.focus();return}
  marks[key(x)]=[...new Set(list)];done()}
}
function bookmark(x,compact=false){
 const b=button('',()=>save(x),'outline mark');b.dataset.id=key(x);b.title=x.h[L];if(compact){b.classList.add('star');b.title=T('Uložiť správu · ','Save story · ')+x.h[L];b.setAttribute('aria-label',b.title)}setMark(b);return b
}
function setMark(b){const active=Object.hasOwn(marks,b.dataset.id);b.textContent=b.classList.contains('star')?(active?'★':'☆'):active?T('★ Uložené','★ Saved'):T('☆ Uložiť','☆ Save');b.setAttribute('aria-pressed',String(active))}
function refresh(){document.querySelectorAll('button.mark').forEach(setMark)}
const docs={legislation:['Právny predpis','Legislation'],proposal:['Návrh','Proposal'],guidance:['Usmernenie','Guidance'],consultation:['Konzultácia','Consultation'],opinion:['Stanovisko','Opinion'],report:['Správa','Report'],procedure:['Procesný krok','Procedural step']};
const reading=x=>x.k===2&&x.day>='2026-12-21'?(docs[x.doc]?.[L]||T('Pravidlá a usmernenia','Rules and guidance')):T('Čítanie','Reading');
const region=x=>x.c.filter(c=>c!=='EU'||x.scope!=='eu').map(c=>label('country',c)).join(', ');
const amount=f=>f?.amount?new Intl.NumberFormat(L?'en-GB':'sk-SK',{style:'currency',currency:f.currency,minimumFractionDigits:0,maximumFractionDigits:6}).format(f.amount):'';
const fine=x=>x.facts?.amount?T('Pokuta ','Fine ')+amount(x.facts):'';
function line(x,extra='',compact=false){
 const item=el('div','rowStory'),a=link(x.h[L],url(x));const side=el('div');
 side.append(el('div','eyebrow',fmt(x.day)+'  ·  '+(extra||x.c.map(c=>label('country',c)).join(', '))),a);
 item.append(side,bookmark(x,compact));return item
}
const sectors={public:['Verejná správa','Public sector'],education:['Školstvo','Education'],tech:['Technológie','Technology'],energy:['Energie a voda','Utilities'],gaming:['Hazard','Gambling'],media:['Médiá a sociálne siete','Media and social networks'],industry:['Priemysel','Industry'],chat:['Komunikácia','Communications'],housing:['Nehnuteľnosti','Real estate'],health:['Zdravotníctvo','Health'],finance:['Financie','Finance'],travel:['Cestovanie','Travel'],shopping:['Obchod','Retail'],work:['Pracovisko','Workplace']};
function score(x){
 return x.c.filter(c=>prefs.country?.includes(c)).length*3+x.t.filter(t=>prefs.topic?.includes(t)).length*2+(prefs.fine&&x.fine?5:0)+(prefs.sector&&x.sector===prefs.sector?4:0)
}
function mine(){
 const d=dialog(T('Moja ranná káva','My morning coffee'));
 d.append(el('p','muted',T('Na úvodnej stránke uprednostním zhodné správy. Tvoj výber zostáva v tomto prehliadači.','Matching stories appear first on the home page. Your preferences stay in this browser.')));
 const form=el('form');d.append(form);
 const select=el('select');select.add(new Option(T('Všetky odvetvia','All sectors'),''));
 for(const [k,v] of Object.entries(sectors))select.add(new Option(v[L],k));
 select.value=prefs.sector||'';select.setAttribute('aria-label',T('Odvetvie','Sector'));form.append(select);
 function group(name,title,keys){
 const box=el('fieldset','chips');box.append(el('legend','',title));
 for(const k of keys){const v=el('label'),c=el('input');c.type='checkbox';c.name=name;c.value=k;c.checked=!!prefs[name]?.includes(k);v.append(c,document.createTextNode(label(name,k)));box.append(v)}
 form.append(box)
 }
 group('topic',T('Témy','Topics'),Object.keys(labels.topic));
 group('country',T('Krajiny a regióny','Countries and regions'),[...new Set(allCountries||data.flatMap(x=>x.c))].sort((a,b)=>label('country',a).localeCompare(label('country',b))));
 const l=el('label','tick'),c=el('input');c.type='checkbox';c.checked=!!prefs.fine;l.append(c,document.createTextNode(T('Zahrnúť aj správy o pokutách','Include fines')));form.append(l);
 const ok=el('button','',T('Použiť výber','Apply'));form.append(ok,button(T('Vymazať voľby','Clear preferences'),()=>finish({})));
 function finish(p){prefs=p;write('prefs',p);d.close();personal();if(!$('.feature'))show(T('Výber sa zobrazí na úvodnej stránke.','See your selection on the home page.'))}
 form.onsubmit=e=>{e.preventDefault();const fd=new FormData(form);finish({country:fd.getAll('country'),topic:fd.getAll('topic'),fine:c.checked,sector:select.value})}
}
const pref=$('#personal');pref.hidden=false;pref.onclick=mine;
function personal(){
 $('#mine')?.remove();if(!$('.feature'))return;
 const picks=data.filter(x=>!x.archive&&score(x)).sort((a,b)=>b.day.localeCompare(a.day)||score(b)-score(a)||b.r-a.r).slice(0,5);
 if(!picks.length)return;
 const sec=el('section');sec.id='mine';sec.append(el('h2','',T('Pre teba','For you')),...picks.map(x=>line(x)));($('.catchup')||$('.feature')).after(sec)
}
function comparison(node,x){
 if(x.note){const note=el('aside','editor');note.append(el('strong','',T('Tomášova poznámka · osobný názor','Tomáš’s note · personal view')),el('p','',x.note[L]));node.append(note)}
 if(!x.compare)return;
 const y=data.find(v=>key(v)===x.compare[0]);if(!y)return;
 const box=el('details','timeline compare');box.append(el('summary','',T('Porovnať prípady','Compare cases')),el('p','',x.compare[L+1]),link(y.h[L],url(y)));
 for(const a of [x,y]){const bar=el('div','bar');bar.append(el('strong','',fmt(a.day)));a.src.forEach((v,i)=>bar.append(link((i+1)+' · '+new URL(v).hostname,v)));box.append(bar)}
 node.append(box)
}
function quick(x){return x.quick?.[L]||x.h[L]}
function home(){
 const f=$('.feature');if(!f)return
 const latest=data[0].day,top=data.filter(x=>x.day===latest&&x.pick).sort((x,y)=>x.pick-y.pick);
 if(!top.length)return;
 const list=el('section','minute');list.append(el('h2','',T('Mám iba minútu','One minute to spare')));
 for(const x of top){const a=link(quick(x),url(x));a.prepend(el('small','',String(x.pick).padStart(2,'0')));list.append(a)}
 f.after(list);
 const catchup=el('details','catchup'),bar=el('div','bar'),date=el('input'),group=el('div');
 date.type='date';date.max=latest;date.setAttribute('aria-label',T('Od dátumu','From date'));
 const savedDay=read('seen'),prev=savedDay.enabled===true?savedDay.day:null;
 const remember=el('input'),label=el('label');remember.type='checkbox';remember.id='remember';remember.checked=!!prev;
 label.append(remember,T(' Zapamätať si dátum najnovšieho vydania pri návšteve úvodu',' Remember the latest issue date when I visit the home page'));
 remember.onchange=()=>{write('seen',remember.checked?{enabled:true,day:latest}:{});if(!remember.checked)location.reload()};
 function showSince(day,strict=false){
  group.replaceChildren();
  const items=data.filter(x=>!x.archive&&(strict?x.day>day:x.day>=day)).sort((a,b)=>b.day.localeCompare(a.day)||(a.pick||9)-(b.pick||9));
  group.append(el('p','muted',T('Počet správ podľa dátumu vydania','Stories by edition date')+' · '+items.length));
  for(const x of items)group.append(line(x))
 }
 function recent(days){date.value=new Date(Date.parse(latest)-(days-1)*86400000).toISOString().slice(0,10);showSince(date.value)}
 date.onchange=()=>{if(date.value&&date.validity.valid)showSince(date.value)}
 const last=()=>{date.value='';showSince(prev,true)};
 if(prev)bar.append(button(T('Od návštevy po vydaní ','Since issue ')+fmt(prev),last))
 bar.append(button(T('3 dni','3 days'),()=>recent(3)),button(T('7 dní','7 days'),()=>recent(7)),date);
 catchup.append(el('summary','',T('Čo som zmeškal?','What did I miss?')),bar,el('p','muted',T('Dni počítame od posledného vydania. Uloženie dátumu je voliteľné.','Periods end with the latest edition. Saving the date is optional.')),group);
 catchup.ontoggle=()=>{if(catchup.open&&!group.childElementCount)prev?last():recent(7)};
 catchup.append(label);list.after(catchup);if(prev&&latest>prev)write('seen',{enabled:true,day:latest});
 const later=el('section','followup');later.append(el('h2','',T('Čo bolo ďalej?','What happened next?')));
 const done=new Set()
 const caseRows=new Map();
 for(const x of data)if(x.case&&x.events){if(!caseRows.has(x.case))caseRows.set(x.case,[]);caseRows.get(x.case).push(x)}
 for(const group of caseRows.values()){
 const x=group[0],ev=group.flatMap(y=>y.events).sort((a,b)=>a[0].localeCompare(b[0]));
 if(ev.length<2||(group.length===1&&ev.length<3))continue;
 done.add(x.case);const r=line(x);
 r.firstChild.append(el('p','',fmt(ev.at(-1)[0])+' · '+ev.at(-1)[2+L]),historyFor(x));later.append(r);
 if(done.size===3)break}
 if(done.size)catchup.after(later);
 const q=data.find(y=>y.quiz);if(q){const t=el('aside','editor');t.append(el('strong','',T('Rozhodli by ste rovnako?','Would you decide the same way?')),el('p','',q.quiz[2][L]),link(T('Zvážiť možnosti →','Consider the options →'),T('/kviz/','/en/quiz/')));(done.size?later:catchup).after(t)}
 const block=el('section','weekdesk');
 const chosen=data.find(x=>x.weekly);
 if(chosen){
 const group=el('div');group.append(link(T('Výber týždňa','Weekly picks')+' · '+fmt(chosen.week)+' – '+fmt(chosen.day),T('/tyzden/','/en/week/')+'#week='+chosen.week));
 for(const [ref] of chosen.weekly){const x=data.find(y=>key(y)===ref);if(x)group.append(link(x.h[L],url(x)))}
 block.append(group)
 }
 const recentItems=data.filter(x=>!x.archive&&x.day>=new Date(Date.parse(latest)-6*86400000).toISOString().slice(0,10));
 const radar=el('div'),num=k=>recentItems.filter(x=>kind(x)===k).length;
 radar.append(link(T('Radar za 7 dní','7-day radar'),T('/radar/','/en/radar/')+'#7'),el('p','muted',T('Vydania do ','Issues through ')+fmt(latest)));
 for(const [label,count] of [[T('Všetky správy','All stories'),recentItems.length],[T('Incidenty','Incidents'),num(0)],[T('Rozhodnutia','Decisions'),num(1)]]){
 const row=el('div','metric',label);row.append(el('strong','',String(count)));radar.append(row)}
 block.append(radar);$('.intro').before(block)
}
home();personal();document.dispatchEvent(new Event('coffee-home'));
function download(filename,body,type){
 const u=URL.createObjectURL(new Blob([body],{type})),a=link('',u);a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),5000)
}
let filter='';
function saved(){
 const panel=$('#saved .panel');panel.replaceChildren();
 const select=el('select');select.setAttribute('aria-label',T('Zbierka','Collection'));select.add(new Option(T('Všetky zbierky','All collections'),''));
 for(const g of groups())select.add(new Option(g,g));
 if(!groups().includes(filter))filter='';select.value=filter;select.onchange=()=>{filter=select.value;saved()};
 const rows=data.filter(x=>has(x)&&(!filter||marks[key(x)].includes(filter)));
 const inFile=el('input');inFile.type='file';inFile.accept='.json';inFile.hidden=true;
 inFile.onchange=async()=>{
  try{const file=inFile.files[0];if(file.size>2000000)throw Error();
  const backup=JSON.parse(await file.text());if(backup.version!==1||!backup.marks)throw Error();
  const merged={...marks};let n=0;
  for(const x of data){let id=key(x),v=backup.marks[id];if(!v)continue;
   if(!Array.isArray(v)||!v.length||!v.every(t=>typeof t==='string'&&t.trim()&&t.length<=60))throw Error();
   merged[id]=[...new Set([...(merged[id]||[]),...v])];n++}
  if(!n)throw Error();marks=merged;write('marks',marks);saved();show(T('Importované správy · ','Imported stories · ')+n)
  }catch{show(T('Záloha neobsahuje platné záznamy pre tento archív.','No valid entries for this archive.'))}
 };
 const bar=el('div','bar');bar.append(select,button(T('Importovať JSON','Import JSON'),()=>inFile.click()),inFile);
 if(Object.keys(marks).length)bar.append(button(T('Záloha JSON','JSON backup'),()=>download('coffee.json',JSON.stringify({version:1,marks},null,2),'application/json')));
 if(rows.length){
 bar.append(button('Markdown',()=>download('coffee.md','# '+(filter||T('Uložené','Saved'))+'\n\n'+rows.map(x=>'## '+x.h[L]+'\n\n'+x.b[L]+'\n\n'+new URL(url(x),location.origin).href+'\n\n'+x.src.join('\n\n')).join('\n\n'),'text/markdown')),button(T('Tlačiť / PDF','Print / PDF'),()=>window.print()))}
 panel.append(bar,el('p','muted',T('Záloha prenáša všetky zbierky. Markdown a tlač zahŕňajú aktuálny výber.','Backup includes all collections. Print and Markdown use the current selection.')));
 if(!rows.length)panel.append(el('p','',T('Pri správe vyber ☆ Uložiť a pomenuj si zbierku.','Use ☆ Save on a story to create your first collection.')));
 for(const x of rows){const r=line(x,marks[key(x)].join(' · '));r.firstChild.append(el('p','paperOnly',x.b[L]+' '+x.src.join(' ')));panel.append(r)}
}
if($('#saved'))saved();
if($('#results')){
 const root=$('#results');const annotate=()=>{for(const a of root.querySelectorAll('a.hit')){
 if(a.nextElementSibling?.classList.contains('mark'))continue;
 const x=data.find(x=>url(x)===a.getAttribute('href'));if(x)a.after(bookmark(x))}};annotate();new MutationObserver(annotate).observe(root,{childList:true})
}
function quiz(){
 const questions=data.filter(x=>x.quiz),panel=$('#quiz .panel'),select=el('select');
 select.setAttribute('aria-label',T('Prípad','Case'));
 questions.forEach((x,i)=>select.add(new Option(T('Týždeň od ','Week of ')+fmt(x.week)+' · '+label('country',x.c[0])+' · '+fmt(x.day),i)));
 panel.append(el('p','',T('Jeden skutočný prípad na týždeň. Zváž možnosti a pozri sa, ako rozhodol súd alebo úrad.','One real case per week. Consider the options before revealing the decision.')),select);
 const box=el('div','challenge');panel.append(box);
 function ask(){const x=questions[+select.value];if(!x)return;
 const [answer,ref,prompt,...rest]=x.quiz;box.replaceChildren(el('h3','',prompt[L]));
 const result=el('div','answer');result.setAttribute('role','status');
 rest.slice(0,3).forEach((v,i)=>{const b=button('ABC'[i]+'. '+v[L],()=>{
 box.querySelectorAll('button').forEach((n,k)=>{n.disabled=true;n.classList.toggle('correct',k===answer)});
 result.replaceChildren(el('strong','',T('Výsledok v tomto prípade · ','Outcome in this case · ')+'ABC'[answer]),el('p','',rest[3][L]),link(T('Pôvodný zdroj ↗','Original source ↗'),x.src[ref-1]),document.createTextNode(' · '),link(T('Prečítať prípad','Read the case'),url(x)),button(T('Ďalší prípad','Next case'),()=>{select.selectedIndex=(select.selectedIndex+1)%questions.length;ask()}))
 });box.append(b)});box.append(result)}
 select.onchange=ask;ask()
}
if($('#quiz'))quiz();
async function radar(){
 const panel=$('#radar .panel'),map=await get('europe'),period=el('select'),country=el('select');
 period.setAttribute('aria-label',T('Obdobie','Period'));country.setAttribute('aria-label',T('Krajina','Country'));
 for(const i of [7,30,90])period.add(new Option(i+T(' dní',' days'),i));period.value=location.hash==='#7'?'7':'30';
 const bar=el('div','bar'),range=el('p','muted'),grid=el('div','atlas'),stats=el('div','stats'),results=el('div');
 bar.append(period,country);
 const atlas=el('details','atlasPanel');atlas.append(el('summary','',T('Mapa a krajiny','Map and countries')),grid);
 panel.append(el('p','',T('Mapa ukazuje, o ktorých krajinách píše Káva. Počet zmienok nevyjadruje počet incidentov. Jedna správa sa môže týkať viacerých krajín.','The map shows which countries we write about. Mentions do not measure incident rates. A story can involve more than one country.')),bar,range,atlas,stats,results);
 const svgTag=(name,attrs)=>{const node=document.createElementNS('http://www.w3.org/2000/svg',name);for(const [a,b] of Object.entries(attrs))node.setAttribute(a,b);return node};
 const end=data[0].day;
 function draw(){
 const from=new Date(Date.parse(end)-(Number(period.value)-1)*86400000).toISOString().slice(0,10);
 const list=data.filter(x=>!x.archive&&x.day>=from),countries=[...new Set(list.flatMap(x=>x.c))];
 range.textContent=fmt(from)+' – '+fmt(end)+' · '+T('Prvé dostupné vydanie ','First available issue ')+fmt(data.at(-1).day);
 const selected=country.value;
 country.replaceChildren(new Option(T('Všetky krajiny','All countries'),''));
 const counts={};for(const c of countries)counts[c]=list.filter(x=>x.c.includes(c)).length;
 for(const k of countries.sort((a,b)=>counts[b]-counts[a]))country.add(new Option(label('country',k)+' · '+counts[k],k));
 country.value=countries.includes(selected)?selected:'';
 function choose(c){country.value=country.value===c?'':c;draw()}
 const svg=svgTag('svg',{viewBox:'-10 -58 848 738',role:'group','aria-label':T('Mapa Európy','Map of Europe')});
 const max=Math.max(1,...Object.keys(map).map(k=>counts[k]||0));
 for(const [c,d] of Object.entries(map)){
 const path=svgTag('path',{d,'stroke-width':1.5,stroke:'var(--paper)',fill:country.value===c?'var(--mark)':counts[c]?'var(--green)':'var(--line)','fill-opacity':country.value===c?1:counts[c]?0.43+0.57*counts[c]/max:0.21});
 const title=svgTag('title',{});title.textContent=label('country',c)+' · '+(counts[c]||0);path.append(title);
 if(counts[c]){path.style.cursor='pointer';path.onclick=()=>choose(c)}
 svg.append(path)}
 const frame=el('div','map');frame.append(svg,el('p','muted',T('Tmavšie alebo sýtejšie plochy znamenajú viac zmienok. Sivá označuje krajiny bez správy.','Stronger colour indicates more coverage. Grey means no stories.')),link('Natural Earth ↗','https://www.naturalearthdata.com/'));
 const ranking=el('div','rank');ranking.append(el('h3','',T('Počet správ','Story count')));
 for(const c of countries)ranking.append(button(label('country',c)+' · '+counts[c],()=>choose(c),country.value===c?'picked':'outline'));
 grid.replaceChildren(frame,ranking);
 const filtered=list.filter(x=>!country.value||x.c.includes(country.value));
 const history={};for(const d of new Set(filtered.map(x=>x.day)))history[fmt(d)]=filtered.filter(x=>x.day===d&&kind(x)===0).length;
 function chart(title,arr){
  const group=el('div');group.append(el('h3','',title));
  const bins=new Map();for(const k of arr)bins.set(k,(bins.get(k)||0)+1);
  const rows=Array.isArray(arr)?[...bins].sort((a,b)=>b[1]-a[1]).slice(0,6):[];
  for(const [k,v] of rows)group.append(el('p','',k+' · '+v));
  if(!rows.length)group.append(el('p','muted',T('Bez doložených údajov','No documented data')));
  return group
 }
 const graph=el('div');graph.append(el('h3','',T('Incidenty podľa vydania','Incidents by edition')));
 for(const [k,v] of Object.entries(history)){
 const meter=el('meter');meter.min=0;meter.max=Math.max(1,...Object.values(history));meter.value=v;
 graph.append(el('div','',k+' · '+v),meter)}
 stats.replaceChildren(chart(T('Odvetvia pri incidentoch','Incidents by sector'),filtered.filter(x=>kind(x)===0&&sectors[x.sector]).map(x=>sectors[x.sector][L])),chart(T('Zmienené úrady','Authorities mentioned'),filtered.filter(x=>x.o!=='-').flatMap(x=>x.o.split('/'))),chart(T('Témy','Topics'),filtered.flatMap(x=>x.t.map(t=>label('topic',t)))),chart(T('GDPR · doložené porušenia vo výbere','Selected GDPR infringements'),filtered.flatMap(x=>(x.articles||[]).map(n=>T('Čl. ','Art. ')+n))),graph);
 results.replaceChildren(el('h2','',(country.value?label('country',country.value):T('Všetky správy','All stories'))+' · '+filtered.length) )
 let shown=0;
 function more(){
 const next=filtered.slice(shown,shown+10).map(x=>line(x));shown+=next.length;
 const prev=results.querySelector('.moreResults');prev?.remove();results.append(...next);
 if(prev)next[0]?.querySelector('a')?.focus();
 if(shown<filtered.length)results.append(button(T('Zobraziť ďalšie','Show more')+' ('+(filtered.length-shown)+')',more,'outline moreResults'))
 }
 more();
 }
 period.onchange=country.onchange=draw;draw()
}
if($('#radar'))radar().catch(()=>$('.panel').textContent=T('Mapa je nedostupná.','Map unavailable.'));
function historyFor(x){
 const others=data.filter(y=>y.case===x.case);
 const events=others.flatMap(y=>(y.events||[]).map(e=>({d:e[0],text:e[2+L],src:y.src[e[1]-1]}))).sort((a,b)=>a.d.localeCompare(b.d));
 const box=el('details','timeline');box.append(el('summary','',T('Ako sa prípad vyvíjal','Case history')+' · '+events.length));
 for(const e of events){const row=el('p');row.append(link(fmt(e.d),e.src),document.createTextNode('  '+e.text));box.append(row)}
 for(const y of others.filter(y=>y!==x))box.append(link(fmt(y.day)+' · '+y.h[L],url(y)));return box
}
function ai(row){
 const choices=[
 ['Prediskutovať s AI','Discuss with AI','',''],
 ['Vysvetli mi to','Explain it','Vysvetli prípad jednoduchým jazykom na jednom príklade.','Explain the story in plain language using one example.'],
 ['Som DPO','DPO review','Spýtaj sa na odvetvie a počkaj. Potom rozlíš riziká pre ľudí, prevádzkovateľa a dodávateľov.','Ask for my sector and wait. Then assess risks for people, controllers and vendors.'],
 ['Priprav checklist','Checklist','Priprav kontrolné otázky a ku každej konkrétny dôkaz. Oddeľ povinnosti od odporúčaní.','Draft audit questions with supporting evidence. Separate legal duties from good practice.'],
 ['Priprav školenie','Training','Priprav anonymný príklad a tri otázky s odpoveďami pre zamestnancov.','Create a fictional training scenario with three questions and answers for staff.'],
 ['Advokát diabla','Challenge the argument','Sformuluj najsilnejší protiargument. Ktorý konkrétny fakt by zmenil výsledok?','Present the strongest counterargument. Which fact could change the outcome?'],
 ['Slovenské právo','Slovak law','Porovnaj prípad s aktuálnym slovenským právom. Over účinné ustanovenia v primárnych zdrojoch, cituj ich a označ medzery.','Compare the case with current Slovak law. Check and cite primary sources and flag gaps.']];
 const b=row.querySelector('.action'),s=el('select','aiMode');s.setAttribute('aria-label',T('Čo chceš riešiť s AI?','AI task'));
 choices.forEach((v,i)=>s.add(new Option(i?v[L]:T('Otázka k prípadu','Story question'),i)));
 s.onchange=()=>{b.dispatchEvent(new CustomEvent('coffee-prompt',{detail:choices[+s.value][2+L]}));b.textContent=+s.value?T('Použiť s AI','Use with AI'):choices[0][L]};
 row.before(s);
}
function audio(where,text){
 const box=el('div','audio'),start=button(T('▶ Vypočuť','▶ Listen'),play),pause=button(T('Pozastaviť','Pause'),toggle),stop=button(T('Zastaviť','Stop'),cancel),status=el('span','muted');
 status.setAttribute('role','status');where.append(box);box.append(start,pause,stop,status);
 let synth=window.speechSynthesis,token=0,paused=false;
 function voice(){box.hidden=!synth?.getVoices().some(x=>x.localService&&x.lang.toLowerCase().split('-')[0]===T('sk','en'))}
 voice();synth?.addEventListener?.('voiceschanged',voice);
 function cancel(){token++;synth?.cancel();paused=false;pause.textContent=T('Pozastaviť','Pause');pause.hidden=stop.hidden=true;start.hidden=false;status.textContent=''}
 function toggle(){if(paused)synth.resume();else synth.pause();paused=!paused;pause.textContent=paused?T('Pokračovať','Resume'):T('Pozastaviť','Pause')}
 function play(){
 cancel();let id=token;
 const v=synth?.getVoices().find(x=>x.localService&&x.lang.toLowerCase().startsWith(T('sk','en')));
 if(!v){status.textContent=T('Prehliadač neponúka lokálny slovenský hlas. Skontroluj hlasové balíky v zariadení.','No local English voice is available. Check your device’s speech settings.');return}
 const chunks=text().replace(/https?:\/\/\S+/g,'').replace(/\s+/g,' ').match(/.{1,185}(?:\s|$)|\S+/gu)||[];
 let i=0;start.hidden=true;pause.hidden=stop.hidden=false;
 function next(){if(id!==token)return;if(i>=chunks.length){cancel();return}
 const u=new SpeechSynthesisUtterance(chunks[i++]);u.lang=v.lang;u.voice=v;u.onend=next;u.onerror=()=>{if(id===token){cancel();status.textContent=T('Čítanie sa prerušilo.','Playback interrupted.')}};
 status.textContent=v.name+' · '+i+'/'+chunks.length;synth.speak(u)}
 next()
 }
 pause.hidden=stop.hidden=true;synth?.getVoices();addEventListener('pagehide',cancel);return cancel
}
function issue(){
 const date=$('nav time').dateTime,items=data.filter(x=>x.day===date);
 const stories=$('.stories'),blocks=[...stories.querySelectorAll('article')];
 if(!items.length||blocks.length!==items.length)return;
 const controls=el('div','reader'),modes=el('div','bar'),brief=el('section','espresso'),extra=el('div','extras');
 if('serviceWorker' in navigator&&'caches' in window&&/^\d{4}-\d{2}-\d{2}$/.test(date)){
 (async()=>{
 const reg=await navigator.serviceWorker.getRegistration('/');
 if(!reg?.active||new URL(reg.active.scriptURL).searchParams.get('offline')!=='1')return;
 const path=location.pathname;
 if(!['/vydania/'+date+'/','/en/issues/'+date+'/'].includes(path))return;
 const store='coffee-pinned',saved=async()=>!!await caches.match(path,{cacheName:store});
 const toggle=button('',async()=>{
 toggle.disabled=true;
 try{
 const cache=await caches.open(store);
 if(await saved())await cache.delete(path);
 else{
 const response=await fetch(path,{cache:'no-store',redirect:'error'});
 if(!response.ok||!response.headers.get('content-type')?.includes('text/html')||!navigator.onLine)throw Error();
 await cache.put(path,response)
 }
 await refresh()
 }catch{show(T('Uloženie sa nepodarilo. Skús to online.','Could not update the offline copy. Try again online.'))}
 finally{toggle.disabled=false}
 });
 async function refresh(){toggle.textContent=await saved()?T('Zrušiť pripnutie offline','Unpin offline copy'):T('Pripnúť vydanie offline','Keep issue offline')}
 await refresh();controls.append(toggle)
 })().catch(()=>{})
 }
 stories.before(controls,brief);controls.append(modes);
 brief.append(el('h1','',stories.querySelector('h1').textContent));
 const rank=items.filter(x=>x.pick).sort((a,b)=>a.pick-b.pick);
 const lead=el('div','bar');lead.append(el('strong','',T('Rýchly výber','Quick read')),el('span','muted',rank.length+' '+T('správ','stories')));brief.append(lead);
 const short=x=>(x.quick?.[L]||x.b?.[L]||x.h[L]).replace(/[*]/g,'').split(/(?<=[!?])\s+|(?<!\d)\.\s+(?=[A-ZÀ-Ž])/u)[0].replace(/([^.!?])$/,'$1.');
 for(const x of rank){
 const r=line(x,'',true),ev=(x.events||[]).map(v=>v[0]).sort().pop();
 r.querySelector('.eyebrow').textContent=[ev?fmt(ev):'',scope(x),region(x),x.k===2?reading(x):'',fine(x),fine(x)?x.status?.[L]:''].filter(Boolean).join(' · ');
 r.firstChild.append(el('p','',x.quick?.[L]||short(x)));r.querySelector('a').onclick=e=>{if(!e.ctrlKey&&!e.metaKey)setMode(1)};brief.append(r)
 }
 const readings=[];
 blocks.forEach((a,i)=>{
 const x=items[i],copy=a.querySelector('.copy'),row=a.querySelector('.actions');
 if(x.type||x.stage||x.status||x.facts||x.scope||x.act||x.local){
 const head=a.querySelector('h3');
 const stages={suspected:['Podozrenie','Suspected'],access:['Potvrdený prístup','Access confirmed'],exfiltration:['Odcudzenie dát','Data theft'],published:['Zverejnené dáta','Data disclosed publicly'],availability:['Nedostupnosť','Loss of availability'],integrity:['Zmena údajov','Integrity affected']};
 const meta=[scope(x),region(x),x.o==='-'?'':x.o,[T('Incident','Incident'),T('Rozhodnutie','Decision'),reading(x),T('Na záver','Closing story')][kind(x)],stages[x.stage]?.[L],fine(x),x.status?.[L]].filter(Boolean).join(' · ');
 const box=el('div','storyHeading');head.before(box);box.append(el('div','eyebrow',meta),head);
 if(x.facts){
 const f=x.facts,card=el('details','facts'),fin={yes:T('Právoplatné','Final'),no:T('Neprávoplatné','Not final'),unknown:T('Právoplatnosť neoverená','Finality unverified')};
 card.append(el('summary','',T('Údaje o rozhodnutí','Decision details')),el('p','',[f.ref,f.decided?fmt(f.decided):'',fin[f.final],amount(f)].filter(Boolean).join(' · ')),el('p','',f.outcome[L]));box.append(card)
 }
 const end=copy.querySelector('.actions'),last=end.previousElementSibling;
 const target=last?.querySelector('a')&&[...last.childNodes].every(v=>v.nodeName==='A'||!v.textContent.replace(/[ ·,|\s]/g,''))?last:end;
 for(const [field,title] of [['act',T('Čo s tým','What to do')],['local',T('Pre slovenskú prax','In Slovakia')]])if(x[field]){
 const p=el('p','practical');p.append(el('strong','',title),document.createTextNode(' '+x[field][L]));target.before(p)
 }
 }
 readings.push([x.h[L],...[...copy.querySelectorAll('p')].map(p=>p.textContent)].join('. '));
 ai(row);row.append(bookmark(x));
 const menu=el('details','storyMenu'),trigger=el('summary','',T('⋯ Viac','⋯ More'));
 trigger.setAttribute('aria-label',trigger.textContent+' · '+x.h[L]);
 menu.append(trigger);copy.append(menu);
 for(const child of copy.querySelectorAll('.aiMode,.actions,.note,.status'))menu.append(child);
 menu.onkeydown=e=>{if(e.key==='Escape'){menu.open=false;trigger.focus()}};
 const d=el('div','deeper');
 const links=el('div','bar');x.src.forEach((v,k)=>links.append(link((k+1)+' · '+new URL(v).hostname.replace(/^www\./,''),v)));d.append(links);
 const related=(detail?.related?.[x.n]||[]).map(id=>data.find(y=>key(y)===id)).filter(y=>y&&y.day<x.day);
 if(related.length){d.append(el('strong','',T('Podobné témy','Related reading')));for(const y of related)d.append(link(y.h[L],url(y)))}
 if(x.case){const next=data.find(y=>y.case===x.case&&y.day>x.day);if(next)copy.append(link(T('Pokračovanie · ','Update · ')+fmt(next.day)+' · '+next.h[L],url(next),'newer'));if(x.events?.length>1||data.some(y=>y!==x&&y.case===x.case))copy.append(historyFor(x))}comparison(copy,x);copy.append(d)
 });
 const buttons=['Espresso','Cappuccino','Lungo'].map((n,i)=>button(n,()=>{write('reader',{mode:i});setMode(i)},'outline'));
 const caption=el('div','muted');modes.append(...buttons);controls.append(caption);
 let mode=1;
 const cancel=audio(controls,()=>mode===0?rank.map(x=>x.h[L]+'. '+short(x)).join('. '):[$('h1').textContent,$('.top .lead')?.textContent,...readings.map((v,i)=>v+(mode===2?' '+(items[i].facts?.outcome[L]||''):''))].join('. '));
 function setMode(i){
 cancel();mode=i;buttons.forEach((b,k)=>b.setAttribute('aria-pressed',String(i===k)));
 brief.hidden=i!==0;stories.hidden=i===0;$('.whole').hidden=i===0;$('.sections').hidden=i===0;
 stories.classList.toggle('lungo',i===2);
 caption.textContent=[T('Rýchly prehľad','Quick summaries'),T('Celé vydanie','Full issue'),T('Celé vydanie so zdrojmi a súvisiacimi správami','Full issue with sources and related stories')][i]
 }
 const days=(navIndex?Object.keys(navIndex):[...new Set(data.map(x=>x.day))]).sort(),ix=days.indexOf(date);
 const nav=el('nav','issuesNav');nav.setAttribute('aria-label',T('Ďalšie vydania','Browse issues'));
 for(const step of [-1,1])if(days[ix+step]){
 const a=link(step<0?T('← Predchádzajúce vydanie','← Previous issue'):T('Ďalšie vydanie →','Next issue →'),T('/vydania/','/en/issues/')+days[ix+step]+'/');
 a.rel=step<0?'prev':'next';nav.append(a)}
 $('.whole').after(nav);
 const preference=read('reader').mode;
 setMode(location.hash?1:[0,1,2].includes(preference)?preference:matchMedia('(max-width:700px)').matches?0:1);addEventListener('hashchange',()=>{if(mode===0&&location.hash)setMode(1)})
}
if($('.stories')){issue();const lang=$('.menu .lang');if(lang){const orig=lang.href;function sync(){const i=[...document.querySelectorAll('article h3')].findIndex(h=>h.id===decodeURIComponent(location.hash.slice(1)));lang.href=orig+(i>=0?'#story-'+(i+1):'')}sync();addEventListener('hashchange',sync)}}
})();
