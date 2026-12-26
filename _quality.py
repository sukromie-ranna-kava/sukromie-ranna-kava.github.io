"""Private review record. Exit 0 green, 2 hold, 1 reject. No publishing."""
import json,sys,hashlib,re
sys.dont_write_bytecode=True
from _format2 import FORMAT2_FROM,selection,review_selection
from pathlib import Path
from datetime import date,timedelta
root=Path(__file__).resolve().parent
channels='AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO UK CH EDPB EDPS COURTS INCIDENTS AI TRACKING'.split()
def coverage_start(d):
 end=date.fromisoformat(d)
 if end.isoformat()!=d or end.weekday() in (4,5):raise ValueError('invalid close date')
 return (end-timedelta(days=2 if end.weekday()==6 else 0)).isoformat()

def snapshot(d):
 start=coverage_start(d)
 files=[f'vydania/{d}.md',f'_edition/{d}.txt',f'en/issues/{d}.md',f'assets/karty/{d}.png',f'assets/karty/en-{d}.png',f'_data/editions/{d}.json']
 hashes={}
 for name in files:
  p=root/name
  if p.is_symlink() or not p.resolve().is_relative_to(root):raise ValueError(name)
  hashes[name]=hashlib.sha256(p.read_bytes()).hexdigest()
 data=json.loads((root/files[-1]).read_text())
 stories=data['rows']
 if any(x['day']!=d for x in stories):raise ValueError('edition mismatch')
 if not stories or any(x.get('archive') for x in stories):raise ValueError('empty or historical')
 result=dict(close=d,start=start,sha256=hashes,
  coverage={k:dict(status='',channels='',dates='',fallback='') for k in channels},
  items={str(x['n']):dict(title=x['h'],published='',age_reason='',event='',new_fact='',evidence='',source='',status='',translation='',duplicate='',legal='',language='',links={u:'' for u in x['src']}) for x in stories},
  second_pass='',omissions='',verdict='HOLD')
 if d>=FORMAT2_FROM:
  result['selection']=dict(**selection(stories),eu_reason='',home_reason='',override='')
  for x in stories:
   if x['n'] in result['selection']['no_action']:result['items'][str(x['n'])]['action_reason']=''
   for name,k in [('action','act'),('local','local'),('deadlines','deadlines'),('facts','facts'),('status_check','status')]:
    result['items'][str(x['n'])][name]='hold' if k in x else 'na'
 return result
def check(actual,expected):
 pending=[]
 def require(ok,msg):
  if not ok:raise ValueError(msg)
 def note(v):
  return isinstance(v,str) and len(v.strip())>=5 and v.strip().lower() not in ('unknown','pending','todo','neoverené')
 for key in ['close','start','sha256']:require(actual[key]==expected[key],key)
 for key in ['items','coverage']:require(set(actual[key])==set(expected[key]),key)
 if 'selection' in expected:review_selection(actual,expected,require,note,pending)
 for k,c in actual['coverage'].items():
  if c['status'] not in ('checked','fallback') or not note(c['channels']) or not note(c['dates']) or (c['status']=='fallback' and not note(c['fallback'])):pending.append(k)
 for n,t in actual['items'].items():
  ref=expected['items'][n]
  require(t['title']==ref['title'] and set(t['links'])==set(ref['links']),n+' mismatch')
  if t['published']:
   dt=date.fromisoformat(t['published']).isoformat()
   # Research spans Fri-Sun. The daily edition may carry Sat only by exception.
   close=expected['close']
   previous=(date.fromisoformat(close)-timedelta(days=1)).isoformat()
   require(dt==t['published'] and max(expected['start'],previous)<=dt<=close,n+' out of window')
   if dt==previous and not note(t.get('age_reason')):pending.append(n+' age_reason')
  else:pending.append(n+' date')
  if not all(note(t[k]) for k in ('event','new_fact','evidence','status')):pending.append(n+' evidence')
  if t['source'] not in t['links']:pending.append(n+' source')
  for k,v in list(t['links'].items())+[(k,t[k]) for k in ['translation','legal','language','duplicate']]:
   require(v not in ('fail','broken','duplicate','contradiction'),n+' '+k)
   if v!='ok':pending.append(n+' '+k)
 require(actual['verdict']!='RED','review rejected')
 if not note(actual['second_pass']) or not note(actual['omissions']) or actual['verdict']!='GREEN':pending.append('editorial review')
 if pending:print('AMBER',*pending[:10]);return 2
 print('GREEN',expected['close'],len(actual['items']));return 0
if __name__=='__main__':
 try:
  if len(sys.argv) not in (3,4):raise ValueError('D /private/review.json [--template]')
  d=sys.argv[1];p=Path(sys.argv[2]).resolve()
  if p.is_relative_to(root):raise ValueError('private record belongs outside site')
  current=snapshot(d)
  if len(sys.argv)==4:
   if sys.argv[3]!='--template':raise ValueError('flag')
   with p.open('x') as f:json.dump(current,f,indent=2,ensure_ascii=False)
   p.chmod(0o600)
  else:sys.exit(check(json.loads(p.read_text()),current))
 except Exception as exc:print('RED',exc);sys.exit(1)
