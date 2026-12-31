import struct,base64
def generate(p,r):
 js="""([r,cap])=>{
 const img=document.createElement('canvas');img.width=r.width;img.height=r.height;
 const c=img.getContext('2d',{willReadFrequently:true});c.translate(img.width/2,img.height/2);c.rotate(Math.PI/2);c.imageSmoothingQuality='high'
 let result=[];
 for(let f=0;f<r.frames;f++){
  const cv=paint(r.id,f/(r.frames-1));
  c.drawImage(cv,-r.height/2,-r.width/2,r.height,r.width);
  let get=a=>img.toDataURL('image/jpeg',a).split(',')[1];
  let x=get(.91),n=x.length*.75;
  if(n>cap){
   let lo=.03,hi=.92,ok=''
   for(let j=0;j<6;j++){
    const m=(lo+hi)/2,z=get(m)
    if(z.length*.75<=cap){ok=z;lo=m}else hi=m
   }
   if(!ok)throw Error('no jpeg fits '+r.id)
   x=ok
  }
  result.push(x)
 }
 return result
}"""
 cap=7400 if r['id']==26 else 13800
 payload=p.evaluate(js,[r,cap])
 imgs=[base64.b64decode(b)for b in payload]
 assert len(set(imgs))>1 and len(imgs)==r['frames']
 off=(len(imgs)+1)*8
 out=bytearray(struct.pack('<II',off,len(imgs)))
 for im in imgs:
  assert im.startswith(b'\xff\xd8') and len(im)<=cap
  out.extend(struct.pack('<II',off,len(im)));off+=len(im)
 return bytes(out)+b''.join(imgs)
