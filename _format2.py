"""Public format. Selection notes belong exclusively in the private review."""
import json,re
from datetime import date
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse
policy=json.loads(Path(__file__).with_name('_data').joinpath('source_policy.json').read_text())
FORMAT2_FROM='2026-12-21'
sections2=[('📜 Pravidlá a usmernenia','Rules and guidance',2),('⚖️ Rozhodnutia','Decisions',1),('🔓 Úniky dát','Data breaches and incidents',0),('⚡ Krátko','In brief',4),('🔍 Na záver','One last thing',3)]
def verify(ok,msg):
 if not ok: raise ValueError(msg)
def bilingual(x,low=1):
 return isinstance(x,list) and len(x)==2 and all(isinstance(s,str) and low<=len(s.strip())<=320 for s in x)
def validate(x,sk):
 k=x['k'];short=k==4
 verify(bool(x['src']) and all(urlparse(s).scheme=='https' for s in x['src']),'Use HTTPS evidence')
 verify(x.get('scope','') in ('','eu','home'),'scope')
 scope=x.get('scope')
 if scope=='home':verify(set(x['c']) & {'SK','CZ'},'Scope does not match countries')
 if scope=='eu':verify('EU' in x['c'],'Scope does not match countries')
 if 'doc' in x:verify(k==2 and x['doc'] in ('legislation','proposal','guidance','consultation','opinion','report','procedure'),'Invalid document type')
 if short:
  verify(x.get('type') in ['decision','breach','reading'] and 'act' not in x,'Brief type or action')
  verify(all(0<len(s.strip())<=280 for s in (re.sub(r'\[[^]]*\]\([^)]+\)','',sk),x['b'][1])),'Brief length')
 else: verify('type' not in x,'Only briefs need type')
 kind=x.get('type') or {0:'breach',1:'decision',2:'reading',3:'closing'}[k]
 if kind in ('decision','breach'):
  verify(x.get('case') and x.get('events'),'Document incident/decision')
 if kind=='breach':
  verify(x.get('stage') in ('suspected','access','exfiltration','published','availability','integrity'),'Incident stage')
 else:verify('stage' not in x,'Unexpected stage')
 if k in (1,2) or kind=='decision':verify(bilingual(x.get('status')),'Missing legal status')
 for f in ('act','local','status'):
  if f in x:verify(bilingual(x[f],1 if f=='status' else 20),'Invalid '+f)
 if 'act' in x:verify(not any(b in s.casefold() for b in policy['banned_actions'] for s in x['act']),'Generic action')
 if k==1 or 'facts' in x:
  f=x.get('facts',{})
  verify(kind=='decision' and set(f)=={'ref','decided','outcome','final','amount','currency'},'Decision facts')
  verify(f['final'] in ['yes','no','unknown'] and bilingual(f['outcome']) and isinstance(f['ref'],str),'Decision status')
  if f['decided']:verify(date.fromisoformat(f['decided']).isoformat()<=x['day'],'Decision date')
  if f['amount'] is not None:
   verify(x.get('fine') is True and type(f['amount']) in (int,float) and 0<f['amount']<1e16 and re.fullmatch('[A-Z]{3}',f['currency']),'Fine')
  else:verify(not f['currency'],'Missing amount')
 for day,typ,a,b,j,how in x.get('deadlines',[]):
  verify(date.fromisoformat(day).isoformat()==day and typ in ['effect','application','deadline','consultation','judgment','opinion','meeting'] and bilingual([a,b]) and type(j)==int and 1<=j<=len(x['src']) and how in ['stated','computed'],'Invalid deadline')
def aggregate(u):
 h=urlparse(u).hostname.lower().rstrip('.')
 return any(h==s or h.endswith('.'+s) for s in policy['aggregators'])
def selection(rows):
 full=[x for x in rows if x['k']!=4]
 return dict(full=len(full),no_action=[x['n'] for x in full if x['k'] in (0,1,2) and 'act' not in x],briefs=len(rows)-len(full),breaches=sum(x['k']==0 for x in full),countries=dict(Counter(c for x in full for c in set(x['c']) if c not in ('EU','INT'))),eu=any(x.get('scope')=='eu' for x in rows),home=any(x.get('scope')=='home' for x in rows),aggregators=[x['n'] for x in rows if all(map(aggregate,x['src']))],low=[x['n'] for x in rows if x['r']<3],lead=next(x['n'] for x in rows if x.get('pick')==1))
def review_selection(a,b,require,note,pending):
 s=a['selection']
 for k,v in b['selection'].items():
  if k not in ('eu_reason','home_reason','override'):require(s[k]==v,'selection mismatch '+k)
 for area in ('eu','home'):
  if not s[area] and not note(s.get(area+'_reason')):pending.append(area+' coverage')
 if s['aggregators']:pending.append('aggregator-only source')
 if (s['low'] or s['full']>6 or s['breaches']>3 or s['briefs']>5 or max(s['countries'].values(),default=0)>2) and not note(s.get('override')):pending.append('selection exception')
 for n,expected in b['items'].items():
  for k in ('action','local','deadlines','facts','status_check'):
   if a['items'][n].get(k)!=('na' if expected[k]=='na' else 'ok'):pending.append(n+' '+k)
 print('Full',s['full'],'· briefs',s['briefs'],'· incidents',s['breaches'],'· lead',s['lead'])
 print('Bez „Čo s tým“:',', '.join(map(str,s['no_action'])) or '—')
 print('Countries' ,s['countries'])
 print('EU',s['eu'],'· SK/CZ',s['home'])
 print('Aggregator-only',s['aggregators'],'· low priority',s['low'])
