'use strict';
window.magicSix=(()=>{
const scenes=[
 {name:'登场 · 偷走一只眼',duration:3.35,poster:1.75,tip:'牌从右眼前滑过。停一下，被偷走的眼睛在牌上眨了眨。'},
 {name:'迎宾 · 礼帽招手',duration:3.75,poster:1.55,tip:'先看帽子，再看你。手腕从帽檐里探出来，轻挥两次。'},
 {name:'坏笑 · 憋不住了',duration:3.2,poster:1.83,tip:'左眼先眯起来，嘴角一勾，笑声跟着蹦出来。'},
 {name:'疑惑 · 猜错了？',duration:3.5,poster:1.94,tip:'两张牌来回换位。摊开的第三张上，竟然只有一个问号。'},
 {name:'偷瞄 · 抓个正着',duration:3.7,poster:1.96,tip:'牌扇挡住脸，偷偷探出一只眼。被发现了，马上缩回去。'},
 {name:'拜拜 · 飞吻谢幕',duration:3.8,poster:1.76,tip:'一眨眼，纸飞机托着红心起飞，带走最后一颗小桃心。'}
];
const pi=Math.PI,T=2*pi,{sin,cos,abs,pow}=Math;
const P='#af7aff',V='#682bd6',M='#a4ff9f',G='#52ffac',D='#20102f',R='#ff4062',F='#fff9e9',B='#090612';
const cl=x=>Math.max(0,Math.min(1,x)),mix=(a,b,p)=>a+(b-a)*p,step=(x,a,b)=>cl((x-a)/(b-a)),ss=(x,a,b)=>{let z=step(x,a,b);return z*z*(3-2*z)},hold=(t,a,b,c,d)=>ss(t,a,b)*(1-ss(t,c,d)),tap=(t,a,b)=>sin(pi*step(t,a,b)),back=z=>1+2.45*(z-1)**3+1.45*(z-1)**2;
function key(t,...v){for(let i=2;i<v.length;i+=2)if(t<=v[i])return mix(v[i-1],v[i+1],ss(t,v[i-2],v[i]));return v.at(-1)}
let c;
function at(x,y,rot,sx,sy,paint,a=1){if(a<=.001||abs(sx*sy)<.00001)return;c.save();c.translate(x,y);c.rotate(rot);c.scale(sx,sy);c.globalAlpha*=cl(a);paint();c.restore()}
function bot(x,y,r,s,paint,a){at(x,y,r,s,s,paint,a)}
function paint(q,fill,stroke,w){if(fill){c.fillStyle=fill;c.fill(q)}if(stroke){c.strokeStyle=stroke;c.lineWidth=w||2;c.stroke(q)}}
const paths=new Map();
function path(s,fill,stroke,w=2){if(!paths.has(s)){if(paths.size>1800)paths.clear();paths.set(s,new Path2D(s))}paint(paths.get(s),fill,stroke,w)}
function oval(x,y,rx,ry,f,b,w){const q=new Path2D;q.ellipse(x,y,rx,ry,0,0,T);paint(q,f,b,w)}
function box(x,y,w,h,r,f,b,l){const q=new Path2D;q.roundRect(x,y,w,h,r);paint(q,f,b,l)}
function grad(x,y,a,b,...colors){const g=c.createLinearGradient(x,y,a,b);colors.forEach((s,i)=>g.addColorStop(i/(colors.length-1),s));return g}
function glow(x,y,r,color,o){if(o<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,color);g.addColorStop(1,color.slice(0,7)+'00');c.save();c.globalAlpha*=cl(o);c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);c.restore()}
const suits=[
 'M0 -25 L17 0 0 25 -17 0Z',
 'M0 22 C-8 12 -25 3 -24 -9 C-23 -23 -6 -26 0 -13 C8 -27 24 -22 24 -9 C24 3 8 13 0 22Z',
 'M0 -25 C6 -15 23 -8 23 4 C23 17 8 20 3 10 Q4 18 11 23 L-11 23 Q-3 16 -3 10 C-8 20 -23 17 -23 4 C-23 -8 -6 -16 0 -25Z',
 'M-7 -4 C-20 -26 20 -30 7 -4 C31 -12 26 24 3 10 Q3 19 10 23 H-10 Q-3 18 -3 10 C-27 25 -31 -13 -7 -4Z',
 'M0 -26 Q3 -4 21 0 Q4 3 0 26 Q-4 4 -21 0 Q-3 -4 0 -26Z'
];
function pip(i,x,y,s,color,ang=0,a=1,border=null){
 bot(x,y,ang,s,()=>{path(suits[i],color,border,border?2.4:0);if(i===1&&s>.6)path('M-17 -7Q-16 -15 -10 -14',null,'#ffbed3',3.4)},a)
}
function twinkle(x,y,size,t,col=M){let k=.77+.22*sin(t*6+x);pip(4,x,y,k*size,col,.25*sin(t*2));pip(4,x,y,k*.54*size,F)}
function burst(t,x,y,dur,span,n=9){
 if(t<=0||t>=dur)return;const z=t/dur;
 for(let j=0;j<n;j++){let a=j*T/n-.39+z*.24,r=span*(1-(1-z)**3)*(.75+.18*sin(j*8));pip([0,4,1,4][j%4],x+r*cos(a),y+r*sin(a)+31*z*z,.38*(1-.48*z),[P,M,R,F][j%4],.3+j+z*2,sin(pi*z)**.65)}
}
// A closed cubic outline keeps each eyelid continuous from a capsule to a laughing arc.
// Pigment stays on the eyelids: keep the diamond's tip when the eye squints.
function stagePaint(w,top,foot,side,m,s,b,brow,mark,small){
 const left=side===1,raise=cl(brow), gleam=left?'#76ffdd':'#85f8ff';
 const topY=top+5, bottomY=foot-5;
 const taper=1-.50*small;
 let topH=(left?1.03:.91)+.08*raise+.11*b;
 let underH=(left?1.09:.88)+.13*mark+.12*b;
 const W=(w/43)*(.99-.06*m);
 const unit=taper*(1-.07*m);
 // Wide, swept brush marks, with two broken strokes at the outer corners.
 at(-2,topY,-.06+.07*raise,W*(1.13-.15*m),unit*topH*(1.22-.22*small),()=>{
   path('M-34 17 Q-22 1 -14 -13 L-9 -30L-7 -23L-2 -39 Q7 -21 16 -10 Q27 4 33 16 Q1 10 -34 17Z',
     grad(-12,-39,0,16,gleam,'#24d6da','#1266b9','#442377'));
   path('M-1 -30 Q2 -12 19 8 L2 2Z','#0078ba');
   path('M-29 8 Q-14 -12 -9 -20 L-18 0Z','#7ffff6');
   path('M-27 0L-17 -18L-21 -5Z','#22c2d9');
 });
 at(-4,bottomY,.06-.11*raise,W*(1.13+.11*s),unit*underH,()=>{
   path('M-32 -9 Q-23 5 -14 15 L-10 25 L-9 18 L-5 44 L5 21 L11 15 L10 20 L23 2 L32 -9 Q2 -3 -32 -9Z',
         grad(-8,-6,3,43,'#2959af','#00b7cc','#44eee0',gleam));
   path('M-14 -6 L-4 32 L-2 14 L13 0Z','#0b76b1');
   path('M1 23 L9 9L7 17Z','#9bfff3');
   path('M-33 -2L-17 13L-23 2Z','#2ecbde');
   at(0,44,0,1,(1-small)*cl(mark+1),()=>path('M-8 1L-3 6L-6 14L-11 8Z',left?'#64e5cc':'#ad7bff'));
 });
 if(small<1){
   // Lifted outer tails act like drawn eyebrows without covering the upper diamond.
   at(-15,topY-(39*topH+6*raise)*(1-small),.03-.14*raise+.18*s,W,(.87+.17*raise)*(1-small),()=>{
    path('M-57 28 Q-51 -7 -21 -10 C5 -14 17 -2 37 -8 C28 1 5 7 -15 7 Q-43 7 -57 28Z',
         grad(-50,6,33,-3,'#a62d6b','#ff4a6b','#ff7f6d','#ef3d70'));
    path('M-46 5 Q-34 -10 -13 -6 L-3 -4 Q-31 -4 -46 5Z','#ffc69f');
    path('M-51 7 L-40 -9 L-40 -4Z','#f44167');
   });
 }
}
function eye(x,y,o={}){
 const {w=41,h=67,close=0,joy=0,tilt=0,sly=0,side=1,brow=0,shade=1,mark=0,alpha=1}=o;
 const b=cl(close),m=cl(joy),s=cl(sly),small=1-ss(w,27,40);
 let H=mix(mix(h*(.88-.08*small),15.5,m)*(1-.52*s),5.6,b),W=w*(.948+.28*m+.14*s+.055*b);
 const arc=(32*m+8*b)*(1-s*.45);
 at(x,y,tilt,side,1,()=>{
  let top=-H-.60*arc,bot=H-.60*arc;
  const p=new Path2D;
  p.moveTo(-W,arc*.62-s*15);
  p.bezierCurveTo(-W,mix(-H*.58,arc*.62-s*15,m),-W*.68,top-s*3,0,top);
  p.bezierCurveTo(W*.69,top+14*s,W,mix(-H*.56,arc*.63,m)+18*s,W,arc*.62+14*s);
  p.bezierCurveTo(W,mix(H*.76+arc*.62,arc*.62+3,m)+7*s,W*.56,bot-7*m,0,bot);
  p.bezierCurveTo(-W*.62,bot-7*m,-W,mix(H*.73+arc*.64,arc*.63+3,m)-s*16,-W,arc*.62-s*15);p.closePath();
  // Dense indigo on the lash line, with an electric teal rim.
  const brush=1-.52*small;
  paint(p,null,grad(-W,0,W,0,'#9a55d9','#5634a8','#3c2574'),brush*25);
  stagePaint(W,top,bot,side,m,s,b,brow,mark,small);
  at(-W-3,arc*.62-s*15,-.17+.11*b,brush,brush,()=>{
   path('M-21 -19Q-12 -3 8 -9 L9 9 Q-13 7 -21 -19Z','#9551d8');
   path('M-20 -6 L-5 8L-14 4Z','#57ddcc');
  });
  paint(p,null,'#120d23',brush*12);
  if(shade){c.save();c.translate(0,brush*3.5);paint(p,'#71efc0');c.restore()}
  paint(p,grad(0,-H,0,H,F,'#fff','#edfff6'));
 },alpha)
}
function pair(x,y,left={},right={},space=84,roll=0){
 bot(x,y,roll,1,()=>{
   eye(-space,0,{...left,side:1});eye(space,0,{...right,side:-1})
 })
}
function frameCard(x,y,ang,k,kind='back',face=0,flip=1,op=1){
 at(x,y,ang,k*flip,k,()=>{
  box(-57,-76,114,159,12,'#472080','#1b0b24',4);
  box(-57,-80,114,158,12,grad(-15,-82,22,92,'#fffdf6','#f2e4f9','#c7b0ee'),'#faf5ff',3.4);
  if(kind==='back'){
    box(-51,-74,102,146,9,grad(-44,-62,51,48,'#8041dc','#371776','#5815a0'),'#422188',2);
    c.save();box(-47,-69,94,136,6,'#3e187d');c.clip(new Path2D('M-47 -69H47V67H-47Z'));
    for(let j=-6;j<=6;j++){path('M'+(j*19-45)+' -73 l94 146 M'+(j*19-45)+' 73 l94 -146',null,'#9b5ae5a0',1.6)}c.restore();
    box(-46,-69,92,136,6,null,'#c89eff',2);
    path('M0 -49L36 0 0 49 -36 0Z','#23133b',M,3.8);
    pip(4,0,0,1.14,M);pip(4,-33,-55,.36,F);pip(4,33,55,.36,F);
  }else{
    const col=kind==='question'?V:kind==='eye'?V:face<2?R:'#382044';
    box(-50,-73,100,144,9,null,col,1.9);
    for(let j of [-1,1])pip(kind==='eye'?0:face,j*37,j*55,.40,col);
    if(kind==='eye'){
      oval(0,0,43,53,'#1a0e2d',V,3);
      eye(0,-1,{h:38,w:22,side:-1,close:face,tilt:-.09});
      pip(4,32,-32,.32,M);
    }else if(kind==='question')question(0,0,.81,0);
    else pip(face,0,0,1.29,col)
  }
 },op)
}
function question(x,y,k,angle){
 bot(x,y,angle,k,()=>{
   const d='M-24 -22 C-21 -55 33 -53 28 -22 C26 -3 2 -8 1 15';
   path(d,null,'#351251',25);path(d,null,'#9a4cf9',18);path('M-21 -26Q-16 -38 -4 -38',null,'#e7baff',4.5);pip(0,1,40,.55,'#e22a59',.04,1,'#6b163e')
 })
}
function grin(x,y,k,r=0){
 bot(x,y,r,k,()=>{
   path('M-70 -13C-48 18 -5 22 36 2 Q59 -10 67 -25 Q55 9 18 22 C-20 35 -59 18 -70 -13Z',grad(-55,0,53,0,'#f41f5c','#ff6357','#f53362'));
   path('M-77 -4Q-73 -17 -59 -15M57 -24Q69 -33 74 -20',null,R,5);
   path('M-42 14Q-14 30 15 18',null,'#ffabb0',3)
 })
}
function steal(t){
 let inPlay=hold(t,.01,.45,2.93,3.34),twitch=hold(t,.54,.70,1.27,1.49),watch=hold(t,.47,1.1,2.17,2.59);
 let smile=hold(t,2.33,2.56,2.91,3.26),wink=hold(t,1.82,1.93,2.01,2.13);
 let x=key(t,0,490,.37,363,.56,382,.85,309,1.12,278,1.36,287,1.66,279,2.06,286,2.31,303,2.69,481);
 let y=key(t,0,471,.37,306,.56,318,.85,185,1.12,203,1.36,194,1.72,199,2.09,195,2.29,248,2.69,431);
 let ang=key(t,0,.80,.4,.17,.55,.28,.85,.02,1.17,-.20,1.65,.15,2.1,.12,2.69,.84);
 let q=ss(t,1.28,1.64),turn=cos(q*pi),pop=ss(t,2.18,2.48);
 let k=1+.11*ss(t,.5,.86)+.12*hold(t,1.07,1.56,2.05,2.4);
 eye(140+12*inPlay-30*watch,192+12*inPlay-25*watch,{tilt:-.04-.17*watch,joy:smile,sly:.28*twitch,brow:.89*watch,mark:watch,close:hold(t,1.01,1.11,1.15,1.26)});
 if(t<.85||t>=2.48)eye(308+7*hold(t,0,.35,.5,.8),192+11*hold(t,0,.35,.54,.81),{side:-1,alpha:1-ss(t,.75,.85)+ss(t,2.18,2.48),joy:smile,close:hold(t,2.63,2.72,2.78,2.86)});
 if(t<2.69)frameCard(x,y,ang,k,t<2.18?(turn<0?'eye':'back'):'face',t<2.18?wink:0,Math.max(abs(turn),.043));
 if(t>=2.18&&t<2.48)eye(mix(288,308,pop),mix(209,192,pop)-59*sin(pi*pop),{h:mix(44,67,pop),w:mix(26,41,pop),side:-1,tilt:.12*(1-pop),joy:smile});
 if(watch>0){twinkle(372,114,.81*watch,t);twinkle(188,270,.53*watch,t,P)}
 burst(t-2.23,296,192,.58,118);grin(223,264,smile*.84,-.07)
}

function hat(x,y,r,k,hand,ang,flex){
 bot(x,y,r,k,()=>{
  path('M-66 -3L-54 61 C-47 80 48 80 54 61L66 -3Z',grad(-60,0,60,0,'#36125d','#9256e8','#5826aa','#311453'),'#c997ff',3);
  path('M-62 14Q0 36 62 14L58 33Q0 55 -58 33Z',grad(-55,0,60,0,'#57dfb6',M,'#64e8ac'));
  oval(0,0,91,21,'#180826',P,4);
  oval(0,0,76,13,'#05030b','#60349e',2.7);
  if(hand>0){c.save();c.clip(new Path2D('M-185 -270 H185 V-6 L74 3 Q0 21 -74 3 L-185 -6Z'));
    window.magicWave(c,0,102-115*hand,1.14,ang,flex);c.restore()}
  path('M-90 0C-83 29 83 29 90 0Q75 13 0 14Q-75 13 -90 0Z','#bf94ff');
  pip(0,1,32,.88,R,0,1,F);pip(4,1,28,.33,F)
 })
}
function wave(t){
 let a=hold(t,.12,.62,3.03,3.69),b=hold(t,.4,.96,2.74,3.32),h=back(step(t,.62,1.03))*(1-ss(t,2.85,3.14));
 let s=key(t,0,0,.74,-.12,1.14,.34,1.54,-.42,1.94,.41,2.33,-.32,2.69,.18,3.12,0);
 pair(224-10*sin(3*t)*a,192-63*b+4*b*cos(6*t),{joy:b*.93,brow:b*.4},{joy:b,close:hold(t,1.34,1.47,1.62,1.8)},94,.09*s);
 let y=key(t,0,485,.08,465,.51,267,.66,294,.95,303,1.4,294,2.6,297,3.21,274,3.68,482);
 hat(224+12*s,y,.08*a*sin(5*t),1,h,s,.8*sin(t*8));
 for(const m of [-1,1]){
   let q=tap(t,.82,2.91);if(q<.001)continue;
   bot(224+m*104,212,.20*m,1,()=>{at(0,0,0,m,1,()=>{
    path('M-4 -18 Q11 -4 4 12 M9 -25 Q26 -7 19 13',null,m==1?M:P,5)
   })},q*.88);
   twinkle(224+m*156,266+sin(5*t+m)*10,.78*q,t,m>0?P:M);
 }
 burst(t-.54,224,249,.62,151,10);
}
function ha(x,y,size,r,col,op){
 bot(x,y,r,size,()=>{
  // Draw hand-lettered syllables so they look the same on a phone.
  for(let [d,k] of [['M-33 -20l-6 39 M-11 -23l-5 41 M-35 1l22 -4 M-4 17 L17 -25 L32 16 M5 4L26 1',0]]){
   path(d,null,D,14);path(d,null,col,8.8)
  }
  path('M39 -24 L38 0',null,col,7);oval(38,12,4.5,4.5,col)
 },op)
}
function laugh(t){
 let sneer=hold(t,.06,.49,1.06,1.34), g=hold(t,.64,1.23,2.36,3),lift=hold(t,.23,.97,2.52,3.2);
 let j=(.5-.5*cos((t-1.18)*16))*g,puff=tap(t,.73,1.31);
 let y=192-44*lift-12*j+22*puff;
 bot(224+12*sneer,y,-.09*lift+.045*j,1,()=>{
   eye(-83,0,{joy:g,sly:.85*sneer,side:1,mark:sneer,brow:lift,tilt:.04*lift});
   eye(83,-13*sneer,{joy:.84*g,sly:.51*sneer,side:-1,brow:.71*lift,tilt:.04*g});
   grin(-3,108+7*j-10*g,(.32*sneer+1.22*g)*(1+.08*j),-.04-.08*j);
 });
 for(let i=0;i<5;i++){
   let u=step(t,1.02+i*.238,1.90+i*.238),s=i%2===0?-1:1;
   ha(224+s*(115+52*u),294+32*(1-u)-77*u,.38+.32*sin(pi*u),s*(.12+u*.33),i%2===0?M:P,sin(pi*u)**.55)
 }
 let a=hold(t,.65,1.13,2.35,2.89);
 for(let i of [-1,1])bot(224+i*129,199+sin(t*16)*4,.1,.87,()=>{
   path('M-13 6l6 -14 M0 6l6 -14 M13 6l6 -14',null,'#ff6684',5)
 },a);
}
function puzzle(t){
 let show=hold(t,0,.56,2.93,3.47),trick=ss(t,.43,1.13),reveal=hold(t,1.13,1.55,2.72,3.02);
 let x=key(t,0,0,.39,-26,1.01,23,1.40,-9,1.81,-25,2.42,-9,2.9,16,3.45,0);
 let y=192-52*show,head=.118*show*sin(t*4.2);
 let flip=cos(pi*ss(t,1.18,1.55));
 bot(224+x-22*reveal,y,head,1,()=>{
   eye(-78,2,{sly:.96*reveal,joy:.19*reveal,brow:show,mark:show,tilt:.16*reveal,close:hold(t,2.37,2.45,2.5,2.6)});
   eye(78,-7*reveal,{side:-1,mark:-1.65*show,brow:.45*show,h:62+7*reveal,w:41+6*reveal})
 });
 const rise=449-146*show;
 for(let i of [-1,1])frameCard(224+i*76*cos(pi*trick),rise+6+i*38*sin(pi*trick),(-i*.29*cos(pi*trick))+i*.06, .70,'face',i<0?1:2);
 frameCard(224,rise-5*reveal,-.06+.055*sin(6*t),.73,flip<0?'question':'back',0,Math.max(.04,abs(flip)),show);
 if(reveal>0){
   bot(383,108,-.27+.15*cos(t*5),.83*reveal,()=>{
    path('M-29 -6L-24 -25M-7 -3L13 -18 M3 14L24 9',null,M,7)
   });
   twinkle(75,231,.7*reveal,t)
 }
 burst(t-1.28,224,270,.48,104,6)
}
function peek(t){
 let a=hold(t,0,.69,3,3.7),b=hold(t,.88,1.41,2.08,2.32),c1=hold(t,2.36,2.68,2.89,3.21);
 let look=key(t,0,0,.38,13,.90,3,1.41,21,1.72,19,1.84,-12,2.06,-11,2.33,8,2.61,-17,3.52,0);
 let f=hold(t,.24,.56,3.16,3.5);
 eye(140+look,192-47*a-4*b,{w:41+7*b,h:70-8*a,tilt:-.12*f,brow:b,close:hold(t,1.47,1.56,1.61,1.74)+.84*c1});
 eye(308+look,192-50*a+79*b,{w:41,h:70-6*a,tilt:.10*f,side:-1,close:.97*b,brow:c1});
 let y=525-308*a+101*b+84*c1+3*a*sin(6*t),theta=-.265*b+.226*c1+.017*f*sin(4*t);
 bot(224,y,theta,.84,()=>{
   for(const i of [-2,2,-1,1,0]){
     let angle=i*(.24+.127*f),dx=204*sin(angle),dy=-88*cos(angle);
     frameCard(dx,dy,angle,1.035,abs(i)==2?'face':'back',i>0?1:2)
   }
   path('M-55 -15Q0 0 55 -15L32 12 Q0 24 -32 12Z',V,P,3);
   pip(0,0,0,.63,M,0,1,D)
 });
 let alert=hold(t,1.76,1.86,2.19,2.4);
 bot(50,101,-.43,.72,()=>path('M-18 17 L-27 1 M-4 9L-7 -14 M12 12 L19 -7',null,M,6),alert);
 twinkle(376,101,.68*c1,t,P)
}
function plane(x,y,k,r){
 bot(x,y,r,k,()=>{
   path('M-78 -57 L86 -15 L-31 51 L-34 15 L-78 -57Z','#8142ed','#cda6ff',4);
   path('M-78 -57L86 -15L-23 0Z',grad(-72,-57,44,0,F,'#e2c9ff'),F,2);
   path('M-23 0L86 -15L-31 51Z','#48217d',P,3);
   path('M-3 12L86 -15L-41 70 L-45 29 Z',D,P,3);
   path('M-74 38L3 69L86 -15Z',F,F,3);
   path('M-62 39L-2 62L64 0',null,'#b998ec',3.1);
   pip(1,-12,37,.55,'#f1395c',-.14);
   pip(0,-41,-35,.36,V,-.29)
 })
}
function bye(t){
 const a=hold(t,.10,.65,2.91,3.63),wink=hold(t,1.25,1.51,1.88,2.09),beam=hold(t,.73,1.28,2.53,3.13);
 const x=key(t,0,224,.6,194,1.2,210,2.05,226,2.72,265,3.55,224);
 pair(x,192-52*a-22*beam,{joy:beam,brow:.8*a},{joy:beam,close:wink},86,.085*sin(3*t)*a);
 let k=key(t,0,0,.2,0,.7,.73,1.33,.95,2.03,.94,2.63,.56,2.92,0);
 let u=key(t,0,-135,.2,-99,.94,136,1.5,210,1.92,222,2.36,289,2.84,514),v=key(t,0,421,.8,307,1.4,280,1.92,284,2.41,255,2.84,160);
 let r=key(t,0,-.53,.72,-.21,1.37,.16,1.94,.13,2.4,-.08,2.83,-.43);
 for(let i=0;i<5;i++){let age=step(t,.45+i*.39,1.33+i*.39);let amp=sin(pi*age);
 pip(1,93+43*i-49*age,309-83*age-7*i,(.27+.2*amp)*amp,i%2?P:R,-.23+.52*age,amp)}
 if(k>.01){
   bot(u,v,r,k,()=>{path('M-101 -6H-64 M-120 10H-80 M-92 24H-68',null,M,4)},.8);
   plane(u,v,k,r);
   pip(1,u+31,v-54*k-13*tap(t,1,2.3),k*(1.11+.2*sin(8*t)),R,.19,1,F)
 }
 burst(t-2.24,320,211,.78,121,9);
 twinkle(91,197,.9*wink,t);
 grin(227,264,.72*tap(t,2.62,3.51),-.12)
}
const fn=[steal,wave,laugh,puzzle,peek,bye];
function draw(ctx,id,t){
 c=ctx;c.save();c.lineJoin='round';c.lineCap='round';c.fillStyle='#030207';c.fillRect(0,0,448,384);
 let d=scenes[id].duration; t=((t%d)+d)%d;
 glow(226,219,222,'#450599',.094);
 const intro=hold(t,0,.41,d-.45,d);
 for(let j=0;j<3;j++){
   let x=[44,373,56][j]+6*sin(2*t+j+id),y=[67,322,310][j]+7*cos(t*3+j*5);
   if((j==0&&id===3)||(j==1&&id===3)||(j==2&&id===2)||(id===4&&j===0))continue;
   pip([4,0,4][j],x,y,.21+.18*(1+sin(t*4+j*3))*.5,[P,'#ad58ff',M][j],sin(t*2)*.31,intro*.79)
 }
 fn[id](t);c.restore()
}

// Prologue. One original court-jester playing card, theatrical light and paper.
// Every coordinate is in the same 448 × 384 eye-screen space as the six acts.
const honey='#ffe39a',ice='#80ffe3';
function crown(t){
 const k=.55*sin(8*t);
 // Three silk points & moving bells. The card contains an emblem, not a portrait.
 path('M-24 3 Q-17 -39 2 -48 Q16 -56 24 -35 Q10 -41 8 -19 L15 2 Z',grad(-8,-41,7,2,'#ff84ba','#fa295f','#7d306e'),honey,1.3);
 path('M-23 -2 C-31 -20 -41 -24 -44 -10 C-45 -34 -13 -42 0 -5 Q13 -39 41 -32 43 -11 Q31 -24 24 2Z',
   grad(-40,-7,39,-7,'#7841de','#b579ff','#5d2db5','#1bb89e','#79ffb4'),honey,1.7);
 path('M-35 -28Q-18 -31 -10 -11L-26 -24Z','#ecd3ff');
 path('M14 -11 Q22 -27 34 -25 L24 -21Z','#e5ffac');
 path('M-27 -4Q0 -11 27 -4L26 5Q0 -1 -26 5Z',grad(0,-8,0,6,honey,'#ffaf4d','#ffeac1'),'#fffbe0',1.3);
 pip(0,0,-1,.37,'#ff3057',0,1,F);
 for(const [x,y] of [[-44,-10],[43,-11],[24,-35]]){
    bot(x,y,k,.91,()=>{path('M0 0V5',null,honey,1.4);oval(0,6,4.3,4.3,honey,'#5e215b',1);oval(-1,5,1.6,1.6,F)});
 }
}
function court(t){
 box(-57,-79,114,161,11,'#422457','#23082e',3);
 box(-57,-80,114,158,11,grad(-30,-80,37,77,'#fff9df','#fffbef','#e4ceff'),'#fffae3',2);
 box(-52,-75,104,148,8,grad(-30,-52,22,68,'#3d155f','#170634','#2b1158'),'#b567da',1.5);
 const foil=grad(-40,-63,43,51,'#fff4bb','#ce789b',honey,'#ff9e79');
 box(-48,-71,96,140,6,null,foil,1);
 for(const d of [0,pi]) bot(0,-1,d,1,()=>{
    path('M-44 -63H-35 M-37 -63V-55 Q-37 -49 -44 -53',null,honey,2.6);
    pip(0,-40,-45,.19,R);
    path('M-25 -64 H-9 L0 -68 L9 -64H35L42 -57 V-41',null,foil,1.2);
    pip(4,.1,-63,.23,ice);
 });
 crown(t);
 // Small laughing crescent stamped in gold foil.
 path('M-33 12 Q-25 6 -15 17 Q-24 12 -33 12 M13 17 Q22 5 32 11 Q25 12 13 17Z',F,honey,1.35);
 path('M-31 22 C-16 34 15 33 32 18 Q15 43 -3 43 Q-22 41 -31 22Z',grad(0,18,0,39,'#ff856b','#ff255c'),honey,1.2);
 path('M-22 28Q-2 36 22 25Q4 36 -6 35Q-20 33 -22 28Z',F);
 for(const i of [-1,1]){pip(0,i*23,19,.16,ice);pip(4,i*32,38,.20,honey)}
 pip(0,0,53,.24,ice);
 // A restrained diagonal pass of metallic light.
 const p=step(t,1.05,1.54);
 if(p>0&&p<1){
    c.save();c.beginPath();c.roundRect(-56,-79,112,156,10);c.clip();
    at(-100+208*p,0,.39,1,1,()=>{c.fillStyle=grad(-23,0,25,0,'#fffdf000','#fffdf067','#fffdf000');c.fillRect(-23,-107,48,214)});
    c.restore()
 }
}
function fanTrick(t){
 const come=back(step(t,.04,.70)),fan=back(step(t,.39,1.12))*(1-.29*ss(t,1.48,1.72));
 const spin=cos(pi*ss(t,.74,1.085)),pop=ss(t,1.71,2.34),dip=hold(t,1.40,1.70,1.74,2.03);
 const rise=key(t,0,461,.14,385,.45,160,.64,187,.86,181,1.35,169,1.70,200,1.99,119,2.34,-155);
 let bx=224+key(t,0,-150,.16,-39,.46,8,.91,-4,1.32,1,1.7,0),tilt=key(t,0,-1.6,.33,-.28,.63,.07,1.11,-.08,1.5,.042,1.71,.03,2.32,.54);
 if(t<=2.34){
  glow(224,rise,182,'#782bff',.46*come);
  for(const j of [-2,2,-1,1]){
    const sign=Math.sign(j),u=step(t,1.74-.045*abs(j),2.37-.04*abs(j)),f=1-(1-u)**2,
     ang=j*fan*.40+sign*f*(1.45+.22*abs(j)),sz=come*(1.02+.015*abs(j))*(1-.38*f);
    const dx=180*sin(j*fan*.389),dy=190*(1-cos(j*fan*.406));
    const x=224+dx+f*sign*(237-abs(j)*4),y=190+dy+f*(abs(j)===1?-136:80)+19*dip;
    const turn=j===-2||j===1?cos(pi*ss(t,.68+.05*j,1.08+.05*j)):1;
    if(come>.03)frameCard(x,y+(1-ss(t,.37,.65))*195,ang,sz,turn<0?'face':'back',j<0?3:1,Math.max(.035,abs(turn)),ss(t,.36,.62)*(1-ss(u,.80,1)));
  }
  const k=1.45*come*(1-.13*dip+.13*pop),flip=Math.max(.045,abs(spin)),sy=1-.98*ss(t,1.89,2.115);
  if(k>.01){
    if(spin>=0)frameCard(bx,rise,tilt,k,'back',0,flip);
    else at(bx,rise,tilt+.32*ss(t,1.74,2.15),k*flip,k*sy,()=>court(t),1-ss(t,1.98,2.115))
  }
 }
}

function stageLight(t){
 let shine=hold(t,0,.35,3.4,4.8),hush=hold(t,1.16,1.69,1.74,2.15);
 glow(224,202,246,'#4a1986',.44*shine);
 for(let side of [-1,1]){
  at(224+side*153,-10,side*(.47+.32*sin(3*t+side)),1,1,()=>{
   const shade=side<0?'#b357ff':'#4dffd3';
   path('M-7 0 L-69 380 H78 L7 0Z',grad(0,0,0,380,shade+'67',shade+'1a',shade+'00'));
   path('M-4 0 L-18 354 H0 L6 0Z',grad(0,0,0,355,shade+'55',shade+'00'));
  },shine*(1-.84*hush)*(.87-.65*ss(t,2,2.64)));
 }
 // Slightly tilted orbital trails, fading as the gaze settles.
 for(let d of [-1,1]){
   let s=step(t,.22,.97),flash=step(t,1.69,2.57),r=155*back(s)+105*flash;
   if(r>1)bot(224,209,d*.29,1,()=>{
    const l=d>0?ice:'#db93ff',a=(s*1.4+.14+flash)*pi+d*pi;
    c.save();c.scale(1,.52);
    for(let j=0;j<26;j++){
     c.beginPath();c.arc(0,0,r,a+j*.077,a+(j+1)*.077+.008);
     c.lineWidth=.2+.20*j;c.strokeStyle=l;c.stroke();
    }
    c.restore();
    twinkle(r*cos(a+2.00),r*.52*sin(a+2.00),.9,t);
   },.85*(tap(t,.22,1.21)+tap(t,1.68,2.57)));
 }
 const poof=step(t,1.78,2.46);
 if(poof>0&&poof<1){
   glow(224,186,194,'#a556ff',.85*sin(pi*poof));
   for(let j=0;j<24;j++){
     const ang=j*T/24+.06,rad=20+223*poof**1.5;
     const len=(75+39*sin(41*j))*sin(pi*poof);
     bot(224,182,ang,1,()=>{
       path('M0 0L-1 -3L1 0L-1 3Z','#8545ba');
       at(rad,0,.04,len/115,1,()=>path('M0 0L116 -5L125 2Z',j%3?'#875ae2':ice));
     },sin(pi*poof)*.73)
   }
 }
}
function streamers(t){
 let u=step(t,1.83,4.50);
 if(u===0||u===1)return;
 for(let j=0;j<44;j++){
   const a=j*2.399+.47,dir=cos(a)>0?1:-1,s=step(u,.045*(j%4),1);
   if(!s)continue;
   const z=1-(1-s)**5,x=224+cos(a)*(185+74*sin(j*71)**2)*z+14*s*sin(j+8*s),
         y=191+(sin(a)*179-42)*z+230*s*s-16*s*cos(j),k=(.4+.24*cos(j*173))*ss(s,0,.19);
   if(x>470||x<-22||y>408||y<-28)continue;
   const col=[ice,honey,'#ff597c','#af72ff'][j%4],op=(1-ss(s,.55,.98))*(1-.8*ss(s,.14,.35)*(1-ss(Math.abs(x-224),106,166)));
   if(j%5===0)pip(4,x,y,k,col,s*3,op);
   else at(x,y,a+dir*s*(8+j%6),(.15+abs(cos(s*15+j)))*k,k,()=>{
     path(j%3?'M-8 -12L7 -7L6 17L-7 11Z':'M-12 -22Q13 -18 1 -2T14 21L4 24Q-17 15 -6 -5T-12 -15Z',col)
   },op)
 }
}
function spotlight(t){
 const arrived=ss(t,1.88,2.34),lift=back(step(t,1.94,2.51)),release=ss(t,4.04,4.96);
 if(!arrived)return;
 const snicker=hold(t,2.36,2.91,3.94,4.49),wink=hold(t,3.23,3.42,3.56,3.83),
       look=hold(t,2.32,2.67,3.85,4.58),spring=tap(t,2.1,2.58),rock=sin(10*(t-2.2))*tap(t,2.15,3.45);
 let xx=224-6*look+4*rock,yy=194-35*lift+33*release-4*rock-11*spring;
 bot(xx,yy,-.092*look+.035*rock,1,()=>{
  const gaze=15+69*lift;
  const smileIn=back(step(t,2.39,2.96))*(1-ss(t,4.00,4.51));
  bot(-1,124-2*rock,-.047*look,1,()=>{
   if(smileIn>.001){
    glow(0,-1,127,'#b6154f',.18*smileIn);
    grin(0,0,1.40*smileIn,-.036);
   }
  });
  for(let i of [-1,1]){
    const l=i===-1,one=ss(t,l?1.89:2.01,l?2.20:2.33);
    bot(i*gaze,l?3*look:-5*look,0,.35+.65*one,()=>{
      eye(0,0,{side:-i,w:41,h:67,tilt:l?.09*look-.04:-.075*look,
        brow:l?.92*look:.37*look,mark:.4*look,joy:(l?.05:.38)*snicker+.32*wink,
        sly:(l?.91:.14)*snicker,close:(1-one)+(l?0:wink)});
    },one);
  }
 },arrived);
 const punch=hold(t,2.28,2.98,3.75,4.26);
 if(punch){
   for(let i of [-1,1]){
    twinkle(224+186*i,168+41*i+10*cos(4*t),1.04*punch,t,i<0?ice:honey);
    pip(0,224+145*i,299+i*23+9*sin(6*t+i),punch*.36,i<0?R:P,.3*i);
    bot(224+157*i,248-12*i,.26*i,punch*.77,()=>{
      at(0,0,0,i,1,()=>path('M-10 -8L-2 -21M4 -5L15 -14M14 7L27 4',null,i<0?'#ff667e':'#b37dff',5))
    });
   }
 }
 if(wink)twinkle(382,87,.83*wink,t,F);
}
function entrance(ctx,seconds){
 c=ctx;c.save();c.lineCap='round';c.lineJoin='round';c.fillStyle='#030207';c.fillRect(0,0,448,384);
 const t=cl(seconds/5)*5;
 glow(226,219,222,'#450599',.094);
 stageLight(t);
 if(t<.56){
   let q=(1-ss(t,.16,.56)),j=ss(t,0,.30);
   glow(224,192,90*q,'#8844f6',.67*q);
   pip(4,224,192,q*(.66+j*1.6),ice,j*.71);
   pip(4,224,192,q*(.44+j),F,-j*.45);
   for(const s of [-1,1])pip(0,224+s*(43+123*j),192,.28*q,honey,j*s);
 }
 streamers(t);burst(t-1.91,224,186,.62,226,16);spotlight(t);fanTrick(t);
 const scatter=hold(t,.05,.42,1.43,1.77);
 if(scatter)for(let j=0;j<6;j++){
   const x=[58,391,178,336,91,368][j],y=[118,76,34,335,306,291][j];
   twinkle(x,y+6*sin(5*t+j),(.47+.35*sin(3*t+j)**2)*scatter,t,[M,P,honey][j%3]);
 }
 c.restore()
}

return {draw,scenes,entrance,stage:ctx=>{c=ctx;return {cl,step,ss,hold,key,mix,back,tap,pip,box,at,bot,path,paint,grad,glow,oval,twinkle,burst,pair,eye,grin,frameCard,hat,plane}}}
})();
