from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import yaml
base=Path(__file__).resolve().parent
assets=base/'assets'
(assets/'karty').mkdir(exist_ok=True)
def font(size,f='DMSans_700Bold'):
 return ImageFont.truetype(str(assets/'fonts'/(f+'.ttf')),size)
def lines(t,f,w):
 rows=['']
 for word in t.split():
  a=(rows[-1]+' '+word).strip()
  if f.getlength(a)>w and rows[-1]: rows.append(word)
  else: rows[-1]=a
 return rows
def card(path,date,title,desc):
 ink='#f2f4ff';accent='#74ffdd';orange='#ff967b'
 im=Image.new('RGB',(1200,630),'#0e1020');d=ImageDraw.Draw(im)
 d.rounded_rectangle((62,49,126,113),10,fill=accent)
 d.arc((74,67,107,99),0,180,fill='#0e1020',width=4)
 d.line((74,83,74,77,107,77,107,83),fill='#0e1020',width=4)
 d.arc((102,77,117,91),270,90,fill='#0e1020',width=3)
 for x in [85,96]:d.line((x,71,x+2,62),fill='#0e1020',width=3)
 d.text((146,79),'Súkromie k rannej káve',font=font(35,'SpaceGrotesk_700Bold'),fill=ink,anchor='lm')
 d.text((1138,79),date,font=font(28),fill=orange,anchor='rm')
 d.line((62,143,1138,143),fill='#536084',width=2)
 for size in range(108,20,-2):
  f=font(size,'BarlowCondensed_700Bold')
  rows=lines(title.upper(),f,1060)
  if len(rows)*size<=284 and max(map(f.getlength,rows))<1070:break
 if len(rows)==2:
  words=title.upper().split()
  rows=min(([" ".join(words[:i])," ".join(words[i:])] for i in range(1,len(words))),key=lambda pair:max(map(f.getlength,pair)))
 for i,row in enumerate(rows):
  d.text((60,298+(i-(len(rows)-1)/2)*size),row,anchor='lm',font=f,fill=accent if i==len(rows)-1 else ink)
 f=font(30,'DMSans_400Regular')
 body=lines(desc,f,1030)
 if len(body)>3:
  body=body[:3];body[-1]=body[-1].rsplit(' ',1)[0].rstrip('.,;')+'…'
 d.rectangle((64,468,69,467+len(body)*40),fill=orange)
 for i,row in enumerate(body):d.text((90,487+40*i),row,anchor='lm',font=f,fill=ink)
 im.save(path,optimize=True)
card(assets/'kontrast.png','Tomáš Mičo','Súkromie k rannej káve','Úniky dát, rozhodnutia a technológie. Každé pracovné ráno výber pre DPO a právnikov, ktorí sa venujú súkromiu.')
for file in (base/'vydania').glob('*.md'):
 a=yaml.safe_load(file.read_text(encoding='utf8').split('---',2)[1])
 if a.get('issue'):card(assets/'karty'/(str(a['issue_date'])+'.png'),a['edition'],a['title'].split(' | ')[0],a['description'])
