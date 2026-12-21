(async()=>{
 const $=id=>document.getElementById(id), en=+(document.documentElement.lang==='en'), tr=(s,e)=>en?e:s;
 const view=+document.querySelector('.finder').dataset.view, weekly=view===3,form=$('filters');
 const make=(tag,text)=>{const x=document.createElement(tag);x.textContent=text;return x};
 const fold=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/ø/g,'o').replace(/ß/g,'ss');
 const get=async p=>{const r=await fetch('/assets/'+p+'.json');if(!r.ok)throw Error(p);return r.json()};
 try{
 const [data,labels]=await Promise.all([get('catalog'),get('labels')]);
 const label=(type,x)=>labels[type][x]?.[en]||x;
 const all=data.filter(x=>!view||weekly||x.k===view-1||(x.k===4&&x.type===(view===1?"breach":"decision")));
 const options=(id,values,fn)=>[...new Set(values)].filter(v=>v!=='-').sort((a,b)=>fn(a).localeCompare(fn(b),en?'en':'sk')).forEach(v=>$(id).add(new Option(fn(v),v)));
 const day=d=>new Date(d+'T12:00:00Z').toLocaleDateString(en?'en-GB':'sk-SK',{timeZone:'UTC'});
 const end=d=>new Date(Date.parse(d)+6*86400000).toISOString().slice(0,10);
 const ids=weekly?['week']:['q','country','office','topic'];
 if(view===2){
  const money=make('select','');money.id='fineOrder';money.add(new Option(tr('Najnovšie','Newest first'),''));
  for(const c of [...new Set(all.map(x=>x.facts?.currency).filter(Boolean))].sort())money.add(new Option(tr('Najvyššie pokuty · ','Largest fines · ')+c,c));
  if(money.options.length>1){const group=make('label',tr('Zoradenie','Sort by'));group.append(money);form.querySelector('button').before(group);ids.push('fineOrder')}
 }
 if(weekly){
   const weeks=[...new Set(all.map(x=>x.week))].filter(d=>end(d)<=data[0].day);
   weeks.forEach(w=>$('week').add(new Option(day(w)+' – '+day(end(w)),w)));
 }else{
   options('country',all.flatMap(x=>x.c),v=>label('country',v));
   options('office',all.flatMap(x=>x.o.split('/')),v=>v);
   options('topic',all.flatMap(x=>x.t),v=>label('topic',v));
 }
 for(const x of all)x.full=fold([x.h,x.b,x.act,x.local,x.facts?.ref,x.facts?.outcome,x.status,x.lead,x.day,x.o,x.c,x.t,x.c.map(c=>labels.country[c]||c),x.t.map(t=>labels.topic[t])].flat(3).join(' '));
 let limit=20;
 function render(){
   let list;
   let selected;
   if(weekly){
    const pool=all.filter(x=>!x.archive&&x.week===$('week').value);
    selected=pool.find(x=>x.weekly)?.weekly;
    list=selected?selected.map(([ref])=>pool.find(x=>x.day+'#'+x.n===ref)).filter(Boolean):pool.sort((a,b)=>b.r-a.r).slice(0,5);
   }
   else{
    const words=fold($('q').value.trim()).split(/\s+/);
    list=all.filter(x=>(!$('country').value||x.c.includes($('country').value))&&
     (!$('office').value||x.o.split('/').includes($('office').value))&&(!$('topic').value||x.t.includes($('topic').value))&&words.every(w=>x.full.includes(w)));
   }
   const currency=$('fineOrder')?.value;
   if(currency)list=list.filter(x=>x.facts?.currency===currency).sort((a,b)=>b.facts.amount-a.facts.amount);
   $('total').textContent=list.length?tr('Počet správ · ','Stories · ')+list.length:tr('Žiadne výsledky. Skús zmeniť výber.','No results. Try changing the filters.');
   if(weekly&&list.length)$('total').textContent=selected?tr('Redakčný výber','Editor’s picks'):tr('Starší výber podľa hodnotenia','Earlier picks by rating');
   $('results').replaceChildren();
   list.slice(0,limit).forEach((x,i)=>{
    const a=make('a','');a.className='hit';a.href=(en?'/en/issues/':'/vydania/')+x.day+'/#story-'+x.n;
    const meta=[x.archive?(en?"Archive note":"Archívna poznámka"):"",day(x.day),x.facts?.amount?tr('Pokuta ','Fine ')+new Intl.NumberFormat(en?'en-GB':'sk-SK',{style:'currency',currency:x.facts.currency,minimumFractionDigits:0,maximumFractionDigits:6}).format(x.facts.amount):'',x.facts?.amount?x.status?.[en]:'',...x.c.map(v=>label('country',v)),x.o==='-'?'':x.o,...x.t.map(v=>label('topic',v))].filter(Boolean);
    const box=make('div','');box.append(make('h3',x.h[en]));
    let s=selected?selected[i][en+1]:x.b[en],start=0;
    if(!weekly){const idx=fold(s).indexOf(fold($('q').value.trim().split(/\s+/)[0]));if(idx>130)start=Math.max(0,s.lastIndexOf(' ',idx-45))}
    box.append(make('p',(start?'… ':'')+s.slice(start,start+240).trim()+(s.length>start+240?'…':'')));
    a.append(make('div',meta.join(' · ')),box,make('span','↗'));$('results').append(a);
   });
   $('more').hidden=list.length<=limit;
 }
 function read(){
   const params=new URLSearchParams(location.hash.slice(1));
   if(ids.some(id=>params.has(id)))history.replaceState(null,'',location.pathname+location.search);
   ids.forEach(id=>{const field=$(id);field.value=(params.get(id)||'').slice(0,120);if(field.tagName==='SELECT'&&field.selectedIndex<0)field.selectedIndex=0});
   update()
 }
 form.autocomplete='off';
 if($('q')){$('q').spellcheck=false;$('q').setAttribute('autocorrect','off')}
 const share=make('details',''),summary=make('summary',tr('Zdieľať filtre','Share filters'));
 const box=make('textarea',''),copy=make('button',tr('Kopírovať odkaz','Copy link')),note=make('span','');
 box.readOnly=true;box.setAttribute('aria-label',tr('Odkaz s filtrami','Filter link'));copy.type='button';note.setAttribute('role','status');
 share.append(summary,make('p',tr('Odkaz obsahuje aj hľadané slová. Pred kopírovaním ho skontroluj.','This link includes your search terms. Check it before copying.')),box,copy,note);form.after(share);
 function preview(){
  const params=new URLSearchParams();ids.forEach(id=>{if($(id).value)params.set(id,$(id).value)});
  box.value=location.origin+location.pathname+(params.size?'#'+params:'');note.textContent=''
 }
 share.ontoggle=()=>{if(share.open)preview();else box.value=''};
 copy.onclick=async()=>{preview();try{await navigator.clipboard.writeText(box.value);note.textContent=tr(' Skopírované',' Copied')}catch{box.focus();box.select();note.textContent=tr(' Skopíruj označený odkaz.',' Copy the selected link.')}};
 function update(){if(share.open)preview();limit=20;render()}
 form.onsubmit=e=>{e.preventDefault();update()};form.oninput=update;form.onreset=()=>setTimeout(update,0);
 $('more').onclick=()=>{limit+=20;render();$('results').querySelectorAll('.hit')[limit-20]?.focus()};
 window.addEventListener('hashchange',read);read();form.hidden=false;
 }catch(e){$('total').textContent=tr('Archív sa nepodarilo načítať. Skús obnoviť stránku online.','Could not load archive. Try refreshing online.');console.error(e)}
})();
