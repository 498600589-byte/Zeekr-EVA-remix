'use strict';
/* Original magic theatre on a 448 x 384 eye display.
   Group starts and ends converge to the actual loop pose, including card yaw. */
window.jesterFrames=(()=>{
const {sin,cos,PI,abs,min,max}=Math,TAU=2*PI;
const P='#b57fff',M='#85ffbf',F='#fffbeb',R='#ff5175',A='#ffda80',T='#68eaff',I='#20103f';
const suites=[[15,16,17],[18,19,20],[33,34,35],[64,65,66],[82,83,84],[85,86,87],[88,89,90],[91,92,93],[111,112,113],[114,115,116]];
// direction of the main prop, mood, signature gesture, stage accent and opening angle.
const plan={
 2:[0,'blink','edge',T,.08],3:[1,'wait','link',M,-.06],
 15:[0,'groove','wave',P,-.12],18:[-1,'jazz','solo',A,.08],
 21:[1,'cool','wind',T,-.055],23:[0,'sly','game',P,.12],
 32:[0,'warm','rub',A,.05],33:[1,'bright','volt',M,-.09],
 36:[0,'proud','done',M,.08],38:[0,'alert','warn',R,.00],
 39:[-1,'up','wind',T,.17],44:[1,'hungry','taste',R,-.09],
 45:[0,'read','book',A,-.045],47:[-1,'hello','wave',A,.09],
 48:[1,'bright','noon',M,-.14],49:[-1,'nap','moon',P,.09],
 51:[0,'love','hearts',R,-.09],52:[0,'shy','peek',P,.04],
 55:[1,'alert','speed',R,-.14],56:[-1,'calm','leaves',M,.09],
 57:[0,'cool','wind',T,.04],64:[1,'sing','solo',R,-.12],
 67:[0,'alert','scan',P,0],68:[-1,'wait','ring',M,.11],
 70:[0,'love','party',R,.06],71:[-1,'up','moon',A,.11],
 72:[1,'proud','wave',P,-.13],73:[0,'hello','party',R,0],
 75:[0,'shock','warn',R,0],76:[1,'calm','strike',A,-.05],
 77:[1,'up','hold',T,-.08],78:[-1,'bright','stars',A,.15],
 79:[0,'wonder','rainbow',P,.05],80:[-1,'wonder','hold',P,.09],
 81:[1,'sly','spark',A,-.1],82:[0,'up','points',A,.02],
 85:[-1,'jazz','chain','#ff9d52',.1],88:[1,'groove','orbit','#ff9552',-.14],
 91:[0,'proud','royal',A,.018],94:[1,'sly','wink',R,-.11],
 95:[0,'warm','hearts',R,.04],96:[-1,'shock','daze',P,.14],
 97:[-1,'hungry','taste',M,.18],98:[0,'angry','puff',R,.02],
 99:[1,'tear','drops',T,-.09],103:[0,'wonder','orbit',M,.075],
 110:[0,'read','scan',T,.039],111:[-1,'speak','voice',P,.13],
 114:[1,'sing','call',T,-.11],117:[0,'groove','splash',M,-.065]
};
function paintFrame(ctx,r,u){
 const id=r.id;
 if(id===26){magicSix.entrance(ctx,5*u);return}
 const {cl,ss,hold,mix,back,tap,pip,box,at,bot,path,grad,glow,oval,twinkle,burst,eye,grin,frameCard}=magicSix.stage(ctx);
 const suite=suites.find(s=>s.includes(id)),root=suite?suite[0]:id,section=suite?suite.indexOf(id):-1;
 const [side,mood,gesture,col,rot]=plan[root],d=side||((root%2)?1:-1);
 const dur=(r.frames-1)/25,steady=section===1||root===76||root===2;
 const rise=section===0?u:section>=1?1:steady?1:ss(u,0,.30);
 const exit=section===2?u:section>=0||steady?0:ss(u,.79,1);
 const k=ss(rise,0,.96)*(1-ss(exit,.025,1)),pose=ss(rise,.0,.9)*(1-ss(exit,.14,1));
 const a=section===0?u-1:section===2?u:section===1?u:u*(steady?1:max(1,Math.round(dur*.8)));
 const theta=TAU*a,t=(r.offset||0)+u*dur, seed=root*.3819;
 const swing=sin(theta),roll=sin(theta+seed),beat=cos(2*theta),pulse=(1-beat)*.5,ray=sin(theta*2+seed);
 const base=side?224+side*78:224,swell=max(0,sin(PI*rise))*(1-exit);
 const b=section<0&&steady?1:back(rise)*(1-exit);
 let cx=mix(224-d*58,base,b)+k*(8*roll+(gesture==='peek'?18*swing:0)),cy= mix(486,277,b)+k*(5*ray-6*pulse);
 let ang=rot+(.058*roll+.025*beat)*k+d*(rise-1)*1.5+d*exit*1.04;
 const small=['blink','calm','wait','nap'].includes(mood);
 const factor=(small?.82:.965)*(.87+.13*k);
 if(small)cy+=10*k;
 if(!side)cy+=2*k;
 if(gesture==='peek')cy-=26*pulse*k;
 let ex=224-side*35*pose+pose*(7*roll),ey=mix(192,117,pose)+4*ray*pose;
 const rhythm=['groove','jazz','sing','speak'].includes(mood);
 if(rhythm){ex+=9*swing*k;ey+=6*beat*k;cx+=11*swing*k}
 if(mood==='hungry')cy-=18*pulse**3*k;
 if(mood==='up')ey-=3*k;
 if(gesture==='peek'){ey+=13*pulse*k;ex-=20*swing*k}
 if(gesture==='daze')ex+=10*sin(3*theta)*k;
 const tilt=k*(.03*side+.041*roll+(rhythm?.084*swing:0));
 const handScale=.74+.08*pulse;
 ctx.save();ctx.fillStyle='#030108';ctx.fillRect(0,0,448,384);ctx.lineJoin='round';ctx.lineCap='round';
 glow(222,196,235,'#450982',.13);
 glow(cx,cy,141,col,.135*k);
 function musicNote(x,y,sc,phi,color,op){
   bot(x,y,phi,sc,()=>{
    path('M-6 8V-13L15 -19V3M-6 -8L15 -14',null,color,4.5);
    oval(-11,8,7.5,5.2,color);oval(10,4,7.5,5.2,color)
   },op)
 }
 function ring(x,y,w,h,color,alpha,angle=0,stroke=2){
   if(w>0&&h>0)bot(x,y,angle,1,()=>oval(0,0,w,h,null,color,stroke),alpha)
 }
 function layer(x,y,sc,angle=0,mirror=1,flex=0){
   at(x,y,angle,sc*mirror,sc,()=>magicWave(ctx,0,0,1,0,flex))
 }
 function pointer(x,y,r,sign,sc){
  at(x,y,r,sign*sc,sc,()=>{
   path('M-33 19 Q-48 -2 -24 -15 L-14 -28 Q-9 -38 -2 -31 L27 -58 Q36 -67 43 -60Q48 -53 40 -46L15 -19Q29 -18 27 -7Q40 -6 35 8Q41 19 24 28L4 38L-22 35Z',grad(-4,-60,15,29,F,'#fff2db','#d799fb'),'#432162',4);
   path('M16 -18L8 -14Q-2 -8 6 -1 Q10 3 26 -7M33 7L17 15Q5 18 3 6L8 1M16 16Q16 27 29 21M-20 -12Q-7 -19 0 -9',null,'#8758af',3);
   box(-40,19,47,24,7,grad(-40,0,7,0,P,F,T),I,3);
   pip(0,-18,30,.42,R,0,1,I)
  })
 }
 function sparkBand(x,y,n,spin){
  for(let j=0;j<n;j++){
   const z=(a+j/n+3)%1,f=sin(z*PI);
   const xx=x+(j%2?1:-1)*(26+z*51)+sin(TAU*z+seed)*10, yy=y-z*107;
   if(rhythm)musicNote(xx,yy,.42+.41*f,spin*z-.34,j%2?col:M,k*f);
   else pip(j%3?4:0,xx,yy,.26+.3*f,j%2?col:P,spin*z,k*f);
  }
 }
 // The background remains subdued so the card can be read at dashboard size.
 if(k>.001){
  const festive=['party','royal','rainbow','orbit','stars','spark','splash'].includes(gesture);
  const drop=gesture==='drops'||gesture==='splash';
  const warn=gesture==='warn';
  if(gesture==='edge'){
   for(const j of [0,1])bot(224,192,0,1,()=>{
    box(-203+8*j,-172+8*j,406-16*j,344-16*j,65,null,grad(-212,70*roll,196,-44*ray,P,'#4178ff',T,'#b448f8'),j?2:6);
   },.57+.19*swing);
   for(const i of [-1,1])twinkle(224+i*194,192+94*swing,.62,theta/2,M)
  }
  for(let i=0;i<(festive?15:6);i++){
    const v=(i*.3819+a+5)%1,sign=i%2?1:-1,amp=sin(PI*v);
    const dx=sign*(159+23*sin(3.1*i+theta)+20*sin(i*72));
    const y=drop?40+v*295:347-v*305;
    if(warn)continue;
    pip(gesture==='hearts'||mood==='love'?1:festive?[4,0,1,4][i%4]:[4,0,4][i%3],224+dx,y,.19+.29*amp,i%3===0?F:i%3===1?col:P,sign*(v-.5),(.33+.47*amp)*k*amp)
  }
  if(['speed','wind','leaves','splash','volt','scan'].includes(gesture)){
   for(let i=0;i<5;i++){
    const p=(i*.20+a+5)%1,sign=i%2?1:-1;
    at(224+sign*(60+p*98),217+i*30,-.14*sign,sign,1,()=>{
      if(gesture==='leaves')path('M-9 0Q3 -19 19 -18Q20 3 -9 0Z',M);
      else path('M-24 2Q-3 -3 28 0L-7 4Z',i%2?col:P)
    },sin(p*PI)*k*.71)
   }
  }
  if(gesture==='link'||gesture==='ring'||gesture==='scan'||gesture==='voice'||gesture==='call'){
   for(let i=0;i<3;i++){
    const z=(a+i/3+3)%1;
    ring(cx,cy,84+z*58,49+z*63,col,(1-z)*.73*k,ang,3)
   }
  }
  if(gesture==='orbit'||gesture==='rainbow'||gesture==='chain'||gesture==='royal'){
    for(const i of [-1,1]){
      ring(224,260,178,49,i>0?col:P,.52*k,.193*i,2.8);
      for(let j=0;j<6;j++){
       const l=theta*i+TAU*j/6;
       oval(224+178*cos(l),260+49*sin(l)+i*34*cos(l),5.5*k,5.5*k,j%2?col:F);
      }
    }
  }
 }

 // The two eyes move together, but a raised lid answers the approaching card.
 let scale=mix(1,side?.846:.82,k);
 bot(ex,ey,tilt,scale,()=>{
  for(const i of [-1,1]){
   const inside=(d===i),left=i<0;
   const blinkPoint=.35+.26*abs(sin(seed)), wink=hold(u,blinkPoint-.064,blinkPoint-.009,blinkPoint+.011,blinkPoint+.069);
   let joy=.13,sly=0,squint=0,brow=.3,lean=0,up=0,h=67,w=41;
   switch(mood){
    case 'blink':joy=0;squint=hold(u,.26,.29,.305,.337)+hold(u,.665,.694,.712,.743)+hold(u,.76,.79,.803,.831);brow=.42+.25*ray;up=5*roll;break;
    case 'wait':joy=inside?.06:.22;sly=inside?.3:0;brow=inside?.93:.11;up=roll*6;lean=i*.071;break;
    case 'groove':joy=.66+.25*ray;squint=(inside?.43:0)*pulse;lean=-i*.14;up=10*i*swing;brow=.83;break;
    case 'jazz':joy=.64+.29*beat;sly=.36;squint=inside?.12:.55;lean=.2*i;brow=.32+.28*roll;up=6*beat;break;
    case 'sing':joy=.41+.46*pulse;brow=.41+.24*ray;squint=inside?.11:.43*pulse;lean=-i*.145;break;
    case 'speak':joy=inside?.09:.27;brow=inside?.55:.78;lean=.16*i;up=6*pulse;h=63-8*beat;break;
    case 'cool':joy=.62+.21*swing;squint=.32+.25*ray;lean=-i*.11;up=5*i*roll;break;
    case 'calm':joy=.54;squint=.52+.34*swing;up=6*swing;brow=.3;break;
    case 'sly':joy=left?.25:.16;sly=left?.85:.14;squint=left?.21:hold(u,.39,.53,.61,.76);lean=left?.14:-.09;brow=left?.93:.17;break;
    case 'warm':joy=.42+.28*pulse;sly=.39;brow=.78;up=6*ray;lean=-i*.1;break;
    case 'bright':joy=.11+.32*pulse;up=4*beat;w=46;h=67;brow=.73;break;
    case 'proud':joy=.58+.29*ray;sly=.51;brow=.9;lean=-i*.18;up=6*beat;break;
    case 'alert':joy=.02;sly=.72+.21*pulse;brow=.25;lean=-i*.15;up=3*beat;w=47;break;
    case 'shock':joy=0;w=46+3*ray;h=70;brow=.65;up=4*roll;lean=i*.12;break;
    case 'up':joy=.05;h=64;w=46;lean=inside?.09:-.11;up=i*7*roll;brow=inside?.9:.34;break;
    case 'hungry':joy=.1+.68*pulse;sly=.32;lean=-i*.16;up=7*pulse;break;
    case 'read':joy=.08;sly=.38;brow=inside?.68:.16;up=8+3*roll;lean=.1*i;break;
    case 'hello':joy=.8+.17*ray;squint=inside?.04:.52*pulse;lean=.11*i;up=7*roll;break;
    case 'nap':joy=.18;squint=.72+.27*beat;lean=-i*.11;up=7*roll;break;
    case 'love':joy=.79+.15*roll;squint=.1+.43*pulse;brow=.9;lean=i*.073;up=5*i*roll;break;
    case 'shy':joy=.48;squint=left?.8*pulse:.22;lean=i*.14;up=11*pulse;brow=.24;break;
    case 'wonder':joy=.036;w=47;h=65;lean=i*.12;up=5*ray;brow=left?.73:.21;break;
    case 'angry':joy=.05;sly=.94;lean=-i*.29;up=4*ray;brow=.78;w=47;break;
    case 'tear':joy=.036;h=63;lean=i*.3;up=8+6*roll;brow=.9;w=46;break;
   }
   const shut=Math.max(squint,mood!=='blink'&&r.frames>40&&section!==0&&section!==2?wink:0);
   const xx=i*(84+pose*5)+(mood==='read'?13*roll:0)*k,yy=up*pose;
   eye(xx,yy,{side:-i,h:mix(67,h,k),w:mix(41,w,k),joy:cl(joy)*k,close:shut*k,sly:sly*k,brow:brow*k,tilt:lean*k,mark:-.55*k});
   if(['shy','love','warm','hungry'].includes(mood))bot(xx+i*41,52,.16*i,.77,()=>{
     path('M-14 6L-8 -6 M0 6L6 -6 M14 6L20 -6',null,R,5)
   },k);
   if(mood==='tear')bot(xx,50+35*(1+ray)*.5,.03,.84,()=>{
     path('M0 -15Q23 10 0 16Q-23 10 0 -15Z','#4accff',T,2);
     oval(-3,5,3,4,F);
   },k)
  }
  if(['sly','love','proud','groove','hello','shy','warm','bright','jazz','cool','hungry','up','sing','speak','wonder'].includes(mood)){
   let y=55;
   if(['sing','speak','hungry','wonder'].includes(mood)){
    bot(0,y,.05*swing,k,()=>{
     oval(0,0,13+4*ray,7+12*pulse,'#6b153d','#ff5970',4);
     oval(1,5+7*pulse,8,3,'#ff7b99')
    })
   }else grin(0,y,.49*k*(1+.14*beat),-.055-.085*roll)
  }
 });
 if(pose>.02){
   const sx=side?224-side*141:73,sy=286;
   if(rhythm&&![85,88,117].includes(root)){sparkBand(side?224-125*side:114,310,4,.65);if(!side)sparkBand(327,323,3,-.43)}
   if(gesture==='solo'||gesture==='voice'||gesture==='call'){
    bot(sx,251,0,k,()=>{for(let j=-2;j<=2;j++){
     const s=10+18*(.5+.5*sin(3*theta+j*1.4));
     box(j*12-3,-s/2,6,s,3,j%2?P:col)
    }});
   }
   if(gesture==='hearts'||gesture==='done')for(const j of [-1,1])
    pip(gesture==='done'?4:1,224+135*j,247+j*12*swing,k*(.79+.18*roll),j===-1?R:M,.23*j,1,F);
   if(gesture==='warn'||gesture==='puff'){
     for(let i of [-1,1])at(224+153*i,274,.15*i,k*i,k,()=>{
      path('M-20 -17L-34 -35M-10 0L-32 0M-20 17L-34 35',null,col,7);
      path('M-48 -12L-56 0L-48 12',null,A,4)
     },.5+.49*pulse);
   }
   if(gesture==='moon'||gesture==='noon'||root===71)bot(sx,262,roll*.26,k,()=>{
    if(gesture==='moon'){
     path('M5 -31C-36 -32 -44 22 -6 29Q15 34 28 10C0 26 -19 -9 5 -31Z',A,F,2);twinkle(19,-14,.67,theta,F)
    }else{
     for(let j=0;j<8;j++)bot(0,0,j*PI/4,1,()=>box(-2,-33,4,10,2,A));
     oval(0,0,18,18,A,F,2)
    }
   });
   if(gesture==='peek'||gesture==='book')for(const j of [-1,1])
    frameCard(cx+55*j*k,cy+22,ang+j*(.32+ray*.04),.79*k,'back');
   if(gesture==='party'||gesture==='royal'||gesture==='stars'||gesture==='spark'){
    for(const j of [-1,1])burst(((a+3+.32*j)%1),224+144*j,240-25*j,.79,72,8)
   }
   if(gesture==='wind'||gesture==='splash'||gesture==='leaves'){
    for(const j of [-1,1])bot(224+j*131,254+j*18*roll,-.15*j,k,()=>{
      at(0,0,0,j,1,()=>path('M-19 -4Q-3 -13 17 -9C50 -4 35 -39 22 -25M-12 9Q20 5 34 17',null,col,4))
    },.78)
   }
 }
 // The hinge is edge-on for one beat, then the state appears on the face.
 const yaw=PI*(1-ss(rise,.30,.82)+ss(exit,.03,.77)+(root===2?2*ss(u,.28,.50):0));
 const flip=cos(yaw);
 const hidden=flip<0;
 const width=max(.026,abs(flip));
 const clearance=factor*(94*abs(cos(ang))+69*abs(sin(ang)));
 if(k>.88)cy=Math.min(cy,mix(cy,377-clearance,ss(k,.88,1)));
 const api=root<=76?suitA:suitB;
 if(cy<450){
  const angle=ang;
  if(hidden)frameCard(cx,cy,angle,1.085*factor,'back',0,width);
  else at(cx,cy,angle,factor*width,factor,()=>{
    // visible edges, hot foil, twin corner pips
    box(-68,-83,136,175,14,'#542d90','#100925',4);
    box(-68,-87,136,173,14,grad(-64,-80,48,80,F,'#fbebff','#ae8adf'),F,2.3);
    box(-62,-80,124,160,10,grad(-35,-76,45,76,'#422474',I,'#2a1055'),'#6b3fa4',2);
    box(-58,-76,116,152,8,null,grad(-41,-71,50,61,A,P,col),1.8);
    glow(0,0,64,col,.12);
    for(const j of [1,-1])bot(0,0,j<0?PI:0,1,()=>{
     pip([0,3,1,2][root%4],-47,-66,.27,col);
     path('M-34 -67H-14 M14 -67H44',null,P,2.5);
     pip(4,0,-67,.305,F)
    });
    ctx.save();ctx.beginPath();ctx.roundRect(-60,-63,120,126,6);ctx.clip();
    api.draw(ctx,id,t,u,k);
    ctx.restore();
    let sweep=(rise<.999?ss(rise,.64,.99):1);
    if(sweep>0&&sweep<1){
      ctx.save();ctx.beginPath();ctx.roundRect(-67,-85,134,169,14);ctx.clip();
      at(-106+212*sweep,0,.38,1,1,()=>{ctx.fillStyle=grad(-23,0,21,0,'#fff6da00','#fffced61','#fffbe800');ctx.fillRect(-23,-135,47,270)});
      ctx.restore()
    }
  });
  if(width<.12)bot(cx,cy,angle,factor,()=>box(-3,-81,6,162,3,F));
  if(!hidden)twinkle(cx+64*d*width,cy-66,.52*k,theta,col)
 }
 if(k>.035){
  const h=k*handScale,sign=-d;
  const lx=side?224-123*side:92;
  if(gesture==='wave'||gesture==='game'||gesture==='hold'){
   layer(lx,319+9*roll,h*1.1,sign*(.22+.28*swing),d,.15+.82*ray)
  }else if(gesture==='points'||gesture==='rub'||gesture==='taste'||gesture==='strike'||gesture==='wink'){
   const count=side?1:2;
   for(let j=0;j<count;j++){
    const m=count===1?d:j===0?1:-1,xx=count===1?224-m*114:224-m*129;
    if(gesture==='rub')layer(xx+15*m*beat,322-10*m*ray,h*1.03,m*(.48+.14*ray),m,.55*ray);
    else pointer(xx+13*m*beat,296+8*ray,gesture==='strike'?.63*m+.37*beat:.36*m,m,h)
   }
  }else if(['love','shy','proud'].includes(mood)&&!side){
   for(const i of [-1,1])layer(224+i*132,318+8*i*swing,h*.87,-i*(.37+.15*ray),-i,.77*ray)
  }
 }
 if(gesture==='done'||gesture==='volt'||gesture==='link'||gesture==='speed'){
   const x=side?224-132*side:100;
   bot(x,271,-.08*d,k,()=>{
    if(gesture==='done')path('M-17 0L-5 14L21 -19',null,M,10);
    if(gesture==='volt')path('M-4 -40L-25 3H-5L-12 40L25 -10H4L16 -40Z',A,F,2);
    if(gesture==='speed')for(let i=-1;i<=1;i++)bot(i*18,0,0,1,()=>path('M-7 -22L6 0L-7 22',null,i?col:F,6));
    if(gesture==='link')for(let i=-1;i<=1;i++)oval(14*i,5*sin(theta+i*2),4,4,i?M:P)
   })
 }
 ctx.restore()
}
return {paintFrame,plan,suites}
})();
