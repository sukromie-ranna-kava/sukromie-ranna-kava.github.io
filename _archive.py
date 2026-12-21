"""Offline publication index. Use --find for a short research shortlist."""
from collections import defaultdict,deque
from pathlib import Path
import argparse,json,unicodedata

ROOT=Path(__file__).resolve().parent
def ref(x):
 return x['day']+'#'+str(x['n'])
def dump(x):
 return json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n'
def fields(x,keys):
 return {k:x[k] for k in keys.split() if k in x}
def features(x):
 tags=set(x['t'])
 articles={str(a) for a in x.get('articles',[])}
 offices=set(x['o'].split('/'))-{'-'}
 kind=x.get('type') or ('breach','decision','reading','closing')[x['k']]
 return tags,articles,offices,kind,x.get('sector')
def signals(f):
 tags,articles,offices,_,sector=f
 for name,group in [('t',tags),('a',articles),('o',offices)]:
  for code in group:yield name,code
 if sector:yield 's',sector
def similarity(a,b):
 t,g,o,k,s=a;u,h,p,l,v=b
 common=t&u
 specific=common-{'governance','security','vendor','ai'}
 law=g&h
 sector=bool(s and s==v)
 office=bool(o&p)
 if not common and not (law-{'5','6','32'} and k==l):return 0
 if k!=l and not (law and specific or len(common)>=2 and specific):return 0
 if k==l and k!='breach' and not (law or office or len(common)>=2 or specific & {'access','bio','transfers','surveillance','chat','cookies'}):return 0
 # A general tag, a sector, or the same regulator alone is not a match.
 if not (law or len(common)>=2 or (specific and (sector or office)) or (sector and office)):return 0
 return 5*len(law)+3*len(specific)+len(common)+2*sector+2*office+(k==l)
def editions(rows):
 days=defaultdict(list)
 for x in rows:days[x['day']].append(x)
 prior={};features_by_id={};buckets=defaultdict(lambda:deque(maxlen=50));cases=defaultdict(list)
 for day in sorted(days):
  current=days[day];used=set();refs={};context={};updates=[];dates=[]
  for x in current:
   f=features(x);case=x.get('case');compare=x.get('compare',[None])[0]
   if compare:context[compare]=prior[compare]
   if case and cases[case]:
    updates.append(fields(x,'day n h case events src'))
    for i in cases[case]:context[i]=prior[i]
   if x.get('deadlines'):dates.append(fields(x,'day deadlines scope src'))
   candidates={i for signal in signals(f) for i in buckets[signal]}
   best=[]
   for i in candidates:
    y=prior[i]
    if x.get('archive') or i in used or i==compare or (case and case==y.get('case')) or set(x['src']).intersection(y['src']):continue
    score=similarity(f,features_by_id[i])
    if score>=6 or (score==5 and x['k']==y['k']==0):best.append((score,y['r'],i))
   chosen=[]
   for _,_,i in sorted(best,reverse=True):
    y=prior[i]
    if any(y.get('case') and y['case']==prior[j].get('case') for j in chosen):continue
    chosen.append(i);used.add(i);context[i]=y
    if len(chosen)==2:break
   if chosen:refs[str(x['n'])]=chosen
  # Index a whole day together. New issues cannot change older recommendations.
  for x in current:
   i=ref(x);prior[i]=x
   if x.get('case'):cases[x['case']].append(i)
   if x.get('archive'):continue
   f=features(x);features_by_id[i]=f
   for signal in signals(f):buckets[signal].append(i)
  # The detail view already has the text in HTML. Only include its display data.
  detail=[{k:v for k,v in x.items() if k not in ('lead','intro','b','question','q','weekly','quiz','deadlines')} for x in current]
  mini=[fields(x,'day n h case events src') for x in context.values()]
  overview=[fields(x,'day n h c o t r k type sector articles fine pick archive week case') for x in current]
  extra=[fields(x,'n quick weekly quiz events src') for x in current if x.get('events') or x.get('pick') or x.get('weekly') or x.get('quiz')]
  yield day,dict(rows=current,display=dict(items=detail,related=refs,context=mini),nav=dict(updates=updates,countries=sorted({c for x in current for c in x['c']})),overview=overview,extra=extra,dates=dates)
def build(rows):
 folder=ROOT/'_data/editions';folder.mkdir(exist_ok=True)
 for day,pack in editions(rows):
  path=folder/(day+'.json')
  if path.is_symlink():raise ValueError('Unsafe archive path')
  body=dump(pack)
  if path.exists() and path.read_text()==body:continue
  if path.exists() and json.loads(path.read_text())['rows']!=pack['rows']:
   raise ValueError('Existing archive differs: '+day)
  path.write_text(body,encoding='utf-8')
def fold(s):
 return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c))
def find(query,limit):
 terms=set(fold(query).split());hits=[]
 if not terms:raise ValueError('Supply a source URL, case ID, topic or keywords')
 for path in sorted((ROOT/'_data/editions').glob('*.json'),reverse=True):
  for x in json.loads(path.read_text())['rows']:
   if x.get('archive'):continue
   exact=fold(query) in [fold(a) for a in [x.get('case',''),*x['src']]]
   summary=fold(' '.join([*x['h'],x.get('case',''),x['o'],*x['t'],*x['c'],*x['src'],x.get('facts',{}).get('ref','')]))
   content=fold(' '.join(x['b']))
   points=sum(3 if t in summary else 1 if t in content else 0 for t in terms)
   if points:hits.append((exact,points,ref(x),x))
 for _,_,i,x in sorted(hits,reverse=True)[:limit]:
  print(i,x.get('case','-'),x['h'][0],x['src'][0],sep=' | ')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--find',required=True);p.add_argument('--limit',type=int,default=6)
 a=p.parse_args();find(a.find,max(1,min(20,a.limit)))
