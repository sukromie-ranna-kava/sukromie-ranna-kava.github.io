"""Publish one new public edition in a fresh checkout. No private report inputs."""
from pathlib import Path
import stat,json,os,subprocess as sp,sys,datetime,re,yaml
os.chdir(Path(__file__).resolve().parent)
def git(*args):
 return sp.check_output(['git',*args],text=True).strip()
def require(ok,msg):
 if not ok:raise SystemExit(msg)
def load_private_checks():
 name=os.environ.get('KAVA_PRIVATE_PATTERNS')
 require(name,'Set KAVA_PRIVATE_PATTERNS to a private file outside this tree')
 path=Path(name)
 require(path.is_absolute() and not path.is_symlink() and path.is_file() and not path.resolve().is_relative_to(Path.cwd()),'Invalid private checks path')
 with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),'r',encoding='utf-8') as stream:
  info=os.fstat(stream.fileno())
  require(stat.S_ISREG(info.st_mode) and info.st_uid==os.geteuid() and info.st_nlink==1 and info.st_mode & 0o077==0,'Private checks require user-only permissions')
  lines=stream.read().splitlines()
 require(lines and lines[0]=='# kava-private-v1','Missing private list header')
 words={line.strip().casefold() for line in lines[1:] if line.strip() and not line.lstrip().startswith('#')}
 require(len(words)>=3,'Incomplete private checks')
 return words
def reject_private(text):
 require(not any(w in text.casefold() for w in private_checks),'Private reference in public output')
def review():
 rc=sp.run([sys.executable,'_quality.py',d,sys.argv[2]]).returncode
 if rc:sys.exit(rc)
prepare=len(sys.argv)==5 and sys.argv[3]=='--prepare-github'
require(len(sys.argv)==3 or prepare,'Usage: python _publish.py YYYY-MM-DD /private/review.json [--prepare-github /private/base.json]')
private_checks=load_private_checks()
d=sys.argv[1]
require(datetime.date.fromisoformat(d).isoformat()==d,'Invalid date')
target='sukromie-ranna-kava/sukromie-ranna-kava.github.io'
paths=[f'vydania/{d}.md',f'_edition/{d}.txt',f'en/issues/{d}.md',f'assets/karty/{d}.png',f'assets/karty/en-{d}.png',f'_data/editions/{d}.json']
if prepare:
 # The connector supplies the current main SHA and its recursive Git tree.
 # Never use this mode to push. Only return validated public blob identities.
 snapshot=json.loads(Path(sys.argv[4]).read_text())
 require(snapshot['repo']==target and snapshot['branch']=='main' and re.fullmatch('[a-f0-9]{40}',snapshot['head']),'Wrong snapshot')
 base=snapshot['head']
 tree=snapshot['tree']
 require(tree['truncated'] is False and tree['url']=='https://api.github.com/repos/'+target+'/git/trees/'+tree['sha'],'Incomplete tree')
 blobs={x['path']:x['sha'] for x in tree['tree'] if x['type']=='blob'}
 require(not set(paths).intersection(blobs) and "assets/catalog.json" in blobs,'Existing issue or missing catalogue')
 require(all(f in blobs for f in ('_build.py','_quality.py','_publish.py','_format2.py','_archive.py','_regression.py','_data/source_policy.json','_checks/test_dates.py','_checks/integrity.py','_checks/blobs.json','_EDITORIAL.md')),'Missing checks')
 def blob(f):
  p=Path(f)
  require(p.is_file() and p.absolute()==p.resolve() and p.resolve().is_relative_to(Path.cwd()),'Unsafe path')
  return git('hash-object','--no-filters','--',f)
 for folder in ('vydania','_edition','_data/editions'):
  require({p.as_posix() for p in Path(folder).iterdir()}==({k for k in blobs if k.startswith(folder+'/')}|set(k for k in paths if k.startswith(folder+'/'))),'Wrong input set')
 for f in blobs:
  if f in ('_build.py','_quality.py','_publish.py','_format2.py','_archive.py','_regression.py','_data/source_policy.json','_checks/test_dates.py','_checks/integrity.py','_checks/blobs.json','_EDITORIAL.md','assets/labels.json','_data/labels.json','_data/source_labels.json') or f.startswith(('vydania/','_edition/','assets/fonts/','_data/editions/')):
   require(blob(f)==blobs[f],'Input differs from main: '+f)
else:
 for options in [('remote.origin.url',),('remote.origin.pushurl',)]:
  urls=sp.run(['git','config','--get-all',*options],capture_output=True,text=True).stdout.splitlines()
  if options[0].endswith('.url') or urls:
   require(len(urls)==1 and urls[0].removesuffix('.git') in ('https://github.com/'+target,'git@github.com:'+target),'Check origin URL')
 require(git('branch','--show-current')=='main' and not git('diff','--cached','--name-only'),'Use a clean main checkout')
 base=git('rev-parse','HEAD')
 require(git('ls-remote','origin','refs/heads/main').split()[0]==base,'Use an up-to-date main checkout without unpublished commits')
 require(not git('ls-files','--',*paths),'Edition already tracked. No overwrite.')
 require(not git('diff','--name-only'),'Checkout has modified tracked files')
old={p:git('hash-object','--no-filters','--',p.as_posix()) for p in Path('_data/editions').glob('*.json') if p.as_posix()!=paths[-1]}
require(set(old)=={Path('_data/editions')/(p.stem+'.json') for p in Path('vydania').glob('*.md') if p.stem!=d},'Incomplete catalogue')
require(all(p.stem<d for p in old),'Only a new closing date is allowed')
for path in paths[:2]:
 p=Path(path);require(p.is_file() and not p.is_symlink(),'Missing public input')
 text=p.read_text()
 reject_private(text)
 require(not re.search(r'(?i)chatgpt\.com/(?:c/|space|library)|sandbox:|libfile_|mail\.google\.com|\{[%{]|<script|javascript:|automations\.peek',text),'Unsafe or private content')
f=yaml.safe_load(Path(paths[0]).read_text().split('---\n',2)[1])
require(set(f)<=set('layout issue issue_date edition title description permalink questions published_at'.split()) and f['layout']=='default','Unexpected metadata')
sp.run([sys.executable,'_build.py'],check=True)
sp.run([sys.executable,'_regression.py'],check=True)
review()
require(all(git('hash-object','--no-filters','--',p.as_posix())==h for p,h in old.items()),'Old edition index changed')
for path in paths:
 p=Path(path)
 require(p.is_file() and not p.is_symlink() and p.resolve()==p.absolute(),'Unexpected file or link')
 if p.suffix in ('.json','.md','.txt'):
  reject_private(p.read_text())
  require(not re.search(r'(?i)chatgpt\.com/(?:c/|space|library)|sandbox:|libfile_|mail\.google\.com|automations\.peek',p.read_text()),'Private reference in public output')
if prepare:
 public={f:blob(f) for f in paths}
 require(paths[-1] not in blobs,'Existing index')
 review()
 require(all(blob(f)==sha for f,sha in public.items()),'Files changed')
 print(json.dumps(dict(prepared=True,published=False,parent=base,tree=tree['sha'],blobs=public)))
 sys.exit(0)
git('add','--',*paths)
require(set(git('diff','--cached','--name-only').splitlines())==set(paths),'Unexpected files')
git('commit','-m','Morning Privacy · '+d,'--',*paths)
rev=git('rev-parse','HEAD')
require(git('rev-list','--parents','-1',rev).split()==[rev,base],'Unexpected parent')
require(set(git('diff','--name-only',base,rev).splitlines())==set(paths),'Unexpected committed files')
for path in paths:
 require(git('rev-parse',rev+':'+path)==git('hash-object','--no-filters',path),'Committed content differs from reviewed files')
review()
git('push','--no-follow-tags','origin',rev+':refs/heads/main')
require(git('ls-remote','origin','refs/heads/main').split()[0]==git('rev-parse','HEAD'),'Remote revision unverified')
print(git('rev-parse','HEAD'))
