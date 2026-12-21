"""Build public files from local, paired editorial sources. No network calls."""
from pathlib import Path
from datetime import date,timedelta
import os, re, json, yaml, html
from urllib.parse import urlparse
import sys
sys.dont_write_bytecode=True
from _format2 import FORMAT2_FROM,sections2,validate
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
os.chdir(root)
def write(path,text):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8')
def page(path,opt,body):
 write(path,'---\n'+yaml.safe_dump(opt,allow_unicode=True,sort_keys=False,width=9999)+'---\n'+body)
def font(size,name='BarlowCondensed_700Bold'):
 return ImageFont.truetype('assets/fonts/'+name+'.ttf',size)
def cup(im,x,y,s):
 d=ImageDraw.Draw(im);c='#0e1020';P=lambda *a:tuple((x if i%2==0 else y)+round(n*s/100) for i,n in enumerate(a));w=max(2,s//17)
 d.rounded_rectangle(P(0,0,99,99),s//5,fill='#74ffdd')
 d.arc(P(59,38,88,65),260,100,fill=c,width=w)
 d.rounded_rectangle(P(17,37,71,79),s//5,fill=c)
 d.rectangle(P(17,37,71,54),fill=c)
 d.line(P(14,85,78,85),fill=c,width=w)
 for n in [36,51]:d.line(P(n,28,n+4,15),fill=c,width=w)
def card(path,ed,short,en=False):
 im=Image.new('RGB',(1200,630),'#0e1020');d=ImageDraw.Draw(im)
 cup(im,54,42,118)
 def fit(t,maxsize,width,name='BarlowCondensed_700Bold'):
  for size in range(maxsize,17,-2):
   f=font(size,name)
   if f.getlength(t)<=width:return f
  raise ValueError(t)
 d.text((1140,102),ed,anchor='rm',fill='#ff967b',font=fit(ed,68,900,'SpaceGrotesk_700Bold'))
 d.line((58,198,1142,198),fill='#536084',width=4)
 words=short.upper().split()
 pair=min([(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words)+1) if i==1 or len(words[i-1])>1],key=lambda a:max(font(100).getlength(t) for t in a))
 f=fit(max(pair,key=font(100).getlength),164,1070)
 for i,t in enumerate(pair):
  d.text((54,305+172*i if pair[1] else 380),t,anchor='lm',fill=['#f2f4ff','#74ffdd'][i],font=f)
 Path(path).parent.mkdir(exist_ok=True,parents=True);im.save(path,optimize=True)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Validation requires Python without -O')
 for size in [180,192,512]:
  im=Image.new('RGB',(size,size),'#0e1020');cup(im,size//8,size//8,3*size//4);im.save(f'assets/icon-{size}.png')
 card('assets/kontrast.png','Tomáš Mičo','Súkromie k rannej káve')
 card('assets/english.png','Tomáš Mičo','Morning Privacy')
 topics=json.loads(Path('assets/labels.json').read_text())
 labels_en=json.loads(Path('_data/source_labels.json').read_text())
 from _archive import build
 cat=[]
 for f in sorted(Path('vydania').glob('*.md'),reverse=True):
  day=f.stem;modern=day>=FORMAT2_FROM;dt=date.fromisoformat(day)
  _,head,body=f.read_text().split('---\n',2);info=yaml.safe_load(head)
  assert info['issue'] and info['issue_date']==day and info['permalink']=='/vydania/'+day+'/'
  rows=Path('_edition/'+day+'.txt').read_text().strip().splitlines()
  extra={}
  for line in rows:
   if line.startswith('@'):
    meta=json.loads(line[1:]);n=meta.pop('n')
    assert n not in extra and set(meta)<=set('quiz case events articles sector fine q intro pick compare note archive quick weekly'.split())| (set('act local scope stage facts status deadlines type doc'.split()) if modern else set())
    extra[n]=meta
  rows=[r for r in rows if not r.startswith('@')]
  assert all(0<n<len(rows) for n in extra)
  sk,en,title=rows.pop(0).split('|')
  assert len(rows)==len(re.findall('^### ',body,re.M))==len(info['questions']),day
  month=['January','February','March','April','May','June','July','August','September','October','November','December'][dt.month-1]
  start=dt-timedelta(days=2) if dt.weekday()==6 else dt
  ed=(str(start.day)+'–' if start.month==dt.month else start.isoformat()+' – ') if start!=dt else ''
  ed+=str(dt.day)+' '+month+' '+str(dt.year)
  u='/en/issues/'+day+'/'
  sections=re.split('^## ',body,flags=re.M)[1:]
  if modern:
   order={sk:(i,en,k) for i,(sk,en,k) in enumerate(sections2)}
   names2=[part.splitlines()[0].strip() for part in sections]
   assert names2 and names2==[sk for sk,_,_ in sections2 if sk in names2],'Section names/order'
  else:assert len(sections)==4
  out=[];i=0;names=[];seen=set();questions={}
  intro=extra[1]['intro']
  assert len(intro)>30 and '|' not in intro
  assert sorted(y['pick'] for y in extra.values() if 'pick' in y)==list(range(1,min(5,len(rows))+1)), day
  for k,part in enumerate(sections):
   if modern:_,heading,k=order[names2[k]]
   chunk=re.split('^### ',part,flags=re.M)[1:]
   if not chunk:continue
   out.append('## '+heading if modern else '## '+['Data breaches and incidents','Decisions','Worth reading','One last thing'][k])
   for raw in chunk:
    h,content=raw.strip().split('\n',1);h=h.strip()
    assert h in info['questions'] and h not in seen,(day,h)
    seen.add(h)
    tags,eh,desc=rows[i].split('|');i+=1
    countries,org,t,rank=tags.split()
    assert all(c in topics['country'] or re.fullmatch('[A-Z]{2}',c) for c in countries.split(',')) and all(c in topics['topic'] for c in t.split(',')) and 1<=int(rank)<=5,(day,tags)
    links=list(dict.fromkeys(re.findall(r'\]\((https?://[^\s)]+(?:\([^)]*\)[^)]*)?)\)',content)))
    assert links and all(urlparse(l).hostname for l in links),(day,h)
    src=' · '.join('['+labels_en.get(l,'Source '+str(j+1))+']('+l+')' for j,l in enumerate(links))
    desc=desc.replace(r'\n','\n\n')
    assert desc.strip() and (len(content)<500 or len(desc)>=180) and eh not in questions and extra[i]['q'].endswith('?'),(day,i)
    questions[eh]=extra[i]['q']
    out.extend(['### '+eh,desc,src]);names.append(eh)
    text=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',content)
    details=extra.get(i,{})
    if 'quiz' in details:
     q=details['quiz']
     assert len(q)==7 and q[0] in (0,1,2) and 1<=q[1]<=len(links) and all(len(v)==2 for v in q[2:])
    for dt0,j,sk0,en0 in details.get('events',[]):
     assert date.fromisoformat(dt0)<=dt and 1<=j<=len(links)
    cat.append(dict(**details,src=links,question=info['questions'][h],lead=[body.split("## ")[0].strip(),info["description"],title,intro] if i==1 else [],day=day,week=(dt-timedelta(days=dt.weekday())).isoformat(),n=i,k=k,c=countries.split(','),o=org,t=t.split(','),r=int(rank),h=[h,eh],b=[' '.join(text.split()),desc]))
    if modern:validate(cat[-1],content)
  if modern:
   assert sum(x['day']==day and x['k']==3 for x in cat)<=1,'One closing story'
   assert sum(x['day']==day and x['k']==4 for x in cat)<=6,'Too many briefs'
  perex=next(v['quick'][1] for v in extra.values() if v.get('pick')==1)
  if day>='2026-12-21':
   from datetime import datetime
   assert datetime.fromisoformat(str(info['published_at']).replace('Z','+00:00')).tzinfo, 'published_at requires timezone'
  page('en/issues/'+day+'.md',dict(layout='english',english_issue=True,issue_date=day,edition=ed,title=title+' | Morning Privacy',questions=questions,description=perex,permalink=u,image='/assets/karty/en-'+day+'.png',other=info['permalink'],**({'published_at':info['published_at']} if info.get('published_at') else {})),'\n\n'.join(['# '+title,intro]+out)+'\n')
  if not Path('assets/karty/'+day+'.png').exists() or day==cat[0]['day']:card('assets/karty/'+day+'.png',info['edition'].replace('Vydanie za ',''),sk)
  if not Path('assets/karty/en-'+day+'.png').exists() or day==cat[0]['day']:card('assets/karty/en-'+day+'.png',ed,en)
 assert len({x['week'] for x in cat if x.get('quiz')})==sum('quiz' in x for x in cat), 'Multiple cases for a single week'
 byid={x['day']+'#'+str(x['n']):x for x in cat}
 for x in cat:
  if 'compare' in x:
   ref,a,b=x['compare']
   assert ref in byid and byid[ref]['day']<x['day'] and a and b
  if x.get('pick'):assert len(x['quick'])==2 and all(x['quick'])
  if 'note' in x:assert len(x['note'])==2 and all(x['note'])
  assert bool(x.get('case'))==bool(x.get('events')), 'Pair case and events'
  assert x['o']!='Datatilsynet', 'Use Datatilsynet-DK or Datatilsynet-NO'
  if x['day']>='2026-12-21' and x['n']==1 and x['day']==str(date.fromisoformat(x['week'])+timedelta(days=6)):
   assert x.get('weekly'), 'Missing weekly selection'
  if 'weekly' in x:
   assert x['n']==1 and date.fromisoformat(x['day']).weekday()==6
   assert 1<=len(x['weekly'])<=5 and len({row[0] for row in x['weekly']})==len(x['weekly'])
   for ref,skwhy,enwhy in x['weekly']:
    y=byid[ref]
    assert y['week']==x['week'] and not y.get('archive') and min(len(skwhy),len(enwhy))>20
  if x['day']>='2026-12-21' and x['k'] in (0,1):assert x.get('case') and x.get('events'), 'Document incident/decision'
  assert not any(tok in str(x) for tok in ('{{','{%','<script','libfile_','chatgpt.com/c/'))
 build(cat)
 print(len(cat),'stories')
