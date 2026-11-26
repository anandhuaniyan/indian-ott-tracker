"""Prepare/validate an original 4x2 performance sheet without discarding its source."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--folder',required=True);a=p.parse_args();src=Path(a.source);folder=Path(a.folder);folder.mkdir(parents=True,exist_ok=True)
im=Image.open(src).convert('RGBA');assert im.width*im.height<16_000_000 and im.getchannel('A').getextrema()[0]==0
sheet=im.resize((1776,888),Image.Resampling.LANCZOS);frames=[sheet.crop((i%4*444,i//4*444,i%4*444+444,i//4*444+444)) for i in range(8)]
assert all(sum(ImageStat.Stat(ImageChops.difference(frames[i],frames[i+1])).mean)>1 for i in range(7)), 'Duplicate poses'
for name,size in [('queen-performance-atlas.webp',(1776,888)),('queen-performance-mobile.webp',(1024,512))]:sheet.resize(size,Image.Resampling.LANCZOS).save(folder/name,'WEBP',quality=88,method=6)
frames[0].save(folder/'queen-performance-preview.webp',save_all=True,append_images=frames[1:],duration=[500,450,500,700,550,70,80,650],loop=1,quality=86,method=6)
outputs=[]
for file in sorted(folder.glob('queen-performance-*.webp')):
 with Image.open(file) as check:
  assert check.width*check.height*getattr(check,'n_frames',1)<32_000_000
  outputs.append({'file':file.name,'size':list(check.size),'frames':getattr(check,'n_frames',1),'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
(folder/'queen-performance-integrity.json').write_text(json.dumps({'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'transparent':True,'distinct_poses':8,'outputs':outputs},indent=2))
print(json.dumps(outputs))
