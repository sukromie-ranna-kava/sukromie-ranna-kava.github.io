"""Publish one new public edition in a fresh checkout. No private report inputs."""
from pathlib import Path
import os,subprocess as sp,sys,datetime,re,yaml
os.chdir(Path(__file__).resolve().parent)
def git(*args):
 return sp.check_output(['git',*args],text=True).strip()
def require(ok,msg):
 if not ok:raise SystemExit(msg)
require(len(sys.argv)==3,'Usage: python _publish.py YYYY-MM-DD /private/review.json')
d=sys.argv[1]
require(datetime.date.fromisoformat(d).isoformat()==d,'Invalid date')
target='sukromie-ranna-kava/sukromie-ranna-kava.github.io'
for options in [('remote.origin.url',),('remote.origin.pushurl',)]:
 urls=sp.run(['git','config','--get-all',*options],capture_output=True,text=True).stdout.splitlines()
 if options[0].endswith('.url') or urls:
  require(len(urls)==1 and urls[0].removesuffix('.git') in ('https://github.com/'+target,'git@github.com:'+target),'Check origin URL')
require(git('branch','--show-current')=='main' and not git('diff','--cached','--name-only'),'Use a clean main checkout')
base=git('rev-parse','HEAD')
require(git('ls-remote','origin','refs/heads/main').split()[0]==base,'Use an up-to-date main checkout without unpublished commits')
paths=[f'vydania/{d}.md',f'_edition/{d}.txt',f'en/issues/{d}.md',f'assets/karty/{d}.png',f'assets/karty/en-{d}.png','assets/catalog.json']
require(not git('ls-files','--',*paths[:5]),'Edition already tracked. No overwrite.')
require(set(git('diff','--name-only').splitlines()) <= {'assets/catalog.json'},'Checkout has modified tracked files')
for path in paths[:2]:
 p=Path(path);require(p.is_file() and not p.is_symlink(),'Missing public input')
 text=p.read_text()
 require(not re.search(r'(?i)chatgpt\.com/(?:c/|space|library)|sandbox:|libfile_|mail\.google\.com|@pdp\.gov\.sk|\{[%{]|<script|javascript:|automations\.peek',text),'Unsafe or private content')
f=yaml.safe_load(Path(paths[0]).read_text().split('---\n',2)[1])
require(set(f)<=set('layout issue issue_date edition title description permalink questions published_at'.split()) and f['layout']=='default','Unexpected metadata')
sp.run([sys.executable,'_build.py'],check=True)
sp.run([sys.executable,'_quality.py',d,sys.argv[2]],check=True)
for path in paths:
 p=Path(path)
 require(p.is_file() and not p.is_symlink() and p.resolve()==p.absolute(),'Unexpected file or link')
 if p.suffix in ('.json','.md','.txt'):
  require(not re.search(r'(?i)chatgpt\.com/(?:c/|space|library)|sandbox:|libfile_|mail\.google\.com|@pdp\.gov\.sk|automations\.peek',p.read_text()),'Private reference in public output')
git('add','--',*paths)
require(set(git('diff','--cached','--name-only').splitlines())==set(paths),'Unexpected files')
git('commit','-m','Morning Privacy · '+d,'--',*paths)
rev=git('rev-parse','HEAD')
require(git('rev-list','--parents','-1',rev).split()==[rev,base],'Unexpected parent')
require(set(git('diff','--name-only',base,rev).splitlines())==set(paths),'Unexpected committed files')
for path in paths:
 require(git('rev-parse',rev+':'+path)==git('hash-object','--no-filters',path),'Committed content differs from reviewed files')
sp.run([sys.executable,'_quality.py',d,sys.argv[2]],check=True)
git('push','--no-follow-tags','origin',rev+':refs/heads/main')
require(git('ls-remote','origin','refs/heads/main').split()[0]==git('rev-parse','HEAD'),'Remote revision unverified')
print(git('rev-parse','HEAD'))
