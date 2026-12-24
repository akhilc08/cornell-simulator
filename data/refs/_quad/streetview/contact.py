import json,sys
from pathlib import Path
from PIL import Image,ImageDraw
p=Path('data/refs/_quad/streetview')
m=json.loads((p/sys.argv[1]).read_text())
for start in range(0,len(m['views']),12):
 v=m['views'][start:start+12]; im=Image.new('RGB',(1800,405*((len(v)+2)//3)),'white');d=ImageDraw.Draw(im)
 for i,e in enumerate(v):
  a=Image.open(p/e['file']);a.thumbnail((600,375));x=i%3*600;y=i//3*405;im.paste(a,(x,y));d.text((x+5,y+378),e['file'],fill='black')
 im.save(p/('contact-%02d.jpg'%(start//12+1)),quality=93)
