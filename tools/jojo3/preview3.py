"""Decode JOJO 3 device resources once to audit, contact sheet and highlights.

Run python -B -X utf8 preview3.py from anywhere in this workspace.
External inputs are only read. Use --legacy for a separate v2 decoder smoke test.
"""
from __future__ import annotations
import argparse,base64,binascii,collections,csv,hashlib,io,json,math,struct,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
ROOT=next((base for base in HERE.parents if (base/'EVA_GitHub_EN/表情包/JOJO漫画').is_dir()),HERE)
REPO=next((base for base in HERE.parents if (base/'表情包/JOJO漫画/表情清单.csv').is_file()),ROOT/'EVA_GitHub_EN')
DEFAULT=HERE/'build/local/emoji'
REF=HERE/'slots3.json'
INDEX=REPO/'表情包/JOJO漫画/表情清单.csv'
LOTTIE=REPO/'使用说明/nailoong/jester/full/lottie.min.js'
HERO={26:'开机',4:'待机',12:'迎宾',50:'开心',102:'疑问',59:'听歌'}
GROUPS=[6,9,15,18,33,58,61,64,82,85,88,91,111,114,127]
COLOURS=['#ffdc46','#62f4dc','#ff749a','#9e94ff','#5fe5ff','#ffb466']
FONT=Path('C:/Windows/Fonts')
def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def load_specs():
    rows=json.loads(REF.read_bytes())
    catalog=[{'编号':r['id'],'文件名':r['file'],'帧数':r['frames'],'原厂场景':r['oem_label']} for r in rows]
    if INDEX.is_file():
        with INDEX.open(encoding='utf-8-sig',newline='') as fp:
            catalog=list(csv.DictReader(fp))
    require(len(rows)==len(catalog)==129,'Expected 129 resources')
    for i,(slot,entry) in enumerate(zip(rows,catalog),1):
        require(i==slot['id']==int(entry['编号']),f'Wrong order for {i}')
        require(slot['file']==entry['文件名'] and slot['frames']==int(entry['帧数']),f'Invalid manifest at {i}')
        require(slot['type']==int(slot['file'].endswith('.dat')),f'Wrong type at {i}')
        require(slot['frames']==slot['op']-slot['ip'] and slot['fps']==25,f'Incorrect timing at {i}')
        slot['oem_label']=entry['原厂场景']
    return rows

# The draw happens at the full physical resolution. Playwright returns all featured
# frames, the most expressive still from each other slot, and endpoint samples.
PLAYER=r"""async ([doc,save])=>{
 const canvas=document.createElement('canvas')
 canvas.width=doc.w;canvas.height=doc.h
 const ctx=canvas.getContext('2d',{willReadFrequently:true,alpha:false})
 const anim=lottie.loadAnimation({animationData:doc,renderer:'canvas',rendererSettings:{context:ctx,clearCanvas:true},autoplay:false,loop:false})
 let blank=[],min=1e9,seen=new Set(),frames=doc.op-doc.ip,sequence=[],score=-1,post=0,seq=[],image,first,last
 const png=()=>canvas.toDataURL('image/png').split(',')[1]
 try{
  await new Promise((res,rej)=>{
    const timer=setTimeout(()=>rej(Error('Lottie load timeout')),15000)
    const done=()=>{clearTimeout(timer);res()}
    anim.addEventListener('data_failed',()=>{clearTimeout(timer);rej(Error('Load failure'))})
    if(anim.isLoaded)done();else anim.addEventListener('DOMLoaded',done)
  })
  if(anim.totalFrames!==frames)throw Error('Duration mismatch')
  anim.setSubframe(false)
  for(let n=0;n<frames;n++){
   anim.goToAndStop(n,true)
   const rgba=ctx.getImageData(0,0,canvas.width,canvas.height).data
   let pix=0,chroma=0,h=2166136261
   for(let i=0;i<rgba.length;i+=4){
    const r=rgba[i],g=rgba[i+1],b=rgba[i+2]
    if(r+g+b>120)pix++
    if(Math.max(r,g,b)-Math.min(r,g,b)>55)chroma++
    h=Math.imul(16777619,h^(r|g<<8|b<<16))>>>0
   }
   seen.add(h);sequence.push(h)
   min=Math.min(min,pix)
   if(pix<80)blank.push(n)
   const weight=(pix+chroma*.43)*(1+.13*Math.sin(Math.PI*n/frames))
   let snap
   if(save||n===0||n===frames-1||weight>score)snap=png()
   if(save)seq.push(snap)
   if(n===0)first=snap
   if(n===frames-1)last=snap
   if(weight>score){score=weight;image=snap;post=n}
  }
 }finally{anim.destroy()}
 return {sequence,unique:seen.size,visible_min:min,blank_frames:blank,poster:post,seq,image,first,last}
}"""
def view(b):
    with Image.open(io.BytesIO(b)) as raw:return raw.convert('RGB').transpose(Image.Transpose.ROTATE_90)
def from64(s):return view(base64.b64decode(s))
def sample(img):return np.asarray(img.resize((84,72),Image.Resampling.BOX),dtype=np.int16)
def diff(a,b):return round(float(np.mean(np.abs(a-b))),3)
def vectors(pg,slot,raw,save):
    doc=json.loads(raw)
    require([doc[k] for k in ('w','h','ip','op','fr')]==[slot[k] for k in ('width','height','ip','op','fps')],'Lottie dimensions or timing mismatch')
    for asset in doc.get('assets',[]):
        if 'p' in asset:
            require(asset['p'].startswith('data:image/'),'Non-embedded asset')
            with Image.open(io.BytesIO(base64.b64decode(asset['p'].split(',',1)[1],validate=True))) as im:im.load()
    result=pg.evaluate(PLAYER,[doc,save])
    result['sequence']=sha(np.asarray(result['sequence'],dtype='<u4').tobytes())
    result.update(layers=len(doc['layers']),assets=len(doc.get('assets',[])))
    img=from64(result.pop('image'))
    frames=[from64(x) for x in result.pop('seq')]
    edges=[sample(from64(result.pop(k))) for k in ('first','last')]
    return result,img,frames,edges
def dat(slot,raw,save):
    offset,count=struct.unpack_from('<II',raw)
    require(offset==8*(count+1) and count==slot['frames'],'DAT header or count mismatch')
    peak=0; minvis=10**8; maxweight=-1; unique=set();frames=[];edges=[];bad=[];seq=hashlib.sha256()
    for n in range(count):
        start,size=struct.unpack_from('<II',raw,8*(n+1))
        require(start==offset and 0<size<=len(raw)-start,f'DAT offset error {n}')
        jpeg=raw[start:start+size]
        require(jpeg.startswith(b'\xff\xd8') and jpeg.endswith(b'\xff\xd9'),f'Invalid JPEG {n}')
        with Image.open(io.BytesIO(jpeg)) as im:
            require(im.format=='JPEG' and im.size==(slot['width'],slot['height']),f'Invalid frame dimensions {n}')
            im.load()
            rgb=im if im.mode=='RGB' else im.convert('RGB')
            digest=sha(rgb.tobytes()); unique.add(digest); seq.update(bytes.fromhex(digest))
            light=np.asarray(rgb.convert('L'))
            vis=int(np.count_nonzero(light>40))
            if vis<80:bad.append(n)
            minvis=min(minvis,vis)
            weight=vis*(1+.15*math.sin(math.pi*n/count))
            if save or weight>maxweight or n in (0,count-1):
                shot=rgb.transpose(Image.Transpose.ROTATE_90)
                if n in (0,count-1):edges.append(sample(shot))
                if save:frames.append(shot)
                if weight>maxweight:
                    poster=n; image=shot; maxweight=weight
        peak=max(peak,size);offset+=size
    require(offset==len(raw),'Extra trailing bytes')
    return dict(unique=len(unique),visible_min=minvis,blank_frames=bad,max_jpeg=peak,poster=poster,sequence=seq.hexdigest()),image,frames,edges

def fonts(sizes):
    return [ImageFont.truetype(str(FONT/('msyhbd.ttc' if fn=='cn' else 'arialbd.ttf')),size) for fn,size in sizes]
def dashboard(rows,shots,path,version):
    cols=10;w=229;h=225;gap=9;margin=28;top=112
    canvas=Image.new('RGB',(margin*2+cols*(w+gap)-gap,top+13*(h+gap)-gap+margin),'#10101a')
    draw=ImageDraw.Draw(canvas)
    Big,sub,keys,lab,sml=fonts([('cn',43),('cn',24),('en',22),('cn',19),('cn',17)])
    draw.text((margin,top/2),'JOJO  '+version+'    /    漫画动态版',fill='#ffdc46',font=Big,anchor='lm')
    draw.text((canvas.width-margin,top/2),'EVA   ·   116 个主编号     /     13 个兼容文件',font=sub,fill='#e1e2ef',anchor='rm')
    for slot in rows:
        i=slot['id'];x=margin+((i-1)%cols)*(w+gap);y=top+((i-1)//cols)*(h+gap)
        color='#76e6da' if i>116 else '#ffdc46'
        draw.rounded_rectangle((x,y,x+w-1,y+h-1),14,'black')
        shot=shots[i]
        k=min((w-5)/shot.width,(h-37)/shot.height)
        mini=shot.resize((round(shot.width*k),round(shot.height*k)),Image.Resampling.LANCZOS)
        canvas.paste(mini,(x+(w-mini.width)//2,y+2))
        draw.text((x+11,y+h-23),f'{i:03d}',fill=color,font=keys,anchor='lm')
        text=slot['oem_label']
        f=lab if draw.textlength(text,font=lab)<w-60 else sml
        if draw.textlength(text,font=f)>w-60:text=text.replace(' · ','·').replace(' ','')
        draw.text((x+54,y+h-23),text,font=f,fill='#f2eff6',anchor='lm')
    x+=w+gap
    draw.rounded_rectangle((x,y,x+w-1,y+h-1),14,'#222239')
    draw.text((x+w/2,y+76),'128 项动态',fill='#ffdc46',font=sub,anchor='mm')
    draw.text((x+w/2,y+126),'001 为绑定提示',fill='#fff6ef',font=lab,anchor='mm')
    draw.text((x+w/2,y+160),'设备包逐项取帧',fill='#a0e1d9',font=sml,anchor='mm')
    canvas.save(path,quality=94,subsampling=0,optimize=True)
def highlight(seqs,path):
    # No re-timing. One 106-frame intro, other expressions loop at the original 25 Hz.
    label,index=fonts([('cn',21),('en',15)])
    width,height=900,582
    plate=Image.new('RGB',(width,height),'#12121e')
    d=ImageDraw.Draw(plate)
    layout={}
    for k,(i,title) in enumerate(HERO.items()):
        x=10+(k%3)*296;y=10+(k//3)*285;col=COLOURS[k]
        d.rounded_rectangle((x,y,x+287,y+276),17,fill='#000000',outline='#343345')
        d.rounded_rectangle((x+88,y+238,x+127,y+260),6,fill=col)
        d.text((x+107,y+249),f'{i:03d}',fill='#10121a',font=index,anchor='mm')
        d.text((x+141,y+248),title,fill='#fff9ec',font=label,anchor='lm')
        W,H=seqs[i][0].size;s=min(265/W,227/H)
        wh=(round(s*W),round(s*H))
        layout[i]=(x+(288-wh[0])//2,y+7)
        seqs[i]=[im.resize(wh,Image.Resampling.LANCZOS) for im in seqs[i]]
    # Use a shared palette to keep the caption colours stable and the GIF compact.
    def paint(n):
        frame=plate.copy()
        for i in HERO:frame.paste(seqs[i][n%len(seqs[i])],layout[i])
        return frame
    N=len(seqs[26]); require(N==106,'Unexpected boot length')
    mosaic=Image.new('RGB',(width*3,height*3))
    for i in range(9):mosaic.paste(paint(4+12*i),(width*(i%3),height*(i//3)))
    for colours in [240,144,96,64]:
        pal=mosaic.quantize(colors=colours,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
        def quant(n):return paint(n).quantize(palette=pal,dither=Image.Dither.NONE)
        quant(0).save(path,save_all=True,append_images=(quant(i) for i in range(1,N)),duration=40,loop=0,optimize=True)
        if path.stat().st_size<7_000_000:break
    total=0
    with Image.open(path) as im:
        for n in range(im.n_frames):
            im.seek(n);im.load();total+=im.info['duration']
        require(im.size==(width,height) and total==4240 and im.info['loop']==0,'GIF timing failed')
        return dict(bytes=path.stat().st_size,duration_ms=total,dimensions=im.size,frames=im.n_frames,ids=list(HERO))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=DEFAULT)
    p.add_argument('--out',type=Path)
    p.add_argument('--legacy',action='store_true',help='Use legacy v2 directory to smoke-test renderers; skip v3 pack checks.')
    p.add_argument('--zip',type=Path)
    p.add_argument('--lottie',type=Path,default=LOTTIE)
    p.add_argument('--audit-only',action='store_true')
    args=p.parse_args()
    version='2.0' if args.legacy else '3.0'
    rows=load_specs()
    folder=(ROOT/'EVA_JOJO_动态版/local/emoji' if args.legacy else args.source).resolve()
    out=(args.out or (HERE/'preview/v2-test' if args.legacy else HERE/'preview')).resolve()
    archive=args.zip or folder.parents[1]/'eva-jojo-3.0.0.zip'
    expected={r['file'] for r in rows}; actual={file.relative_to(folder).as_posix() for file in folder.rglob('*') if file.is_file()}
    require(len(expected)==129 and expected<=actual, f'Missing assets {sorted(expected-actual)}')
    if not args.legacy:require(expected==actual, f'Surplus assets {sorted(actual-expected)}')
    out.mkdir(parents=True,exist_ok=True)
    manifest={}
    archive_sha=None
    if not args.legacy and (args.zip or archive.exists()):
        with zipfile.ZipFile(archive) as z:
            require(z.testzip() is None,'Invalid ZIP')
            names=[n for n in z.namelist() if not n.endswith('/')]
            require(len(names)==len(set(n.casefold() for n in names)),'Duplicate ZIP names')
            for name in names:
                if 'local/emoji/' not in name:continue
                fn=name.split('local/emoji/',1)[1]
                require(fn not in manifest,f'Duplicate resource {fn}')
                manifest[fn]=sha(z.read(name))
            require(set(manifest)==expected,'Archive contents differ from expected slots')
        archive_sha=sha(archive.read_bytes())
    audit=[];shots={};sequences={};ends={};issues=[];errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=['--disable-gpu'])
        pg=browser.new_page(offline=True)
        pg.on('pageerror',lambda err:errors.append(str(err)))
        pg.add_script_tag(path=str(args.lottie.resolve()))
        for slot in rows:
            i=slot['id'];name=slot['file'];raw=(folder/name).read_bytes();digest=sha(raw)
            if manifest:require(digest==manifest[name],f'ZIP mismatch {name}')
            keep=i in HERO and not args.audit_only
            try:
                stats,shot,frames,edge=dat(slot,raw,keep) if slot['type'] else vectors(pg,slot,raw,keep)
            except Exception as e:
                raise ValueError(f'{i:03d} {name}: {e}') from e
            if keep:
                require(len(frames)==slot['frames'],f'Incomplete highlights source {name}')
                sequences[i]=frames
            shots[i]=shot; ends[i]=edge
            if stats['blank_frames']:issues.append(f"{i:03d} blank {stats['blank_frames']}")
            if stats['unique']<2 and i!=1:issues.append(f'{i:03d} no motion')
            cap=7400 if i==26 else 13800
            if not args.legacy and stats.get('max_jpeg',0)>cap:issues.append(f'{i:03d} JPEG > {cap} bytes')
            audit.append(dict(id=i,label=slot['oem_label'],file=name,frames=slot['frames'],width=slot['width'],height=slot['height'],
                              fps=slot['fps'],bytes=len(raw),sha256=digest,crc=binascii.crc_hqx(raw,0xffff),**stats))
            if i%20==0:print(f'Decoded {i} / 129',flush=True)
        browser.close()
    hashes=collections.Counter(r['sha256'] for r in audit)
    duplicate_ids=[r['id'] for r in audit if hashes[r['sha256']]>1]
    if duplicate_ids and not args.legacy:issues.append(f'Duplicate files {duplicate_ids}')
    seqs=collections.defaultdict(list)
    for r in audit:seqs[r['sequence']].append(r['id'])
    matching=[ids for ids in seqs.values() if len(ids)>1]
    pairs=[(26,4)]+[(k+n,k+n+1) for k in GROUPS for n in (0,1)]
    seams=[dict(start=i,end=j,mae=diff(ends[i][-1],ends[j][0]))for i,j in pairs]
    loops=[dict(id=k+1,mae=diff(*ends[k+1]))for k in GROUPS]
    summary=dict(version=version,slots=len(rows),dat=sum(r['type'] for r in rows),lottie=sum(1-r['type'] for r in rows),
                 frames=sum(r['frames'] for r in rows),moving=sum(int(r['unique']>1) for r in audit),
                 still_ids=[r['id'] for r in audit if r['unique']<=1],blank_ids=[r['id'] for r in audit if r['blank_frames']],
                 duplicate_ids=duplicate_ids,matching_timelines=matching,boot_peak=audit[25]['max_jpeg'],zip_sha256=archive_sha,
                 checked_zip_entries=len(manifest),max_vector_bytes=max(r['bytes'] for r in audit if r['file'].endswith('.json')),issues=issues,renderer_errors=errors)
    if summary['frames']!=10109 or summary['still_ids']!=[1]:issues.append('Unexpected timeline or still count')
    def save():
        (out/'audit.json').write_text(json.dumps(dict(summary=summary,seams=seams,loops=loops,entries=audit),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save()
    print(json.dumps(summary,ensure_ascii=False),flush=True)
    print('Large transitions', [s for s in seams if s['mae']>2.5],flush=True)
    if not args.audit_only:
        dashboard(rows,shots,out/'overview.jpg',version)
        print('Encoding preview GIF',flush=True)
        summary['gif']=highlight(sequences,out/'highlights.gif')
        save();print('GIF',summary['gif'],flush=True)
    if not args.legacy:require(not errors and not issues,'Review audit.json before publication')
if __name__=='__main__':main()
