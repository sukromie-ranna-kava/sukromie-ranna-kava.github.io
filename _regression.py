"""Local regressions. Run in the checked-out project after _build.py."""
import sys,contextlib,io
sys.dont_write_bytecode=True
from datetime import date
from pathlib import Path
import json,copy,hashlib
from _quality import check
from _archive import editions,ref
from _format2 import selection,validate,review_selection

def require(test,reason):
 if not test:raise ValueError(reason)
def test_scope():
 item=dict(k=2,n=1,pick=1,r=4,src=['https://example.org/'],status=['Text','Text'])
 for scope,c,ok in [('home',['FR'],False),('eu',['FR'],False),('home',['SK'],True),('home',['CZ'],True),('eu',['EU','DE'],True)]:
  try:validate(dict(item,scope=scope,c=c),'Sample')
  except ValueError as exc:
   require(not ok and 'Scope does not match' in str(exc),'wrong validation')
  else:require(ok,'accepted false coverage')
 s=selection([dict(item,c=['EU'],scope='eu'),dict(item,n=2,c=['CZ'],scope='home',pick=2)])
 require(s['no_action']==[1,2],'private reminders')
 a=dict(items={},selection=s);pending=[]
 with contextlib.redirect_stdout(io.StringIO()):review_selection(a,a,require,bool,pending)
 require(not pending,'optional actions blocked review')
def test_coverage_exception():
 # Synthetic, non-publishable fixture. Test the same gate used by _publish.py.
 def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 d='2027-01-04'
 hashes={name:'1'*64 for name in ('sk','en','input','card-sk','card-en','catalogue')}
 url='https://example.org/'
 item=dict(title=['Test','Test'],links={url:''})
 expected=dict(close=d,start=d,sha256=hashes,coverage={'SK':{},'CZ':{}},items={'1':item})
 actual=copy.deepcopy(expected)
 actual.update(verdict='GREEN',second_pass='Synthetic independent review',omissions='Synthetic explanation',editorial_exceptions={})
 actual['coverage']={'SK':dict(status='gap',channels='Example index',dates='No dated match',fallback='Alternative unavailable'),'CZ':dict(status='checked',channels='Example index',dates=d,fallback='')}
 actual['items']['1'].update(published=d,event='Example event',new_fact='Example fact',evidence='Example passage',status='Example status',source=url,links={url:'ok'},translation='ok',duplicate='ok',legal='ok',language='ok')
 actual['independent_review']=dict(agent='synthetic reviewer',verdict='PASS',items={'1':'PASS'},public_sha256=copy.deepcopy(hashes))
 def run(a,e=expected):
  with contextlib.redirect_stdout(io.StringIO()):
   try:return check(a,e)
   except ValueError:return 1
 require(run(actual)==2,'gap released without approval')
 actual['coverage_exception']=dict(version=2,close=d,approved_on='2027-01-05',approval='Synthetic explicit approval',reason='Synthetic gap reason',gaps=['SK'],public_sha256=copy.deepcopy(hashes),coverage_sha256=digest(actual['coverage']))
 require(run(actual)==0,'valid edition-bound approval rejected')
 for field,value in [('approved_on','2027-01-06'),('close','2027-01-03'),('approval',''),('reason',''),('gaps',[]),('coverage_sha256','2'*64),('public_sha256',{}),('version',True)]:
  bad=copy.deepcopy(actual);bad['coverage_exception'][field]=value
  require(run(bad)==1,'accepted invalid approval '+field)
 bad=copy.deepcopy(actual);bad['coverage']['SK']['dates']='Different date'
 require(run(bad)==1,'approved different coverage')
 bad=copy.deepcopy(actual);bad['coverage']['SK']['fallback']='';bad['coverage_exception']['coverage_sha256']=digest(bad['coverage'])
 require(run(bad)==1,'accepted undocumented gap')
 bad=copy.deepcopy(actual);bad['sha256']['sk']='2'*64;fresh=copy.deepcopy(expected);fresh['sha256']['sk']='2'*64
 require(run(bad,fresh)==1,'approved changed output')
 for field,value in [('verdict','HOLD'),('public_sha256',{}),('items',{'1':'HOLD'})]:
  bad=copy.deepcopy(actual);bad['independent_review'][field]=value
  require(run(bad)==1,'accepted unapproved independent review '+field)
 for field,value,rc in [('legal','fail',1),('translation','hold',2),('duplicate','duplicate',1),('published','2027-01-02',1),('evidence','',2)]:
  bad=copy.deepcopy(actual);bad['items']['1'][field]=value
  require(run(bad)==rc,'coverage approval waived '+field)
 bad=copy.deepcopy(actual);bad['verdict']='HOLD';require(run(bad)==2,'coverage approval waived editorial HOLD')
 bad=copy.deepcopy(actual)
 for field in ('version','public_sha256','coverage_sha256'):del bad['coverage_exception'][field]
 require(run(bad)==1,'legacy approval accepted for another date')
 print('Coverage exception regression checks passed')
def test_catalogue():
 folder=Path('_data/editions')
 parts={p.stem:json.loads(p.read_text()) for p in sorted(folder.glob('*.json'))}
 require(parts and set(parts)=={p.stem for p in Path('vydania').glob('*.md')}=={p.stem for p in Path('en/issues').glob('*.md')}=={p.stem for p in Path('_edition').glob('*.txt')},'missing issue')
 rows=[x for day,p in parts.items() for x in p['rows']]
 byid={ref(x):x for x in rows}
 require(len(byid)==len(rows),'duplicate id')
 for day,p in editions(rows):
  require(parts[day]==p,'stale index '+day)
  targets=set()
  for i,links in p['display']['related'].items():
   x=byid[day+'#'+i]
   require(len(links)<=2,'too many links')
   for target in links:
    y=byid[target]
    require(y['day']<day and not y.get('archive') and not x.get('archive') and target not in targets,'invalid or duplicate recommendation')
    require(not x.get('case') or x['case']!=y.get('case'),'duplicate case')
    require(not set(x['src']).intersection(y['src']),'same source')
    targets.add(target)
 print(len(parts),'issues',len(rows),'stories')
def test_dates():
 seen=set()
 for e in json.loads(Path('_data/calendar.json').read_text()):
  require(e['src'].startswith('https://') and len(e['text'])==2 and all(e['text']),'invalid calendar text')
  require(e['scope'] in ['home','eu','other'],'calendar scope')
  if e['day']:require(date.fromisoformat(e['day'])<=date.fromisoformat(e.get('end',e['day'])),'reversed dates')
  date.fromisoformat(e['checked'])
  k=(e['day'],e['kind'],e['src'],e['text'][0])
  require(k not in seen,'duplicate date');seen.add(k)
def test_home():
 # Titulka ostáva statická: bez skriptov a bez inline štýlov.
 for name in ('index.html','en/index.html',*map(str,Path('_includes').glob('*.html'))):
  text=Path(name).read_text().lower()
  require(not any(bad in text for bad in ('<script',' style=',' onclick','javascript:','<iframe','<form')),'home page must stay static: '+name)
if __name__=='__main__':
 test_scope();test_coverage_exception();test_catalogue();test_dates();test_home();print('Regression checks passed')
