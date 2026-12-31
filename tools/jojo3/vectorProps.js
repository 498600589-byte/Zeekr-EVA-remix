// Pop-art props. Draw each printable shape once and move it on a separate track.
function stockPlates(){
 const panel=(key,width,height,paint)=>plate(key,width,height,paint,.96)
 panel('wave',158,171,()=>{
  c.translate(-3,14)
  const glove='M-36 46 Q-78 5 -70 -7 Q-64 -20 -44 -5 L-35 4 L-55 -44 Q-61 -65 -45 -64 Q-36 -64 -16 -18 L-24 -61 Q-27 -82 -11 -80 Q-1 -78 4 -24 L9 -60 Q14 -77 27 -70 Q36 -66 26 -18 L40 -40 Q53 -57 61 -46 Q67 -39 53 -13 L42 21 Q37 38 25 46Z'
  D(glove,paper,ink,8);screenDots(new Path2D(glove),-70,-13,130,62,'#b098ed',7,3.1)
  S('M-37 1 Q-6 -3 -9 26 M-7 -9 L8 -4 M14 -9 L23 -5',ink,4)
  rect(-38,39,74,26,9,berry,ink,6);rect(-29,45,54,8,4,sun)
 })
 panel('peace',138,182,()=>{
   c.translate(0,24)
   D('M-32 25L-54 -37L-64 -91C-67 -115 -40 -117 -35 -99L-11 -36L3 -40L19 -93C24 -118 52 -114 50 -95L35 -27Q68 -21 53 8L26 37Z',paper,ink,8)
   let p=D('M-37 -10L0 -41L45 -20L38 36L-22 37Z',paper);screenDots(p,-41,-32,93,73,'#9276df',7,3.4)
   for(let j=0;j<2;j++)wrap(28+j*6,-22+j*21,.32,1,1,()=>{rect(-23,-11,44,23,11,paper,ink,5);S('M-16 -4L-8 -5',iris,3)})
   D('M-34 31Q-68 2 -41 -16L-14 -28Q17 -34 8 -13L-8 2Q5 3 7 29',paper,ink,6)
   S('M-28 9Q-9 2 -3 6 M-27 -77L-41 -88',ink,3)
   rect(-34,30,67,27,9,berry,ink,7);rect(-26,36,51,8,5,sun)
 })
 panel('hey',163,106,()=>{
  const p=D('M-70 -8Q-63 -46 9 -36L49 -49L39 -32Q79 -20 71 9Q60 48 -24 38Q-80 30 -70 -8Z',paper,berry,6)
  screenDots(p,-73,-37,145,82,'#ffb428',8,3.5);typeHit('嗨!',-4,0,44,-.12,.89,sun)
 })
 panel('vinyl',150,150,()=>{
  E(0,0,70,70,iris,sun,5);E(0,0,67,67,ink,paper,3)
  for(let i=0;i<6;i++)E(0,0,31+5.8*i,31+5.8*i,null,'#56558f',1.9)
  for(let i=0;i<2;i++)wrap(0,0,i*Math.PI,1,1,()=>{D('M-60 -21L-22 -1L-62 19Q-66 0 -60 -21Z','#fffee75e');S('M-56 -5L-35 -1',paper,3)})
  E(0,0,26,26,berry,sun,3);D('M-3 -19L-17 1L-6 1L-9 20L15 -5L5 -5L11 -19Z',sun);E(0,0,4,4,ink)
 })
 panel('needle',82,106,()=>{
   S('M24 -37L4 26L-15 32',ink,17);S('M24 -37L4 26L-15 32',paper,7)
   E(24,-37,12,12,sun,ink,4);E(24,-37,5,5,berry)
   D('M-32 25L-6 16L1 33L-24 43Z',acid,ink,4)
 })
 for(let i of [0,1])panel('note'+i,72,78,()=>note(0,10,.96,0,i?sun:acid))
 panel('lens',204,228,()=>{
  c.translate(-18,-24)
  S('M36 47L91 106',ink,30);S('M36 47L91 106',sun,20);S('M60 75L88 104',berry,10)
  E(0,0,68,68,'#92fff71e',ink,17);E(0,0,68,68,null,acid,8);E(0,0,74,74,null,paper,2)
  S('M-49 -27Q-41 -49 -16 -51',paper,7);S('M-54 -12L-51 -19',paper,5)
 })
 panel('drum',130,98,()=>{
   D('M-54 -25L-50 24Q-44 56 50 34L56 -21Z',berry,paper,6)
   S('M-47 -19L-29 32L-3 -9L20 37L46 -15',sun,6)
   E(0,-22,57,21,paper,ink,6);E(0,-22,48,13,'#b7a0f7',iris,3)
   S('M-39 -24Q-16 -36 21 -31',paper,5)
 })
 panel('stick',32,106,()=>{S('M0 -31L0 47',ink,14);S('M0 -31L0 47',sun,7);E(0,-35,11,14,paper,berry,5)})
 panel('sax',177,144,()=>{
   S('M-78 -54L-58 -57Q-38 -58 -35 -43L-5 33Q25 76 40 14',ink,30)
   S('M-78 -54L-58 -57Q-38 -58 -35 -43L-5 33Q25 76 40 14',sun,20)
   S('M-32 -42L-3 27Q12 64 32 34',paper,5)
   D('M26 26Q29 -5 6 -17L69 -39Q58 19 49 31Z',sun,ink,5)
   E(38,-29,37,13,berry,paper,5,-.32);E(40,-29,25,6,ink,null,0,-.32)
   S('M-79 -54L-66 -56',violet,10)
   for(let j=0;j<3;j++)E(-32+9*j,-19+21*j,7,6,paper,ink,3)
 })
 panel('heart',112,106,()=>{
  let d=D('M0 44Q-75 -8 -43 -38Q-18 -53 0 -27Q24 -54 45 -34Q68 -7 0 44Z',berry,paper,6)
  screenDots(d,-46,-14,99,58,'#970e5f',7,3);S('M-37 -12Q-37 -29 -22 -28',paper,7)
 })
 panel('drop',59,80,()=>{D('M-3 -35Q2 -28 21 -3C43 40 -31 52 -24 6Q-21 -8 -3 -35',acid,paper,4);S('M-14 5Q-19 18 -7 22',iris,5)})
 panel('puff',112,76,()=>{D('M-51 2L-33 -4Q-44 -21 -22 -20Q-18 -41 4 -25Q32 -35 26 -11Q62 -11 40 15Q30 33 12 19Q-10 42 -22 11Z',paper,iris,5)})
 panel('moon',108,102,()=>{
  D('M19 -43Q-12 0 44 14Q20 59 -18 39C-67 13 -39 -57 19 -43',sun,paper,4)
  S('M-24 6Q-17 16 -9 7',ink,4);wrap(25,-19,.2,.48,.48,()=>burst(5,33,15,acid))
 })
 panel('bar',19,78,()=>rect(-8,-37,16,74,8,acid,paper,2))
 panel('mic',79,100,()=>{
   rect(-17,-44,34,61,17,iris,paper,5);S('M-29 -11C-31 41 30 41 30 -11 M0 28V44 M-18 44H18',sun,6)
   S('M-9 -26H1 M-9 -13H1 M7 -26H11 M7 -13H11',acid,4)
 })
 panel('talk',82,90,()=>{
  D('M-33 -14H-18L13 -36L13 36L-18 14H-33Z',sun,paper,5)
  S('M21 -11Q32 -1 21 12M30 -23Q47 0 30 23',acid,5)
 })
 panel('call',105,104,()=>{
  D('M-36 -40 Q-26 -53 -11 -16 L-20 -7 Q-8 13 10 19 L22 7 Q60 25 38 39 Q8 54 -27 13 Q-55 -20 -36 -40Z',acid,paper,5)
  S('M6 -22Q25 -22 26 -4M4 -39Q40 -39 43 -6',sun,6)
 })
 panel('bolt',96,106,()=>{D('M-11 -48L38 -48L9 -12H34L-28 49L-12 10H-39Z',sun,berry,6);S('M-8 -38L12 -40',paper,4)})
 for(let id of [27,28,29,30,37,40,41,53,54,74,119,120,126])panel('obj'+id,180,128,()=>symbol(id))
}
function symbol(i){
 const h=(d,col=paper,w=6)=>S(d,col,w),disk=(x,y,r,f)=>E(x,y,r,r,f,ink,4)
 if(i===27){
  D('M-75 42L-59 -35L-17 -47L26 -31L62 -40L77 33L28 49L-18 34Z',iris,paper,5)
  h('M-17 -45L-18 31M26 -28L28 47',violet);h('M-56 28L-28 -8L13 21L44 -6',sun)
  D('M-12 -41 L20 17L-8 9L-37 19Z',acid,ink,5)
 }
 if(i===28){
  D('M-76 23L-54 -40Q-51 -51 -29 -51H58Q71 -51 71 -37V44H-75Z',iris,paper,5)
  D('M-62 12L-42 -39H55V12Z',acid,ink,5)
  h('M-71 20H68 M10 31H43',sun);h('M-29 0L-7 -27M-12 2L4 -17',paper,4)
 }
 if(i===29||i===30){
  rect(-48,-53,40,26,10,iris,paper,4)
  D('M-46 -16Q-13 -25 -10 -8L-6 14H48Q62 31 39 41H-35Z',iris,paper,6)
  h('M-48 -5L-41 40H24',berry,7)
  if(i===30)h('M10 -10Q19 -20 12 -29Q4 -40 15 -49M35 -8Q46 -21 36 -30Q27 -39 41 -50',acid,6)
  else h('M34 -39V-7 M19 -24H48',sun,7)
 }
 if(i===37){
  disk(-10,-39,14,paper)
  D('M-39 37L-36 4Q-34 -19 -11 -18Q15 -18 18 7L16 37Z',paper,paper,5)
  h('M-52 19L27 41 M-41 30L35 -47',ink,20);h('M-52 19L27 41M-41 30L35 -47',berry,12)
  rect(-43,16,20,17,3,sun,ink,4)
 }
 if(i===40){
  D('M-57 -25H26L17 22Q-11 51 -43 24Z',paper,berry,7)
  h('M23 -15Q75 -22 37 12L21 14 M-66 45H46',paper,7)
  h('M-37 -34L-45 -43L-36 -53 M-5 -34L-12 -42L-5 -55',sun)
 }
 if(i===41){
  gPhone();h('M-52 48L53 -51',ink,19);h('M-52 48L53 -51',berry,11)
 }
 function gPhone(){rect(-27,-49,54,96,10,iris,paper,6);h('M-14 -37H14M-7 34H7',paper,5);h('M-12 7L6 -12',acid,6)}
 if(i===53){
  rect(-41,-23,79,71,19,violet,paper,5);rect(-14,-48,28,23,4,sun,ink,4)
  h('M-23 31V2Q-22 -10 -12 -8 M-9 -42H22',paper)
  wrap(8,13,0,.66,.66,()=>burst(5,30,16,sun));h('M35 -40L69 -50M38 -33L71 -28',acid)
 }
 if(i===54||i===74){
  if(i===54){
   E(-23,0,48,48,ink,paper,7)
   h('M-65 -9L-25 6L19 -8 M-23 4V43',iris,12);disk(-23,0,14,acid)
   h('M46 22Q59 9 47 -4Q34 -14 47 -32 M67 24Q81 10 68 -2Q57 -11 69 -32',berry,6)
  }else{
   h('M-78 49L-39 -46M78 49L39 -46',acid,5)
   D('M-37 -9L-25 -30H24L36 -9V11H-37Z',iris,paper,5)
   h('M-26 -2H-16 M15 -2H25',sun,7);h('M-23 23H23M-33 39H33',acid,5)
  }
 }
 if(i===119||i===120){
  if(i===119){
   for(let j=0;j<3;j++)wrap(0,0,j*TAU/3,1,1,()=>D('M0 -5 Q-41 -51 0 -56 Q31 -57 14 -26 L5 0Z',acid,paper,5))
   disk(0,0,11,sun)
  }else{
   for(let j of [-1,1])wrap(30*j,-12*j,-.38,1,1,()=>rect(-36,-19,72,38,18,null,j>0?sun:acid,11))
  }
 }
 if(i===126){
  h('M-39 45L32 -30',ink,21);h('M-39 45L32 -30',sun,11)
  D('M-12 -31L9 -50L53 -11L38 4Z',violet,paper,6)
  h('M-36 -19L37 44',ink,22);h('M-36 -19L37 44',acid,10)
  D('M-59 -18L-65 -37L-45 -29L-35 -40L-44 -54Q-15 -54 -20 -24L-32 -11Z',paper,iris,4)
 }
}
function showVector(i,id,r){
 const {u,t}=r,w=sin(u),z=cos(2*u),q=sin(3*u),a=clamp(r.a),b=cos(4*u),d=i===9||i===101||i===13||i===121?-1:1
 const pts=(key,x,y,k=1,rot=0,opacity=1,h=k)=>put(key,x,y,k,rot,a*opacity,h)
 const word=(text,x=240,y=349,sz=52,angle=-.1,col=sun)=>placeCaption(text,x,y,sz,angle,.83+.17*a,a,col)
 const hit=(x=89,y=328)=>pts('glint',x,y,.69+.22*q,u*2)
 const notes=()=>{pts('note0',112,347+16*w,.88,-.28+.15*q);pts('note1',368,344+19*q,.78,.14+.2*w)}
 if(i===4){let x=240+curve(t,0,-119,.07,-111,.226,-67,.401,141,.593,17,.777,123,.935,148)
   pts('shoot',x,115-23*sin(u*3),.95,.36*cos(u*4));placeCaption('咻',260,342,46,.03,1,beat(t).p(.25,.33,.49,.58),acid);return}
 if(i===22||i===42||i===43||i===123||i===124){
   const tx=230+(i===22?149*r.gx:106*w),ty=i===22?343+13*z:i===42||i===124?107+12*z:360+12*z
   pts(i>=123?'glint':'shoot',tx,ty,.83+.12*q,i>=123?2*u:.26*w);return
 }
 if(i===5||i===24||i===25||i===46){
   if(i===5){for(let j=0;j<3;j++)pts('bar',198+42*j,346+8*sin(u*2+j),.8,0,.94,.18);return}
   if(i===24)pts('moon',144,339,.96,.18*w)
   if(i===25||i===46)pts('puff',158+15*w,344+8*z,.81+.1*q,.06*z)
   for(let j=0;j<2;j++)word(i===25?'!':i===46?'哈':'Z',240+j*63,372-j*45+12*sin(u*2+j),37+j*18,-.11+q*.13,j?sun:acid)
   return
 }
 if([6,9,100,101,121,125,69].includes(i)){
   pts(i===69?'call':i>=100&&i<102?'talk':'mic',240+4*d*w,339,.94+.05*q,.1*d*w)
   for(let side of [-1,1])for(let j=0;j<3;j++)pts('bar',240+side*(72+j*22),344,.68,.02*side,1,.25+.79*(1+sin((4+(i===69))*u+side*j*1.8+.7*d))/2)
   word(i===69?'喂':i===100||i===101?'播':i===121||i===125?'嗯':'听',240,84,43,.1*d);return
 }
 if(i===12||i===13||i===14){
   let q=i===14;
   pts(q?'wave':'peace',240+107*d+(q?23*sin(4*u):8*w),335+13*(1-a)+6*z,.82*a+.01,(q?.38*sin(4*u):.16*sin(3*u))*d)
   if(!q)pts('hey',240-102*d,341+8*z,.95*a+.01,-.08*d)
   else word('拜拜',140,345,47,-.17)
   hit(240+153*d,266);return
 }
 if(i===58||i===61||i===127){
   if(i===58){pts('vinyl',232,344+14*(1-a),.91+.036*b,3*u);pts('needle',280+5*q,331,.96,.24+.18*w);word('咚!',237,79+4*b,48,-.12)}
   if(i===61){for(let s of [-1,1]){pts('drum',240+64*s,365+4*s*b,.94,-.15*s);pts('stick',240+40*s,309+17*s*b,.87,.48*s+.57*b)}word('咚咚',236,80,44,.025*z)}
   if(i===127){pts('sax',240,344+5*z,.95,.18*w);word('♪',240,84,51,.1*w)}
   if(i!==61)notes()
   return
 }
 if(i===50||i===107){
   for(let j=0;j<3;j++)placeCaption(i===50?'哈':['好','耶','!'][j],133+105*j,341+15*sin(u*5-j*1.8),64+j*6,.17*j-.17,(.92+.08*q)*(.2+.8*a),a,[acid,sun,berry][j])
   for(let j of [-1,1])pts('glint',240+113*j,108-11*j*z,.85+.14*b,j*u)
   return
 }
 if(i===102||i===108){
   let loc=i===102?327:240+104*w
   pts('lens',loc,243+48*(1-a)+12*q,.87,-.1*w)
   if(i===102){word('?',145,348,91,-.21);word('?',92,316,42,-.44,acid)}
   else word('搜索',230,368,43,-.06,acid)
   return
 }
 if(i===31||i===105){
   for(let side of [-1,1])pts('drop',240+side*(i===31?159:93),278+21*sin(3*u+side),.85,.17*side)
   word(i===31?'热!':'呜…',240,358,49,-.1,i===31?sun:acid);return
 }
 if(i===104||i===106||i===109||i===118){
   if(i===104||i===118){
     pts('heart',240,337+7*w,1+.09*z,.1*w)
     if(i===118)for(let side of [-1,1])pts('heart',240+side*85,315+side*13*w,.51+.09*q,.26*side)
     else word('抱抱',240,85,38,.03,acid)
   }else{
    word(i===109?'嘿嘿':'3',222,339,i===109?54:76,.08*w)
    if(i===109)pts('wave',323,325+13*q,.57,.86)
    else pts('heart',317+17*z,316+16*w,.62,.21)
   }return
 }
 if(i===122){pts('bolt',240,335,.97+.08*q,.15*w);word('醒!',240,83,43,-.1);hit();return}
 const copy={27:'导航',28:'车窗',29:'座椅',30:'通风',37:'请系好安全带',40:'注意休息',41:'请专心驾驶',53:'香氛',54:'加热',74:'巡航',119:'送风',120:'连接中',126:'劳动节'}
 if(!copy[i])throw Error('missing prop '+i)
 let warn=[37,40,41].includes(i)
 word(copy[i],240,82+2*z,warn?39:42,warn?0:-.07,warn?paper:sun)
 pts('obj'+i,240+4*w,340+5*z,.96+.03*q,i===119?u*2:i===120?.15*w:warn?0:.08*w)
 if(warn){for(let s of [-1,1])placeCaption('!',240+s*114,337,71,.14*s,1+.09*q,a,berry)}
 else {hit(123,329);hit(357,361)}
}
