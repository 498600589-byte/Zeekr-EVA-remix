// JOJO 3.0 • Original EVA ink eyes. 448 × 384 visible stage in the factory orientation.
const score={2:'连线',3:'连接中',15:'节拍!',18:'♪',21:'呼',23:'GO!',32:'搓搓',33:'充电中',36:'满格!',38:'请减速',39:'风起',44:'咔嚓',45:'嘘…',47:'早安',48:'午安',49:'晚安',51:'啾',52:'哎呀',55:'性能',56:'节能',57:'舒适',64:'啦啦',67:'哨兵',68:'来电',70:'生日快乐',71:'团圆',72:'劳动节',73:'新年好',75:'注意后方',76:'叩',77:'聚力',78:'闪!',79:'彩虹',80:'水晶',81:'星芒',82:'看!',85:'转运',88:'好运',91:'金运',94:'嘿!',95:'哼',96:'?!',97:'嚼嚼',98:'嗷!',99:'呜',103:'晕…',110:'发现!',111:'听这边',114:'看这边',117:'端午安康'}
const phases=[6,9,15,18,33,58,61,64,82,85,88,91,111,114,127]
const groups=Object.fromEntries(phases.flatMap(id=>[0,1,2].map(n=>[id+n,[id,n]])))
function pose(id,t){
 let [i,stage]=groups[id]||[id,-1]
 const {p,b,blink}=beat(t),u=(stage===0?(t-1)*.45:stage===2?t*.38:t)*TAU,
 w=sin(u),z=cos(2*u),beat3=sin(3*u),blinkAt=f=>1-ease(Math.abs(t-f)/.045),
 a=stage===0?ease(t/.93):stage===1?1:stage===2?1-ease((t-.04)/.95):p(.015,.188,.804,.98)
 const neutral={x:0,y:227,s:.99,tilt:0,gx:0,gy:0,brow:0,other:0,h:1,look:1,lid:0,wink:0,joy:0,amp:.21}
 const r={...neutral,u,t,a,i,stage,id}
 const dir=[9,13,101,121,114,80,81].includes(i)?-1:1
 const set=o=>Object.assign(r,o)
 const wave=n=>sin(n*u+i*.84)
 r.x=(5+i%5)*wave(1+i%3)
 r.y=194+(3+i%6)*wave(1+i%2)
 r.tilt=(.038+.013*(i%4))*wave(1+i%2)
 r.s=.874+.018*wave(2)
 r.brow=.33+.42*wave(2);r.other=.49+.41*wave(1)
 r.gx=.4*wave(1);r.gy=.42+.18*z
 r.h=.96+.08*beat3;r.amp=.43+.17*z
 r.lid=stage===-1||stage===1?blinkAt(.26+.055*(i%8)):0
 if([4,12,13,50,102].includes(i)){
  let k=({4:'idle',12:'welcome',13:'welcome',50:'happy',102:'question'})[i]
  const o=controls(k,t)
  set({...o,y:o.y-(i===12||i===13?22:7),x:o.x*dir,look:i===102?1+.08*o.a:.98,s:o.s+.034})
  if(i===13)set({gx:-r.gx,tilt:-r.tilt,brow:o.other,other:o.brow})
  if(i===4)set({amp:.21+.06*w,y:227+4*w+8*r.a,s:.99-.048*r.a,h:1-.12*r.a,look:1})
  if(i===50)set({y:212+11*cos(7*u),s:.94-.02*z})
  if(i===102)set({y:224-6*a})
  for(const k of Object.keys(neutral))r[k]=neutral[k]+(r[k]-neutral[k])*p(0,.08,.924,1)
  return r
 }
 switch(i){
 case 5:set({h:.62+.11*z,gx:.82*w,gy:.1,brow:-.69,other:-.36,tilt:-.08+.03*w,y:211+6*z});break
 case 6:case 9:case 121:case 125:
  set({x:-dir*17,gx:-dir*(.74+.13*w),gy:.06,h:1.08+.04*z,tilt:-dir*.053,brow:dir===1?.93:.35,other:dir===1?.35:.93,amp:.19+.1*z});break
 case 14:set({gx:.62,h:1,gy:.11,tilt:.083+.048*w,wink:p(.33,.42,.56,.65),lid:blinkAt(.78)});break
 case 15:case 58:case 61:case 64:case 18:case 127:
  set({x:(i===61?5:11)*beat3,tilt:(i===15?.19:.112)*beat3,y:197+(i===61?12:8)*cos(4*u),gx:i===58?-.29:i===18?-.46:.32*w,gy:.61,h:.91+.14*z,brow:.49+.36*z,other:.33-.41*z,amp:.52+.24*beat3,lid:Math.pow(Math.max(0,-z),5)});break
 case 22:set({gx:b(0,0,.18,-1,.38,-1,.5,.98,.73,.98,.84,-.29,1,0),gy:0,y:219,brow:.59+.57*w,other:.63-.43*w,tilt:.09*w,lid:blinkAt(.446)});r.x=19*r.gx;break
 case 24:set({lid:1,h:.42,y:214+6*w,brow:-.6,other:-.55,amp:.04,tilt:.09+.04*z});break
 case 25:set({h:1.09,look:.8,brow:.98,other:.84,y:199+10*z,gy:-.55,amp:.71});break
 case 27:case 28:case 29:case 30:case 37:case 38:case 40:case 41:case 67:case 74:case 75:
  set({x:0,y:199+2*w,h:.95,tilt:0,brow:-.42,other:-.42,amp:.38+.12*z,gx:.15*w,gy:.22,lid:0,look:.94});if([28,29,30].includes(i))set({gx:.54*w,gy:.7,brow:.45});break
 case 31:case 52:case 99:case 105:set({brow:-.86,other:-.83,gx:wave(1)*.68,gy:-.22,h:1.09,look:1.13,tilt:.075*z,lid:blinkAt(.53)});break
 case 42:case 43:case 123:case 124:
  {const d=(i===42||i===124)?-1:1;set({gx:.79*w,gy:d,y:223+15*d+3*z,brow:-.61*d,other:-.44*d,h:1.06,tilt:.043*w})}break
 case 46:set({lid:p(.21,.34,.54,.69),h:.75,y:208+14*w,brow:.62,other:.7,tilt:-.076});break
 case 47:case 70:case 73:case 107:set({lid:p(.2,.29,.64,.72),wink:p(.34,.41,.7,.88),y:191+7*beat3,joy:1,brow:.85,other:.49,amp:.73+.2*z});break
 case 51:case 94:case 109:case 118:set({wink:p(.208,.31,.64,.76),brow:1.21,other:.26,gx:.64,gy:0,tilt:-.1+.07*z,joy:.7});break
 case 55:case 98:set({brow:-.31,other:-.35,h:.68+.14*z,y:201+5*w,tilt:-.067,amp:.84+.12*z,gx:0,gy:0,look:.85});break
 case 56:case 57:case 91:set({gx:.3*w,amp:.22+.09*z,lid:Math.pow(Math.max(0,-w),3),gy:.2,h:.9});break
 case 69:case 100:case 101:set({x:-dir*11,gx:-dir*.63,gy:0,brow:dir*.66*w+.4,other:.45-.37*w,h:1+.045*beat3,y:201+6*beat3});break
 case 77:case 80:case 111:case 114:set({gx:-.69*dir,gy:.72,x:-11*dir,brow:dir===1?.99:.26,other:dir===1?.26:.99});break
 case 95:case 106:set({brow:-.53,other:-.17,gx:-.79,gy:-.55,look:.89,tilt:-.09+.052*w});break
 case 96:set({look:.68,h:1.21,tilt:0,gx:0,gy:-.31,y:191+10*w,brow:1.36,other:1.3,lid:blinkAt(.66)});break
 case 103:case 108:case 110:set({gx:w,gy:i===103?cos(u):0,tilt:i===103?.12*z:0,y:i===108?221:198,h:1.12,look:.87});break
 case 104:set({brow:-.62,other:-.65,gx:.18*w,gy:.05,y:201+6*w,tilt:.1+.063*w,lid:Math.pow(Math.max(0,-w),5)});break
 case 122:set({y:202+6*z,h:1.08,gx:curve(t,0,0,.33,-.91,.72,.93,1,0),brow:1.24,other:1.12,gy:0});break
 }
 for(let k of Object.keys(neutral))r[k]=neutral[k]+(r[k]-neutral[k])*a
 if(i===24)r.lid=ease(t/.2)
 if(i===25||i===122)r.lid=Math.max(1-ease(t/.27),blinkAt(.47))
 return r
}
function stageFace(r){
 put('speed',240,240,.96+r.amp*.035,0,r.amp)
 wrap(240+r.x,r.y,r.tilt,r.s,r.s,()=>eyes(r))
}
function intro(t){
 const {p,b,blink}=beat(t),u=t*TAU,impact=p(.07,.25,.61,.89)
 const r={...pose(4,0),x:-7*impact,y:227+10*impact,tilt:-.119*impact,
  h:1+.04*impact,s:.99+.08*sin(4*u)*impact,amp:.21+impact*.77,gx:b(0,0,.24,0,.34,-.85,.5,.65,.73,0),
  brow:impact*1.06,other:impact*.47,wink:p(.54,.59,.65,.72),lid:1-ease((t-.166)/.136)}
 const x=240,y=228-113*p(.1,.29,.62,.86),m=b(0,.74,.08,1.18,.145,1,.31,.63,.655,.63,.81,0)
 let reveal=ease((t-.08)/.16)
 streaks(240,233,u*6,.74*p(0,.09,.22,.49),sun)
 wrap(240,236,0,.08+.92*reveal,1,()=>wrap(-240,-236,0,1,1,()=>fade(ease((t-.08)/.11),()=>stageFace(r))))
 if(m>.005)wrap(x,y,-.12+.12*sin(3*u),m,m,()=>{
  wrap(0,0,-.13,1.2,.88,()=>{burst(12,88,42,berry,ink,7);burst(11,66,28,iris,paper,2.7)})
  D('M-15 -70L54 -76L11 -13L48 -19L-53 76L-10 10L-52 16Z',sun,ink,9)
  D('M-14 -63L27 -67L-36 3Z',paper)
 })
 for(let i=0;i<2;i++)wrap(240,228,0,i?1:-1,1,()=>{
  let a=p(.026,.087,.15,.244),v=t*720
  if(a>.01)fade(a,()=>{const d='M0 0L'+v*.48+' -32L'+v*.4+' 0L'+v+' -51 L'+v*.95+' -25 L'+1.68*v+' -58';S(d,berry,15);S(d,sun,8);S(d,paper,3)})
 })
 let a=p(.21,.32,.661,.86)
 typeHit('醒!',240,359+5*sin(5*u),70,-.15,a,sun)
 if(a>.01)for(let j of [-1,1])put('glint',240+j*124,337+16*cos(4*u),a*.8,j*u*2)
}
function paintFrame(id,t){
 const r=pose(id,t)
 if(id===26)return intro(t)
 stageFace(r)
 if(raster.has(id)){
  const {i,a,u}=r
  if(a<.001)return
  const text=score[i]
  if(!text)throw Error('No cue: '+i)
  const safety=i===38||i===75
  wrap(240+4*sin(u),349+16*(1-a)+3*cos(2*u),.04*sin(u)*(safety?0:1),a,a,()=>datProp(id,t,a,u))
  typeHit(text,240,88+2*sin(u),text.length>=4?38:44,safety?0:-.066,a*(1+.035*sin(u*3)),safety?paper:sun)
 }else showVector(r.i,id,r)
}
const film=bitmap(896,768),pen=film.getContext('2d',{alpha:false,willReadFrequently:true})
pen.lineJoin=pen.lineCap='round'
function draw(id,t){
 c=pen;c.setTransform(2,0,0,2,-32,-96)
 c.fillStyle='#000';c.fillRect(16,48,448,384)
 paintFrame(id,t)
}
window.paint=(id,t)=>{draw(id,t);return film}
window.collect=(r)=>{
 let list=[]
 for(let f=0;f<r.frames;f++){
  tracks=[];c=pen
  c.setTransform(0,r.height/448,-r.width/384,0,r.width*432/384,-r.height*16/448)
  paintFrame(r.id,f/Math.max(1,r.frames-1));list.push(tracks)
 }
 tracks=null;return list
}
const raster=new Set(window.layout.filter(v=>v.type).map(v=>v.id))
parts();stockPlates()
window.initAtlas=()=>atlas
window.sheet=(shots,n)=>{
 let b=bitmap(300*n,Math.ceil(shots.length/n)*258),ctx=b.getContext('2d')
 shots.forEach(([id,t],j)=>{let x=j%n*300,y=Math.floor(j/n)*258;ctx.drawImage(paint(id,t),x,y,300,258);ctx.fillStyle='#aaa';ctx.font='13px Arial';ctx.fillText(id,x+4,y+16)})
 return b.toDataURL('image/jpeg',.97).split(',')[1]
}
