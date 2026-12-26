// Original stage-trick icons. Local design area [-57,57] x [-61,61].
// Animated stems share their first & last pose and use the caller's stage envelope.
window.suitA=(()=>{
'use strict';
const labels={
 2:'蓝紫镜框里的星瞳眨眼',3:'两枚金属环扣紧，信号向外扩散',
 15:'镜球落下，舞步起拍',16:'彩色镜片追光，音符左右跳步',17:'舞曲定拍，镜球抬起',
 18:'金色萨克斯抬起喇叭口',19:'音键轮流亮起，音符从喇叭口跃出',20:'萨克斯尾音收住',
 21:'风扇转起，气流卷成小旋涡',23:'手柄摇杆摆动，彩色按键起落',32:'针织手套搓出暖星',
 33:'插头归位，电池点亮',34:'电量逐格充入，闪电跳动',35:'电量锁定，闪电收起',36:'满格电量弹出确认勾',
 38:'仪表指针回落，红区亮起',39:'菱形风筝随风扬起，尾结摇摆',
 44:'西瓜咬出牙印，果汁飞溅',45:'金边书页从右向左翻动，书签轻摆',
 47:'日光越过云层，晨鸟掠过',48:'午后柠檬冰茶，冰块浮动',49:'弯月下吊着轻晃的小星',
 51:'两只软爪托起跳动的爱心',52:'粉色情书掀开信封，心从封口探出来',
 55:'火箭加速，尾焰脉冲',56:'嫩叶舒展，水珠沿叶脉滑落',57:'轻羽在云朵上摇摆',
 64:'复古麦克风立起，音轨亮灯',65:'麦克风跟拍摇动，两侧音柱交替跳跃',66:'麦克风谢幕，最后一个音符飘远',
 67:'盾牌中的镜头左右巡查',68:'电话听筒弹起，两侧铃声扩开',
 70:'生日蛋糕上烛光跳动，糖珠闪亮',71:'玉兔捧着月饼赏月，流云掠过',
 72:'扳手与锤子交错敲出火花',73:'金边红灯笼摇摆，流苏追随',
 75:'三角警示牌亮起，侧面提示波纹扩散',76:'槌头落在木鱼上，金色声纹弹开'
};
let c;
const {sin,cos,PI,abs,max,min}=Math, TAU=PI*2;
const ink='#130e31',lav='#c9a0ff',purple='#8854eb',royal='#55319b',navy='#392868',
 mint='#79ffcf',cyan='#42d0eb',sea='#1784ae',yellow='#ffcd44',gold='#ec8420',white='#fff8e0',snow='#fff',
 red='#ff3762',ruby='#ac235e',rose='#ff839c',peach='#ffc4a7';
const cache=new Map();
function norm(x){return min(1,max(0,x))}
function smooth(a,b,x){const k=norm((x-a)/(b-a));return k*k*(3-2*k)}
function pulse(x){return (.5-.5*cos(TAU*x))}
function at(x,y,r,k,fn,h=k,opacity=1){
 if(abs(k*h)<.0001||opacity<=0)return;
 c.save();c.translate(x,y);c.rotate(r);c.scale(k,h);c.globalAlpha*=norm(opacity);fn();c.restore()
}
function paint(q,f,s,w=2){
 if(f){c.fillStyle=f;c.fill(q)}
 if(s&&w>0){c.strokeStyle=s;c.lineWidth=w;c.stroke(q)}
}
function path(d,f,s,w){
 let q=cache.get(d);if(!q){q=new Path2D(d);if(cache.size<1600)cache.set(d,q)}
 paint(q,f,s,w)
}
function line(d,s,w=2.6){path(d,null,s,w)}
function oval(x,y,w,h,f,s,l){
 if(w<=0||h<=0)return;
 const q=new Path2D();q.ellipse(x,y,w,h,0,0,TAU);paint(q,f,s,l)
}
function dot(x,y,r,f,s,l){oval(x,y,r,r,f,s,l)}
function round(x,y,w,h,r,f,s,l){
 const q=new Path2D();q.roundRect(x,y,w,h,r);paint(q,f,s,l)
}
function grad(y,Y,...colors){
 const g=c.createLinearGradient(0,y,0,Y);colors.forEach((s,i)=>g.addColorStop(i/(colors.length-1),s));return g
}
function beam(x,y,r,a,b,s,l=3){
 const q=new Path2D();q.arc(x,y,r,a,b);paint(q,null,s,l)
}
function shine(x,y,k,f=yellow,r=0){at(x,y,r,k,()=>{
 path('M0 -11Q1 -2 9 0Q1 2 0 11Q-1 2 -9 0Q-1 -2 0 -11Z',f);
 dot(0,0,1.9,white)
})}
function bolt(x,y,k,f=yellow){
 at(x,y,0,k,()=>{path('M4 -31L-19 3L-4 3L-10 30L20 -5L5 -5L14 -31Z',f,ink,4);line('M6 -25L-10 -1L-3 -1',white,2.5)})
}
function heart(x,y,k,r=0,f=red){
 at(x,y,r,k,()=>{
 path('M0 23C-7 15 -29 3 -24 -11C-20 -23 -8 -24 0 -14C8 -24 21 -23 24 -11C29 3 7 15 0 23Z',f,white,2.3);
 line('M-17 -7 Q-16 -14 -10 -14',peach,3.6)
 })
}
function note(x,y,k,r,f){
 at(x,y,r,k,()=>{line('M0 4V-15Q3 -10 11 -10',f,4.4);at(-4,5,-.35,1,()=>oval(0,0,7.5,5.3,f));dot(-7,4,1.35,white)})
}
function dots(x,y,n,gap,r,f,p){
 for(let j=0;j<n;j++)dot(x+j*gap,y,r,typeof f==='function'?f(j):f,p&&ink,p)
}
function glints(p){
 shine(-40,-35,.65+.41*sin(p),mint,.18);
 shine(41,34,.60+.37*cos(p),yellow,-.24);
}
function halo(p,x,y,n,r,col){
 for(let i=0;i<n;i++)at(x,y,TAU*i/n,.9,()=>{
  const k=2.2+4*pulse(p+i/n);
  round(-1.65,-r-k,3.3,k,1.6,col)
 })
}
function eyeCard(t,u){
 const p=TAU*u;
 const wink=pulse(u*3)**10;
 at(0,-1+2*sin(p*2),.055*sin(p),1,()=>{
  for(let i=0;i<4;i++)at(0,0,i*PI/2,1,()=>{
   line('M14 -42H27Q42 -42 42 -27V-14',i%2?purple:cyan,6);
   line('M21 -43H27Q40 -43 42 -32',i%2?lav:mint,2.2);
   dot(42,-6,2,i%2?mint:rose);
  });
  path('M-16 -13L-2 -39L14 -11ZM-14 15L-2 39L13 10Z',grad(-40,40,mint,sea,mint));
  at(0,0,0,1,()=>{
   path('M-37 0Q0 -46 37 0Q0 45 -37 0Z',white,lav,3);
   at(8*sin(p),0,0,1,()=>{dot(0,0,16,grad(-15,17,sea,cyan,mint),navy,2);dot(0,0,11,ink);shine(-3,-3,.88,white);dot(7,6,2.1,white)})
  },1-.95*wink);
  at(0,0,0,1,()=>line('M-34 0Q0 9 34 0',lav,4),1,wink);
 });
 shine(0,45,.85+.23*cos(p*4),rose);shine(0,-47,.7+.22*sin(p*5),yellow)
}
function connect(t,u){
 const p=u*TAU,q=pulse(u);
 at(0,6,-.66,1,()=>{
  const left=16+8*(1-q);
  for(let s of [-1,1]){
   const f=s<0?mint:yellow;
   round(s*left-23,-14,46,28,13,null,ink,12);
   round(s*left-23,-14,46,28,13,null,s<0?sea:gold,8.6);
   round(s*left-23,-16,46,28,13,null,f,6.7);
   at(s*left,0,0,s,()=>line('M3 -17H10Q20 -17 22 -9',white,2.1),1)
  }
  at(-left,0,0,1,()=>{line('M7 14H10Q21 14 23 4',ink,12);line('M7 14H10Q21 14 23 4',sea,9);line('M7 12H10Q21 12 23 2',mint,6)})
 });
 for(let i=0;i<3;i++){
   const n=.5+.4*cos(p-1.5*i);at(-17,-11,0,1,()=>beam(0,0,18+9*i,-PI*.96,-PI*.54,[purple,lav,mint][i],4.5),1,n)
 }
 shine(38,30,.54+q*.62);shine(24,43,.4+q*.23,lav)
}
function dance(id,t,u,k){
 const z=(t-1.28)/1.76,p=z*TAU;
 const b=.5+.5*sin(p*4);
 line('M0 -56V-22',lav,2.5);
 at(0,-2-10*(1-k)+2*sin(p*2),.12*sin(p*2),.86+.14*k,()=>{
  round(-7,-39,14,13,4,yellow,ink,2);
  dot(0,0,34,grad(-35,38,lav,royal,navy),mint,3);
  c.save();c.beginPath();c.arc(0,0,32,0,TAU);c.clip();
  for(let i=-3;i<=3;i++)for(let j=-5;j<5;j++){
    let q=(j+(z*4-Math.floor(z*4)))*10.9;
    const f=[mint,cyan,lav,rose,white,purple][(i+12+Math.floor((q+41)/11))%6];
    const x=q*(1-.024*i*i);
    at(x,i*9.5,.004*i*x,1,()=>round(-4.4,-3.8,8.8,7.7,1.6,f),1,.64+.35*cos(.07*q+p*2+i*.4));
  }
  c.restore();beam(0,0,30,-2.87,-2.12,white,2.9);shine(22,-21,.86+b*.40,white)
 });
 for(const s of [-1,1]){
   let a=(s<0?z:z+.5)*2;
   note(s*40,18+10*cos(TAU*a),.77+.13*sin(p*2),.24*s,s<0?yellow:mint);
   shine(s*42,-26+6*sin(TAU*a),.75+.23*sin(p*4),s<0?yellow:rose)
 }
 for(let i=-4;i<=4;i++){
  const h=2+8*k*pulse(z*4+i/4);
  round(i*7-2.5,51-h,5,h,2,i%2?mint:lav)
 }
}
function sax(id,t,u,k){
 const z=(t-1.68)/2.92,p=z*TAU,beat=pulse(z*5);
 at(-1,1+3*(1-k)-1.7*beat,-.08+.16*(1-k)+.044*sin(3*p),.96,()=>{
  // Cane reed, narrow crook, tapered lower bow and flared brass bell.
  const bend='M-31 -38Q-31 -49 -19 -47Q-7 -45 -10 -29L-19 16C-26 51 23 57 26 10';
  line(bend,ink,16);line(bend,gold,12);line(bend,yellow,8);
  line('M-25 -45Q-6 -52 -10 -29L-20 18Q-23 36 -6 41',white,2);
  path('M-39 -32L-32 -44L-25 -39L-30 -28Z',navy,white,1.6);line('M-38 -31L-31 -27',mint,2.6);
  path('M-18 -25L-5 -23L-11 21Q-13 36 1 36Q17 38 18 21L16 5L33 4L38 17Q37 49 3 51Q-36 50 -27 15Z',grad(-24,53,yellow,gold,'#fdc935',gold),ink,2.7);
  line('M-23 18Q-29 45 1 47Q28 49 32 22',yellow,4.5);
  line('M-18 24Q-18 45 10 42',white,3.2);
  line('M-3 -14L-10 24',ink,6);line('M-3 -14L-10 24',yellow,3.3);
  for(let i=0;i<5;i++){
   const y=-17+i*9.5,x=-12-i*1.75;
   const v=norm((cos(5*p-i*1.4)+.3)*.86)*k;
   at(x,y,.18,1,()=>{line('M-7 0H10',ink,3.3);dot(-4+v*2.2,0,4.5,navy,ink,1);dot(-4+v*2.2,-.8,3.3,v>.42?mint:white);dot(7,0,2.45,v>.72?rose:gold)})
  }
  at(23,0,-.36,1,()=>{
    path('M-17 -14Q-7 -5 -11 17L7 18Q6 0 17 -13Z',grad(-13,18,yellow,gold,yellow),ink,2.9);
    line('M-9 -10Q-4 0 -7 12',white,3.3);
    oval(0,-13,20,8,grad(-19,-7,ruby,ink),yellow,4);
    beam(0,-11,9,-2.76,-.51,gold,1.9);
    line('M-11 14L8 15',gold,3)
  })
 });
 const q=sin(3*p);
 note(22+7*q,-36-5*beat,.81+.17*k,.22+.17*q,mint);
 shine(40,-20,.51+.34*beat,white);shine(-38,23,.58+.26*sin(p*4),lav);
 if(id===18)shine(-38,-13,.85*(1-k),mint);
 if(id===20)shine(7,-28-12*u,.95*pulse(u),white)
}

function fan(t,u){
 const p=u*TAU;
 round(-22,37,44,11,5,royal,lav,2);round(-8,22,16,20,4,cyan,mint,2);
 dot(0,-5,37,grad(-41,31,royal,navy),mint,3);dot(0,-5,32,ink,sea,2);
 for(let i=0;i<3;i++)at(0,-5,i*TAU/3+p*3,1,()=>{
   path('M-4 -4Q-19 -26 1 -30Q18 -31 23 -15Q7 -19 5 -2Z',grad(-32,-3,mint,cyan,sea));
   line('M-8 -19Q-7 -29 5 -27',white,2.25)
 });
 dot(0,-5,9,navy,lav,2);dot(0,-5,5,mint);
 for(let s of [-1,1]){
  let q=sin(2*p*s);
  at(s*(37+q*2),4+4*q,0,s,()=>{
   line('M-11 19Q6 22 13 12Q17 2 8 2Q2 2 4 8',white,3.3);line('M-6 27Q5 30 12 25',cyan,3)
  },1,.78+.22*q)
 }
 shine(27,-35,.53+.25*cos(p*5),white)
}
function gamepad(t,u){
 const p=u*TAU;
 at(0,5*sin(p*2),.14*sin(p*3),.97,()=>{
  line('M-13 -16V-24Q-11 -34 0 -34Q13 -34 14 -43',lav,4);
  path('M-47 15L-40 -12Q-36 -30 -19 -27L-8 -23H8L20 -27Q37 -31 42 -10L48 17Q49 39 30 31L18 18L-17 17L-32 32Q-51 39 -47 15Z',grad(-30,37,white,lav,purple,royal),white,3);
  path('M-38 -4Q-36 -22 -23 -20L-6 -14H9L19 -21Q36 -24 38 -3L42 16Q42 29 34 22L22 10H-20L-35 23Q-44 26 -38 -4Z',grad(-23,23,royal,ink,navy));
  at(-23,-3,.2*sin(3*p),1,()=>{
    path('M-5 -13H5V-5H13V5H5V13H-5V5H-13V-5H-5Z',mint,sea,1.6);
    dot(-3*sin(p*3),-3*cos(p*3),4,white)
  });
  for(let j=0;j<4;j++){
    const v=pulse(4*u+j/4);
    dot(23+sin(j*PI/2)*9,-3+cos(j*PI/2)*9,4.8+v*.85,[mint,yellow,red,lav][j],v>.7?white:ink,2);
  }
  dots(-4,0,2,8,2,white);
  at(0,14,.3*sin(p*4),1,()=>round(-7,-3,14,6,3,rose,ink,1.5))
 });
 for(let s of [-1,1]){shine(38*s,-36,.65+.29*sin(p*3*s),s<0?yellow:mint);dot(s*21,-42,2.1,lav)}
}
function mitten(x,y,s,r,f){
 at(x,y,r,s,()=>{
  path('M-13 19L-19 -5Q-26 -28 -9 -35Q7 -40 12 -18L13 -7Q21 -17 27 -9Q34 3 13 22L-10 22Z',grad(-30,22,f,f,s<0?sea:ruby),white,2.8);
  line('M-16 -18Q-19 -27 -9 -30',white,3.3);
  path('M-16 -9L-8 -4L-3 -11L3 -6L10 -12L11 -4L4 1L-3 -4L-9 2L-15 -2Z',white);
  line('M17 -10Q10 -4 11 7',navy,2);
  round(-16,16,34,14,4,lav,white,2.4);
  for(let i=-1;i<=1;i++)line('M'+i*7+' 20v6',navy,2.8)
 },1)
}
function rub(t,u){
 const p=TAU*u,q=sin(6*p),h=abs(q);
 mitten(16,7+9*q,-1,-.27,mint);mitten(-17,7-9*q,1,.34,red);
 for(let i=-1;i<=1;i++)at(i*16,-41-4*sin(3*p+i*2),.16*sin(p*4+i),.99,()=>line('M0 6Q6 3 0 -2Q-5 -6 1 -10',i?yellow:rose,3.6));
 shine(38,-23,.4+.67*h,yellow);shine(-41,16,.4+.5*(1-h),white)
}
function battery(id,t,u,k){
 const z=(t-.36)/2.52;
 const full=id===36;
 const p=full?u*TAU:z*TAU;
 const b=full?1:id===33?smooth(0,.85,u)*.35:id===35?.35+.65*smooth(0,.58,u):.35+.65*pulse(u);
 round(-11,-48,22,12,4,lav,white,2.4);
 round(-31,-40,62,83,10,grad(-45,45,royal,navy,ink),white,4);
 round(-26,-35,52,73,6,ink,cyan,2);
 for(let i=0;i<5;i++){
  const y=23-13.5*i,rate=norm(b*5-i);
  round(-21,y,42,10,2.5,navy);
  if(rate>0)at(-21,y,0,rate,()=>{round(0,0,42,10,2.5,grad(0,10,mint,cyan));line('M4 2H36',white,1.4)},1)
 }
 if(!full){
   const a=id===35?1-smooth(.2,1,u):1;
   bolt(1,-3+2*sin(p*2),(.90+.09*cos(p*3))*a,grad(-26,21,white,yellow,gold));
   const q=pulse(z*2);
   at(32+(id===33?(1-k)*8:0),30-10*q,PI*.19,.85,()=>{
    line('M0 9Q-3 25 -26 23',mint,4);line('M-6 -7V-20M6 -7V-20',white,5);
    path('M-12 -10H12V-1Q12 11 0 11Q-13 11 -12 -10Z',grad(-10,11,lav,purple),white,2.6)
   })
 }else{
   const pop=.94+.14*pulse(u*2);
   at(21,24,-.16*(1-pop),pop,()=>{
    dot(0,0,23,grad(-21,22,white,yellow,gold),ink,3);line('M-11 -1L-3 8L13 -10',ink,6)
   });
   glints(p*3)
 }
 shine(-42,-20+11*sin(p*2),.56+.40*cos(p*3),full?yellow:mint);
 shine(42,-29+4*sin(p*2),.62+.24*sin(p*2),full?mint:lav)
}
function meter(t,u){
 const p=u*TAU;
 at(0,11,0,1,()=>{
  beam(0,0,42,.82*PI,2.18*PI,white,4.5);beam(0,0,35,.83*PI,1.75*PI,cyan,5);beam(0,0,35,1.81*PI,2.16*PI,red,7.2);
  for(let j=0;j<13;j++)at(0,0,(-.67+.111*j)*PI,1,()=>line(j%3?'M0 -29V-26':'M0 -30V-22',j>8?rose:mint,j%3?2.3:3.7));
  at(0,0,.82+.51*sin(2*p)+.08*sin(6*p),1,()=>{
   path('M0 -33L5 0L3 10H-3L-5 0Z',red,white,2);
   dot(0,0,8,grad(-8,8,white,lav),ink,2.3);dot(0,0,3,navy)
  });
  round(-25,24,50,12,5,ruby,red,2);
  for(let j=0;j<6;j++)round(-21+j*7,27,5,6,1,cos(3*p-.9*j)>.1?white:rose)
 });
 at(0,-36,0,.95+.09*sin(p*5),()=>{
  path('M-18 9L-3 -18Q0 -22 3 -18L18 9Q20 13 15 13H-15Q-20 13 -18 9Z',red,white,2.6);
  line('M0 -9V0',white,4.1);dot(0,6.5,2.1,white)
 })
}
function kite(t,u){
 const p=TAU*u;
 const dx=8*sin(2*p),dy=5*cos(p*3);
 const q=new Path2D();q.moveTo(0,-8);q.bezierCurveTo(-18,27,-10*dx,30,-39,45);
 q.bezierCurveTo(-24,26,dx,41,-9,55);paint(q,null,lav,1.9);
 at(dx,dy-14,.20*sin(p*2)+.17,.95,()=>{
  path('M0 -34L34 -8L0 35L-34 -8Z',grad(-32,30,rose,ruby),white,3.5);
  path('M0 -34L0 -8L34 -8ZM-34 -8H0V35Z',grad(-41,25,mint,cyan,sea));
  line('M-34 -8Q0 -18 34 -8M0 -34V35',yellow,3);
  dot(0,-13,5.5,purple,white,2);
  for(let j=0;j<2;j++){
   const len=j?29:11;
   const x=sin(3*p+j*.7)*len*.52;
   if(j===0)line('M0 34Q'+x+' 50 '+2*x+' 64',mint,1.9);
   at(x,34+len,.26*sin(p*3+j),.93-.15*j,()=>path('M-11 -6L0 0L10 -6V6L0 0L-11 6Z',j?yellow:rose,white,1.8))
  }
 });
 shine(-40,-5,.6+.23*sin(3*p),mint);
 line('M22 35H39Q48 35 46 26Q44 21 39 25M31 42H43',mint,2.9)
}
function fruit(t,u){
 const p=u*TAU,bite=norm((u-.18)*9)*(1-smooth(.83,.93,u)),bite2=smooth(.49,.57,u)*(1-smooth(.8,.93,u));
 at(0,4+4*sin(p*3),-.21+.14*sin(p*2),.96,()=>{
  c.save();
  const q=new Path2D('M-47 -15H47C45 59 -45 59 -47 -15Z');
  c.clip(q);
  path('M-49 -15H49V45H-49Z',grad(-14,39,white,mint,'#03ad80'));
  path('M-48 -15Q-39 78 62 2L54 51H-55Z',sea);
  path('M-42 -16Q-39 33 2 33Q42 30 42 -16Z',white);
  path('M-38 -16Q-38 27 1 28Q37 25 38 -16Z',grad(-18,27,rose,red,ruby));
  for(let j=0;j<7;j++)at((j%4)*16-24+8*Math.floor(j/4),j>3?10:-4,-.5+j*.17,.85,()=>path('M0 -6Q-7 5 0 5Q7 5 0 -6Z',ink));
  c.restore();
  line('M-47 -15H47C45 59 -45 59 -47 -15Z',white,3);
  for(let j=0;j<2;j++){
   const a=j?bite2:bite;
   at(j?-13:18,-17,0,a,()=>{
    path('M-19 -6Q-16 7 -8 8Q-4 17 4 12Q15 13 17 0L18 -6Z','#20103f');
    line('M-18 2Q-15 8 -8 8Q-4 17 4 12Q15 13 17 2',white,2.3)
   });
   const v=norm((u-.18-.3*j)*4);
   for(let l=-1;l<=1;l++)at((j?-13:18)+l*(7+10*v),-17-18*v-6*sin(PI*v),.4*l,pulse(v),()=>oval(0,0,3,5,l?rose:yellow))
  }
 });
 glints(p*3)
}
function book(t,u){
 const p=u*TAU;
 at(0,3+3*sin(p*2),.045*sin(p),1,()=>{
  at(28,31,.15*sin(p*3),1,()=>path('M-6 -7H6V20L0 14L-6 20Z',red,white,1.5));
  for(let s of [-1,1])at(0,0,0,s,()=>{
   path('M0 -19Q14 -32 46 -26V32Q14 27 0 38Z',purple,lav,3);
   path('M1 -23Q19 -34 43 -31V26Q21 22 1 32Z',grad(-32,32,white,'#ffdfbc',lav),yellow,2);
   path('M2 -25Q21 -39 38 -35V19Q24 15 2 28Z',white,peach,2);
   if(s===-1)at(20,-12,.05,.5,()=>path('M0 -24L17 0L0 23L-17 0Z',red));
   for(let j=0;j<4;j++)if(s>0||j>1)at(0,-26+j*10,0,1,()=>line('M9 5Q19 0 31 1',s<0?ruby:purple,2.7));
   line('M8 15Q16 10 29 10',navy,2.4)
  },1);
  const v=(u*2)%1;
  at(0,0,0,cos(PI*v),()=>{
   path('M1 -23Q20 -38 40 -32V22Q18 18 1 29Z',grad(-35,26,white,'#e2cffb'),white,2.6);
   for(let j=0;j<4;j++)at(0,-23+j*10,0,1,()=>line('M8 2Q20 -4 32 -1',purple,2.5));
  },1+sin(v*PI)*.35,sin(v*PI)**.5);
  path('M-3 -23H3V31L0 36L-3 31Z',gold)
 });
 shine(38,-40,.7+.27*sin(p*3),mint);shine(-34,-42,.61+.28*sin(p*3),yellow)
}

function cloud(x,y,k,f=white){
 at(x,y,0,k,()=>{
  path('M-26 11C-43 9 -36 -12 -21 -7Q-9 -33 11 -11Q23 -15 25 -4C42 -3 38 12 26 11Z',f,lav,2.3);
  path('M-28 5Q-13 11 0 5Q17 11 30 4Q30 10 25 10H-26Z',lav);
  line('M-15 -6Q-11 -14 -3 -13',snow,3)
 })
}
function sun(x,y,k,u){
 at(x,y,0,k,()=>{
  halo(u*2,0,0,12,31,yellow);
  dot(0,0,24,grad(-22,23,'#fff6a3',yellow,'#ff643a'),white,2.6);
  beam(0,0,17,-2.96,-1.88,white,3)
 })
}
function morning(t,u){
 const p=TAU*u;
 sun(0,3-15*pulse(u),1,u);
 cloud(-18-7*cos(p),13, .78,'#92def9');cloud(15+5*sin(p),19,.95);
 for(let j=0;j<3;j++){
  const h=5*sin(p*2+j);
  at(h,35+7*j,0,1,()=>round(-27+j*7,-1,54-14*j,3,1.5,j%2?rose:yellow))
 }
 for(let j=0;j<2;j++)at(-34+21*j+9*sin(p),-30-10*j+3*sin(2*p+j),-.23,.65,()=>{
   line('M-13 0Q-6 -4 0 5Q3 -6 12 -5',ink,6);line('M-13 0Q-6 -4 0 5Q3 -6 12 -5',mint,2.8)
 })
}
function lemon(){
 dot(0,0,17,white,yellow,2);
 for(let i=0;i<8;i++)at(0,0,TAU*i/8,1,()=>path('M-5 -13Q0 -15 5 -13L0 -1Z',i%2?yellow:'#ffa635'));
 dot(0,0,2.5,white)
}
function tea(t,u){
 const p=TAU*u;
 sun(20,-22,.88,u);
 at(-5,4,.04*sin(p*3),1,()=>{
  at(-8,1,-.32+.07*sin(p*2),1,()=>{
   line('M0 18V-48H-17',mint,7.5);line('M-2 -4V-50H-15',white,1.8)
  });
  path('M-30 -22H31L21 41Q0 47 -20 41Z','#d1fcff8c',white,3.1);
  path('M-25 -10Q-6 -6 25 -11L18 37Q6 43 -17 37Z',grad(-10,39,yellow,'#ff9435',red));
  oval(0,-10,25,6,'#ffda61',white,2.5);
  for(let i=0;i<3;i++)at(-12+13*i,-10+4*sin(p*2+i),sin(p+i),1,()=>round(-6,-6,12,12,2,mint,white,2));
  for(let i=0;i<4;i++)dot(-9+i*6,31-24*((i*.23+u*2)%1),1.1+i*.3,white);
  line('M-23 -13L-17 22M-31 -23H32',white,3);
  at(20,-14+2*sin(p*3),p,1,lemon)
 });
 shine(-41,0,.7+.31*sin(p*3),yellow);shine(36,24,.75+.28*cos(p*2),mint)
}
function crescent(){
 path('M-3 -37C-24 -7 -7 20 30 15Q19 41 -11 33C-46 22 -49 -27 -3 -37Z',grad(-36,34,white,yellow,gold),white,3.1);
 line('M-18 -24Q-39 -9 -25 16',white,3.3);
}
function moon(t,u){
 const p=TAU*u;
 at(0,-7,.16*sin(p),1.08,()=>{
  crescent();at(20,21,.40*sin(p*2),1,()=>{
   line('M0 0V15',peach,2.5);shine(0,19,1.05,mint)
  })
 });
 for(let j=0;j<3;j++)shine(12+j*14,-14-19*(j%2)+5*sin(p*2+j),.68+.25*sin(p*3+j),j===1?yellow:lav);
 cloud(-15+7*sin(p),32,.83,white)
}
function paws(t,u){
 const p=u*TAU,h=pulse(3*u);
 heart(0,-10-7*h,1.46+h*.18,.08*sin(p*3),grad(-20,21,rose,red,ruby));
 for(let s of [-1,1])at((31+3*cos(p*3))*s,26+3*sin(p*3*s),.28*s,s,()=>{
  path('M-19 6C-25 -6 -18 -15 -12 -13Q-7 -25 2 -16Q15 -21 15 -8Q24 -5 16 9L16 20H-12Z',grad(-14,18,white,'#ffe6dd',lav),white,2.6);
  path('M-9 5Q-2 -7 7 2C17 12 9 15 3 12C-9 16 -14 13 -9 5Z',rose);
  for(let j=0;j<3;j++)dot(-12+11*j,j===1?-10:-7,3.55,rose)
 },1);
 shine(39,-31,.55+.38*h,mint);shine(-39,-37,.88-.3*h,yellow)
}
function envelope(t,u){
 const p=TAU*u,h=pulse(u*2);
 at(0,8+3*sin(p),-.08+.1*sin(2*p),.98,()=>{
  round(-41,-15,82,53,6,ruby,white,2.7);
  path('M-40 -13L-7 -44Q0 -50 7 -44L40 -13Z',grad(-46,-9,lav,purple),white,2.5);
  heart(0,-10-16*h,.96+h*.16,.1*sin(p*2),red);
  path('M-40 -14L0 13L40 -14V33Q40 38 34 38H-34Q-40 38 -40 33Z',grad(-11,36,'#fffce1',peach,rose),white,2.4);
  path('M-38 36L-3 8Q0 6 4 8L38 36Z',grad(9,36,white,peach),rose,2.5);
  dot(0,10,9,yellow,white,2);shine(0,10,.66,ruby)
 });
 for(let s of [-1,1])at(40*s,-25-10*h,.2*s,s,()=>line('M-5 3L-6 -8M2 7L8 -3',s<0?mint:yellow,3.4),1)
}
function rocket(t,u){
 const p=TAU*u;
 for(let j=0;j<6;j++){
  const q=(j*.1+u*4)%1,x=(j%2?1:-1)*(21+j*3);
  at(x,90*q-44,-.23,.8,()=>line('M0 -9L-4 4',j%2?lav:gold,3.6),1,sin(PI*q))
 }
 at(1+3*cos(p*2),-3+3*sin(p*4),.64+.09*cos(p*2),.95,()=>{
  at(0,22,0,.8,()=>{
   path('M-15 0Q-14 18 0 38Q15 18 15 0Z',grad(0,35,yellow,gold,red),rose,2);
   path('M-7 0L0 27L7 1Z',white)
  },.73+.22*cos(9*p));
  path('M-10 -8Q-34 2 -28 29L-13 20H13L28 29Q34 2 10 -8Z',grad(-10,30,red,ruby),white,2.6);
  path('M-12 21C-24 -11 -13 -36 0 -47C15 -37 23 -7 13 21Z',grad(-35,21,white,lav,purple),white,3);
  path('M-13 -29Q-9 -39 0 -47Q9 -39 13 -29Q0 -23 -13 -29Z',red,white,2);
  dot(0,-8,10,grad(-18,0,mint,sea),ink,3.8);dot(-3,-11,3.2,white);
  round(-14,15,28,8,3,navy,yellow,2.5)
 });
 shine(-32,-29,.8+.23*cos(p*3),mint)
}
function leaf(t,u){
 const p=TAU*u;
 at(-1,-3,.11*cos(p),.96+.04*sin(2*p),()=>{
  path('M-27 23C-51 -17 -6 -37 31 -45Q49 25 -11 29Z',grad(-44,28,'#ceff4d','#52ed8e',sea),white,3);
  path('M-25 25L22 -30Q30 20 -25 25Z','#1fa97d');
  line('M-40 37Q-6 7 24 -34M-6 1L-10 -16M4 -12L15 -14M-20 17L4 13',white,3.4);
  const v=pulse(u);
  at(34-v*7,17+20*v,.11*sin(p*2),1,()=>{
   path('M0 -14C-2 -6 -13 1 -9 8Q0 19 9 8C12 2 4 -8 0 -14Z',grad(-14,12,mint,cyan,sea),white,2.4);
   line('M-4 2L-3 6',white,2)
  })
 });
 shine(-33,-32,.85+.26*cos(p*2),yellow);
 for(let j=0;j<2;j++)at(-6,38+j*8,0,1,()=>line('M-11 1L11 -1',mint,j?2.3:3.6))
}
function feather(t,u){
 const p=TAU*u;
 cloud(-1+6*cos(p),27,1.18,'#d2f7ff');
 at(2+4*sin(2*p),-9+7*sin(p*2),.18*sin(p*2),1,()=>{
  path('M-27 21Q-36 -25 -1 -28L-9 -19L1 -25Q21 -36 32 -36Q39 -18 29 -7L18 -4L28 -2Q18 16 -1 15L6 8L-6 17Z',grad(-37,15,white,mint,cyan),white,2.9);
  path('M-24 18L31 -34L10 -10L22 -12L2 -1L12 -3Q0 7 -24 18Z',lav);
  line('M-32 25Q-15 2 24 -28',white,3.9);
  line('M-20 4L-15 -7M-5 -5L-2 -16',sea,2.4)
 });
 shine(-37,-21,.7+.3*sin(p*2),yellow);shine(40,6,.63+.2*cos(p*3),lav);
 line('M-18 47H15',lav,3.5)
}
function microphone(id,t,u,k){
 const z=(t-.88)/2.04,p=TAU*z,b=pulse(4*z);
 for(let s of [-1,1])for(let j=0;j<3;j++){
   const h=3+(7+16*pulse(z*4+j*.22+.18*s))*k*(1-.15*j);
   round(s*(34+7*j)-2.3,-2-h,4.6,h*2,2.3,[mint,rose,yellow][j])
 }
 round(-24,40,48,10,5,purple,white,3);round(-7,6,14,36,4,grad(6,42,white,lav,purple),lav,2.5);
 at(0,-9,.31*(1-k)+.09*sin(3*p),.99,()=>{
   path('M-27 0V6C-27 41 27 41 27 6V0',null,lav,5);
   round(-20,-35,40,58,17,grad(-37,22,white,yellow,gold,peach),white,2.8);
   for(let j=0;j<4;j++){
    const w=j===0?25:31;
    round(-w/2,-25+9*j,w,5.7,2.9,navy);round(-w/2+1,-25+9*j,w*(.22+.57*pulse(z*4+j*.16)),2.65,1.5,sea)
   }
   round(-3,-30,6,43,3,white);
   for(let s of [-1,1])dot(26*s,3,5,rose,white,2)
 });
 note(34,-35-4*b,.72+.14*k,.16,mint);shine(-37,-36,.7+b*.34,yellow);
 if(id===66)note(-29,-39-7*u,pulse(u)*.80,-.24,rose)
}

function watch(t,u){
 const p=u*TAU;
 path('M0 -46L40 -30L37 8Q33 33 0 48Q-33 33 -37 8L-40 -30Z',grad(-45,48,lav,purple,navy),mint,3.5);
 path('M0 -37L33 -24L31 5Q27 27 0 40Q-27 27 -31 5L-33 -24Z',ink,lav,2);
 at(0,-2,0,1,()=>{
   path('M-29 0Q-3 -37 29 0Q-3 37 -29 0Z',white,mint,3);
   at(9*sin(p*2),0,0,1,()=>{
     dot(0,0,14,grad(-12,13,cyan,sea,lav),navy,2);dot(0,0,9,ink);shine(-2,-3,.63,mint);dot(4,4,2,white)
   });
   const v=sin(p*3);
   line('M-27 '+v*14+'H27',rose,2);dot(27,v*14,2.6,white)
 });
 for(let s of [-1,1])at(s*47,-10,0,s,()=>line('M0 -10V9M5 -4V4',yellow,3.5),.9,.66+.3*cos(p*4));
 dots(-7,26,3,7,1.9,i=>sin(p*3-i)>0?mint:purple)
}
function ringer(t,u){
 const p=u*TAU,tremolo=sin(p*4)*sin(p*12);
 at(-6,5+3*tremolo,.1+.13*tremolo,.99,()=>{
  path('M-33 -38Q-27 -42 -21 -35L-10 -17Q-7 -11 -14 -8L-20 -6Q-20 5 4 19L8 11Q11 5 18 8L37 17Q43 20 39 27L34 34Q30 41 19 40Q-39 23 -42 -24Q-40 -34 -33 -38Z',grad(-40,37,mint,'#17e59a',sea),white,3.2);
  path('M-38 -27Q-38 10 11 33Q-26 25 -38 -12Z',sea);
  line('M-27 -29L-20 -17M18 16L32 22',white,4);
  line('M-31 -11Q-25 4 -16 11',mint,3.2)
 });
 for(let j=0;j<3;j++)at(3,-2,0,1,()=>beam(0,0,19+j*10,-1.41,-.17,j===1?yellow:rose,5),1,.74+.26*cos(p*4-j*1.4));
 shine(-39,30,.76+.31*cos(4*p),lav)
}
function cake(t,u){
 const p=u*TAU;
 oval(0,35,46,10,lav,white,2.4);
 round(-36,-6,72,41,8,grad(-12,29,rose,red,ruby),white,2.3);
 line('M-34 21H34',yellow,4.4);
 for(let j=0;j<3;j++){
  const x=j*21-21,h=j===1?8:0;
  round(x-4,-24-h,8,26+h,2,j===1?yellow:mint,white,2);
  for(let i=0;i<2;i++)at(x,-11-7*i-h,0,1,()=>line('M-3 3L3 -1',j===1?red:purple,2.8));
  at(x,-32-h,.24*sin(5*p+j),1,()=>{
   path('M0 -13Q10 -2 5 4Q0 9 -5 4Q-9 -3 0 -13Z',grad(-12,5,red,yellow),yellow,1.8);dot(0,1,2.7,white)
  },.83+.18*sin(p*6+j))
 }
 path('M-38 -3Q-38 -10 -32 -10H33Q39 -10 39 -3V8Q34 19 27 8Q19 -1 14 8Q10 20 3 8Q-3 -2 -9 8Q-13 18 -20 8Q-27 -2 -30 6Q-38 16 -38 5Z',white,peach,2);
 dots(-28,-3,8,8,2.3,j=>[red,purple,sea,gold][(j+Math.floor(u*4))%4]);
 shine(37,-29,.6+.37*sin(3*p),mint);
 shine(-38,-25,.6+.37*cos(3*p),yellow)
}
function rabbit(t,u){
 const p=u*TAU;
 dot(1,-3,41,grad(-43,39,white,yellow,'#ff8c24'),gold,3);
 dot(21,-23,9,'#fdbd45');dot(30,-12,3,peach);
 cloud(22+9*sin(p*2),-10,.56,'#d7b2ff');
 at(-11,13+3*sin(4*p),-.05,.98,()=>{
   for(let s of [-1,1])at(s*7,-22,s*.30+.12*sin(4*p),1,()=>{oval(0,-11,7,21,white,navy,2.5);oval(0,-11,3,14,rose)});
   oval(0,12,21,17,white,navy,2.5);
   oval(0,-9,22,18,white,navy,2.5);
   for(let s of [-1,1]){dot(s*10,-10,3,navy);oval(s*15,-4,3.5,2,rose)}
   line('M-3 -7L0 -5L3 -7',ruby,2);
   at(10,15-.8*sin(4*p),.04*sin(4*p),1,()=>{
    for(let i=0;i<10;i++)dot(12*sin(TAU*i/10),12*cos(TAU*i/10),5,gold,navy,1.8);
    dot(0,0,13,gold,yellow,2);dot(0,0,9,ruby,yellow,2);shine(0,0,.82,yellow)
   });
   for(let s of [-1,1])oval(10+s*15,13,5.5,6,white,navy,1.8)
 });
 cloud(25-8*sin(p),33,.62,lav);
 shine(40,-31,.6+.31*sin(p*6),mint);shine(-40,24,.51+.24*cos(p*4),yellow)
}
function labor(t,u){
 const p=u*TAU,hit=pulse(4*u)**4;
 at(0,1,.79-.06*hit,.97,()=>{
  path('M-17 -45L-8 -35L2 -38L6 -47Q26 -40 13 -24L6 -15L10 30Q9 47 -5 44Q-13 42 -10 32L-7 -16Q-29 -28 -17 -45Z',grad(-50,47,mint,sea,lav),white,3);
  dot(0,33,4,navy);line('M-12 -30L-4 -24',white,3)
 });
 at(0,4,-.92+.33*hit,.99,()=>{
  round(-6,-31,12,76,4,grad(-30,45,gold,yellow,red),ink,3);
  path('M-22 -42H6Q21 -40 25 -22Q14 -31 6 -25H-23V-42Z',grad(-42,-24,white,lav,purple),white,2.6);
  round(-25,-44,10,21,2,lav,white,2);
  round(-8,11,16,35,5,red,white,2.7);
  for(let j=0;j<3;j++)at(0,17+j*8,0,1,()=>line('M-4 1L4 -1',ruby,3))
 });
 shine(3,-39,.65+.46*hit,yellow);
 for(let s of [-1,1])shine(42*s,7,.48+.39*hit,rose)
}
function lantern(t,u){
 const p=u*TAU;
 line('M0 -55V-37',yellow,3.6);
 at(0,-45,.13*sin(p*2),1,()=>{
  round(-16,3,32,14,4,gold,yellow,2.7);
  oval(0,36,37,29,grad(6,68,rose,red,'#c4083b'),yellow,3);
  for(let s of [-1,1])at(0,0,0,s,()=>{
   line('M7 9C29 15 29 58 7 64',gold,3.3);
   line('M16 21Q22 32 17 50',peach,2.3)
  },1);
  path('M0 15L16 36L0 56L-16 36Z',ruby,yellow,2.8);
  shine(0,36,1.13+.21*cos(4*p),yellow);
  round(-15,60,30,10,3,grad(60,70,yellow,gold),white,2);
  at(0,70,.23*sin(p*2-.81),1,()=>{
   line('M0 0V16',yellow,2);dot(0,9,5,mint);path('M0 11L-8 28H8Z',red,yellow,1.8);line('M0 16V26',peach,1.9)
  })
 });
 shine(41,-36,.6+.35*sin(3*p),mint);shine(-43,12,.5+.31*cos(p*5),yellow)
}
function warning(t,u){
 const p=u*TAU,b=pulse(3*u);
 at(0,6,0,.93+.06*b,()=>{
   path('M-44 22L-7 -42Q0 -52 7 -42L44 22Q50 34 37 34H-37Q-50 34 -44 22Z',grad(-43,34,rose,red,ruby),white,3);
   path('M-33 23L0 -34L33 23Z',ink,yellow,2);
   path('M-4 -15Q0 -20 4 -15L3 4Q0 9 -3 4Z',white);
   dot(0,14,4.25,white)
 });
 for(let s of [-1,1])at(35*s,-19,0,s,()=>{
   line('M-6 -12L4 -26M4 -4L16 -11',b>.43?yellow:rose,4.5)
 },1,.66+.34*b);
 dots(-15,50,5,7.5,2.3,i=>sin(p*3-i)>0?mint:red)
}
function fish(t,u){
 const p=TAU*u,hit=pulse(u)**6;
 at(-5,16+3*hit,.04*sin(p),1,()=>{
  path('M-36 16C-51 -22 -19 -42 13 -35Q45 -29 44 1L30 3Q28 25 6 30Q-23 34 -36 16Z',grad(-37,31,peach,'#ff922e','#813347'),white,2.9);
  path('M-25 4C-24 -19 9 -22 16 -1Q13 24 -14 17C-23 12 -10 -4 -3 4L-6 8Q-3 13 3 5Q8 -5 -4 -6Q-22 -6 -12 11Q-6 20 8 12L5 23Q-19 26 -25 4Z',ruby);
  line('M39 -2Q18 0 8 18',ink,5);line('M-28 -15Q-23 -29 -10 -27',white,3.7);
  dot(25,-13,5,ink);dot(26,-14,1.8,white);
  oval(-10,30,30,5,navy,lav,2)
 },1-.13*hit);
 at(36,-37,.20-.63*pulse(u),1,()=>{
  line('M8 -4L-33 1',gold,7.6);line('M8 -6L-33 -1',white,2);
  oval(-37,1,10,12,grad(-10,13,yellow,gold,ruby),white,2.2)
 });
 for(let j=0;j<2;j++)beam(-12,-19,23+8*j,PI*.96,PI*1.25,j?yellow:mint,2+hit*2);
 shine(28,-13,hit*.90,mint)
}

function draw(ctx,id,t=0,u=0,k=1){
 c=ctx;c.save();c.lineCap='round';c.lineJoin='round';
 try{
  if(id===2)eyeCard(t,u);
  else if(id===3)connect(t,u);
  else if(id>=15&&id<=17)dance(id,t,u,k);
  else if(id>=18&&id<=20)sax(id,t,u,k);
  else if(id===21)fan(t,u);
  else if(id===23)gamepad(t,u);
  else if(id===32)rub(t,u);
  else if(id>=33&&id<=36)battery(id,t,u,k);
  else if(id===38)meter(t,u);
  else if(id===39)kite(t,u);
  else if(id===44)fruit(t,u);
  else if(id===45)book(t,u);
  else if(id===47)morning(t,u);
  else if(id===48)tea(t,u);
  else if(id===49)moon(t,u);
  else if(id===51)paws(t,u);
  else if(id===52)envelope(t,u);
  else if(id===55)rocket(t,u);
  else if(id===56)leaf(t,u);
  else if(id===57)feather(t,u);
  else if(id>=64&&id<=66)microphone(id,t,u,k);
  else if(id===67)watch(t,u);
  else if(id===68)ringer(t,u);
  else if(id===70)cake(t,u);
  else if(id===71)rabbit(t,u);
  else if(id===72)labor(t,u);
  else if(id===73)lantern(t,u);
  else if(id===75)warning(t,u);
  else if(id===76)fish(t,u);
  else throw Error('Unknown stage card '+id);
 }finally{c.restore()}
}
return {labels,draw}
})();
