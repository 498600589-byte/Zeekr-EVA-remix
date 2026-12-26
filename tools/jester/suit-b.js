/* Jester suit B — original miniature stage props, in 114 × 122 card space.
 * Canvas origin is the centre. Time carries through adjacent clips.
 * Deliberately no fonts, bitmaps, or Web-only compositing effects.
 */
window.suitB = (() => {
  'use strict';
  const {sin, cos, abs, PI, pow} = Math, TAU = 2 * PI;
  const ivory='#fff9df', white='#ffffff', ink='#210d3a', wine='#6f2668',
    gold='#ffc54b', tea='#ff8a35', rose='#ff487b', lilac='#d9a7ff',
    violet='#8953f4', ice='#70ffed', mint='#aaff9a', sea='#008eaf', navy='#352366';
  const labels={
    77:'掌心翻出一颗会转的星球，光环穿过玻璃球',
    78:'金色流星拖出两条弧光，亮片从尾端散开',
    79:'彩虹跃过云层，星环绕着云端转动',
    80:'右手托起紫水晶，切面依次折出冷光',
    81:'金色罗盘展开，长短星芒交替发亮',
    82:'两只白手套从牌角探出，指尖碰出火花',
    83:'两指托住星星，光芒在两边来回传递',
    84:'星光收成一粒，双手沿牌角退回',
    85:'琥珀珠串从两端垂落，坠子随之摆开',
    86:'红穗随琥珀珠串摆动，一道高光滑过珠面',
    87:'红穗先收拢，两列珠子顺势上提',
    88:'橘色星珠拢成圆环，一颗星从中间升起',
    89:'橘色珠子追着一颗金星绕圈，背后透出星芒',
    90:'星星向里收，橘色珠环旋小',
    91:'两列金珠从底端向外展开，围成心形',
    92:'金珠绕着心形跑动，中央红宝石跟着心跳闪亮',
    93:'金珠绕回心尖，留下最后一点金光',
    94:'舞会面具歪头眨眼，右边的嘴角悄悄翘起',
    95:'一颗爱心鼓起两边脸颊，吹出两枚小心心',
    96:'礼帽里突然弹出一对长耳朵，小兔愣住半拍',
    97:'巧克力曲奇少了一角，几粒饼干屑往下掉',
    98:'一小簇火苗竖起眉毛，火星向上蹿',
    99:'大泪滴在眼角打转，小水珠跟着落下',
    103:'三颗星追着彼此转圈，细长的星轨交错掠过',
    110:'双目镜左右搜寻，蓝色镜片依次闪过反光',
    111:'紫色扩音器从左侧抬起，喇叭口朝右',
    112:'喇叭口一张一合，薄荷色声波向右传开',
    113:'最后一道声波淡去，扩音器向左收回',
    114:'镶金的小喇叭从右侧探出，红心亮起',
    115:'喇叭向左送出一串越飞越大的红心',
    116:'红心散开，喇叭转身藏回牌边',
    117:'龙舟穿过青色浪花，两支船桨交替划水'
  };
  let c;
  const paths = new Map();
  const sat=n=>Math.max(0,Math.min(1,n));
  function ramp(a,b,x){const r=sat((x-a)/(b-a));return r*r*(3-2*r)}
  function at(x,y,rad,sx,sy,fn,alpha=1){
    if(alpha<=.0001||abs(sx*sy)<.0001)return;
    c.save(); c.translate(x,y); c.rotate(rad); c.scale(sx,sy); c.globalAlpha*=sat(alpha);
    fn(); c.restore();
  }
  function obj(x,y,angle,size,fn,a){at(x,y,angle,size,size,fn,a)}
  function grad(g,cols){cols.forEach((p,i)=>g.addColorStop(i/(cols.length-1),p));return g}
  const lin=(x,y,X,Y,...p)=>grad(c.createLinearGradient(x,y,X,Y),p);
  const rad=(x,y,r,...p)=>grad(c.createRadialGradient(x,y,0,x,y,r),p);
  function paint(p,fill,line,width=2.3){
    if(fill){c.fillStyle=fill;c.fill(p)}
    if(line&&width){c.strokeStyle=line;c.lineWidth=width;c.stroke(p)}
  }
  function path(d,...args){
    if(!paths.has(d))paths.set(d,new Path2D(d));
    paint(paths.get(d),...args)
  }
  function oval(x,y,w,h,...args){
    const p=new Path2D();p.ellipse(x,y,w,h,0,0,TAU);paint(p,...args)
  }
  const dot=(x,y,r,...args)=>oval(x,y,r,r,...args);
  function arc(x,y,r,from,to,line,width){
    const p=new Path2D(); p.arc(x,y,r,from,to);paint(p,null,line,width)
  }
  function halo(x,y,r,col,opacity=.35){
    c.save();c.globalAlpha*=opacity;
    dot(x,y,r,rad(x,y,r,col,col+'00'));c.restore()
  }
  const sparkPath='M0 -14 Q1 -2 11 0 Q1 2 0 14 Q-1 2 -11 0 Q-1 -2 0 -14Z';
  const heartPath='M0 18 C-5 14 -22 3 -20 -8 C-18 -19 -5 -20 0 -11 C6 -21 20 -18 20 -7 Q21 3 0 18Z';
  function spark(x,y,s,col=ivory,a=0){
    obj(x,y,a,s,()=>{path(sparkPath,col);path('M0 -6L4 0L0 6L-4 0Z',white)})
  }
  function heart(x,y,s,a=0){
    obj(x,y,a,s,()=>{
      path(heartPath,lin(-7,-17,5,18,'#ff9cba',rose,'#d92065'),ivory,2.3);
      path('M-15 -6Q-13 -14 -7 -12',null,white,3)
    })
  }
  function star(x,y,s,a=0){
    obj(x,y,a,s,()=>{
      path('M0 -28L9 -10L29 -8L14 6L18 26L0 16L-18 26L-14 6L-29 -8L-9 -10Z',
           lin(-4,-25,6,25,'#fffdd9','#ffd750',tea),ivory,2.5);
      path('M0 -26V2L9 -9ZM1 3L27 -7L14 6ZM0 3L17 24L0 15ZM-1 3L-16 24L-14 6ZM-1 2L-27 -7L-9 -9Z','#fd933b');
      path('M-20 -6L-7 -7L-2 -17',null,white,2.8)
    })
  }
  function gem(x,y,s,a=0){
    obj(x,y,a,s,()=>{
      path('M0 -30L19 -17L22 6L0 30L-22 6L-19 -17Z',lin(0,-30,0,26,'#fae2ff','#be7cff','#602cee'),ivory,2.7);
      path('M0 -28L9 -9L-8 -9Z','#b47dfd');path('M-8 -9L-19 -16L0 -28Z',ice);
      path('M9 -9L18 -16L0 -28Z','#f7d7ff');path('M9 -9L20 5L18 -16Z','#662491');
      path('M-8 -9L-20 5L-18 -16Z','#fff3ff');path('M-8 -9L9 -9L10 5H-10Z','#ebcdff');
      path('M-8 -9L-20 5L-10 5Z','#b076fa');path('M-20 5L0 28L-10 5Z','#714bde');
      path('M20 5L0 28L10 5Z','#b8d6ff');path('M-10 5L0 28L10 5Z','#936cff');
      path('M-17 -13L-4 -21',null,white,2.5)
    })
  }
  const satin=()=>lin(0,-8,10,25,'#fffdf5','#f2edfc','#ac89d7');
  // Palm up, tiny thumb joint, fingertips and folded silk at the bracelet.
  function palm(facing,t){
    at(0,18+2*sin(4*t),.05*sin(4*t),facing,1,()=>{
      path('M-35 13C-29 -3 -26 -5 -16 -6L-3 -6Q6 -5 7 0L18 -5Q28 -13 31 -7Q38 -12 40 -5Q46 -6 44 0Q38 12 18 18L-14 24L-27 31Z',satin(),ivory,3);
      path('M-38 14L-26 28Q-18 24 -13 23Q16 20 23 15Q40 7 43 -1 M-27 4Q-24 -5 -12 -5L-2 -5Q7 -5 6 0L22 -6L29 -8 M8 0L1 4L-12 6 M24 -2L36 -7M30 3L41 -4',null,'#965db4',2.5);
      path('M-14 13Q-7 13 -1 17M-27 12L-20 15',null,'#b796dc',2);
      path('M-47 12L-35 5L-15 27L-30 36L-45 29Z',lin(-42,11,-22,28,sea,ice,violet),ivory,2.5);
      path('M-39 16L-29 16L-27 26L-37 26Z',rose,ivory,2)
    })
  }
  function orb(t){
    const y=-13-4*sin(4*t);
    halo(-1,-11,44,ice,.45);
    obj(-1,y,-.3+.1*sin(t*2),1,()=>{
      oval(0,1,43,9,null,ice,3.6);
      dot(0,0,27,rad(-10,-13,40,white,ice,'#0699c6','#4b40be'),ivory,2.5);
      path('M-22 -9 Q-19 -20 -9 -21',null,white,4.3);
      path('M-22 11Q-7 26 21 11Q13 27 -9 24Z','#53deff');
      const a=t*4;
      star(4*cos(a),1,.52,a*.3);
      path('M-42 3C-26 16 31 14 42 3',null,ivory,3.2);
      dot(42*cos(a),10*sin(a),4,gold,ivory,1.8)
    });
    spark(-37,-34,.59+.25*sin(6*t),mint);spark(36,-29,.63+.24*cos(5*t),gold);
    palm(1,t)
  }
  function quartz(t){
    halo(2,-13,44,lilac);
    obj(1,-17-3*cos(4*t),-.06+.19*sin(t*2.8),1.08,()=>{
      gem(0,0,1);
      spark(9*sin(t*6),-8-7*cos(t*5),.68+.18*sin(5*t),white)
    });
    for(let i of [-1,1]){
      gem(i*34,-5+4*cos(t*3+i*3),.44,.34*i);
      spark(i*35,-30+i*5,.6+.28*cos(t*5+i),i>0?ice:gold)
    }
    palm(-1,t)
  }
  function comet(t){
    obj(0,0,.13*sin(3*t),1,()=>{
      path('M-42 44Q-45 3 15 -22Q-30 19 -42 44Z',lin(-35,44,11,-22,rose,tea,gold));
      path('M-30 46Q-22 19 15 -14',null,gold,5);
      path('M-44 19Q-35 -9 -14 -18',null,rose,3.8);
      path('M-11 38Q-6 23 19 9',null,ivory,2.8);
      for(let j=0;j<5;j++){
        const a=(t*1.12+j/5)%1;
        spark(11-a*34-13*sin(PI*a),-16+70*a,.58*sin(PI*a),ivory)
      }
      halo(15,-20,35,gold);star(15+3*sin(3*t),-20+3*cos(3*t),1.03,.35+.2*cos(4*t));
      spark(30,26,.9+.24*cos(t*6),ice);spark(-30,-30,.66+.23*sin(5*t),ice)
    })
  }
  function compass(t){
    halo(0,0,51,tea,.4);
    dot(0,0,34,navy,gold,2.4);
    dot(0,0,28,null,'#bf502c',3);
    for(let j=0;j<8;j++){
      const a=j*PI/4+.26*sin(t*2.8);
      const size=(j%2?.7:1.08)*(.96+.09*cos(t*4+j*PI));
      obj(0,0,a,size,()=>{
        path('M0 -44L11 -10L0 -2L-11 -10Z',gold,ivory,2);
        path('M0 -42L9 -10L0 -3Z',tea)
      })
    }
    dot(0,0,13,wine,ivory);spark(0,0,.87,ice,.45*sin(4*t));
    const a=t*3;
    spark(39*sin(a),39*cos(a),.65,white);spark(-39*sin(a),-39*cos(a),.54,white)
  }
  function rainbow(t){
    const bands=[rose,tea,gold,mint,ice,violet];
    at(0,4,0,1,1,()=>{
      for(let j=0;j<6;j++)arc(0,0,46-j*5.2,PI+.02,TAU-.02,bands[j],5.8);
      for(const d of [-1,1])at(31*d,3+3*sin(4*t+d),0,d,1,()=>{
        path('M-14 11Q-25 10 -21 1Q-21 -5 -13 -6Q-7 -20 5 -13Q10 -12 10 -7C25 -8 24 10 12 11Z',lin(0,-11,0,11,white,'#d5fffd','#789df5'),ivory,2.1);
        path('M-9 -6Q-6 -12 1 -10',null,white,3)
      });
      obj(0,25,-.19+.15*cos(2*t),1,()=>{
        oval(0,0,39,8,null,lilac,3.2);
        star(0,0,.73,.25*sin(t*4));
        path('M-38 1Q-17 16 39 0',null,ice,2.3);
        spark(39*cos(t*4),8*sin(t*4),.56,gold)
      })
    });
    for(let j=0;j<2;j++){let a=(t*1.8+j*PI)%PI;spark(-35*cos(a),4-35*sin(a),.75*sin(a),white)}
  }
  function pointing(){
    path('M-27 10L-19 -8C-16 -13 -13 -14 -9 -15L11 -28C19 -33 25 -25 19 -19L8 -10L14 -9Q20 -8 18 -1Q25 2 20 9Q23 17 15 19Q9 27 -4 25Q-15 21 -26 21Z',satin(),ivory,2.8);
    path('M-24 10L-18 -7Q-16 -10 -9 -14L11 -26Q18 -31 20 -25M8 -10L-2 -4M18 -2Q7 -4 5 3Q3 10 15 11L20 10M16 19Q6 17 9 11M-12 1Q-5 -5 0 -4L6 1Q9 9 -1 10L-4 8Q-7 17 -14 16',null,'#985ba9',2.8);
    path('M-31 2L-20 -1L-10 25L-24 31Z',lin(-30,6,-16,25,ice,violet),ivory,2.1);
    dot(-21,15,4,rose,ivory,1.8)
  }
  function twins(t,k){
    const d=26+11*(1-k)+2*sin(4*t), y=22+10*(1-k);
    halo(0,-14,43,gold,.18+.26*k);
    star(0,-16-4*cos(4*t),(.42+.52*k)*(.96+.09*sin(t*6)),.19*sin(4*t));
    for(const i of [-1,1]){
      const s=.53+.3*k;
      at(i*d,y+i*2*cos(3*t),i*(.59-.38*k),-i*s,s,pointing);
      spark(i*36,-18+i*9,.66+.23*sin(5*t+i*2),i<0?ice:lilac)
    }
  }
  // Distinct bead necklaces with a shared foil and lacquer finish.
  function bead(x,y,r,style,glint){
    const cols=[[ivory,'#ffca54','#ff612b','#a71d3b'],[ivory,'#ffa755','#ff6739','#af1a5c'],[ivory,'#fff59a',gold,'#b85919']][style];
    dot(x,y,r,rad(x-r*.35,y-r*.48,r*1.4,...cols),style===2?'#fff1a1':'#ffbc5d',1.25);
    dot(x-r*.31,y-r*.37,r*.27,white);
    if(glint>.25)spark(x,y,.62*glint,ivory)
  }
  function tassel(){
    path('M-3 5L-12 29L-3 25L0 31L7 26L12 26L3 5Z',lin(-11,20,9,20,wine,rose,tea,rose),gold,2);
    path('M-2 10L-5 22M2 10L4 20',null,'#ffd37b',1.8);
    path('M-7 7L-5 0H5L7 7Z',gold,ivory,1.6);
    dot(0,0,6,rose,gold,2)
  }
  function amber(t,k){
    const turn=.16*sin(3*t);
    obj(0,-19*(1-k),turn*.48,.72+.28*k,()=>{
      const step=t*4;
      const pts=[];
      for(let i=0;i<13;i++){
        const a=PI*i/12;
        pts.push([-41*cos(a),-35+55*sin(a)+2*cos(a*2+t*4)])
      }
      const p=new Path2D();pts.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));paint(p,null,gold,4);
      obj(0,21-2*cos(4*t),-.34*sin(3*t),.69+.30*k,tassel);
      pts.forEach(([x,y],i)=>bead(x,y,5.95+.75*abs(cos(PI*i/12)),0,pow(.5+.5*cos(i*.52-step),7)));
      dot(0,-13,15,rad(-5,-20,19,white,gold,tea,rose),ivory,2);
      path('M0 -24L9 -13L0 -2L-9 -13Z',wine,'#ffc944',2);
      spark(0,-13,.64,ivory,.3*sin(step))
    })
  }
  function stellar(t,k){
    const spin=1.48*t,ring=.34+.66*k;
    halo(0,0,42,tea,.4);
    for(let i=0;i<16;i++){
      const a=spin+TAU*i/16;
      const x=38*cos(a)*ring,y=39*sin(a)*ring;
      bead(x,y,(i%4===0?7.2:5.7)*(.5+.5*ring),1,(.5+.5*cos(a-3*t))**6)
    }
    star(0,0,(.3+.58*k)*(1+.10*sin(5*t)),.36*sin(3*t));
    for(let i of [-1,1])spark(i*33,i*-35,.64+.26*cos(t*7+i*2),mint)
  }
  function affection(t,k){
    const size=.35+.65*k,pulse=pow(.5+.5*sin(t*6.8),5);
    halo(0,1,42,rose,.25+.23*pulse);
    at(0,0,0,size,size,()=>{
      const contour=new Path2D('M0 42C-14 26 -53 -1 -39 -27Q-23 -53 0 -27Q23 -53 39 -27C53 -1 14 26 0 42Z');
      paint(contour,null,gold,4);
      heart(0,-2,.94+.21*pulse,.09*cos(3*t));
      for(let d of [-1,1]){
        const ctrl=[0,-27,18,-51,47,-37,42,-13,42,4,21,23,0,42];
        const cubic=(a,b,d,e,q)=>a*(1-q)**3+3*b*(1-q)**2*q+3*d*(1-q)*q*q+e*q**3;
        for(let i=0;i<=10;i++){
          if(d===1&&(i===0||i===10))continue;
          const j=i<=5?0:6,z=i<=5?i/5:(i-5)/5;
          const pt=n=>cubic(ctrl[j+n],ctrl[j+n+2],ctrl[j+n+4],ctrl[j+n+6],z);
          bead(pt(0)*d,pt(1),5.75+(i%2?.35:0),2,(.5+.5*cos(i*.61-d*4*t))**6);
        }
      }
    })
  }
  function masquerade(t,u){
    const wink=1-ramp(.35,.49,u)+ramp(.65,.85,u);
    obj(0,-5,-.1-.22*sin(PI*u),.93,()=>{
      path('M-52 -31Q-27 -14 -17 -19Q-7 -21 0 -10Q10 -23 20 -19Q31 -15 52 -31Q49 15 23 17Q10 20 0 10Q-11 21 -25 16Q-49 11 -52 -31Z',lin(0,-32,0,18,ice,violet,'#5c218d'),ivory,2.5);
      path('M-49 -27Q-42 -5 -32 9L-46 0ZM49 -27L44 0L32 8Z',gold);
      path('M-36 -8Q-19 -17 -8 1Q-25 10 -36 -8Z',white,ink,3);
      at(22,-2,0,1,.12+.88*wink,()=>path('M-14 1Q0 -17 16 -7Q3 10 -14 1Z',ivory,ink,3));
      if(wink<.65)path('M8 0Q20 -11 38 -7',null,ivory,4);
      path('M0 -24L8 -11L0 3L-8 -11Z',rose,gold,2.1);
      path('M-24 27Q2 39 33 16Q9 52 -24 27Z',rose,ivory,1.5);
      spark(39,-27,.57+.27*cos(6*t),gold)
    })
  }
  function puffy(t,u){
    const h=sin(PI*u),z=1+.08*sin(7*t);
    at(0,3,0,(1.72+.18*h)*z,1.8-.11*h,()=>{
      heart(0,0,1);
      for(let d of [-1,1]){
        path(d<0?'M-12 -3Q-8 -8 -5 -3':'M5 -3Q8 -8 12 -3',null,ink,1.75);
        oval(11*d,2,3.4+1.4*h,2.5,ivory)
      }
      path('M-3 3Q0 6 3 3',null,wine,1.8)
    });
    for(let d of [-1,1]){
      let r=(u*1.55+(d>0?.5:0))%1;
      heart(d*(32+9*r),-29-19*r,.46*sin(PI*r),d*.42)
    }
  }
  function rabbit(t,u){
    const pop=ramp(.06,.36,u),bounce=sin(PI*ramp(.15,.55,u)),shock=sin(PI*u);
    obj(0,0,.05*sin(t*8),1,()=>{
      path('M-35 13L-27 42Q0 53 27 42L35 13Z',lin(-29,15,29,15,'#381679',violet,navy),lilac,2.3);
      path('M-33 21Q0 33 33 21L30 31Q0 43 -30 31Z',ice);
      oval(0,12,48,10,ink,lilac,3);
      c.save();c.beginPath();c.rect(-50,-58,100,76);c.clip();
      obj(0,38-44*pop-3*bounce,0,1,()=>{
        for(let d of [-1,1])obj(11*d,-11,d*(.18+.25*bounce),1,()=>{
          oval(0,-13,8,23,ivory);
          oval(0,-13,4,17,'#ff8da1')
        });
        oval(0,5,26,21,ivory);
        for(let d of [-1,1]){oval(10*d,0,3.5,4.9,ink);dot(10*d-1,-1.5,1.3,white)}
        oval(0,5,3.7,2.6,rose);oval(0,11,2.5,2+2*shock,wine)
      });c.restore();
      path('M-46 14Q0 26 46 14',null,lilac,4);
      for(let d of [-1,1])obj(34*d,-19,.18*d,shock,()=>path('M0 5L10 -6M-3 -3L0 -13',null,gold,4))
    })
  }
  function biscuit(t,u){
    const bite=ramp(.26,.34,u),jump=sin(PI*ramp(.26,.52,u));
    obj(-3,0+3*jump,-.26+.24*sin(t*6),.96,()=>{
      const core='M36 -20C42 -6 45 10 33 25Q20 46 -6 42Q-32 39 -40 12Q-48 -19 -23 -36Q-10 -45 8 -42';
      const d=core+(bite<.5?'Q29 -41 36 -20Z':'Q1 -29 12 -26 Q8 -12 24 -15Q28 -10 36 -20Z');
      path(d,rad(-12,-14,59,'#ffef9f','#ffc65d','#d56723'),ivory,3);
      path('M-36 14Q-20 45 9 35',null,'#ad5227',4);
      for(let [x,y,s] of [[-7,-7,7],[-23,-22,5],[19,4,6],[-20,18,5],[6,24,5],[-30,-2,3],[-2,-29,3],[28,17,2],[-17,5,2]]){
        dot(x,y,s,'#713247');dot(x-1,y-1.5,s*.38,'#bf6846')
      }
      if(bite>.5)for(let j=0;j<4;j++){
        let q=ramp(.30,.87+j*.04,u);
        dot(19+j*6+8*sin(q*3),-28-j*3+74*q*q-11*sin(PI*q),(.1+3*(1-q)),gold)
      }
    });
    spark(-37,-36,.57+.28*cos(t*5),mint)
  }
  function fire(t,u){
    const h=sin(t*8.2);
    at(0,1+.92*h,.065*sin(t*8),1+.035*h,.97-.055*h,()=>{
      path('M0 45Q-57 36 -31 -21Q-28 -8 -20 -6Q-17 -34 -1 -51Q0 -33 13 -31Q34 -21 23 1Q35 -3 37 -20Q56 31 0 45Z',lin(0,-41,0,40,ivory,gold,'#ff7021','#ec2162'),ivory,2.6);
      path('M-4 36Q-33 20 -17 -2Q-12 9 -8 9Q-4 -14 7 -19Q5 -2 18 5Q32 20 -4 36Z','#ffd158');
      for(let d of [-1,1]){
        at(d*15,5,0,d,1,()=>{path('M-8 2L8 -4',null,ink,5);oval(-1,5,3.8,5,ink)});
        spark(d*40,-25-13*sin(4*t+d),.48+.12*cos(8*t+d),gold)
      }
      path('M-7 25Q0 19 7 25',null,wine,4)
    })
  }
  function tears(t,u){
    const z=sin(PI*u);
    obj(-3,-2,.10*cos(7*t),1,()=>{
      path('M0 -47Q9 -30 25 -12C47 14 25 43 0 43C-26 43 -44 13 -25 -11Q-8 -33 0 -47Z',lin(0,-44,0,43,ivory,ice,'#3599e0',violet),ivory,2.6);
      path('M-25 3L-16 -13',null,white,5);
      path('M-21 24Q-10 37 9 34',null,ice,3.2);
      path('M-16 7L-9 2M9 2L16 7',null,navy,3.6);
      oval(0,17,5,3+3*z,wine);
      for(const d of [-1,1]){
        const q=(u*1.5+.5*(d+1)/2)%1;
        obj(40*d,-15+52*q,.24*d,sin(PI*q),()=>path('M0 -12Q14 5 0 9Q-14 5 0 -12Z',ice,ivory,2))
      }
      spark(11,-16,.61+.18*cos(6*t),white)
    })
  }
  function whirligig(t){
    const a=1.86*t;
    halo(0,0,51,violet,.54);
    for(let j=0;j<3;j++){
      const b=a+j*TAU/3, col=[gold,ice,lilac][j];
      arc(0,0,34,b-1.76,b-.16,col,3.3);
      arc(0,0,27,b-1.54,b-.45,col,1.5);
      dot(34*cos(b-1.74),34*sin(b-1.74),2.4,ivory);
      star(34*cos(b),34*sin(b),(.42+.17*(1+sin(b))*.5),b)
    }
    spark(0,0,1.10+.19*sin(4*t),ice,-.5*t)
  }
  function lenses(t){
    const sweep=sin(3.8*t);
    obj(0,3,.11*sin(2*t),.97,()=>{
      for(const j of [-1,1])at(j*25,5,0,j,1,()=>{
        path('M-21 -3L-14 -33Q-13 -39 -4 -39H7Q12 -38 14 -32L25 -4Z',lin(-19,-20,19,-20,sea,ice,navy),ivory,2.6);
        path('M-11 -32H11M-12 -26H13',null,'#086699',3)
      });
      path('M-23 -14Q0 -25 23 -14L28 8L-26 8Z',lilac,ivory);
      dot(0,-10,5.6,ink,gold,2.1);
      for(const j of [-1,1])obj(j*26,9,0,1,()=>{
        dot(0,0,25,navy,ivory,3);dot(0,0,20,rad(-6,-9,29,ice,'#1266c7','#291e75'),ice,2.3);
        path('M-14 -6Q-10 -15 -2 -15',null,white,4.4);
        path('M-7 14Q6 20 15 4',null,'#7e8dff',2.1);
        dot(sweep*5,3,9,navy,ice,1.6);
        spark(sweep*5,3,.5+.12*cos(t*5+j),white)
      });
      for(const d of [-1,1])obj(d*40,-29,0,1,()=>path('M-2 -8L-6 -17M3 -6L9 -13',null,gold,3),.68+.32*cos(t*6+d))
    })
  }
  function trumpet(t,k,second){
    const beat=.5+.5*cos(t*12.2),h=k*(.75+.25*beat),
      ink2=second?'#f3ab38':ice,trim=second?gold:lilac;
    at(0,0,0,second?-1:1,1,()=>{
      obj(-9-4*(1-h),5+5*(1-k)+2*beat,.28*(1-k)-.20-.08*beat,.79+.085*h,()=>{
        path('M-25 8L-24 38Q-24 43 -17 43H-8Q-1 43 -5 36L-13 9Z',lin(-23,10,-12,39,lilac,violet,'#4f227b'),ivory,3.2);
        path('M-23 17L-11 16M-23 24L-12 23M-22 31L-10 30',null,trim,2.7);
        path('M-36 -17Q-44 -14 -44 -5V4Q-43 12 -36 14H-17L-11 -17Z',lin(-41,-17,-35,14,lilac,violet,'#6238aa'),ivory,3);
        path('M-37 -8V4',null,ink,4);
        path('M-29 -19Q-4 -18 25 -37L27 29Q-2 12 -28 15Z',lin(0,-26,0,23,ivory,lilac,violet,'#5328b1'),ivory,3);
        path('M-21 -17L-21 13M-14 -16V13',null,ink2,3.1);
        path('M-6 -14L17 -25L13 -19L-6 -11Z','#fff5fb');
        oval(26,-4,13+beat,34,trim,ivory,3);
        oval(27,-4,9,28,lin(18,-5,36,-5,violet,ink),wine,2);
        oval(25,-4,4,11,ink2);
        if(second)heart(1,0,.47);
        else spark(1,0,.75,ice)
      });
      if(second){
        for(let j=0;j<2;j++){
          const a=(t*1.23+j*.50)%1;
          heart(26+14*a,-4-32*a,.16+.39*sin(PI*a),-.45+.42*a)
        }
      }else{
        for(let j=0;j<3;j++){
          const a=(t*2.3+j/3)%1;
          arc(14,-9,13+25*a,-.94,.49,j===1?ivory:ice,(1.5+3*sin(PI*a))*(.55+.45*k))
        }
      }
    })
  }
  function dragon(t){
    const sw=sin(5*t),cl=cos(5*t);
    obj(0,-4+2*sw,-.045*cl,.98,()=>{
      path('M17 -5L13 -43',null,ivory,3);
      path('M14 -43Q29 -49 45 -40Q34 -37 40 -29Q32 -33 16 -26Z',lin(17,-43,42,-27,rose,'#f43354',tea),gold,2);
      spark(26,-37,.46,ivory);
      path('M-36 13Q17 23 48 4Q38 34 16 36H-9Q-26 36 -36 13Z',lin(0,12,0,36,gold,rose,wine),ivory,3.2);
      path('M-24 28Q14 34 36 22',null,gold,3);
      for(let j=0;j<5;j++)dot(-16+j*11,23-abs(j-2)*.9,2.45,mint);
      dot(2,8,10,rose,gold,3);oval(2,2,10,4,ivory,tea,2);
      path('M-4 -2L-11 -16M6 -2L12 -13',null,gold,3);
      path('M-32 18Q-36 2 -29 -8L-3 -3Q-23 2 -10 18Z',lin(-32,0,-8,3,ice,sea,navy),ivory,2);
      path('M-21 -8L-9 -22L-9 -10L-2 -12L-11 2L-3 3L-17 11L-12 14L-19 17L-25 6Z',gold,tea,1.8);
      path('M-34 -22L-37 -39L-29 -34L-19 -49L-21 -34L-10 -38L-22 -22Z',gold,ivory,2);
      path('M-50 -10L-41 -15Q-45 -29 -30 -30Q-14 -29 -16 -16L-23 -4L-32 4L-48 0Z',mint,ivory,2.6);
      oval(-32,-20,6.6,6.8,ivory,ink,2.2);dot(-34,-21,3.6,ink);dot(-35,-22,1.3,white);
      path('M-48 -5L-34 -3L-28 -8',null,wine,3);
      dot(-44,-11,2.3,ink);
      path('M-47 4Q-40 14 -28 3',null,rose,4);
      for(let d of [0,1])obj(-8+24*d,16,-.36+.45*sin(t*5+d*.65),1,()=>{
        path('M0 -10V17',null,ivory,3);
        path('M0 10L5 20L4 29H-4L-5 20Z',gold,ivory,1.8)
      })
    });
    obj(3*cl,40+sw*2,0,1,()=>{
      path('M-48 -5Q-36 8 -21 -4Q-7 8 6 -4Q20 8 33 -4Q40 2 48 -3',null,ice,4.5);
      path('M-40 5Q-26 14 -14 6Q-1 15 12 6Q26 14 37 4',null,'#52a1e7',3.3)
    })
  }
  function draw(ctx,id,t=0,u=0,k=1){
    id=Number(id);if(!Object.hasOwn(labels,id))return;
    c=ctx;c.save();c.lineCap='round';c.lineJoin='round';
    k=sat(k);u=sat(u);
    try{
      if(id===77)orb(t);
      else if(id===78)comet(t);
      else if(id===79)rainbow(t);
      else if(id===80)quartz(t);
      else if(id===81)compass(t);
      else if(id<=84)twins(t,k);
      else if(id<=87)amber(t,k);
      else if(id<=90)stellar(t,k);
      else if(id<=93)affection(t,k);
      else if(id===94)masquerade(t,u);
      else if(id===95)puffy(t,u);
      else if(id===96)rabbit(t,u);
      else if(id===97)biscuit(t,u);
      else if(id===98)fire(t,u);
      else if(id===99)tears(t,u);
      else if(id===103)whirligig(t);
      else if(id===110)lenses(t);
      else if(id<=116)trumpet(t,k,id>=114);
      else if(id===117)dragon(t)
    }finally{c.restore()}
  }
  return {draw,labels};
})();
