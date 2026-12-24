import json
from pathlib import Path
from PIL import Image,ImageDraw
p=Path('data/refs/_quad/codex-2');v=json.loads((p/'manifest.json').read_text())['images']
for start in range(0,len(v),12):
 batch=v[start:start+12];out=Image.new('RGB',(1800,430*((len(batch)+2)//3)),'white');d=ImageDraw.Draw(out)
 for i,e in enumerate(batch):
  a=Image.open(p/e['filename']).convert('RGB');a.thumbnail((600,390));x=i%3*600;y=i//3*430;out.paste(a,(x,y));d.text((x+3,y+391),str(start+i)+': '+Path(e['filename']).name[:75],fill='black')
 out.save(p/('contact-%02d.jpg'%(start//12+1)),quality=94)
