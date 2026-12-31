"""Render from the original EVA comic eye plates. No USB access."""
import argparse,base64,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
import packed,tracks
from PIL import Image
from io import BytesIO
from functools import lru_cache
@lru_cache(maxsize=240)
def optimize(url):
 raw=base64.b64decode(url.split(",")[1])
 buf=BytesIO()
 with Image.open(BytesIO(raw)) as im:im.save(buf,format="PNG",optimize=True)
 return "data:image/png;base64,"+base64.b64encode(min([raw,buf.getvalue()],key=len)).decode()

HERE=Path(__file__).resolve().parent
OUT=HERE/'build/local/emoji'
SLOTS=json.loads((HERE/'slots3.json').read_bytes())
BINDING='7e9f6a1e5a88e2f90c60503371b86675b71b89b2db7750921f8499d8ec311323'
def load(b):
 p=b.new_page(offline=True)
 p.on('pageerror',lambda err:print('PAGE',err,flush=True))
 p.evaluate('x=>window.layout=x',SLOTS)
 p.add_script_tag(content='\n'.join((HERE/n).read_text('utf-8-sig') for n in ['ink.js','plates.js','vectorProps.js','datProps.js','show.js']))
 return p
def vec(p,r):
 stacks=p.evaluate('r=>collect(r)',r)
 atlas=p.evaluate('keys=>Object.fromEntries(keys.map(k=>[k,initAtlas()[k]]))',sorted({q[0][1:] for frame in stacks for q in frame}))
 for tile in atlas.values():tile['p']=optimize(tile['p'])
 for tolerance in (.175,.27,.4,.55,.75,1,1.25):
  tracks.precision=tolerance
  use=range(r['frames'])
  doc=tracks.compile_tracks(r,[f+r['ip'] for f in use],[stacks[f] for f in use],atlas,'JOJO 3.0')
  raw=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
  if len(raw)<240000:break
 if len(raw)>=240000:raise ValueError((r['id'],len(raw)))
 print('layers',len(doc['layers']),'tolerance',tolerance,end=' ')
 return raw
def sample(p):
 shots=[(26,f) for f in (.01,.11,.26,.4,.6,.94)]+[(i,.354)for i in (4,12,50,102,59,13,7,10,19,28,38,55,63,68,70,75,88,104,111,128)]
 (HERE/'sample.jpg').write_bytes(base64.b64decode(p.evaluate('([s,n])=>sheet(s,n)',[shots,5])))
def run():
 a=argparse.ArgumentParser()
 a.add_argument('--binding',type=Path,default=OUT/'Disconnect.json')
 a.add_argument('--sample',action='store_true')
 a.add_argument('--only',type=int,nargs='+')
 t=a.add_mutually_exclusive_group()
 t.add_argument('--vectors',action='store_true')
 t.add_argument('--raster',action='store_true')
 opt=a.parse_args()
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--disable-gpu'])
  p=load(b)
  if opt.sample:return sample(p)
  for r in SLOTS:
   if (opt.vectors and r["type"]) or (opt.raster and not r["type"]):continue
   if opt.only and r['id'] not in opt.only:continue
   target=OUT/r['file']
   if r['id']==1:
    data=opt.binding.read_bytes()
    if hashlib.sha256(data).hexdigest()!=BINDING:raise ValueError('需要原版 001 Disconnect.json')
   else:data=packed.generate(p,r) if r['type'] else vec(p,r)
   target.parent.mkdir(exist_ok=True,parents=True)
   target.write_bytes(data)
   print(r['id'],len(data),target.name,flush=True)
  b.close()
if __name__=='__main__':run()
