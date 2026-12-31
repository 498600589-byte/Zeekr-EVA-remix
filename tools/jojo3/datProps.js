/* JOJO 3.0 | original pop-art props. Stage context, 320 x 126 logical units.
   id is the factory slot. The caller owns entrance/exit and face motion.
   u is a common periodic action phase for every member of each triplet. */
function datProp(id,t,a,u) {
 u=(u%TAU+TAU)%TAU
 const s=sin(u),z=cos(u),hit=sin(2*u),swing=cos(2*u),pulse=(1+hit)/2,
   coral='#ff793d',blue='#2e39ab',pink='#ff9dc4',mint='#2adb98',
   gold=()=>Y(-28,-54,42,101), grape=()=>L(-45,-43,2,47,'#ccb7ff',violet,iris,blue),
   cyan=()=>L(0,-45,7,40,paper,acid,'#259fed'),red=()=>L(-20,-41,10,38,pink,berry,'#bd1550'),
   duo=(fn)=>{for(const d of [-1,1])fn(d)},
   line=(x,y,X,Y,col,w=4)=>S('M'+x+' '+y+'L'+X+' '+Y,col,w),
   stamp=(x,y,r,ang,col=sun)=>wrap(x,y,ang,r,r,()=>{burst(4,1,.31,col,ink,.105);burst(4,.56,.17,paper,null,0)}),
   emph=(x,y,rot=0,size=1,col=sun)=>wrap(x,y,rot,size,size,()=>{
     D('M0 -7L17 -33L26 -26Z M7 0L38 -9L38 2Z M6 9L31 18L25 26Z',col,ink,2)
   }),
   stars=(x,y,phase=u,col=sun)=>{stamp(x,y,10+6*sin(phase),.25*cos(phase),col);stamp(x+20,y+13,7-3*sin(phase),.12,acid)},
   heat=(x,y,d,col)=>wrap(x,y,0,d,1,()=>{for(let i=0;i<3;i++)wrap(i*19,-4*cos(2*u+i),.06,1,.82+.12*sin(u+i),()=>S('M0 12C-13 0 13 -1 0 -17',i===1?paper:col,5))}),
   heart=(x,y,q,col=berry,ang=0)=>wrap(x,y,ang,q,q,()=>{
     const h=D('M0 39C-8 31 -49 8 -40 -18Q-29 -49 0 -23Q24 -49 39 -23C57 6 9 32 0 39Z',col,ink,5)
     screenDots(h,-42,2,84,37,'#97164a',7,2.9)
     S('M-29 -9Q-26 -24 -15 -23',paper,6)
   }),
   noteGlyph=(x,y,ang,q,col)=>wrap(x,y,ang,q,q,()=>{
    S('M-14 15V-19L18 -28V8',ink,14);S('M-14 15V-19L18 -28V8',col,7)
    S('M-13 -9L16 -17',col,5);E(-23,17,13,10,col,ink,4,-.35);E(9,10,13,10,col,ink,4,-.35)
   }),
   waves=(x,y,d,col)=>wrap(x,y,0,d,1,()=>{for(let j=0;j<3;j++){
    const k=1+.12*sin(u*3-j);fade(.65+.33*cos(3*u-j),()=>wrap(j*17,0,0,k,k,()=>S('M1 '+(-14-8*j)+'Q21 0 1 '+(14+8*j),j===1?paper:col,6)))
   }}),
   bolt=(x,y,ang,q,col=sun)=>wrap(x,y,ang,q,q,()=>{
    D('M-9 -40L22 -40L3 -7L26 -8L-17 45L-6 8L-28 9Z',col,ink,6)
    D('M-7 -36L7 -36L-20 2Z',paper)
   }),
   cuff=()=>{rect(-28,23,56,21,7,berry,ink,5);S('M-20 31H20',sun,5);E(14,36,3,3,ink)},
   glove=(x,y,ang,q,kind)=>wrap(x,y,ang,q,Math.abs(q),()=>{
     if(kind==='point'){
       D('M-25 25Q-45 2 -32 -21Q-29 -30 -21 -29L30 -29Q66 -29 65 -17Q64 -7 24 -7Q35 -1 27 9Q31 18 17 25Z',paper,ink,6)
       S('M15 -7H24 M4 4Q26 2 26 8 M4 15Q22 14 20 21',ink,4)
       D('M-29 -3Q-39 -23 -26 -30Q-14 -37 -5 -18L1 -7Q7 10 -9 7L-15 2',paper,ink,5)
     }else{
       let palm=D('M-29 22Q-53 -7 -25 -23L19 -23Q50 -15 18 29Z',paper,ink,6)
       screenDots(palm,-30,0,64,28,'#a59bea',7,3)
       for(let i=3;i>=0;i--){
        const h=kind==='palm'?[43,49,44,36][i]:22
        wrap(-22+i*15,-11,kind==='palm'?-.27+.17*i+.055*sin(u*2-i):-.13,1,1,()=>{
         rect(-9,-h,18,h+14,9,paper,ink,4);S('M-4 -8L3 -6',iris,2.5)
        })
       }
       D('M-24 18C-63 -17 -36 -26 -25 -16L-8 -7Q5 6 -11 9L-17 6',paper,ink,5)
       S('M-9 10Q-2 9 1 18',ink,3.5)
     }
     cuff()
   }),
   frame=(x,y,ang,q,fn)=>wrap(x,y,ang,q,q,fn)
 c.save();c.lineCap='round';c.lineJoin='round'
 try{
 // Optical balance of shallow silhouettes at the same viewing distance.
 if(id===47)c.translate(0,-5)
 if(id===95)c.translate(0,3)
 const stretch=({21:1.04,47:1.06,48:1.06,56:1.06,57:1.04,78:1.09,81:1.09,
  82:1.05,83:1.05,84:1.05,95:1.04,96:1.05,98:1.09,103:1.09,117:1.04})[id]
 if(stretch)c.scale(1,stretch)
 switch(id){
 case 2:{
  for(let i=0;i<3;i++)frame(0,0,.07*s,1-i*.17,()=>{
    const h=29+18*(.5+.5*cos(u*2-i*.8))
    rect(-112,-h,224,h*2,23,null,[iris,violet,acid][i],7)
  })
  frame(0,0,0,1,()=>{let x=64*sin(2*u);line(x-8,-21,x+8,21,paper,9);line(x+5,-17,x+16,12,berry,4)})
  duo(d=>stamp(135*d,22*d*z,14+4*s,.26+u,acid));break
 }
 case 3:{
  duo(d=>wrap(d*(52+19*z),0,0,-d,1,()=>{
    rect(-41,-27,67,54,13,grape(),ink,6)
    rect(-8,-36,29,72,9,acid,ink,6)
    for(let j of [-13,13])rect(21,j-6,26,12,5,sun,ink,4)
    S('M-39 0H-78',violet,11);S('M-41 -4H-72',paper,3)
    S('M-30 -14H-20M-30 -3H-20M-30 8H-20',paper,4)
  }))
  fade(.72-.28*z,()=>frame(0,0,.1*s,1.04-.18*z,()=>{burst(10,49,29,berry,ink,5);bolt(0,0,.05,.94)}));break
 }
 case 15:case 16:case 17:{
  // Mirrored disco tiles, two stepping vinyl speakers and a counter-rotating gleam.
  duo(d=>frame(99*d,8+4*hit*d,.11*d,.93,()=>{
   rect(-34,-47,68,94,8,grape(),ink,5)
   for(let [y,r] of [[-27,12],[13,26]]){
    E(0,y,r,r,ink,acid,3);E(0,y,r*(.48+.18*hit*d),r*(.48+.18*hit*d),d<0?berry:sun,paper,3)
   }
  }))
  let orb=E(0,0,50,50,cyan(),ink,7)
  clip(orb,()=>{for(let i=-4;i<4;i++)for(let j=-4;j<4;j++){
   let x=((j+4)*17+u/TAU*136)%136-68
   rect(x,i*16+2,16,15,1,[acid,paper,violet,iris,sun,berry,paper,acid][(j+i*3+32)%8],ink,2)
  }})
  E(0,0,50,50,null,paper,4);stamp(-33+9*z,-26,19+6*hit,u);stamp(35,23,12-4*hit,-u,paper);break
 }
 case 18:case 19:case 20:{
  frame(-23,0,.095*s,.92,()=>{
   const tube='M-72 -39L-53 -47Q-31 -52 -24 -31L-10 21C2 65 44 48 46 20L45 5'
   S(tube,ink,27);S(tube,coral,19);S(tube,sun,13)
   S('M-73 -39L-55 -46',ink,15);S('M-72 -39L-59 -44',paper,6)
   D('M32 13Q28 -17 6 -23L73 -46Q61 -13 60 6L59 16Z',gold(),ink,5)
   E(39,-34,39,10,sun,ink,5,-.34);E(39,-34,29,6,berry,ink,3,-.34)
   S('M33 -12L36 3M-4 31Q10 49 26 37',paper,4)
   for(let i=0;i<4;i++){let v=.5+.5*sin(4*u-i); E(-15+5*i,-28+i*14,6+v,6+v,v>.55?acid:paper,ink,3)}
  })
  noteGlyph(92,-17+9*hit,.3*s,.85,acid);noteGlyph(110,27+7*z,-.25,.64,berry)
  stars(-124,19,u);break
 }
 case 21:{
  frame(-60,0,0,1,()=>{
   E(0,0,52,52,blue,ink,6);E(0,0,47,47,null,paper,5)
   for(let i=0;i<4;i++)frame(0,0,2*u+i*TAU/4,1,()=>{
    D('M-5 -7Q-37 -22 -17 -39Q7 -51 14 -28Q16 -12 6 -5Z',cyan(),ink,4)
    S('M-17 -33Q-8 -41 1 -35',paper,3)
   })
   E(0,0,13,13,sun,ink,4)
  })
  for(let i=0;i<3;i++)wrap(18+7*sin(2*u-i),-28+29*i,0,1,1,()=>{
    S('M0 3Q30 -6 65 1Q102 10 104 -9Q102 -24 87 -14',i===1?acid:paper,6)
    line(11,11,42,9,iris,3)
  });break
 }
 case 23:{
  frame(0,0,.105*s,.9,()=>{
   let body=D('M-96 -21Q-90 -52 -52 -49L-33 -40H36L55 -48Q90 -54 96 -20L113 29Q120 63 87 51L52 26H-53L-82 49Q-117 66 -112 26Z',grape(),ink,7)
   screenDots(body,-116,0,232,65,blue,8,3.4);S('M-84 -25Q-80 -42 -53 -40M44 -33L59 -40',paper,5)
   frame(-61,-8,.13*hit,1,()=>{S('M-17 0H17M0 -17V17',ink,17);S('M-17 0H17M0 -17V17',acid,9)})
   for(let i=0;i<4;i++){let v=TAU*i/4;E(60+19*cos(v),-9+19*sin(v),9,9,[berry,sun,acid,pink][i],ink,4);if(cos(3*u-v)>.5)E(59+19*cos(v),-11+19*sin(v),5,5,paper)}
   for(let i of [-11,11])rect(i-7,-6,14,7,3,sun,ink,3)
  });duo(d=>stamp(d*118,-19+d*s*12,12+4*d*hit,u,acid));break
 }
 case 32:{
  duo(d=>{emph(d*82,4,d<0?3.12:0,.76+.19*z,coral);heat(d*54,-31,d*.8,sun)})
  glove(-20+10*hit,12+10*z,.7,.81,'palm');glove(20-10*hit,12-10*z,-.68,-.81,'palm')
  line(-28,50,34,48,berry,4);break
 }
 case 33:case 34:case 35:case 36:{
  const done=id===36
  rect(-91,-39,176,78,15,paper,ink,6);rect(84,-17,19,34,5,sun,ink,5)
  rect(-80,-30,154,60,8,ink)
  for(let i=0;i<5;i++)rect(-74+i*28,-25,24,50,5,done?mint:L(0,-28,0,20,acid,cos(u-i*.55)>.06?mint:blue))
  frame(0,0,-.1*s,.91+.08*hit,()=>{
   burst(11,58,38,done?mint:berry,ink,5)
   if(done){S('M-28 -1L-6 21L31 -23',ink,22);S('M-28 -1L-6 21L31 -23',paper,12)}
   else bolt(0,0,-.08,1.1)
  })
  duo(d=>stamp(d*119,16*d*s,15+6*d*hit,u,done?acid:sun));break
 }
 case 38:case 55:case 56:case 57:{
  let col=({38:berry,55:coral,56:mint,57:acid})[id]
  if(id===38||id===55){
   E(0,2,55,55,ink,col,5)
   for(let i=-7;i<=7;i++)frame(0,2,i*.31,1,()=>line(0,-46,0,i%2?-38:-31,i>=4?berry:paper,i%2?4:6))
   frame(0,7,(id===38?1.35:.64)+.49*s,1,()=>D('M-7 0L0 -47L7 0L0 12Z',col,paper,3))
   E(0,7,9,9,sun,ink,4)
   if(id===55)duo(d=>wrap(76*d,1,0,d,1,()=>{for(let j=0;j<3;j++)fade(.65+.33*sin(3*u-j),()=>S('M'+18*j+' -24l21 24l-21 24',j===1?paper:col,8))}))
   else duo(d=>waves(73*d,0,d,berry))
  }else if(id===56){
   frame(-12,0,.12*s,1,()=>{
    const leaf=D('M-45 33Q-86 -22 -15 -30Q25 -33 56 -51Q77 37 4 44Q-18 48 -45 33Z',L(-14,-41,20,57,paper,mint,'#188883'),ink,6)
    screenDots(leaf,-60,-5,124,59,'#0c745b',9,3)
    S('M-78 49Q-9 8 34 -24M-6 5V-13M-29 20L8 24',ink,6)
    S('M-50 -3Q-45 -14 -22 -19',paper,4)
   })
   stars(81,-29,u);stars(-111,3,-u,mint)
  }else{
   frame(0,4+2*s,.04*hit,1.11,()=>{
    let cloud=D('M-57 35Q-102 30 -90 -4Q-84 -22 -60 -19Q-47 -57 -15 -43Q2 -66 25 -40Q48 -48 58 -17Q84 -22 92 1Q99 37 62 36Z',cyan(),ink,6)
    screenDots(cloud,-96,8,192,33,iris,9,3);S('M-64 -2Q-55 -9 -49 2M-24 -26Q-6 -45 12 -31',paper,6)
    heart(0,-6,.76+.075*hit,red(),.09*s)
   });duo(d=>stamp(110*d,17*d*s,11+4*hit*d,.3,acid))
  }break
 }
 case 39:{
  S('M-126 44Q-107 7 -68 29Q-26 56 13 10',paper,4)
  for(let i=0;i<3;i++)frame(-100+i*33,23+(i===0?0:11)+3*sin(u*2+i),.32*cos(u+i),.7,()=>D('M-14 -12L14 12L14 -12L-14 12Z',i%2?acid:berry,ink,4))
  frame(31+9*s,-6+5*hit,.26+.16*z,.95,()=>{
   D('M0 -50L62 -12L0 54L-62 -12Z',sun,ink,6)
   D('M0 -50L62 -12H0V54L-62 -12H0Z',berry)
   S('M0 -46V50M-59 -12H59',ink,5);stamp(2,-10,18,.04,acid)
  });stars(102,18,u);break
 }
 case 44:case 97:{
  frame(0,6+2*hit,.125*s,1,()=>{
   S('M1 -31Q-1 -50 -12 -59',sun,6)
   D('M0 -38Q15 -67 42 -52Q35 -31 0 -38Z',mint,ink,4)
   let body=D('M-2 -35C-68 -64 -67 39 -25 45Q-12 49 0 43Q16 49 31 44Q51 38 55 8Q37 4 42 -9Q28 -16 40 -33Q21 -49 -2 -35Z',red(),ink,6)
   screenDots(body,-52,10,110,37,'#93183e',7,3);S('M-37 -5Q-38 -26 -20 -27',paper,7)
   S('M40 -31Q31 -16 42 -9Q37 4 54 9','#ffe5a1',7)
  })
  if(id===97)glove(-68,12+5*s,.43,.84,'fist')
  else stars(-97,10,u)
  for(let i=0;i<4;i++){let q=(u*2/TAU+i*.25)%1;E(63+50*q,-15+40*q*q-16*q,6*sin(Math.PI*q),5*sin(Math.PI*q),i%2?sun:paper)}
  break
 }
 case 45:{
  frame(0,0,.055*s,.93,()=>{
   duo(d=>wrap(0,0,0,d,1,()=>{
    D('M0 -34Q47 -61 101 -39L112 45Q50 24 0 55Z',violet,ink,6)
    D('M0 -36Q54 -67 95 -46L101 33Q58 18 0 46Z',paper,ink,5)
    for(let j=0;j<4;j++)S('M16 '+(-29+j*16)+'q25 -10 64 -7',j===0?berry:blue,5)
   }))
   const sx=cos(u)
   wrap(0,0,0,sx,1,()=>{D('M0 -37Q40 -69 89 -52L89 27Q45 8 0 46Z','#fff3b9',ink,4);S('M18 -31Q46 -46 69 -40M18 -15Q46 -30 69 -24M18 1Q46 -14 69 -8',violet,4)})
   D('M-70 -48L-50 -45L-50 -7L-59 -16L-71 -8Z',berry,ink,3)
  });stamp(114,-11,12+6*hit,u);break
 }
 case 47:case 48:case 49:case 71:{
  if(id===49||id===71){
   frame(id===71?-42:0,-2+3*s,.09*hit,1,()=>{
    D('M15 -52C-69 -61 -73 51 0 52Q39 54 52 17C3 46 -34 -13 15 -52Z',gold(),ink,5)
    S('M-34 -14Q-31 -31 -12 -40',paper,6)
    stamp(24,-15,16+5*hit,u,acid)
   })
   if(id===71){
    frame(43,9,.11*z,1,()=>{
     let base=D('M-43 -14L-40 27Q-24 51 38 31L44 -14Z',coral,ink,5)
     screenDots(base,-39,8,80,32,'#ab3843',7,3)
     E(0,-10,45,34,sun,ink,5)
     wrap(0,-10,u,1,.72,()=>burst(13,40,33,coral,ink,3));E(0,-10,23,19,sun,ink,3);heart(0,-9,.36,berry)
    });stars(98,-27,u)
   }else{stars(-114,-13,u);stars(75,11,-u,paper)}
  }else{
   const dawn=id===47
   frame(0,dawn?8+9*s:0,0,1,()=>{
    frame(0,0,u,.93,()=>burst(13,53,38,coral,ink,4))
    E(0,0,35,35,gold(),ink,5);E(-12,-12,10,6,paper,null,0,-.66)
   })
   if(dawn){S('M-92 18H92M-56 31H56M-25 44H25',sun,7);duo(d=>line(64*d,-1,88*d,-9,coral,5))}
   else duo(d=>frame(d*(86+s*8),15+hit*d*8,0,.82,()=>D('M-31 18Q-54 7 -39 -9Q-29 -19 -19 -14Q-4 -48 26 -16Q49 -19 47 4Q46 20 31 18Z',cyan(),ink,5)))
  }break
 }
 case 51:case 52:{
  heart(0,2,1.17+.16*hit,red(),.13*s)
  duo(d=>{glove(d*(69+8*hit),id===52?-8:14+6*d*z,.26*d,d*(id===52?.78:-.84),id===52?'palm':'point')
   if(id===52)wrap(108*d,0,0,d,1,()=>S('M-3 -8L11 9M13 -11L27 6M29 -14L43 3',pink,5))
   else stamp(d*126,d*17*z,13+4*hit,u,acid)
  });break
 }
 case 64:case 65:case 66:{
  frame(-5,1,.53+.13*s,.89,()=>{
   D('M-20 -11L-10 62H10L20 -11Z',grape(),ink,6)
   rect(-10,13,20,24,6,ink);rect(-6,hit*4+20,12,9,3,acid)
   let mic=E(0,-26,34,32,cyan(),ink,6)
   clip(mic,()=>{for(let i=-7;i<=7;i++){line(-37,i*11-55,37,i*11+10,blue,2.5);line(37,i*11-55,-37,i*11+10,blue,2.5)}})
   rect(-31,-10,62,15,6,berry,ink,5);line(-18,-3,9,-3,paper,3)
  })
  noteGlyph(-90,-8+10*hit,-.19+.16*z,.99,sun);noteGlyph(101,7-13*hit,.23+.13*s,.91,berry)
  break
 }
 case 67:{
  frame(0,0,0,1,()=>{
   let shield=D('M-54 -31L0 -54L54 -31Q54 27 0 55Q-54 27 -54 -31Z',grape(),paper,4)
   screenDots(shield,-60,-22,120,76,ink,8,3)
   D('M-40 -6Q0 -44 40 -6Q1 38 -40 -6Z',paper,ink,4)
   E(13*s,-5,14,14,berry,ink,5);E(13*s-4,-9,4,4,paper)
   clip(shield,()=>{line(-56,s*45,56,s*45,acid,4)})
  })
  duo(d=>waves(d*84,0,d,acid));break
 }
 case 68:{
  frame(0,0,-.98+.23*sin(5*u),1.2,()=>{
   D('M-61 -9Q-68 -29 -43 -29L-19 -28Q-14 -13 -27 -10Q-12 17 21 17Q22 -3 35 -5L62 13Q64 38 43 38C4 43 -43 27 -61 -9Z',mint,ink,6)
   S('M-50 -19H-30M34 5L51 16',paper,5)
  })
  duo(d=>waves(79*d,0,d,mint));break
 }
 case 70:{
  rect(-87,40,174,13,6,acid,ink,4)
  rect(-63,-6,126,49,9,red(),ink,5);S('M-56 28H56',sun,6)
  D('M-64 -9Q-57 -22 -33 -17H52Q73 -14 63 4Q45 2 45 14Q32 22 27 6Q25 -2 13 5Q1 15 -7 5Q-19 -7 -32 11Q-43 21 -46 4L-63 4Z',paper,ink,4)
  for(let i=-1;i<=1;i++){
   rect(28*i-6,-38,12,24,4,i===0?violet:acid,ink,3)
   frame(28*i,-44,.25*sin(3*u+i),.83+.12*cos(3*u+i),()=>D('M0 8Q-16 8 -2 -16Q17 6 0 8Z',sun,coral,3))
  }
  duo(d=>stamp(d*97,d*18*s,14+4*hit*d,.2,berry));break
 }
 case 72:{
  duo(d=>frame(0,0,d*(.75+.06*hit),1,()=>{
   rect(-9,-40,18,101,6,coral,ink,5)
   if(d<0){
    D('M-38 -52H-10Q4 -54 37 -23L7 -28L-36 -26Z',cyan(),ink,5);S('M-27 -46L-11 -46',paper,4)
   }else D('M-20 -56L-10 -33H11L21 -56Q45 -34 15 -15L12 56Q0 66 -10 56L-13 -15Q-48 -31 -20 -56Z',paper,ink,5)
  }))
  stamp(0,13,19+6*hit,.22,sun);stars(-100,-4,u);stars(77,-19,-u);break
 }
 case 73:{
  duo(d=>frame(67*d,-5,.13*sin(2*u+d),1,()=>{
   rect(-21,-42,42,17,6,sun,ink,4)
   E(0,-2,39,34,red(),ink,5)
   for(let r of [13,26])E(0,-2,r,32,null,coral,3)
   rect(-18,27,36,10,4,sun,ink,3);S('M-5 38L-7 57M3 38L7 56',berry,5);stamp(1,-4,23,.12,sun)
  }))
  stars(-11,-18,u);stamp(0,30,14-4*s,u,paper);break
 }
 case 75:{
  frame(0,0,0,.98,()=>{
   D('M-8 -47Q0 -59 8 -47L65 32Q74 45 54 45H-54Q-74 45 -65 32Z',berry,paper,5)
   D('M0 -31L43 31H-43Z',ink)
   S('M0 -11V7',paper,9);E(0,21,5,5,paper)
  })
  duo(d=>waves(86*d,0,d,berry));break
 }
 case 76:{
  // Compression on the wooden block peaks as the head of the mallet lands.
  let contact=Math.pow((1+cos(u))/2,7)
  rect(-73,40,128,14,7,berry,ink,5)
  wrap(-13,45,0,1+.05*contact,1-.09*contact,()=>{
   let hull=D('M-48 -5Q-86 -44 -32 -64C15 -82 73 -54 58 -22Q52 -1 16 -2Z',L(3,-65,4,3,sun,coral,'#b32922'),ink,6)
   screenDots(hull,-72,-29,140,25,'#8e3429',7,3)
   D('M-65 -31Q-20 -49 -9 -32Q-6 -22 -16 -22L-62 -24Z',ink)
   E(-10,-30,13,12,ink);S('M-28 -54Q6 -68 34 -48',paper,5)
  })
  let y=-45+15*(z+1)/2
  line(8,y,94,-35+14*z,sun,11)
  E(8,y,16,14,coral,ink,5);E(3,y-5,6,4,paper)
  fade(contact,()=>{emph(29,-28,-.36,.71);emph(-18,-28,3.56,.63)})
  break
 }
 case 77:case 80:{
  const crystal=id===80,d=crystal?1:-1
  glove(49*d,20+4*s,1.19*d,d*.81,'palm')
  frame(11*d,-18+6*s,.11*hit,.86,()=>{
   if(crystal){
    D('M-46 -10L-21 -35H22L46 -10L0 38Z',cyan(),ink,6)
    D('M-44 -9H44L0 37Z',violet);D('M-17 -9L0 37L17 -9Z',acid)
    S('M-44 -9H44M-21 -33L-17 -9L0 -33L17 -9L21 -33',paper,4)
   }else{
    E(0,0,35,35,R(-9,-12,43,paper,sun,coral,berry),paper,4)
    E(0,0,51,11,null,acid,4,-.42+.22*s);stamp(-15,-10,14+6*hit,u,paper)
   }
  });stars(d*95,-14,u);stars(-d*74,4,-u,acid);break
 }
 case 78:case 81:case 103:{
  const orbit=id===103,mirror=id===81?-1:1
  const pieces=[]
  function trailStar(x,y,r,ang,col){
   frame(x,y,ang,r,()=>{
    burst(5,1,.48,col,ink,.13,-Math.PI/2)
    D('M0 -.89L.19 -.23L.01 -.06L-.31 -.23Z',paper)
    D('M-.52 .69L.01 -.06L.44 .07L.55 .74L0 .48Z',coral)
   })
  }
  if(orbit){
   E(0,0,114,34,null,blue,6,-.055);E(0,0,93,27,null,acid,3,-.055)
   for(let j=0;j<5;j++){let b=u+j*TAU/5;pieces.push([111*cos(b),33*sin(b),19+6*sin(b),.34*sin(b*2),j===0?berry:sun])}
   pieces.sort((x,y)=>x[1]-y[1]).forEach(f=>trailStar(...f))
  }else{
   wrap(0,0,0,mirror,1,()=>{
    let x=25+39*s,y=-9*z
    for(let j=-1;j<=1;j++)line(-115+9*j+15*hit,j*14+8,x-14,y+9*j,[violet,sun,berry][j+1],8)
    trailStar(x,y,51+4*hit,.25+.22*s,sun);stars(-110,-27,u);stars(93,9,-u,paper)
   })
  }break
 }
 case 79:{
  for(let i=0;i<5;i++){
   S('M-103 32 Q0 '+(-120+i*18+8*s)+' 103 32',[berry,coral,sun,mint,violet][i],9)
  }
  E(0,8,120,23,null,paper,3,.1*s)
  frame(0,9,u,1,()=>burst(5,39,18,sun,ink,5))
  duo(d=>stamp(d*120*z,8+d*23*s,14+6*s*d,u,paper));break
 }
 case 82:case 83:case 84:{
  duo(d=>glove((91+9*s)*d,5+6*hit*d,-.08*d,-d,'point'))
  frame(0,0,u,1.15+.12*hit,()=>{burst(8,40,19,berry,ink,4);burst(4,34,10,sun,ink,3)})
  break
 }
 case 85:case 86:case 87:case 88:case 89:case 90:case 91:case 92:case 93:{
  const gilded=id>=91,combo=id>=88&&id<=90,d=combo?-1:1
  const beads=[]
  E(0,0,72,43,null,gilded?sun:coral,7,.07*s)
  for(let i=0;i<18;i++){
   let ang=u*d+i*TAU/18, x=72*cos(ang),y=43*sin(ang)+.07*s*x
   beads.push([x,y,10+4*sin(ang),i])
  }
  beads.sort((a,b)=>a[1]-b[1]).forEach(([x,y,r,i])=>{
   let col=i%6===0?acid:gilded?sun:coral
   E(x,y,r,r,R(x-3,y-5,r*1.46,paper,col,i%6===0?blue:gilded?coral:'#d52b39'),ink,3.5)
   E(x-r*.27,y-r*.24,r*.22,r*.22,paper)
  })
  if(combo)frame(0,0,u,.9,()=>burst(5,24,12,sun,ink,4))
  if(gilded)stamp(0,0,17+4*s,u,paper)
  duo(k=>stamp(106*k,16*k*s,13+5*k*hit,u,k>0?sun:paper));break
 }
 case 94:{
  frame(0,0,-.17-.09*hit,1.16,()=>{
   D('M-74 -1Q-6 32 73 -29Q74 19 21 33Q-43 48 -74 -1Z',berry,ink,6)
   D('M-66 4Q-2 33 65 -20Q27 34 -52 20Z',paper,ink,3)
   S('M54 -28Q69 -39 80 -24',sun,7)
  })
  stamp(83,-32,19+7*s,u,acid);stars(-108,-8,u);break
 }
 case 95:{
  duo(d=>wrap((53+8*hit)*d,1,0,d,1,()=>{
   E(0,7,34+4*s,34+5*s,red(),ink,4)
   S('M-16 -5L-11 6M-3 -5L2 6M10 -5L15 6',paper,3)
   heart(52,-25,.72+.1*d*s,berry,.24*d)
  }))
  S('M-22 -11Q18 -13 0 0Q15 14 -21 14',sun,7);break
 }
 case 96:{
  E(0,15,21+4*s,29+4*s,ink,paper,6)
  for(let i=-1;i<=1;i++)E(i*32,-37-5*cos(u*2+i*1.5),7,7,[acid,paper,sun][i+1])
  duo(d=>wrap(d*60,0,0,d,1,()=>{
   D('M0 -21L71 -43L66 -33Z M0 -3L68 7L60 15Z M0 18L57 41L47 47Z',violet)
  }));break
 }
 case 98:{
  wrap(0,4,.07*s,1.19,1.53,()=>{
   D('M-59 -21Q-22 -37 0 -22Q35 -42 61 -18L52 28Q-11 2 -48 32Z',berry,ink,6)
   D('M-49 -17L-30 5L-20 -20L-7 -11L12 -13L24 -23L33 4L51 -18Q23 -32 2 -18Q-27 -29 -49 -17Z',paper,ink,3)
  })
  duo(d=>wrap(d*83,-4+6*hit*d,0,d,1,()=>{
   S('M-6 -13Q12 -9 14 -34M28 -34Q26 -11 46 -10M-6 9Q12 9 14 31M28 32Q26 9 46 8',berry,7)
  }));break
 }
 case 99:{
  duo(d=>frame(73*d,2+6*s*d,.15*d,1.02,()=>{
   D('M0 -49Q-52 14 -24 39Q0 60 26 36Q52 15 0 -49Z',cyan(),ink,6)
   S('M-16 9Q-23 28 -7 30',paper,6)
  }))
  S('M-31 14Q-25 -8 -13 0Q0 10 11 -1Q23 -13 31 14',paper,6)
  break
 }
 case 110:{
  frame(0,1,.06*s,1,()=>{
   rect(-65,-20,130,32,13,grape(),ink,6)
   duo(d=>wrap(d*62,0,0,d,1,()=>{
    D('M-42 -20L-32 -44H17L43 -15Z',iris,ink,6)
    E(0,5,45,44,iris,paper,4)
    E(0,5,34,34,R(8,-10,45,acid,iris,ink),ink,5)
    S('M-20 -2Q-10 -19 4 -16',paper,5);stamp(11*s,6*z,12,.21,paper)
   }))
   E(0,-1,13,13,sun,ink,4)
  })
  break
 }
 case 111:case 112:case 113:case 114:case 115:case 116:{
  const d=id<114?-1:1
  wrap(-16*d,0,-.09*d+.06*hit,d,1,()=>{
   D('M-51 -5L-39 48Q-8 57 -16 38L-24 -4Z',violet,ink,5)
   S('M-33 25L-27 45',acid,5)
   rect(-82,-31,63,47,12,berry,ink,6)
   const cone=D('M-28 -27Q8 -31 44 -50L44 33Q7 11 -28 12Z',grape(),ink,5)
   screenDots(cone,-40,-19,90,50,ink,8,3.2)
   E(47,-8,21,43,violet,ink,6);E(50,-8,14,35,blue,paper,4)
   E(45,-7,7+3*hit,12+5*hit,sun,ink,4)
   S('M-70 -19H-53M-70 -8H-53M-70 3H-53',paper,4)
   waves(84,-7,1,acid)
  })
  break
 }
 case 117:{
  frame(0,5+3*hit,.037*s,1,()=>{
    for(let i=0;i<4;i++)frame(-54+i*32,-8,0,1,()=>{
      E(0,-8,11,11,sun,ink,4);D('M-16 -10L0 -28L17 -10Z',berry,ink,4)
    })
    const hull=D('M-117 -20Q-29 13 82 -9L77 -31L106 -16L86 24Q13 46 -92 22Z',berry,ink,6)
    screenDots(hull,-105,-6,198,39,blue,7,3)
    S('M-105 -8Q-36 13 89 -2',sun,6)
    for(let i=0;i<4;i++)frame(-54+i*32,3,.49*s-.25,.95,()=>{
     S('M0 -9V34',paper,5);D('M-5 23H5L8 44H-8Z',sun,ink,3)
    })
    D('M68 -17L55 -44L81 -35L84 -55L102 -37L125 -38L137 -22L108 -16L131 -10L95 -2Z',gold(),ink,5)
    E(92,-28,6,6,paper,ink,3);E(94,-28,3,3,ink)
    S('M-115 36Q-105 27 -93 36T-70 36M68 37Q82 28 96 36T124 36',acid,5)
  });break
 }
 case 26: break // Opening is composed by the main rig.
 default: throw Error('Missing prop: '+id)
 }
 } finally {c.restore()}
}
