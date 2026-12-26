"""Build the 71 rotated card sequences from original, local canvas artwork."""
from pathlib import Path
import base64, hashlib, io, json, math, struct, sys
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
ASSETS=ROOT/'docs/nailoong/jester/full'
DEST=HERE/'pack'
def enc(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def catalog():
    rows=load(HERE/'spec.json')
    assert [r['id'] for r in rows]==list(range(1,130))
    for row in rows:
        row.pop('format',None)
        path=Path(row['src'])
        assert path.is_relative_to('pack/local/emoji') and '..' not in path.parts
    return rows
def packdat(frames):
    cur=8+8*len(frames)
    idx=bytearray(struct.pack('<II',cur,len(frames)))
    for j in frames:
        assert len(j)<=14000 and j[:2]==b'\xff\xd8' and j[-2:]==b'\xff\xd9',(len(j),j[:3],j[-3:])
        idx.extend(struct.pack('<II',cur,len(j)))
        cur+=len(j)
    return bytes(idx)+b''.join(frames)
def setup(page,rows):
    for src in ['glove','magic','suit-a','suit-b','stage']:
        fp=HERE/(src+'.js')
        if fp.exists():page.add_script_tag(path=str(fp))
    for group in page.evaluate('jesterFrames.suites'):
        off=0
        for n in group:
            r=rows[n-1]
            r['offset']=off
            off+=(r['frames']-1)/25
    page.evaluate("""()=>{
      const s=document.createElement('canvas');s.width=896;s.height=768;
      const c=s.getContext('2d',{willReadFrequently:true});c.scale(2,2);
      window.snap=(r,u)=>{c.save();jesterFrames.paintFrame(c,r,u);c.restore();return s};
    }""")
def sample(page,rows,out):
    a=page.evaluate("""rows=>{
     const g=document.createElement('canvas'),w=186,h=179,cols=7;
     g.width=w*cols;g.height=h*Math.ceil(rows.length/cols);
     const c=g.getContext('2d');c.fillStyle='#21152e';c.fillRect(0,0,g.width,g.height);
     c.font='bold 14px Consolas'; c.fillStyle='#46ffc8';c.imageSmoothingQuality='high';
     rows.forEach((r,i)=>{
       let k=jesterFrames.suites.find(x=>x.includes(r.id))?.indexOf(r.id);
       const p=k===0?.95:k===2?.055:r.id===26?.615:.56;
       const x=i%cols*w,y=~~(i/cols)*h;
       c.drawImage(snap(r,p),x+1,y+1,184,158);
       c.fillText(String(r.id),x+6,y+174);
     });return g.toDataURL('image/jpeg',.96).split(',')[1]
    }""",rows)
    (HERE/out).write_bytes(base64.b64decode(a))
def render(page,r):
    b=page.evaluate("""r=>{
     const raw=document.createElement('canvas');raw.width=r.width;raw.height=r.height;
     const d=raw.getContext('2d',{willReadFrequently:true});
     d.translate(r.width/2,r.height/2);d.rotate(Math.PI/2);d.imageSmoothingQuality='high';
     let a=[];let q0=.87;
     for(let f=0;f<r.frames;f++){
       d.drawImage(snap(r,f/(r.frames-1)), -r.height/2,-r.width/2,r.height,r.width);
       let b;
       for(let q of [.92,.84,.76,.68,.60,.52,.45,.39,.33,.27,.21,.16,.12,.09,.06]){
        b=raw.toDataURL('image/jpeg',q).split(',')[1];if(b.length<=18664){q0=q;break}
       }
       if(b.length>18664)throw Error([r.id,f,b.length].join('/'));a.push(b)
     }
     return a;
    }""",r)
    raw=packdat([base64.b64decode(x) for x in b])
    assert len(set(b))>1
    path=HERE/r['src'];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    print(r['id'],len(set(b)),len(b),len(raw),flush=True)
if __name__=='__main__':
    rows=catalog()
    with sync_playwright() as w:
        b=w.chromium.launch()
        p=b.new_page(offline=True)
        p.on("pageerror",lambda e:print(str(e)))
        setup(p,rows)
        rs=[r for r in rows if r['type'] and (len(sys.argv)<3 or str(r['id']) in sys.argv[2:])]
        if sys.argv[1]=='sample':sample(p,rs,'proof.jpg')
        else:
            labels=p.evaluate("()=>({...suitA.labels,...suitB.labels,26:'牌阵翻开，金铃帽腾空，彩绘双眼挑眉坏笑'})")
            assert all(str(r['id']) in labels for r in rows if r['type'])
            (HERE/'dat-labels.json').write_bytes(enc(labels))
            for r in rs:render(p,r)
        b.close()
