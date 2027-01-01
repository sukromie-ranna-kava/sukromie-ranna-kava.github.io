"""Private review record. Exit 0 green, 2 hold, 1 reject. No publishing."""
import json,sys,hashlib,re
sys.dont_write_bytecode=True
from _format2 import FORMAT2_FROM,selection,review_selection
from pathlib import Path
from datetime import date,timedelta
root=Path(__file__).resolve().parent
channels='AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO UK CH EDPB EDPS COURTS INCIDENTS AI TRACKING'.split()
# Optional, explicitly approved editorial additions; normal date checks still apply.
MONTHS_SK='januára februára marca apríla mája júna júla augusta septembra októbra novembra decembra'.split()
MONTHS_EN='January February March April May June July August September October November December'.split()
def dated_addition(row):
 labels=[re.match(r'^\*?Doplnenie:[^\n*]*? (\d{1,2})\. ('+'|'.join(MONTHS_SK)+r') (\d{4})\.',row['b'][0]),
         re.match(r'^\*?Additional item:[^\n*]*? (\d{1,2}) ('+'|'.join(MONTHS_EN)+r') (\d{4})\.',row['b'][1])]
 dates=[]
 for match,months in zip(labels,(MONTHS_SK,MONTHS_EN)):
  if match is None:return None
  day,month,year=match.groups()
  try:dates.append(date(int(year),months.index(month)+1,int(day)).isoformat())
  except ValueError:return None
 return dates[0] if dates[0]==dates[1] else None
def snapshot(d):
 end=date.fromisoformat(d)
 if end.isoformat()!=d or end.weekday() in (4,5):raise ValueError('invalid close date')
 start=end-timedelta(days=2 if end.weekday()==6 else 0)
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
 result=dict(close=d,start=start.isoformat(),sha256=hashes,
  coverage={k:dict(status='',channels='',dates='',fallback='') for k in channels},
  items={str(x['n']):dict(title=x['h'],published='',event='',new_fact='',evidence='',source='',status='',translation='',duplicate='',legal='',language='',links={u:'' for u in x['src']}) for x in stories},
  second_pass='',omissions='',verdict='HOLD',editorial_exceptions={})
 # The check trusts only the fresh snapshot for public metadata, not the review.
 weekly_refs={v[0] for x in stories for v in x.get('weekly',[])}
 for x in stories:
  n=str(x['n'])
  if not (x.get('pick') or x.get('quick') or x.get('archive') or d+'#'+n in weekly_refs):
   original=dated_addition(x)
   if original:result['items'][n]['visible_addition_date']=original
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
 coverage_pending=[]
 for k,c in actual['coverage'].items():
  if c['status'] not in ('checked','fallback') or not note(c['channels']) or not note(c['dates']) or (c['status']=='fallback' and not note(c['fallback'])):coverage_pending.append(k)
 # Manual coverage exceptions are explicit, per-edition and bound to the reviewed
 # public files and actual coverage. They never waive content or other checks.
 manual=actual.get('coverage_exception')
 if manual is not None:
  def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
  legacy={'close','approved_on','approval','reason','gaps'}
  current=legacy|{'version','public_sha256','coverage_sha256'}
  require(isinstance(manual,dict) and set(manual) in (legacy,current),'Invalid manual coverage approval')
  require(expected['close']==manual['close'] and manual['approved_on']==(date.fromisoformat(expected['close'])+timedelta(days=1)).isoformat(),'Manual approval: wrong edition or approval date')
  require(coverage_pending and note(manual['approval']) and note(manual['reason']),'Manual approval: gaps or evidence missing')
  if set(manual)==legacy:
   # Preserve the old, truly one-off authorisation, not a generic legacy path.
   require(expected['close']=='2026-12-27' and manual['approved_on']=='2026-12-28','Legacy manual approval is limited to one edition')
   require(digest(expected['sha256'])=='4dfbffe58fc386489b2f50f5bb9ef07f75afaa257ef1d344854ca667dbbdb7d6','Manual approval: different public files')
   require(digest(actual['coverage'])=='f5f1b410f8d00683d36802f2cc228d1fdc7c9bffaf1fb42f1687645d2308cc4e','Manual approval: different coverage evidence')
   require(manual['gaps']==coverage_pending,'Manual approval: gaps mismatch')
  else:
   require(type(manual['version']) is int and manual['version']==2,'Invalid manual coverage approval version')
   require(manual['public_sha256']==expected['sha256'],'Manual approval: different public files')
   require(manual['coverage_sha256']==digest(actual['coverage']),'Manual approval: different coverage evidence')
   require(manual['gaps']==sorted(coverage_pending),'Manual approval: gaps mismatch')
   for k in coverage_pending:
    c=actual['coverage'][k]
    require(c.get('status') in ('gap','partial','unavailable','unchecked','unknown','not_checked','checked','fallback') and all(note(c.get(field)) for field in ('channels','dates','fallback')),'Manual approval: undocumented gap '+k)
   independent=actual.get('independent_review')
   require(isinstance(independent,dict) and note(independent.get('agent')) and independent.get('verdict')=='PASS','Manual approval: missing independent PASS')
   require(independent.get('public_sha256')==expected['sha256'] and independent.get('items')=={n:'PASS' for n in expected['items']},'Manual approval: independent review mismatch')
 else:pending.extend(coverage_pending)
 exceptions=actual.get('editorial_exceptions',{})
 require(isinstance(exceptions,dict) and set(exceptions)<=set(expected['items']),'Unknown editorial exception')
 used_exceptions=set()
 for n,t in actual['items'].items():
  ref=expected['items'][n]
  require(t['title']==ref['title'] and set(t['links'])==set(ref['links']),n+' mismatch')
  if t['published']:
   dt=date.fromisoformat(t['published']).isoformat()
   require(dt==t['published'],n+' noncanonical date')
   if not expected['start']<=dt<=expected['close']:
    e=exceptions.get(n,{})
    required={'close','published','source','title','approved_on','approval','reason'}
    require(isinstance(e,dict) and set(e)==required,n+' out of window')
    require(dt<expected['start'] and ref.get('visible_addition_date')==dt,n+' undated or ineligible editorial addition')
    require(e['close']==expected['close'] and e['published']==dt and e['title']==ref['title'] and e['source']==t['source'] and e['source'] in ref['links'],n+' editorial exception mismatch')
    require(e['approved_on']==(date.fromisoformat(expected['close'])+timedelta(days=1)).isoformat() and note(e['approval']) and note(e['reason']),n+' missing specific editorial approval')
    used_exceptions.add(n)
  else:pending.append(n+' date')
  if not all(note(t[k]) for k in ('event','new_fact','evidence','status')):pending.append(n+' evidence')
  if t['source'] not in t['links']:pending.append(n+' source')
  for k,v in list(t['links'].items())+[(k,t[k]) for k in ['translation','legal','language','duplicate']]:
   require(v not in ('fail','broken','duplicate','contradiction'),n+' '+k)
   if v!='ok':pending.append(n+' '+k)
 require(set(exceptions)==used_exceptions,'Unused editorial exception')
 require(actual['verdict']!='RED','review rejected')
 if not note(actual['second_pass']) or not note(actual['omissions']) or actual['verdict']!='GREEN':pending.append('editorial review')
 if pending:print('AMBER',*pending[:10]);return 2
 print('GREEN (manual coverage exception)' if manual is not None else 'GREEN',expected['close'],len(actual['items']));return 0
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
