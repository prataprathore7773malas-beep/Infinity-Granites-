from pathlib import Path
from PIL import Image, ImageOps
import re, subprocess
root=Path('.')
mapping={}
for p in sorted(root.iterdir()):
    if p.suffix.lower() not in ('.png','.jpeg','.jpg'): continue
    out=p.with_name(p.name+'.webp')
    with Image.open(p) as original:
        im=ImageOps.exif_transpose(original)
        im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
        im.save(out,'WEBP',quality=83,method=6)
    if out.stat().st_size < p.stat().st_size:
        mapping[p.name]=out.name
    else: out.unlink()
for p in sorted(root.iterdir()):
    if p.suffix.lower() != '.mp4': continue
    out=p.with_name(p.stem+'-web.mp4')
    subprocess.run(['ffmpeg','-y','-i',str(p),'-vf','scale=min(1280\\,iw):-2','-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(out)],check=True)
    mapping[p.name]=out.name
for name in ('index.html','style.css','script.js'):
    p=root/name
    s=p.read_text()
    for old,new in mapping.items():
        s=re.sub(r'(?<![\w./-])'+re.escape(old)+r'(?![\w.-])',lambda m:new,s)
    p.write_text(s)
print(mapping)
