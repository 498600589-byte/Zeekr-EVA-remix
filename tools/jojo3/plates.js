// Jointed panels, rotated into native display space only when exporting.
const pics={},atlas={},bitmap=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
let tracks=null
function plate(key,w,h,fn,q=1){
 if(pics[key])return
 const W=Math.round(w*q),H=Math.round(h*q),v=bitmap(W,H),old=c;
 c=v.getContext('2d');c.scale(W/w,H/h);c.translate(w/2,h/2);c.lineJoin=c.lineCap='round';
 try{fn()}finally{c=old}
 pics[key]={w,h,v};atlas[key]={id:key,w:W,h:H,e:1,u:'',p:v.toDataURL()}
}
function put(key,x,y,s=1,a=0,op=1,sy=s){
 const {v,w,h}=pics[key]; const o=clamp(op)*c.globalAlpha
 if(!tracks){
  if(o>.001)wrap(x,y,a,s,sy,()=>{c.globalAlpha=o;c.drawImage(v,-w/2,-h/2,w,h)})
  return
 }
 const m=c.getTransform().translate(x,y).rotate(a*180/Math.PI)
 const {a:A,b:B,c:C,d:D,e,f}=m,k=Math.hypot(A,B),r=x=>Math.round(x*100)/100
 tracks.push(['@'+key,0,r(100*o),[[r(e),r(f),0],[r(k*w*s),r((A*D-B*C)/k*h*sy)],r(Math.atan2(B,A)*180/Math.PI)]])
}
function parts(){
 plate('speed',426,352,()=>{
  for(let i=0;i<40;i++){
   const a=i*TAU/40+.032*sin(i*39),x=cos(a),y=sin(a),d=Math.min(206/Math.abs(x),169/Math.abs(y))-3-7*(1+sin(87*i));
   const h=i%3===0?5:2.2,r=d*(.79+.13*cos(i*73))
   wrap(0,0,a,1,1,()=>D('M'+r+' 0 L'+d+' '+(-h)+' L'+(d-5)+' '+h+'Z',[sun,berry,paper,iris,acid,sun][i%6]))
  }
 },.78)
 plate('shadow',204,104,()=>{
  c.translate(-7,-30);
  let path=D('M-81 12L-51 32L-80 19L-28 54L-39 39L18 67L12 49L83 62L59 47L100 29L74 16L99 -8L64 -2L-3 -9Z',L(-57,0,59,26,'#272c92',violet,berry),ink,4)
  screenDots(path,-82,-11,182,88,ink,8,3.8)
  S('M52 66L84 60M45 70L74 69M68 48L96 36',berry,3)
  S('M-77 26L-47 45M-58 46L-37 56',paper,3)
  for(let n=0;n<4;n++)S('M'+(14+12*n)+' 46l8 -13',ink,3)
 })
 plate('brow',214,86,()=>{
  c.translate(-11,43)
  const path='M-73 -9L-80 -34Q-60 -28 -21 -52Q23 -82 87 -58L73 -52L105 -48L76 -36L56 -42Q14 -40 -20 -21Q-42 -9 -73 -9Z'
  wrap(2,5,0,1,1,()=>D(path,berry,berry,7))
  D(path,ink,paper,3.5);S('M-67 -29Q-5 -61 23 -57',sun,4)
  D('M-61 -22L-54 -23L-2 -49L-40 -24Z','#363266')
  D('M46 -62L59 -61L39 -51Z M64 -57L75 -55L54 -48Z',paper)
 })
 plate('white',210,96,()=>{
  c.translate(-10,-6)
  let front='M-84 16 Q-9 -54 76 -10',p=D(front+' Q47 78 -34 43 Q-65 34 -84 16Z',paper,ink,7)
  screenDots(p,-79,12,160,50,'#f6c482',7,2.4)
  clip(p,()=>S(front,'#40327a42',18))
  S(front,ink,8);S(front,paper,2.5)
 })
 plate('pupil',62,70,()=>{
  E(0,0,28,32,L(0,-27,0,29,'#181248',iris,acid),ink,4)
  for(let i=0;i<16;i++)wrap(0,0,i*TAU/16,1,1,()=>D('M-1 13L1 22L2 27Z',ink))
  E(0,-3,15,22,ink);E(-9,-12,6.8,7.7,paper);
  D('M7 0L10 7L17 10L10 13L8 21L5 13L-2 10L5 7Z',paper)
 },1.2)
 plate('wink',186,70,()=>{
  c.translate(0,11)
  D('M-83 16 Q-6 -80 81 6 Q-5 -19 -83 16Z',sun,ink,10)
  S('M-83 16 Q-6 -80 81 6',paper,4)
 })
 plate('slash',46,49,()=>{S('M-16 -2L-1 -16M-14 5L13 -4M-17 15L-4 12',sun,4)})
 plate('glint',70,78,()=>{burst(4,30,9,sun,paper,2);burst(4,16,4,berry,ink,1.6)})
 plate('shoot',133,76,()=>{
   c.translate(26,0);S('M-35 2L-80 18M-37 18L-69 32',berry,5);burst(4,32,10,sun,paper,3);burst(4,15,5,berry,ink,2)
 })
}
function eyes(r){
 for(const side of [-1,1]){
  const b=side<0?r.brow:r.other,l=clamp(Math.max(r.lid,side>0?r.wink:0)),stretch=r.h*(1-l),joy=r.joy,
  squash=Math.max(.062,stretch),alpha=1-ease((l-.6)/.4)
  wrap(side*99,0,0,side,1,()=>{
   put('shadow',7,30-6*l,1,0,1,1-.26*l)
   put('white',10,5+6*l,1,0,alpha,squash)
   let dx=-5+side*r.gx*23, dy=8+5*r.gy-.16*dx
   put('pupil',dx,dy*stretch+6*l,r.look,0,alpha,r.look*squash)
   put('wink',0,3+11*(1-l),.98,0,ease((l-.32)/.5),.52+.48*l)
   put('slash',96,-14+14*l,.92,.18*b)
   put('brow',11,-51-14*b-3*joy+.8*l,1,.235*b+.042*joy,1,1+.11*b)
  })
 }
}
function caption(text,color=sun,sz=54){
 const name='type'+text+color.slice(1)+sz
 plate(name,Math.ceil((Array.from(text).length+.64)*sz),Math.ceil(sz*1.55),()=>typeHit(text,0,-2,sz,0,1,color),.94)
 return name
}
function placeCaption(text,x,y,sz,rot,s,alpha,color=sun){put(caption(text,color,sz),x,y,s,rot,alpha)}
