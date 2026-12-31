import numpy as np
from difflib import SequenceMatcher
error=.35
precision=.175
def fix(v):return {'a':0,'k':v}
def cut(t,v,eps):
 if len(t)<3:return t,v
 if isinstance(v[0],dict):
  z=np.asarray([[e['v'],e['i'],e['o']] for e in v],dtype=float).reshape(len(v),-1)
 else:z=np.asarray(v,float).reshape(len(v),-1)
 times=np.array(t)
 use=[0,len(v)-1]
 def step(a,b):
  if b<=a+1:return
  est=z[a]+(z[b]-z[a])*(times[a+1:b,None]-times[a])/(times[b]-times[a])
  err=np.max(np.abs(est-z[a+1:b]),axis=1);m=err.argmax()
  if err[m]>eps:
   k=a+1+m;use.append(k);step(a,k);step(k,b)
 step(0,len(v)-1)
 use.sort()
 return [t[i] for i in use],[v[i] for i in use]
def prop(t,v,kind='normal'):
 if all(x==v[0] for x in v):return fix(v[0])
 t,v=cut(t,v,error if isinstance(v[0],dict) else precision if isinstance(v[0],list) else max(.45,precision))
 def key(x):return x if isinstance(x,list) else [x]
 ks=[]
 for j,val in enumerate(v):
  if 0<j<len(v)-1 and val==v[j-1] and val==v[j+1]:continue
  e={'t':t[j],'s':key(val)}
  if j+1<len(v):
   if val==v[j+1]:e['h']=1
   else:e.update(o={'x':.3,'y':.3},i={'x':.7,'y':.7})
  ks.append(e)
 return {'a':1,'k':ks}
def signature(rec):
 col,w,opacity,points=rec
 if col.startswith('@'):return col
 return col,w>0,points['c'],len(points['v'])
def groups(stacks):
 # Keep draw order including inserted/omitted effects in a stable coordinate space.
 keys=[];rows=[]
 for j,s in enumerate(stacks):
  ids=[signature(a) for a in s]
  if keys==ids:
   for track,v in zip(rows,s):track.append(v)
   continue
  match=SequenceMatcher(a=keys,b=ids,autojunk=False)
  nk=[];nr=[]
  for op,a,b,c,d in match.get_opcodes():
   if op=='equal':
    nk+=keys[a:b];nr+=rows[a:b]
    for track,v in zip(rows[a:b],s[c:d]):track.append(v)
   else:
    nk+=keys[a:b]+ids[c:d]
    for x in rows[a:b]:x.append(None);nr.append(x)
    for x in s[c:d]:nr.append([None]*j+[x])
  keys,rows=nk,nr
 return rows
def compile_tracks(r,ts,stacks,atlas,role):
 ip,op=r['ip'],r['op'];layers=[];assets={}
 def ks():return dict(o=fix(100),r=fix(0),p=fix([0,0,0]),a=fix([0,0,0]),s=fix([100,100,100]))
 def layer(k):
  return dict(ddd=0,ind=len(layers)+1,ty=k,sr=1,ip=ip,op=op,st=0,bm=0,ks=ks(),ao=0)
 for track in reversed(groups(stacks)):
  if not any(e and e[2]>.1 for e in track):continue
  first=next(x for x in track if x)
  last=first;vals=[]
  for t in track:
   if t:last=t
   vals.append(last)
  alpha=prop(ts,[a[2] if a else 0 for a in track])
  col=first[0];pt=[e[3] for e in vals]
  if col.startswith('@'):
   key=col[1:];item=layer(2)
   asset=atlas[key];assets[key]=asset
   w=asset['w'];h=asset['h'];deg=[]
   for v in pt:
    d=v[2]
    if deg:d+=360*round((deg[-1]-d)/360)
    deg.append(round(d,1))
   item['refId']=key
   item['ks']=dict(o=alpha,r=prop(ts,deg),a=fix([w/2,h/2,0]),p=prop(ts,[q[0] for q in pt]),s=prop(ts,[[round(q[1][0]*100/w,2),round(q[1][1]*100/h,2),100] for q in pt]))
   layers.append(item);continue
  if not layers or layers[-1]['ty']!=4:
   item=layer(4);item['shapes']=[];layers.append(item)
  color=fix([round(int(col[x:x+2],16)/255,4) for x in [0,2,4]]+[1])
  path={'ty':'sh','ks':prop(ts,pt)}
  paint=dict(ty='st',c=color,o=alpha,w=prop(ts,[v[1] for v in vals]),lc=2,lj=2,ml=4) if first[1] else dict(ty='fl',c=color,o=alpha,r=1)
  layers[-1]['shapes'].append({'ty':'gr','it':[path,paint,dict(ty='tr',**ks())]})
 return dict(v='5.12.1',fr=r['fps'],ip=ip,op=op,w=r['width'],h=r['height'],nm=f"EVA {role} {r['id']:03d}",ddd=0,assets=list(assets.values()),layers=layers)
