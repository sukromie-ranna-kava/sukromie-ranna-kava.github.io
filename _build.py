"""Build public files from local, paired editorial sources. No network calls."""
from pathlib import Path
from datetime import date,timedelta
import os, re, json, yaml, html
from urllib.parse import urlparse
import sys
sys.dont_write_bytecode=True
from _format2 import FORMAT2_FROM,sections2,validate
from itertools import combinations
from PIL import Image,ImageDraw,ImageFont,ImageOps
root=Path(__file__).resolve().parent
os.chdir(root)
def write(path,text):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8')
def page(path,opt,body):
 write(path,'---\n'+yaml.safe_dump(opt,allow_unicode=True,sort_keys=False,width=9999)+'---\n'+body)
def font(size):
 return ImageFont.truetype('assets/fonts/SpecialGothic-SemiBold.ttf',size)
S=2 # kreslí sa dvojnásobne a zmenší, aby boli hrany hladké
def small(im,path):
 """Obmedzená paleta: karta má ako doteraz desiatky kB, nie stovky."""
 im.quantize(colors=64,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(path,optimize=True)
def bezier(*p):
 (a,b),(c,d),(e,f),(g,h)=p;out=[]
 for i in range(49):
  t=i/48;u=1-t;q=(u*u*u,3*u*u*t,3*u*t*t,t*t*t)
  out.append((q[0]*a+q[1]*c+q[2]*e+q[3]*g,q[0]*b+q[1]*d+q[2]*f+q[3]*h))
 return out
def icon(path,size):
 """Oko v žalúziách. Rovnaká kresba ako _includes/oko.html."""
 k=size*4*.86/58;im=Image.new('RGB',(size*4,size*4),'#4a2918');d=ImageDraw.Draw(im)
 P=lambda pts:[(size*2+(x-29)*k,size*2+(y-20)*k) for x,y in pts]
 C=lambda x,y,r,c:d.ellipse([*P([(x-r,y-r)])[0],*P([(x+r,y+r)])[0]],fill=c)
 for y,s in ((13,-17),(27,17)):
  arc=P(bezier((1,y),(14,y+s),(44,y+s),(57,y)));d.line(arc,fill='#8ba3b7',width=round(4*k),joint='curve')
 d.polygon(P(bezier((1,20),(14,3),(44,3),(57,20))+bezier((57,20),(44,37),(14,37),(1,20))),fill='#ffc71f')
 C(29,20,10.5,'#ffffff');d.rectangle([*P([(37,18)])[0],*P([(45,22)])[0]],fill='#ffffff');C(29,20,7.5,'#4a2918')
 small(im.resize((size,size),Image.LANCZOS),path)
def curve(edge,mid):
 """Oblúk lamely: výška edge na okrajoch, mid je riadiaci bod v strede."""
 return [(x*S,(edge+2*(x/1200)*(1-x/1200)*(mid-edge))*S) for x in range(0,1201,10)]
def shade(im,pts,top,bottom):
 ys=[y for _,y in pts];y0,y1=int(min(ys)),int(max(ys))+1
 mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon(pts,fill=255)
 fill=ImageOps.colorize(Image.linear_gradient('L').resize((im.width,y1-y0)).point(lambda v:v//18*18),top,bottom)
 im.paste(fill,(0,y0),mask.crop((0,y0,im.width,y1)))
def card(path,ed,short,en=False):
 """Karta na zdieľanie: titulok v odchýlených žalúziách. Skladá sa sama pri každom vydaní."""
 im=Image.new('RGB',(1200*S,630*S),'#ffc71f');d=ImageDraw.Draw(im)
 light=ImageOps.colorize(Image.radial_gradient('L').resize((1500*S,800*S)).point(lambda v:v//12*12),'#ffffff','#ffd95c',blackpoint=120,whitepoint=235)
 lens=curve(272,-120)+curve(307,699)[::-1]
 mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon(lens,fill=255)
 im.paste(light.crop((250*S,110*S,1450*S,740*S)),(0,0),mask)
 ring=lambda x,y,r,**k:d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],**k)
 d.rounded_rectangle([1060*S,268*S,1170*S,312*S],10*S,fill='#b7c9d7')
 ring(948,290,152,fill='#a9becf');ring(948,290,144,fill='#e9eff3');ring(948,290,117,fill='#4a2918')
 d.arc([843*S,185*S,1053*S,395*S],208,262,fill='#ffffff',width=13*S)
 for i in range(5):
  e=272-64*i;m=-120+4*i;up=215-64*i;um=-115.3+6*i
  pts=curve(up,um)+curve(e,m)[::-1];shade(im,pts,'#dfe9f0','#a3b9ca')
  d.line(curve(e-1,m-1),fill='#6f889c',width=(5 if i==0 else 3)*S);d.line(curve(up,um),fill='#fdeeb4',width=2*S)
  e=307+64*i;m=699-4*i;lo=364+64*i;lm=694.3-6*i
  pts=curve(e,m)+curve(lo,lm)[::-1];shade(im,pts,'#dfe9f0','#a3b9ca')
  d.line(curve(e+1,m+1),fill='#f3f7fa',width=(5 if i==0 else 3)*S);d.line(curve(lo,lm),fill='#8ba3b7',width=2*S)
 if short.isupper():short=short.capitalize()
 words=re.sub(r'(?<!\w)([aikosuvzAIKOSUVZ]) ','\\1\u00a0',short).split(' ');best=None
 for size in range(88,30,-2):
  f=font(size*S)
  splits=[short.split('\n')] if '\n' in short else [[' '.join(words[a:b]) for a,b in zip((0,)+cut,cut+(len(words),))] for n in (1,2,3) for cut in combinations(range(1,len(words)),n-1)]
  for rows in splits:
   w=max(map(f.getlength,rows))
   if w<=600*S and len(rows)*size*1.04<=212 and (best is None or w<best[0]):best=(w,size,rows)
  if best:break
 if not best:raise ValueError('Dlhý titulok karty: '+short)
 _,size,rows=best;f=font(size*S)
 for i,row in enumerate(rows):d.text((176*S,(290+(i-(len(rows)-1)/2)*size*1.04)*S),row,anchor='lm',font=f,fill='#2c1810')
 d.rectangle([0,564*S,1200*S,630*S],fill='#e9eff3');d.rectangle([0,564*S,1200*S,571*S],fill='#8ba3b7')
 d.text((36*S,601*S),'Morning Privacy' if en else 'Súkromie k rannej káve',anchor='lm',font=font(28*S),fill='#2c1810')
 d.text((1164*S,601*S),ed,anchor='rm',font=font(26*S),fill='#2c1810')
 Path(path).parent.mkdir(exist_ok=True,parents=True);small(im.resize((1200,630),Image.LANCZOS),path)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Validation requires Python without -O')
 for size in [180,192,512]:icon(f'assets/icon-{size}.png',size)
 card('assets/kontrast.png','Vyberá Tomáš Mičo','Správy pre DPO\nkaždé pracovné ráno')
 card('assets/english.png','Picked by Tomáš Mičo','Privacy news,\nevery weekday morning',True)
 topics=json.loads(Path('_data/labels.json').read_text())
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
  if not Path('assets/karty/en-'+day+'.png').exists() or day==cat[0]['day']:card('assets/karty/en-'+day+'.png',ed,en,True)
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
