"""Native path-only Lottie renderer. Design space is the upright 448 x 384 panel."""
from math import pi, tau, sin, cos
from functools import lru_cache
from fontTools.svgLib.path import parse_path
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from hand_shapes import assemble

G='#ffcd42'; L='#fff2ae'; D='#141927'; C='#65dcff'; R='#ff4654'; P='#ff7796'; W='#fbfdff'; V='#c298ff'; M='#69efbc'
def q(x): return round(x,2)
def sub(a,b):return [q(a[0]-b[0]),q(a[1]-b[1])]
class Pen(BasePen):
    def __init__(self,fonts=None):
        super().__init__(fonts);self.paths=[]
    def _moveTo(self,a):
        self.d={'v':[[q(x) for x in a]],'i':[[0,0]],'o':[[0,0]],'c':False}
        self.paths.append(self.d)
    def _lineTo(self,p):
        self.d['v'].append(list(map(q,p)));self.d['i'].append([0,0]);self.d['o'].append([0,0])
    def _curveToOne(self,a,b,c):
        self.d['o'][-1]=sub(a,self.d['v'][-1]);self._lineTo(c);self.d['i'][-1]=sub(b,c)
    def _closePath(self):
        d=self.d;d['c']=True
        if d['v'][0]==d['v'][-1] and len(d['v'])>1:
            d['i'][0]=d['i'][-1]
            for k in 'vio':d[k].pop()
    def _endPath(self):pass
@lru_cache(None)
def path(s):
    p=Pen();parse_path(s,p);return p.paths
def text(s,h):
    f=TTFont('C:/Windows/Fonts/msyhbd.ttc',fontNumber=0)
    gs=f.getGlyphSet();cmap=f.getBestCmap();glyphs=[gs[cmap[ord(ch)]] for ch in s]
    dx=-sum(g.width for g in glyphs)/2;z=h/f['head'].unitsPerEm;out=[]
    for g in glyphs:
        p=Pen(gs);g.draw(p)
        for d in p.paths:
            for k in 'vio':
                d[k]=[[q((x+(dx if k=='v' else 0))*z),q(-y*z)] for x,y in d[k]]
            out.append(d)
        dx+=g.width
    f.close();return out
def fixed(k):return {'a':0,'k':k}
def col(h):return fixed([round(int(h[i:i+2],16)/255,4) for i in (1,3,5)]+[1])
def val(v,t):return v(t) if callable(v) else v
def lerp(a,b,t):return a+(b-a)*t
def smooth(t,a,b):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def gate(t,a=.03,b=.2,c=.77,d=.98):
    return smooth(t,a,b)*(1-smooth(t,c,d))
def curve(*keys):
    def at(t):
        last=keys[0]
        for key in keys[1:]:
            if t<=key[0]:return lerp(last[1],key[1],smooth(t,last[0],key[0]))
            last=key
        return last[1]
    return at
def bounce(t,n):return .5-.5*cos(t*tau*n)
def wave(t,n=1):return sin(t*tau*n)

class Movie:
    def __init__(self,raw,n,title):
        self.data={k:raw[k] for k in ['w','h','ip','op','fr','v']}
        self.data.update(nm=title,ddd=0,assets=[],layers=[],markers=[])
        self.ip,self.op=raw['ip'],raw['op'];self.last=self.op-self.ip-1
        self.n=n;self.at=[i/max(1,self.last) for i in range(self.last+1)]
    def keys(self,fn,rate=18):
        count=min(rate,self.last)
        pairs=[]
        for j in range(count+1):
            i=round(self.last*j/max(count,1))
            obj=fn(self.at[i])
            pairs.append((i+self.ip,obj))
        if all(p[1]==pairs[0][1] for p in pairs):return fixed(pairs[0][1])
        keeps=[pairs[0]]+[b for a,b,c in zip(pairs,pairs[1:],pairs[2:]) if a[1]!=b[1] or b[1]!=c[1]]+[pairs[-1]]
        k=[]
        for i,(frame,v) in enumerate(keeps):
            e={'t':frame,'s':v if isinstance(v,list) else [v]}
            if i<len(keeps)-1:e.update(i={'x':[.68],'y':[.76]},o={'x':[.32],'y':[.24]})
            k.append(e)
        return {'a':1,'k':k}
    def add(self,name,shape,color=G,stroke=None,width=4,x=224,y=268,scale=1,rot=0,alpha=1,rate=18):
        w,h=self.data['w'],self.data['h']
        if isinstance(shape,str):shape=path(shape)
        if isinstance(shape,tuple):
            rx,ry=shape;items=[dict(ty='el',p=fixed([0,0]),s=fixed([rx*2,ry*2]),d=1)]
        elif callable(shape):
            items=[dict(ty='sh',ks=self.keys(shape,rate))]
        else:items=[dict(ty='sh',ks=fixed(d)) for d in shape]
        if color:items.append(dict(ty='fl',c=col(color),o=fixed(100),r=1,bm=0))
        if stroke:items.append(dict(ty='st',c=col(stroke),o=fixed(100),w=fixed(width),lc=2,lj=2,ml=4,bm=0))
        def size(t):
            a=val(scale,t);a,b=a if isinstance(a,tuple) else (a,a)
            return [q(a*100*h/448),q(b*100*w/384),100]
        tr_rate=rate
        tr={'p':self.keys(lambda t:[q((384-val(y,t))*w/384),q(val(x,t)*h/448),0],tr_rate),
            'a':fixed([0,0,0]),'s':self.keys(size,tr_rate),'r':self.keys(lambda t:q(90+val(rot,t)),tr_rate),
            'o':self.keys(lambda t:q(100*max(0,min(1,val(alpha,t)))),tr_rate)}
        layers=self.data['layers']
        layers.insert(0,dict(ty=4,ddd=0,ind=len(layers)+1,nm=name,sr=1,st=0,ip=self.ip,op=self.op,ks=tr,shapes=items,ao=0,bm=0))


# EVA Jester — independently animated eyes, pigment, printed playing cards and cues.
# Only native vector paths, groups, strokes and fills. No external image assets.
import json, sys
from pathlib import Path
from math import atan2, radians, sqrt

W='#fffaea'; I='#160d2e'; U='#642cac'; V='#a46aff'; F='#e7ceff'
A='#52ffe3'; C='#08bedf'; B='#1274ce'; P='#ff3165'; R='#ff6e78'; G='#ffc755'; M='#a6ff8c'
SP='M0 -23Q3 -3 18 0Q3 3 0 23Q-3 3 -18 0Q-3 -3 0 -23Z'
HP='M0 20C-12 12 -25 4 -24 -8C-23 -20 -10 -25 0 -13C8 -26 23 -22 24 -9C25 4 12 12 0 20Z'
DP='M0 -23L16 0L0 23L-16 0Z'
CL='M-7 -4C-19 -26 19 -30 7 -4C31 -12 27 24 3 10Q3 17 10 21H-10Q-3 16 -3 10C-27 25 -31 -13 -7 -4Z'
SD='M0 -23C7 -13 22 -7 22 4C22 17 9 20 3 10Q4 17 10 22H-10Q-3 16 -3 10C-20 23 -30 -2 0 -23Z'
def rect(w,h,r):
    a,b=w-r,h-r
    return f'M{-a} {-h} H{a} Q{w} {-h} {w} {-b} V{b} Q{w} {h} {a} {h} H{-a} Q{-w} {h} {-w} {b} V{-b} Q{-w} {-h} {-a} {-h}Z'
def cl(t):return min(1,max(0,t))
def hold(t,k):
    a,b,c,d=k
    return gate(t,a,b,c,d)
def flutter(t,p=.42,z=.13):return gate(t,p-z*.55,p-.005,p+.017,p+z*.65)
def coord(a,t):return q(val(a,t))
def vector(t,a):
    xy=val(a,t)
    if not isinstance(xy,(list,tuple)):xy=(xy,xy)
    return [q(v*100) for v in xy]
def tr(m,x=0,y=0,r=0,z=1,a=1,rate=15):
    return dict(ty='tr',a=fixed([0,0]),p=m.keys(lambda t:[coord(x,t),coord(y,t)],rate),
            r=m.keys(lambda t:coord(r,t),rate),
            s=m.keys(lambda t:vector(t,z),rate),
            o=m.keys(lambda t:q(100*cl(val(a,t))),rate),sk=fixed(0),sa=fixed(0))
class Draw:
    """Nested shape groups ensure both pips and instruments turn with the card."""
    def __init__(self,m,items=None):
        self.m=m
        self.nodes=[] if items is None else items
    def group(self,**kw):
        items=[tr(self.m,**kw)]
        self.nodes.insert(0,dict(ty='gr',it=items))
        return Draw(self.m,items)
    def p(self,d,ink=None,border=None,w=3,**kw):
        items=[]
        if isinstance(d,str): d=path(d)
        if isinstance(d,tuple):
            items.append(dict(ty='el',d=1,p=fixed([0,0]),s=fixed([2*d[0],2*d[1]])))
        elif callable(d):
            items=[dict(ty='sh',ks=self.m.keys(d,kw.get('rate',20)))]
        else:items=[dict(ty='sh',ks=fixed(h)) for h in d]
        if border:items.append(dict(ty='st',c=col(border),o=fixed(100),w=fixed(w),lc=2,lj=2,ml=4,bm=0))
        if ink:items.append(dict(ty='fl',c=col(ink),o=fixed(100),r=1,bm=0))
        items.append(tr(self.m,**kw))
        self.nodes.insert(0,dict(ty='gr',it=items))
    def l(self,d,ink,w,**kw):self.p(d,None,ink,w,**kw)
    def dot(self,x,y,r,ink,**kw):self.p((r,r),ink,x=x,y=y,**kw)
def layer(m,title,x=224,y=192,z=1,r=0,a=1,rate=20):
    m.add(title,[],None,x=x,y=y,scale=z,rot=r,alpha=a,rate=rate)
    return Draw(m,m.data['layers'][0]['shapes'])

TAGS={
1:'断链提示和绑定文字常亮',4:'星屑交错，双眼轻眨再补一拍',5:'半睁的眼睛左右游移，沙漏翻转，砂粒落下',
6:'向主驾偏头，转出薄荷绿麦克风',7:'主驾麦克风随说话节奏伸缩，声纹从左向右传播',8:'左眼笑着回应，收回麦克风',
9:'向副驾抬眉，翻出珊瑚色麦克风',10:'副驾麦克风轻摆，右边的声纹向内回荡',11:'向副驾眨眼回应，话筒翻回牌背',
12:'礼帽朝主驾驶偏转，白手套探头挥动两次',13:'帽子从右侧跳入，手指随腕摇摆，右眼眨一下',14:'白手套连挥三次，把一颗红心送走',
22:'先向左偷看，再向右瞄，菱形光标跟着视线跳动',24:'双眼慢慢呼吸，月牙和三个睡意符号从牌中升起',25:'金色日出唤醒双眼，阳光穿过云层',
27:'跟随折线导航，绿色箭头落在地图转角',28:'蓝色车窗沿倾斜导轨升降，眼睛跟着向下看',29:'座椅靠背向后舒展，双箭头提示调节方向',30:'座椅下翻出三股薄荷绿凉风',
31:'三滴汗先后滑落，双眼尴尬偏向左右',37:'红色肩带斜跨在座椅上，卡扣在腰部合拢',40:'困倦眯眼后突然睁大，咖啡杯口升起热气',41:'视线分散后回正，红色警示牌亮起',
42:'眼睛追逐两道上升的箭头',43:'眨眼后向下看，两道箭头落入底线',46:'眼睛眯起，白手套挡住张开的嘴打哈欠',
50:'双眼笑弯，红色笑弧大幅弹起，星芒闪动',53:'香氛牌亮起，五片花瓣旋转，两条香气向外舒展',54:'银色方向盘缓慢左右转动，热浪依次变亮',
58:'紫牌飞入，翻出戴着音符的耳机',59:'耳机跟拍，音符上下跳动，声柱依次弹起',60:'耳机随着余拍转回紫色牌背',
61:'鼓牌升起，鼓槌向两边打开',62:'鼓槌轮流敲打，鼓面随节拍弹动',63:'收拢鼓槌，小鼓牌转身退场',
69:'绿色听筒左右轻摇，三道弧形声波依次传出',74:'巡航车辆沿两条车道线行进，车距刻度轮流点亮',
100:'转向主驾，扬声器朝左播报，青色声波逐层展开',101:'转向副驾，右侧珊瑚声浪连续三拍',
102:'左右挑眉换边，三张牌依次散开，亮出大问号',104:'两只白手套捧住扑克牌红心，心跳三次',105:'泪珠依次落下，白手套抬起来揉眼',
106:'圆嘴噘起，粉色泡泡一颗颗往上飞',107:'两边笑眼交替蹦跳，彩色纸屑像礼花飞开',108:'放大镜扫过黑桃牌，交叉光斑掠过镜面',
109:'单边眉毛抬起，手套悄悄遮住笑弧',118:'手套轻轻撒娇摇晃，桃心浮上去',119:'三个扇叶转动，吹出弯曲的青色气流',120:'断链卡逐渐合拢，进度光环轮流明灭',121:'右声道话筒从牌中弹出，再听完收回',
122:'双眼从一点星光舒展，金铃小丑冠缓缓出现',123:'视线跟着三颗彩钻向下俯冲',124:'追着轨迹上的星芒向上看',125:'左声道话筒转出，声纹提起后消失',
126:'金色榔头和银色扳手交叉致意',127:'转出萨克斯金管，吹口扬起',128:'萨克斯弯管跟拍，三颗活键跳动，音符飞出',129:'金管下沉，最后一个音符飘走'}
TRIOS=[(6,7,8),(9,10,11),(58,59,60),(61,62,63),(127,128,129)]
def phase(n):
    for s in TRIOS:
        if n in s:return s.index(n)
    return -1
def show(n,t):
    p=phase(n)
    if p==0:return smooth(t,.015,.36)
    if p==1:return 1
    if p==2:return 1-smooth(t,.615,1)
    if n==24:return 1
    return gate(t,.01,.16,.84,.99)
def pose(n,t,s):
    # s=-1 left, s=1 right. Motion cues are keyed separately for each event.
    a=show(n,t);u,v,w=wave(t),wave(t,2),wave(t,3)
    j=sin(pi*t);b=bounce(t,2)
    x=y=rot=bl=joy=sly=lift=0;z=1
    if n==1:y=-77;z=.71;lift=.8 if s==-1 else .3;sly=.42 if s==-1 else 0
    elif n==4:bl=max(flutter(t,.36,.115),flutter(t,.79,.10));y=4*u;rot=s*2*v;lift=.3*(1-b)
    elif n==5:sly=.91*a;x=curve((0,0),(.22,21),(.41,21),(.55,-26),(.75,-26),(1,0))(t);rot=s*6*a;y=4*u;lift=a if s==1 else 0;bl=flutter(t,.62)
    elif n in (6,7,8,9,10,11,121,125):
        d=-1 if n in (6,7,8,125) else 1
        l=phase(n);freq=2 if d<0 else 3
        x=d*(a*25+6*wave(t,freq)*j)
        y=-s*d*6*a-5*wave(t,freq);rot=-d*6*a;lift=(.65+.27*wave(t,2))*a if s==d else .15*a
        if l==0:bl=flutter(t,.32)
        if l==1:sly=.24*bounce(t,freq);joy=.08*bounce(t,2)
        if l==2:joy=(.67 if d<0 else .44)*j;bl=.9*j*j if d==1 and s==1 else 0
        if l==-1:bl=flutter(t,.56) if s==d else 0;joy=.35*bounce(t,2)
    elif n in (12,13,14,118):
        d=-1 if n==12 else 1
        joy=a*(.82+.1*v) if n!=118 else (.54+.24*v)*a
        bl=flutter(t,.58,.19) if n in (13,118) and s==1 else 0
        x=(d*21 if n<14 else 16*v)*a;rot=(d*4+7*v)*a;y=(-6*w+5*s*v)*a;lift=.4*a
    elif n==22:
        x=curve((0,0),(.21,-41),(.4,-41),(.56,40),(.78,40),(1,0))(t);rot=-x*.15
        bl=flutter(t,.48);y=-5*a;lift=abs(x)/46 if x*s>0 else 0
    elif n==24:bl=.91+.07*b;joy=.27;y=10*u;rot=4*s+4*u;z=.97+.04*u
    elif n==25:bl=max(1-smooth(t,.13,.32),flutter(t,.62));joy=.35*a;y=-8*u;lift=.96*a;z=1+.09*a
    elif n==27:x=26*a*u;rot=-9*a*u;y=-8*v;lift=(.5+.4*u)*a;bl=flutter(t,.66)
    elif n==28:y=12*a*v;lift=.5*a*b;bl=flutter(t,.27)
    elif n==29:rot=-12*a*b;y=8*a*b;x=14*a*b;sly=.54*a*b
    elif n==30:joy=.66*a;x=6*w;rot=4*w;y=-8*b*a
    elif n==31:sly=.8*a if s==-1 else .2*a;rot=-s*10*a;lift=.9*a if s==1 else 0;x=11*w;y=4*v;bl=flutter(t,.63)
    elif n==37:y=-8*b*a;lift=.62*a;rot=9*s*a;bl=flutter(t,.24);sly=.27*a
    elif n==40:
        bl=max(gate(t,.07,.27,.36,.44),flutter(t,.63));rot=6*s*a;y=12*bl-8*gate(t,.39,.44,.53,.58);lift=.82*gate(t,.36,.43,.52,.76)
    elif n==41:x=31*a*wave(t,2)*gate(t,.08,.19,.55,.64);sly=.6*gate(t,.03,.17,.39,.49);rot=-s*7*a;lift=.83*a
    elif n in (42,43,123,124):
        d=-1 if n in (42,124) else 1
        y=d*a*(29+4*v);rot=-s*7*a*d;bl=flutter(t,.29 if d==1 else .64)
        x=15*v if n>116 else 0;lift=.48*a
    elif n==46:bl=.93*gate(t,.19,.36,.57,.78);rot=-s*7*a;joy=.36*a;y=-10*a*b
    elif n in (50,107):
        joy=a;rot=(6*v if n==107 else 5*s*w)*a;x=18*v*a if n==107 else 0
        y=-13*bounce(t,3)*a;bl=flutter(t,.47) if n==107 and s==-1 else 0;lift=.7*a
    elif n==53:bl=.8*gate(t,.34,.47,.62,.74);joy=.6*a;rot=7*u*a;y=-7*a;x=15*u*a
    elif n==54:y=-6*a*b;rot=-9*a*v;x=14*a*v;bl=flutter(t,.42)
    elif n in range(58,64) or n in (127,128,129):
        f=phase(n);band=0 if n<61 else 1 if n<64 else 2
        beat=(u,v,w)[band];subbeat=bounce(t,band+2)
        x=(14,7,-13)[band]*beat*a;y=(-10*subbeat+4*s*beat)*a;joy=(.58+.22*subbeat)*a
        if band==1:joy=(.23+.56*subbeat)*a;sly=.3*a if s==-1 else 0
        if band==2:joy=.65*a if s==1 else .32*a;sly=.54*a if s==-1 else 0
        rot=(7+band*2)*beat*a;lift=.34*a
        bl=flutter(t,.68,.18) if s==1 and f==1 else 0
    elif n==69:rot=-8*a;x=-16*a;y=-4*w;bl=flutter(t,.26);lift=(.28+.43*b)*a
    elif n==74:rot=-7*s*a;sly=.38*a;x=10*v*a;bl=flutter(t,.55);lift=.42*a
    elif n in (100,101):
        d=-1 if n==100 else 1;x=d*(28+6*w)*a;rot=-5*d*a;joy=.31*a;lift=.28*a;y=6*wave(t,2 if d==1 else 3)*a;bl=flutter(t,.58)
    elif n==102:
        tilt=1-2*smooth(t,.38,.52);x=17*tilt*a;rot=-10*tilt*a
        sly=a*.84 if s*tilt>0 else 0;lift=a*(1-s*tilt)*.46;y=(10*s*tilt+5*v)*a;bl=flutter(t,.45)
    elif n==104:joy=.71*a;y=-8*bounce(t,3)*a;rot=-5*s*a;lift=.42*a
    elif n==105:sly=.31*a;rot=s*13*a;x=-12*a;y=6*w*a;bl=flutter(t,.42)
    elif n==106:sly=(.73 if s==1 else .39)*a;rot=-s*8*a;x=16*a;y=7*u*a;lift=.6*a
    elif n==108:bl=.75*a if s==-1 else 0;lift=.76*a if s==1 else 0;x=-16*a+13*v*a;rot=-6*a;y=-6*u
    elif n==109:joy=.62*a;rot=-12*a;y=-8*w*a;x=9*a;bl=gate(t,.31,.4,.68,.78) if s==1 else 0;lift=.6*a
    elif n==119:x=16*w*a;y=-7*b*a;rot=6*w*a;joy=.61*a;bl=flutter(t,.28)
    elif n==120:rot=s*6*a;lift=.54*a;y=6*v;x=8*a;bl=flutter(t,.49)
    elif n==122:joy=.72*a;x=7*u;y=-12*b*a;lift=.65*a;bl=1-smooth(t,.04,.23)
    elif n==126:joy=.58*a;rot=8*w*a;bl=flutter(t,.56);y=-9*bounce(t,4)*a;x=11*u*a
    else:raise ValueError(n)
    if n not in (1,4,22,42,43,123,124):
        y-=a*(68 if n not in (50,107,105,106,109,31,46) else 44)
        z*=1-a*(.205 if n not in (50,107,105,106,109,31,46) else .09)
    return (224+x+86*s,192+y,z,rot,cl(bl),cl(joy),cl(sly),cl(lift))


def face(m):
    n=m.n
    for s in (-1,1):
        @lru_cache(None)
        def P0(t):return pose(n,t,s)
        def E(t):
            bl,joy,sly,lift=P0(t)[4:]
            sly*=1-.65*bl
            H=lerp(lerp(59,15.5,joy)*(1-.52*sly),7.2,bl)
            W=41*(.948+.28*joy+.14*sly+.055*bl)
            arc=(32*joy+8*bl)*(1-.45*sly)
            return W,H,arc,-H-.60*arc,H-.60*arc,bl,joy,sly,lift
        def shape(t):
            w,h,a,top,bot,b,j,r,_=E(t)
            v=[[-w,.62*a-15*r],[0,top],[w,.62*a+14*r],[0,bot]]
            ins=[[-w,lerp(h*.73+.64*a,.63*a+3,j)-r*16],[-w*.68,top-r*3],[w,lerp(-h*.56,.63*a,j)+18*r],[w*.56,bot-j*7]]
            outs=[[-w,lerp(-h*.58,.62*a-r*15,j)],[w*.69,top+14*r],[w,lerp(h*.76+.62*a,.62*a+3,j)+7*r],[-w*.62,bot-7*j]]
            return dict(v=[[q(a),q(b)] for a,b in v],i=[sub(p,vv) for p,vv in zip(ins,v)],o=[sub(p,vv) for p,vv in zip(outs,v)],c=True)
        f=layer(m,'左眸' if s<0 else '右眸',lambda t:P0(t)[0],lambda t:P0(t)[1],lambda t:(-s*P0(t)[2],P0(t)[2]),lambda t:P0(t)[3],rate=24)
        # The indigo contour, pigment and crisp white lens share one eyelid spline.
        rate=31
        f.p(shape,'#452681','#723fc1' if s<0 else '#552c9e',24,rate=rate)
        top=f.group(x=-2,y=lambda t:E(t)[3]+5,r=lambda t:-3+5*E(t)[8],z=lambda t:(E(t)[0]/40,1.12+.12*E(t)[8]),rate=rate)
        top.p('M-34 17Q-22 1 -14 -13L-9 -30L-7 -23L-2 -39Q7 -21 16 -10Q27 4 33 16Q1 10 -34 17Z',C)
        top.p('M-1 -30Q2 -12 19 8L2 2Z',B)
        top.p('M-29 8Q-14 -12 -9 -20L-18 0ZM-2 -39L2 -27L-6 -25Z',A)
        bot=f.group(x=-4,y=lambda t:E(t)[4]-5,r=4,z=lambda t:(E(t)[0]/39,1.04 if s<0 else .87),rate=rate)
        bot.p('M-32 -9Q-23 5 -14 15L-10 25L-9 18L-5 44L5 21L11 15L10 20L23 2L32 -9Q2 -3 -32 -9Z',C)
        bot.p('M-14 -6L-4 32L-2 14L13 0Z',B)
        bot.p('M-6 32L-5 44L3 25L-3 34ZM1 23L9 9L7 17Z',A)
        bot.p('M-8 45L-3 50L-6 58L-11 52Z',A if s<0 else V)
        brush=f.group(x=-14,y=lambda t:E(t)[3]-33-8*E(t)[8],r=lambda t:2-8*E(t)[8]+10*E(t)[7],z=lambda t:(E(t)[0]/43,.93+.09*E(t)[8]),rate=rate)
        brush.p('M-57 28Q-51 -7 -21 -10C5 -14 17 -2 37 -8C28 1 5 7 -15 7Q-43 7 -57 28Z',P)
        brush.p('M-47 8Q-33 -16 -10 -9L25 -5L7 0Q-32 -6 -47 8Z',R)
        brush.p('M-46 5Q-34 -10 -13 -6L-3 -4Q-31 -4 -46 5Z','#ffdda4')
        lash=f.group(x=lambda t:-E(t)[0]-3,y=lambda t:E(t)[2]*.62-15*E(t)[7],r=-10)
        lash.p('M-21 -19Q-12 -3 8 -9L9 9Q-13 7 -21 -19Z',V)
        lash.p('M-20 -6L-5 8L-14 4Z',A)
        f.p(shape,'#72f9c0',I,10,rate=rate)
        f.p(shape,W,y=-2.1,rate=rate)
def blinkstars(m):
    n=m.n
    group=next((trio[0] for trio in TRIOS if n in trio),n)
    for i,(x,y) in enumerate([(44,75),(401,294),(48,310),(401,76)]):
        k=.45+i*.123+group*.77
        layer(m,'游动的花色',lambda t:x+9*cos(t*tau+k),lambda t:y+12*sin(t*tau+k),
          z=lambda t:(.38+.24*bounce(t+k,2))*(.84 if i>1 else 1),r=lambda t:18*sin(t*tau+k),
          a=lambda t:.53+.33*bounce(t+k,2),rate=10).p([SP,DP,HP,SP][i],[V,M,R,A][i])
def grin(m,x,y,scale,ang=0,alpha=1):
    h=layer(m,'歪笑',x,y,scale,ang,alpha)
    h.p('M-70 -13C-48 18 -5 22 36 2Q59 -10 67 -25Q55 9 18 22C-20 35 -59 18 -70 -13Z',P)
    h.l('M-77 -4Q-73 -17 -59 -15M57 -24Q69 -33 74 -20',R,6)
    h.l('M-42 14Q-14 30 15 18','#ffbdad',3)
def card(m,n):
    # Turn the entire card including all printed matter, using distinct faces.
    # Reveal, playing and dismissal sequences have identical boundary poses.
    ph=phase(n)
    idx=next((trio[0] for trio in TRIOS if n in trio),n)
    nohide=n in (24,)
    def stage(t):
        if ph==0:return smooth(t,.015,.37)
        if ph==1:return 1
        if ph==2:return 1-smooth(t,.63,1)
        if nohide:return 1
        return gate(t,0,.17,.84,.999)
    def flip(t):
        flip=1
        if ph==0:flip=smooth(t,.248,.619)
        elif ph==2:flip=1-smooth(t,.29,.71)
        elif ph!=1 and not nohide:flip=gate(t,.125,.287,.748,.878)
        return cos(pi*flip)
    d=-1 if n in (6,7,8,100,125) else 1 if n in (9,10,11,101,121) else 0
    ang=(-1 if idx%2==0 else 1)*(-3 if not d else 0)
    freq=2 if idx in (58,61) else 1
    def fx(t):return 224+(d*37 if d else 0)+(1-stage(t))*(62 if idx%2 else -62)+wave(t,freq)*6*stage(t)
    def fy(t):return 280+204*(1-stage(t))-bounce(t,freq*2)*5*stage(t)
    def fr(t):return ang+(1-stage(t))*(34 if idx%2 else -32)+wave(t,freq)*5*stage(t)
    def sco(t):
        z=(.935+.033*bounce(t,freq*2))*(.85+.15*stage(t))
        return z*(.037+.963*abs(flip(t))),z
    def opacity(t):return smooth(stage(t),.04,.35)
    card=layer(m,'翻牌 · '+TAGS[n],fx,fy,sco,fr,opacity,rate=min(65,m.last))
    card.p(rect(73,84,15),U,'#472273',4,y=4)
    card.p(rect(73,84,15),'#f7eefe',W,3)
    ac=[U,'#ec315a','#0e845e'][idx%3]
    card.l(rect(67,77,12),ac,2.5)
    face=card.group(a=lambda t:1-smooth(flip(t),-.12,.12),rate=min(65,m.last))
    for s in (-1,1):
        face.p([SD,HP,CL,DP][idx%4],ac,x=53*s,y=62*s,z=.43,r=180 if s==1 else 0)
    face.p('M-35 -66H-6L0 -70L6 -66H34M-34 66H-6L0 70L6 66H35',None,ac,2)
    art=face.group(z=.95)
    if ph!=1 and not nohide:
        back=card.group(a=lambda t:smooth(flip(t),-.12,.12),rate=min(65,m.last))
        back.p(rect(68,79,13),'#532394',U,2)
        back.l(rect(62,72,10),F,1.7)
        back.l('M-58 -12L0 -68L58 -12L0 47ZM-58 12L0 -47L58 12L0 68ZM-56 -41L51 62M-56 41L51 -62M56 -41L-51 62M56 41L-51 -62',V,1.5)
        back.p('M0 -52L41 0L0 52L-41 0Z',I,M,4)
        back.p(SP,M,z=1.5)
        for s in (-1,1):back.p(SP,W,x=s*46,y=s*53,z=.51)
    return art

def note(g,x=0,y=0,ink=U,z=1,r=0):
    a=g.group(x=x,y=y,z=z,r=r)
    a.p('M-13 12V-20L18 -26V4H12V-14L-7 -10V12Z',ink)
    a.p((9,7),ink,x=-16,y=12,r=-12)
    a.p((9,7),ink,x=9,y=6,r=-12)
def beam(g,x,y,k):
    g.l('M-8 0H8M0 -8V8',I,5,x=x,y=y,z=k)
def wind(g,x=0,y=0,z=1,ink=B):
    v=g.group(x=x,y=y,z=z)
    for i in range(3):
        v.l('M0 14C9 4 -9 -1 0 -16',ink,5,x=(i-1)*18,y=lambda t:-10*bounce(t-.08*i,2),a=lambda t:.35+.65*bounce(t-.08*i,2))
def route(g):
    g.p('M-51 -30L-18 -48L17 -33L52 -48V35L17 51L-17 36L-51 49Z','#91eaca',I,5)
    g.p('M-18 -48L17 -33V51L-17 36Z','#ffedb2')
    g.l('M-17 -43V35M17 -28V46',I,2)
    g.l('M-34 26L-21 13L4 13L28 -17',U,6)
    g.dot(28,-17,8,P)
    g.p('M-16 14L0 -21L16 14L0 7Z',C,I,4,x=lambda t:-28+51*bounce(t,1),y=lambda t:17-26*bounce(t,1),r=lambda t:8+52*bounce(t,2))
def chair(g):
    g.p('M-32 -21Q-29 -28 -17 -23L-6 12L31 8Q46 11 36 25L-6 31Q-19 34 -23 20Z',U,I,5)
    g.p(rect(12,10,6),V,I,4,x=-29,y=-39)
    g.p('M-18 31H17L24 43H-24Z',B,I,4)
    g.l('M-23 -16L-12 19L29 16',F,4)
def speaker(g,d):
    g.p('M-42 -14H-25L-2 -34Q5 -39 5 -29V29Q5 39 -2 34L-25 14H-42Z',C if d<0 else R,I,5)
    g.l('M-24 -10V10',I,4)
    for j in range(3):
        p=13+j*14; h=10+j*11
        g.l(f'M{p} {-h}Q{p+h*.77} 0 {p} {h}',U,5,a=lambda t:.25+.75*bounce(t-j*.08,2 if d<0 else 3))
def instrument(m,n,g):
    phaseid=phase(n)
    if n in (58,59,60):
        h=g.group(r=lambda t:9*wave(t,2))
        h.l('M-47 12V-6C-47 -64 47 -64 47 -6V12',I,12)
        h.l('M-47 12V-6C-47 -64 47 -64 47 -6V12',V,6)
        h.l('M-28 -36Q0 -52 28 -36',W,3)
        for d in (-1,1):
            h.p(rect(12,22,8),C if d<0 else P,I,5,x=45*d,y=12,r=-d*9)
            h.l('M0 -8V8',W,4,x=45*d,y=12,r=-d*9)
        note(h,y=lambda t:6-8*bounce(t,4),r=lambda t:12*wave(t,2),ink=U)
        for i in range(5):
            g.l('M0 0V-15',P if i==2 else U,5,x=(i-2)*10,y=53,z=lambda t:(1,.25+.75*bounce(t-i*.06,3)))
    if n in (61,62,63):
        h=g.group(y=lambda t:5+4*bounce(t,4),r=lambda t:4*wave(t,2))
        h.p('M-48 -4V31Q0 51 48 31V-4Z',P,I,5)
        h.l('M-45 3L-24 32L0 8L24 32L45 3',G,5)
        h.p((48,15),W,I,4,y=-5)
        h.l('M-44 28Q0 43 44 28',I,3)
        for d in (-1,1):
            stick=g.group(x=d*49,y=-42,r=lambda t:-d*(12+23*(1+d*wave(t,2))),z=(-d,1),rate=26)
            stick.l('M-4 0H51',I,9);stick.l('M-4 0H51',G,5);stick.p((8,7),G,I,3,x=51)
            g.l('M-10 -10L-14 -18M5 -11L9 -18',P,4,x=d*22,y=-8,a=lambda t:cl(2*d*wave(t,2)-.8),rate=22)
    if n in (127,128,129):
        h=g.group(r=lambda t:10*wave(t,2))
        horn='M-42 -48H-27Q-20 -48 -18 -31L-8 24C-4 52 34 47 34 13'
        h.l(horn,I,23);h.l(horn,G,15)
        h.l('M-45 -48H-37',U,14)
        h.p('M8 -13L52 -23L39 14L26 18Z',G,I,5)
        h.p((25,7),'#d76120',I,4,x=29,y=-16,r=-12)
        h.l('M-14 -24L-6 17Q-2 41 19 37',W,3)
        for i in range(3):h.p((5,4),U,I,1.5,x=lambda t:-23+i*3+4*bounce(t-i*.09,3),y=i*13-17)
        note(h,30,lambda t:-42-6*bounce(t,2),P,z=.51,r=-8)


def symbols(m,n,g):
    if n in (58,59,60,61,62,63,127,128,129):instrument(m,n,g)
    elif n==5:
        h=g.group(r=lambda t:180*smooth(t,.41,.58))
        h.p('M-30 -38H30C30 -9 7 -11 7 0C7 12 30 8 30 38H-30C-30 9 -7 13 -7 0C-7 -11 -30 -12 -30 -38Z','#beeeff',I,5)
        h.p('M-20 -20H20L0 -4Z',G,z=lambda t:(1,.2+.8*bounce(t+.25,1)))
        h.p('M-21 33L0 12L21 33Z',G,z=lambda t:(1,.4+.6*bounce(t-.25,1)))
        h.dot(0,lambda t:-2+16*bounce(t,3),3,'#ed902d')
        h.l('M-36 -41H36M-36 41H36',I,12);h.l('M-36 -41H36M-36 41H36',V,5)
    elif n in (6,7,8,9,10,11,121,125):
        d=-1 if n in (6,7,8,125) else 1
        h=g.group(x=11*d,r=lambda t:4*d*wave(t,2),y=lambda t:-3*bounce(t,3))
        h.p(rect(15,30,15),A if d<0 else R,I,5,y=-13)
        h.l('M-8 -27H-3M-9 -16H-4M-9 -5H-4M4 -27H9M4 -16H9M4 -5H9',I,3)
        h.l('M-26 -4C-26 40 26 40 26 -4M0 30V45M-15 45H15',U,7)
        for i in range(3):
            g.l('M0 -22V22',U if i!=1 else P,5,x=-d*(26+i*11),y=-6,z=lambda t:(1,.17+.85*bounce(t-i*.073,2 if d<0 else 3)),rate=21)
    elif n in (12,13,14,118):
        g.p(HP if n in (14,118) else DP,P,I,3,z=lambda t:1.31+.3*bounce(t,3))
    elif n==24:
        g.p('M2 -41C-23 -28 -13 19 36 16C4 65 -69 4 2 -41Z',G,I,5,x=-4,y=6)
        g.p(SP,V,z=lambda t:.51+.23*bounce(t,2),x=24,y=-18)
        g.p(SP,C,z=.35,x=43,y=-40)
    elif n==25:
        h=g.group(y=lambda t:10-31*smooth(t,.17,.5))
        for i in range(8):
            h.l('M0 -34V-45','#d26711',6,r=lambda t:i*45+t*90)
        h.dot(0,0,26,G)
        h.l('M-20 -5Q-16 -19 -4 -20',W,4)
        g.p('M-46 22Q-53 4 -31 4Q-14 -19 6 4Q36 -8 31 15Q58 21 38 35H-40Z','#d7eeff',B,4,x=lambda t:-8*wave(t,1))
    elif n==27:route(g)
    elif n==28:
        g.p('M-38 -29L34 -44Q46 -45 46 -33V35H-48Z',I,I,5)
        g.p('M-32 -20L35 -35V25H-39Z','#7862c9')
        rise=lambda t:27*bounce(t,2)
        def glass(t):
            v=rise(t)
            return path(f'M-31 {q(-17+v)}L32 {q(-32+v)}V22H-36Z')[0]
        g.p(glass,A)
        g.l('M-30 -17L32 -32',W,4,y=rise)
        g.l('M-10 -6L0 4L10 -6M-10 5L0 15L10 5',I,5,y=lambda t:8*bounce(t,2))
    elif n in (29,30):
        h=g.group(x=-9,r=(lambda t:-10*bounce(t,2)) if n==29 else 0);chair(h)
        if n==29:
            g.l('M9 -25H43M19 -34L9 -25L19 -16M33 -34L43 -25L33 -16',P,6,x=lambda t:5*wave(t,2))
        else:wind(g,16,-14,.77)
    elif n==37:
        g.p(rect(32,45,16),U,I,5)
        g.p((14,14),G,I,4,y=-23)
        g.p('M-23 33V6Q0 -15 23 6V33Z',W,I,4)
        g.l('M-35 17L34 22M31 -38L-27 30',P,10)
        g.p(rect(10,7,3),G,I,3,x=lambda t:4-23*gate(t,.24,.41,.77,.93),y=21,r=6)
    elif n==40:
        h=g.group(y=13)
        h.p((17,14),None,I,7,x=30,y=6)
        h.p('M-37 -13H31L26 15Q-2 40 -31 15Z',G,I,5)
        h.p((34,9),'#7a3d21',I,5,x=-3,y=-14)
        h.l('M-43 32H40',U,6)
        wind(g,-4,-29,.67,P)
    elif n==41:
        h=g.group(z=lambda t:.9+.16*bounce(t,3))
        h.p('M-48 26L-9 -42Q0 -55 9 -42L48 26Q56 40 40 40H-40Q-56 40 -48 26Z',P,I,5)
        h.l('M0 -20V5',W,10);h.dot(0,22,6,W)
    elif n==53:
        g.p(rect(34,28,12),'#ae78ed',I,5,y=16)
        g.p(rect(16,9,5),G,I,4,y=-21)
        g.l('M0 -25V-37H-17',I,6)
        for j in range(5):
            g.p((7,12),P if j%2 else '#ffb4dd',x=lambda t:11*sin(tau*j/5+t*3),y=lambda t:16-11*cos(tau*j/5+t*3),r=lambda t:j*72+t*172)
        g.dot(0,16,6,G)
        for i in range(3):g.dot(lambda t:-24-11*bounce(t+i*.11,2),lambda t:-34-12*bounce(t+i*.11,2),4-i*.7,U)
    elif n==54:
        w=g.group(r=lambda t:21*wave(t,2))
        w.p((42,42),None,I,12);w.p((42,42),None,'#8a5ece',6)
        w.l('M-38 -6L0 6L38 -6M0 6V40',I,10)
        w.p((13,12),G,I,4)
        wind(g,0,-18,.75,P)
    elif n==69:
        h=g.group(r=lambda t:8*wave(t,3),x=-5,y=4)
        h.p('M-30 -40L-11 -20Q-8 -17 -18 -11Q-12 11 10 18L21 9L43 26Q45 35 28 41C-5 45 -50 -1 -43 -29Q-40 -41 -30 -40Z',M,I,5)
        h.l('M-37 -16Q-27 9 -15 15',W,5)
        for i in range(3):g.l('M-6 -22Q20 -20 22 6',U,5,x=8+10*i,y=-6-10*i,a=lambda t:.3+.7*bounce(t-i*.06,3))
    elif n==74:
        g.l('M-25 -8L-50 50M25 -8L50 50',I,5)
        for i in range(3):g.l('M-18 0H18',U if i==0 else B,5,y=13+i*12,a=lambda t:.15+.85*bounce(t+i*.072,2))
        car=g.group(x=lambda t:4*wave(t,2),y=-25)
        car.p('M-38 9V-3L-28 -18Q-25 -23 -17 -23H17Q25 -23 28 -18L38 -3V18H-38Z',C,I,4)
        car.p('M-26 -5L-20 -16H20L26 -5Z',I)
        car.l('M-30 7H-19M19 7H30',W,6)
    elif n in (100,101):
        d=-1 if n==100 else 1
        speaker(g.group(z=(d,1)),d)
    elif n==102:
        h=g.group(r=lambda t:12*wave(t,2),z=lambda t:.98+.07*bounce(t,3))
        d='M-28 -20C-26 -55 31 -56 28 -23C27 -4 2 -8 1 16'
        h.l(d,I,22);h.l(d,V,14);h.l('M-23 -25Q-16 -39 -5 -38',F,4)
        h.p(DP,P,I,3,z=.49,y=40)
    elif n==108:
        g.p(SD,U,I,3,z=1.8)
    elif n==119:
        h=g.group(r=lambda t:t*1080)
        for i in range(3):h.p('M-4 -7C-30 -14 -24 -46 5 -47C25 -48 39 -30 16 -18L6 -6Z',C,I,4,r=i*120)
        g.p((11,11),G,I,5)
    elif n==120:
        h=g.group(r=lambda t:-32+35*smooth(t,.37,.74))
        h.l('M-28 7H-12C0 7 0 -9 -12 -9H-31Q-45 0 -30 7M28 7H12C0 7 0 -9 12 -9H31Q45 0 30 7',U,7)
        h.l('M-12 -1H12',B,6,a=lambda t:smooth(t,.3,.7))
        for i in range(10):
            a=i*tau/10
            g.p((4.3,4.3),P if i%2 else B,x=49*cos(a),y=49*sin(a),a=lambda t:.25+.75*bounce(t-i*.05,2))
    elif n==122:
        h=g.group(r=lambda t:7*wave(t,2),y=lambda t:-7*bounce(t,2))
        h.p('M-18 14Q-4 -64 25 -29Q6 -34 7 11Z',P,I,3)
        h.p('M-24 8Q-47 -6 -49 -1Q-43 -41 0 6Q36 -45 48 -3Q31 -12 23 12Z',U,I,4)
        h.p('M0 6Q36 -45 48 -3Q31 -12 23 12L3 14Z',C,I,4)
        h.p(rect(26,8,4),G,I,4,y=14)
        h.p(DP,P,z=.45,y=14)
        for x,y in [(-48,0),(24,-26),(48,-1)]: h.p((6,6),G,I,2,x=x,y=y)
        h.p('M-22 29Q1 47 23 28Q5 59 -22 29Z',R)
    elif n==126:
        a=g.group(r=lambda t:-44+10*wave(t,2))
        a.l('M0 48V-31',I,18);a.l('M0 47V-31',G,11)
        a.p(rect(26,12,4),V,I,5,y=-28)
        b=g.group(r=lambda t:43+12*wave(t,2))
        b.l('M0 48V-24',I,18);b.l('M0 47V-24',C,11)
        b.p('M-17 -51L-15 -32L0 -25L15 -32L17 -51C41 -4 -41 -4 -17 -51Z',C,I,4)
    else:raise KeyError(n)


def spectacle(m):
    n=m.n;on=lambda t:show(n,t)
    hand=assemble(m)
    if n==1:
        for i,line in enumerate(['请在极+/极物','完成绑定']):m.add('绑定提示',text(line,32),W,x=224,y=271+i*45)
        m.add('断链','M-17 -2L-29 -14Q-48 -40 -21 -42L1 -22M17 2L29 14Q48 40 21 42L-1 22M-6 8L-15 17M7 -8L15 -17',None,A,9,x=224,y=208,scale=.59)
    elif n in (4,22,42,43,123,124):
        if n==4:
            for s in (-1,1):
                layer(m,'小钻',lambda t:224+158*s+10*wave(t,2),lambda t:210+25*s*wave(t),.55,r=lambda t:14*wave(t,2),a=lambda t:.33+.56*bounce(t,2)).p(DP,P if s<0 else A)
            return
        d=1 if n in (43,123) else -1
        for j in range(3):
            if n==22:
                x=lambda t:224+(1 if t>.49 else -1)*(28+14*j+10*bounce(t,2))
                y=320
            else:
                x=lambda t:224+29*wave(t) if n>116 else 224
                y=lambda t:192+d*(69+26*j+18*bounce(t,1))
            h=layer(m,'眼神轨迹',x,y,.61 if n>116 else 1,
                (lambda t:-90 if t<.49 else 90) if n==22 else 0 if d<0 else 180,
                lambda t:on(t)*(.28+.72*bounce(t-j*.07,2))*(1-flutter(t,.49,.16) if n==22 else 1))
            if n>116:h.p(SP if n==124 else DP,[W,A,P][j])
            else:h.l('M-16 5L0 -6L16 5' if n!=22 else 'M-15 4L0 -4L15 4',[A,V,R][j],7)
    elif n in (12,13):
        d=-1 if n==12 else 1
        a=curve((0,0),(.17,-9),(.28,19),(.42,-23),(.57,20),(.71,-12),(.81,5),(1,12)) if d<0 else curve((0,-16),(.13,12),(.22,-15),(.37,22),(.50,-18),(.60,11),(.77,-17),(1,10))
        fx=lambda t:224+d*43+7*wave(t,2)
        fy=lambda t:465-162*gate(t,.01,.2,.8,1)
        h=layer(m,'礼帽',fx,fy,1,r=lambda t:4*wave(t,2),rate=26)
        h.p('M-67 0L-55 58Q0 83 55 58L67 0Z',U,V,4)
        h.p('M-50 7L-41 58L-18 64L-20 13Z','#8c4ad4')
        h.p('M-64 12Q0 32 64 12L59 29Q0 53 -59 29Z',M)
        h.p((87,21),I,V,4)
        h.p((73,14),None,U,2)
        h.p(DP,P,W,3,y=32,z=.91);h.p(SP,W,y=32,z=.38)
        g=lambda t:gate(t,.10,.28,.72,.89)
        hand('open',lambda t:fx(t)-d*a(t)*.23,lambda t:fy(t)-9*g(t),-d,lambda t:-d*a(t),lambda t:1.06*g(t),g,lambda t:.9*wave(t,3)-1.6*(1-g(t)))
        for s in (-1,1):
            layer(m,'动作弧',lambda t:fx(t)+s*(105+7*wave(t,3)),lambda t:fy(t)-64,z=(s,1),a=lambda t:g(t)*(.36+.61*bounce(t,4))).l('M0 -16Q11 0 0 16M13 -25Q32 0 13 25',M if s<0 else V,5)
    elif n in (14,118):
        hand('open',lambda t:218+12*wave(t,2),lambda t:430-103*on(t),1,lambda t:21*wave(t,3 if n==14 else 2),1.22,on,lambda t:wave(t,3))
        for s in (-1,1):
            layer(m,'挥手弧',224+s*97,263,z=(s,1),a=lambda t:on(t)*(.4+.6*bounce(t,3))).l('M0 -15Q15 0 0 15M14 -23Q36 0 14 23',V if s<0 else M,6)
        for j in range(3):
            layer(m,'飞心',lambda t:294+47*smooth(t,j*.16,.44+j*.16),lambda t:316-111*smooth(t,j*.16,.44+j*.16),z=lambda t:.65*gate(t,j*.16,.21+j*.16,.28+j*.16,.5+j*.16),r=16).p(HP,P,W,3)
    elif n==31:
        for i in range(3):
            s=(-1,1,1)[i]
            v=lambda t:smooth(t,.08+.19*i,.5+.19*i)
            layer(m,'冷汗',lambda t:224+s*(147+18*v(t)),lambda t:120+188*v(t),z=lambda t:(.58+.17*i)*sin(pi*v(t))**.5).p('M0 -30C-42 17 0 38 17 15Q28 0 0 -30Z',C,W,3)
        layer(m,'苦笑',224,268,z=on).l('M-37 0Q-15 -20 0 -5T37 0',P,7)
    elif n==46:
        layer(m,'哈欠',224,260,z=lambda t:(on(t),on(t)*(.3+.82*bounce(t,1)))).p((29,36),'#851953',P,6)
        hand('cover',220,lambda t:435-108*on(t),-1,lambda t:23+8*wave(t,2),1.1,on,lambda t:wave(t,2))
    elif n in (50,107,109):
        grin(m,224,lambda t:244-6*bounce(t,3),lambda t:on(t)*(1.34+.1*wave(t,3)),-8,on)
        if n==109:hand('cover',192,lambda t:434-122*on(t)+4*wave(t,5),-1,lambda t:40+8*wave(t,4),1.06,on,lambda t:wave(t,4))
        for j in range(6 if n!=109 else 2):
            s=-1 if j%2 else 1
            v=lambda t:smooth(t,.1+j*.073,.52+j*.073)
            c=layer(m,'彩纸',lambda t:224+s*(69+108*v(t)),lambda t:278-109*v(t)+15*j,z=lambda t:sin(pi*v(t))*(.75 if n==50 else .53),r=lambda t:s*23*v(t))
            c.p(SP if n==50 else [HP,DP,SP][j%3],[A,G,P,V,M,R][j])
    elif n==104:
        beat=lambda t:bounce(t,3)
        y=lambda t:470-197*on(t)-4*beat(t)
        h=layer(m,'掌心红桃',224,y,z=lambda t:2.95+.23*beat(t))
        h.p(HP,P,W,1.7)
        h.p('M-22 -3Q0 14 22 -3Q18 7 0 20Q-15 9 -22 -3Z','#cb2150')
        h.l('M-18 -8Q-15 -15 -10 -14','#ffcfbd',3)
        for s in (-1,1):hand('cup',lambda t:224+s*(78-7*beat(t)),lambda t:y(t)+12-6*beat(t),-s,lambda t:s*(8-10*beat(t)),lambda t:1+.04*beat(t),on)
    elif n==105:
        layer(m,'委屈',214,268,z=on).l('M-33 7Q0 -18 33 7',P,8)
        for s in (-1,1):
            v=lambda t:smooth(t,.15+.11*s,.69+.1*s)
            layer(m,'眼泪',214+103*s,lambda t:188+114*v(t),z=lambda t:.72*sin(pi*v(t))).p('M0 -26C-34 12 -4 24 8 19C25 13 18 -4 0 -26Z',C,W,3)
        hand('rub',322,lambda t:430-188*on(t)+7*wave(t,4),1,lambda t:-23+13*wave(t,3),.99,on)
    elif n==106:
        h=layer(m,'撅嘴',230,255,z=on,r=-12)
        h.p('M-26 -9Q-4 -25 2 -7Q23 -20 28 0Q21 22 -3 13Q-15 17 -26 -9Z',P)
        h.l('M-8 -2Q-2 4 13 1',I,5)
        for j in range(3):
            v=lambda t:smooth(t,.08+.17*j,.58+.17*j)
            layer(m,'气泡',lambda t:245+102*v(t),lambda t:274+48*sin(pi*v(t)),z=lambda t:sin(pi*v(t))*.84).p((18,18),R,W,3)
    else:
        if n==102:
            for s in (-1,1):
                h=layer(m,'扇面',lambda t:224+s*97*on(t),lambda t:474-175*on(t),z=.73,r=lambda t:s*22*on(t),a=on)
                h.p(rect(65,81,9),W,F,3)
                h.l(rect(57,72,8),P if s>0 else U,3)
                h.p(HP if s>0 else SD,P if s>0 else U,z=1.63)
        art=card(m,n)
        symbols(m,n,art)
        if n in (6,7,8,9,10,11,100,101,121,125):
            d=-1 if n in (6,7,8,100,125) else 1
            for i in range(5):
                x=224-d*(85+i*18)
                layer(m,'声纹',x,280,z=lambda t:(1,on(t)*(.2+.86*bounce(t-.085*i,2 if d<0 else 3))),a=on,rate=21).l('M0 -27V27',A if i%2 else V,8)
        if n==24:
            for j in range(3):
                layer(m,'睡意',lambda t:308+j*30+8*wave(t),lambda t:278-j*35+9*wave(t),z=.62+j*.14,r=8,a=lambda t:.46+.54*bounce(t-.12*j,1)).l('M-13 -14H13L-13 14H13',M,6)
        if n in (58,59,60,61,62,63,127,128,129):
            for s in (-1,1):
                h=layer(m,'音符',lambda t:224+s*(125+9*wave(t,2)),lambda t:276+s*23-21*bounce(t,.0+2)*on(t),z=lambda t:.79+.20*bounce(t,3),r=lambda t:s*(13+11*wave(t,2)),a=on)
                note(h,ink=A if s<0 else R)
                h.p(SP,W,x=s*25,y=39,z=.44)
        if n in (37,40,41,74,27,53,54,119,30,29,69,25,122,126,28,120):
            for s in (-1,1):
                tint=P if n in (37,40,41) else G if n in (25,54,122,126) else A
                h=layer(m,'状态应答',x=lambda t:224+s*(98+9*bounce(t,3)),y=lambda t:275+12*s*wave(t,2),
                        z=lambda t:(s*on(t),on(t)),a=lambda t:(.33+.62*bounce(t,.0+3))*on(t),rate=22)
                if n in (37,40,41):h.l('M-4 -9L6 -27M4 0L25 -8M3 12L19 21',tint,6.5)
                elif n in (74,27):h.l('M0 -20L14 0L0 20M19 -20L33 0L19 20',tint,5)
                elif n in (53,25,122,126):h.p(SP,tint,z=.97);h.p(SP,R if s>0 else V,z=.43,x=23,y=26)
                elif n in (29,30,119,28):h.l('M0 -12Q24 -22 35 -6M0 4Q12 0 23 11',tint,5)
                else:h.l('M0 -20Q15 0 0 20M12 -27Q34 0 12 27',tint,5)
        if n==108:
            x=lambda t:251+42*wave(t,1)*on(t)
            y=lambda t:462-202*on(t)+21*wave(t,2)
            gl=layer(m,'放大镜',x,y,a=on)
            gl.l('M27 35L72 83',V,22)
            gl.l('M27 35L72 83',I,10)
            gl.p((49,49),C,a=.37)
            gl.p((49,49),None,U,12);gl.p((49,49),None,G,6)
            gl.l('M-38 -9Q-30 -35 -9 -36',W,6)
            hand('grip',lambda t:x(t)+63,lambda t:y(t)+74,1,-22,.77,on)
def build():
    base=Path(__file__).resolve().parent.parent
    sizes={}
    rows=json.loads((base/'spec.json').read_text(encoding='utf-8'))
    for row in rows:
        if row['type']:continue
        n=row['id']
        raw=row['format']
        m=Movie(raw,n,'鬼牌戏法 · '+row['label'])
        blinkstars(m);face(m);spectacle(m)
        buf=json.dumps(m.data,ensure_ascii=False,separators=(',',':')).encode('utf8')
        sizes[n]=len(buf)
        out=base/row['src']
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(buf)
    print(len(sizes),sum(sizes.values()),sorted(sizes.items(),key=lambda p:-p[1])[:12])
    assert max(sizes.values())<245000
    assert set(sizes)==set(TAGS)
    (base/'vector-labels.json').write_text(json.dumps(TAGS,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':build()
