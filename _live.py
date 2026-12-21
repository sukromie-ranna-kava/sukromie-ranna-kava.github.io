"""Validate the exact public update batch before sending only _data/updates.json."""
import json,re,sys,hashlib
from pathlib import Path
from datetime import date,datetime,timedelta
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit
root=Path(__file__).resolve().parent
def check(ok,why):
    if not ok: raise ValueError(why)
def unique(pairs):
    check(len(pairs)==len(dict(pairs)),'duplicate key')
    return dict(pairs)
def clean(s,limit):
    check(type(s)==str and 1<=len(s)<=limit and s.strip()==s,'text length')
    check(not re.search(r'[<>\x00-\x1f\u202a-\u202e\u2066-\u2069]|\{[%{]|\b(?:https?://|javascript:|sandbox:|libfile_|Automation_)|@',s,re.I),'unsafe text')
def validate(old,new,cutoff,now):
    check(type(new)==type(old)==list and new[:len(old)]==old and len(new)>len(old),'append only')
    ids=set()
    last=None
    for i,x in enumerate(new):
        check(set(x)=={'id','case','day','checked','sk','en','sources'},'fields')
        for k in ('id','case'):check(re.fullmatch('[a-z0-9][a-z0-9-]{2,89}',x[k]),k)
        check(x['id'] not in ids,'duplicate event')
        ids.add(x['id'])
        t=datetime.fromisoformat(x['checked'])
        check(t.isoformat()==x['checked'] and t.astimezone(ZoneInfo('Europe/Madrid')).isoformat()==x['checked'],'Madrid timestamp')
        check(last is None or t>=last,'order')
        last=t
        d=date.fromisoformat(x['day'])
        check(d.isoformat()==x['day'] and d<=t.date(),'event date')
        if i>=len(old):
            check(cutoff<d and now-timedelta(hours=24)<=t<=now+timedelta(minutes=2),'stale or future')
        for lang in ('sk','en'):
            row=x[lang]
            check(set(row)=={'title','text'},'translation')
            clean(row['title'],140);clean(row['text'],850)
        check(x['sk']!=x['en'],'missing translation')
        check(1<=len(x['sources'])<=4,'sources')
        for src in x['sources']:
            check(set(src)=={'url','label'},'source fields')
            clean(src['label'],70)
            url=src['url'];u=urlsplit(url)
            check(url.startswith('https://') and re.fullmatch(r'[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',u.netloc) and len(url)<1800,'URL')
            check(not re.search(r'[\s<>\\{}]|chatgpt\.com|mail\.google\.com|libfile_|token=|utm_|signature=',url,re.I),'private or unsafe link')
if __name__=='__main__':
    try:
        # Arguments: unmodified baseline, latest issue date, actual time in Madrid
        base,close,at=sys.argv[1:]
        path=root/'_data/updates.json'
        data=path.read_bytes()
        new=json.loads(data,object_pairs_hook=unique)
        check((json.dumps(new,ensure_ascii=False,indent=2)+'\n').encode()==data,'noncanonical json')
        validate(json.loads(Path(base).read_bytes(),object_pairs_hook=unique),new,date.fromisoformat(close),datetime.fromisoformat(at))
        print('VALID',hashlib.sha256(data).hexdigest())
    except Exception as e:sys.exit('HOLD '+str(e))
