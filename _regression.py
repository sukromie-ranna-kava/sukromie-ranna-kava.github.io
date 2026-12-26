"""Local regressions. Run in the checked-out project after _build.py."""
import sys,contextlib,io
sys.dont_write_bytecode=True
from datetime import date
from pathlib import Path
import json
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
 import subprocess
 subprocess.run([sys.executable,'-B','_checks/test_dates.py'],check=True)
 test_scope();test_catalogue();test_dates();test_home();print('Regression checks passed')
