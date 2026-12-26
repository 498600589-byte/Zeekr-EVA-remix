"""Small-panel glove artwork. Coordinates are local to the wrist or object grip."""
from math import sin, pi, tau
import json

G='#8551be'; L='#ffeabc'; A='#29edcc'; K='#69338e'; D='#d8baed'; B='#fff6e4'; H='#ffdcc7'; I='#ffffff'
def fill(d,ink,edge=None,width=0): return (d,ink,edge,width)
def line(d,ink,width): return (d,None,ink,width)
def clip(v):return min(1,max(0,v))
def step(t,a,b):
    f=clip((t-a)/(b-a));return f*f*(3-2*f)
def hold(t,a,b,c,d):return step(t,a,b)*(1-step(t,c,d))
def lerp(a,b,q):return a+(b-a)*q
def v(a,t):return a(t) if callable(a) else a

# Cuff at the joint. A dark inset separates the gold piping from the clasp.
CUFF=[
    fill('M-23 -4 Q-2 1 23 -4 L26 11 Q25 16 17 17 Q0 21 -18 17 Q-25 16 -26 11 Z',K,G,3.3),
    fill('M-21 -1 Q-1 4 20 -1 L22 9 Q-1 15 -23 9Z',B),
    fill('M-22 9 Q1 14 22 9 L22 13 Q-1 18 -22 13Z',A),
    line('M-21 9 Q-16 11 -9 11 M9 11 Q17 11 21 9',G,2.4),
    fill('M-10 7 L0 -2 L10 7 L0 16Z','#fc3b59','#fff9e7',2.2),
    fill('M-5 7 L0 3 L5 7 L0 11Z','#ffbdad'),
    line('M-19 3 L-11 4 M-5 3 L-1 0',L,2)
]

# The four long digits use separate pivot points and different contour heights.
DIGIT=[
    fill('M-8 4 Q-9 -9 -8 -30 C-8 -43 7 -43 8 -31 Q9 -18 8 4Z',B),
    fill('M4 -37 Q8 -34 8 -28 L8 5 L-2 5 Q4 -13 4 -37Z',D),
    line('M-8 1 Q-9 -9 -8 -30 C-8 -43 7 -43 8 -31 Q9 -18 8 1',G,3),
    line('M-4 -11 L-5 -29 Q-5 -34 0 -34',H,3.3),
    line('M-4 -30 Q-3 -34 0 -34',I,2.2),
    line('M-5 -17 Q0 -19 5 -17',K,1.8),
    line('M-4 -15 L1 -15',H,1.4)
]
PALM=[
    fill('M-32 -44 C-34 -31 -30 -9 -20 1 Q0 13 22 2 C31 -9 35 -25 32 -42 L17 -47 L0 -49 L-16 -48Z',B),
    line('M32 -42 Q35 -14 21 0 M-32 -44 Q-34 -17 -22 0',G,3.2),
    fill('M29 -42 Q31 -11 18 -2 Q1 6 -15 -2 C6 -1 19 -19 29 -42Z',D),
    fill('M-24 -40 Q-5 -45 22 -38 Q28 -36 21 -30 Q-2 -34 -18 -27 Q-22 -28 -24 -40Z',H),
    line('M-23 -30 Q-3 -37 19 -31',K,3.2),
    line('M-15 -29 Q-4 -32 5 -31',I,1.75),
    line('M-7 -11 Q-3 -21 13 -23 M15 -23 L19 -22',D,3.1),
    line('M-3 -12 Q5 -19 12 -19',H,2.4),
    line('M-17 -45 L-16 -40 M0 -48 L1 -43 M17 -45 L16 -40',D,2)
]
THUMB=[
    fill('M-18 4 Q-28 -2 -34 -16 L-44 -31 Q-50 -42 -42 -46 C-36 -50 -30 -44 -26 -38 L-16 -28 Q-6 -23 -5 -14 Q-4 -2 -18 4Z',B),
    fill('M-22 -3 Q-8 -8 -17 -24 Q-2 -19 -7 -7 Q-11 0 -22 -3Z',D),
    line('M-21 1 Q-28 -2 -34 -16 L-44 -31 Q-50 -42 -42 -46 C-36 -50 -30 -44 -26 -38 L-18 -29',G,3.5),
    line('M-40 -37 Q-36 -36 -30 -25 Q-21 -19 -19 -15',H,5),
    line('M-41 -39 Q-40 -43 -36 -41',I,2.8),
    line('M-35 -26 L-30 -30 M-21 -31 Q-5 -26 -6 -11',K,2.6)
]
BACK=[
    fill('M-32 -43 Q-32 -15 -21 1 Q0 9 23 0 Q33 -18 32 -42 L16 -48 L-10 -48Z',D),
    line('M-32 -43 Q-32 -15 -21 1 M23 0 Q33 -18 32 -42',G,3.4),
    fill('M-27 -36 Q-2 -50 25 -37 L18 -16 L0 -5 L-20 -16Z',B,H,2),
    fill('M-24 -34 Q-2 -44 23 -35 L0 -26Z',H),
    line('M-18 -30 L-2 -20 L16 -30 M-13 -20 L-2 -13 L12 -20',K,3),
    line('M-21 -37 L-12 -39 M-6 -40 L2 -40',I,2.5),
]
# Finger pads face the heart. The thumb comes around its upper edge.
CUP=[
    fill('M-38 4 L-31 -13 L-21 -19 Q-18 -35 -5 -38 Q5 -40 7 -33 L6 -25 L21 -30 C32 -33 38 -20 30 -14 C43 -15 44 1 34 4 Q39 16 26 19 Q27 29 9 33 Q-4 37 -15 31 L-28 25Z',D,G,3.8),
    fill('M-29 -5 Q-19 -16 -5 -20 L7 -22 L6 18 Q-6 30 -17 23 L-28 17Z',B),
    fill('M-15 -22 Q-10 -36 1 -34 L3 -30 L-3 -24Z',H),
    line('M-12 -15 Q-2 -26 22 -29 Q32 -30 32 -22 M-3 -4 L24 -13 Q36 -16 37 -7 M0 10 L30 3 M2 22 L24 17',K,3.2),
    fill('M-8 -16 L19 -26 Q30 -30 30 -18 L14 -12 L-2 -8Z M0 -1 L27 -11 Q36 -12 36 -4 L13 4 L3 6Z M4 12 L30 5 Q34 11 25 14 L7 19Z M4 24 L22 20 Q21 26 4 29Z',B),
    line('M-4 -16 L21 -25 M3 0 L30 -9 M8 12 L27 7 M8 24 L18 22',H,3.4),
    line('M13 -22 L20 -25 M20 -6 L26 -8 M-23 -4 L-16 -11',I,2.7),
    line('M-13 -8 L-8 0 L-10 11 M-4 3 L-2 11',K,2.7),
    fill('M-39 -7 L-19 27 L-31 36 L-40 32 L-53 6 L-51 1Z',K,G,3),
    fill('M-48 5 L-42 1 L-26 26 L-32 30Z',A),
    line('M-45 5 L-31 27',G,3),
    fill('M-39 5 L-30 11 L-35 22 L-44 17Z',G,K,2),
    fill('M-38 10 L-35 13 L-37 17 L-40 15Z',K)
]
GRIP=[
    fill('M-28 -6 Q-35 -20 -17 -24 L-4 -27 Q10 -31 21 -18 L33 -6 L29 20 L14 27 L-16 26 Q-27 25 -25 16 Q-34 13 -31 3 Q-36 -3 -28 -6Z',D,G,3.9),
    fill('M13 -17 L34 -2 L26 19 Q19 25 4 20Z',B),
    fill('M-23 -13 L-15 -22 L7 -24 L9 19 L-13 24 L-25 20Z',B),
    line('M-26 -6 L-7 -9 M-29 5 L-4 2 M-24 16 L-4 14 M-4 19 Q1 14 -3 8',K,3),
    line('M-23 -13 L-13 -16 M-26 -1 L-12 -3 M-24 10 L-11 8 M-18 20 L-9 19',H,3.5),
    fill('M21 -4 C14 -25 6 -32 -6 -28 L-14 -23 Q-20 -15 -10 -12 L0 -13 Q4 -3 12 3Z',B,K,3),
    line('M24 -12 Q6 -39 -13 -25',G,3.1),
    line('M-9 -21 Q2 -26 12 -11',H,4.5),
    line('M-8 -22 L-2 -23 M-27 -1 L-22 -2',I,2.8),
    fill('M24 -14 L37 -12 L40 -4 L33 25 L20 25 L16 19Z',K,G,3.3),
    line('M32 -8 L26 19',A,7),
    line('M30 -9 L24 19',G,2.8),
    fill('M30 -4 L37 6 L27 13 L20 4Z',G,K,2),fill('M30 1 L32 6 L27 8 L25 4Z',K)
]
# Closed knuckles and the folded thumb face forward when rubbing away tears.
RUB=[
    fill('M-23 -1 Q-33 -16 -30 -39 Q-31 -51 -19 -51 Q-14 -61 -3 -56 Q6 -62 15 -54 Q26 -57 29 -42 L30 -23 Q31 -10 19 2Z',B,G,3.8),
    fill('M18 -48 Q29 -38 25 -18 L15 -4 L-21 -4 Q-30 -12 -27 -26 L13 -25Z',D),
    line('M-18 -47 L-17 -33 M-2 -51 L-2 -33 M13 -50 L13 -35',K,3.1),
    line('M-25 -43 L-24 -39 M-11 -48 L-11 -41 M4 -49 L4 -42 M18 -45 L18 -40',I,3.6),
    fill('M-31 -21 C-34 -34 -25 -32 -16 -31 L5 -35 C18 -36 18 -21 9 -19 L-6 -16 Q-9 -3 -19 -4Z',B,K,3),
    line('M-27 -24 Q-22 -28 5 -29',H,4),
    line('M-29 -12 Q-37 -32 -25 -33',G,3)
]

def assemble(m):
    from vector import path,col,fixed
    def node(op):
        d,ink,edge,width=op
        content=[dict(ty='sh',ks=fixed(k)) for k in path(d)]
        if edge:content.append(dict(ty='st',c=col(edge),o=fixed(100),w=fixed(width),lc=2,lj=2,ml=4,bm=0))
        if ink:content.append(dict(ty='fl',c=col(ink),o=fixed(100),r=1,bm=0))
        return dict(ty='gr',it=content+[tr()])
    def tr(x=0,y=0,ang=0,sx=1,sy=1):
        return dict(ty='tr',a=fixed([0,0]),p=fixed([x,y]),
            r=m.keys(lambda t:round(v(ang,t),1),25),
            s=m.keys(lambda t:[round(100*v(sx,t),1),round(100*v(sy,t),1)],19),o=fixed(100),sk=fixed(0),sa=fixed(0))
    def group(parts,**kw):
        return dict(ty='gr',it=[node(op) for op in reversed(parts)]+[tr(**kw)])
    def hand(mode,x,y,side=1,ang=0,scale=1,alpha=1,flex=0):
        m.add('手势 · '+mode,[],None,x=x,y=y,scale=lambda t:(side*v(scale,t),v(scale,t)),rot=ang,alpha=alpha,rate=34)
        nodes=[]
        if mode in ('open','cover'):
            cover=mode=='cover'
            for j,(baseX,baseY,fan,length) in enumerate([(-23.8,-42,-14,1.02),(-7.8,-45,-4,1.15),(8.5,-44,8,1.01),(24,-40,23,.80)]):
                def bent(t):return v(flex,clip(t-.008*j))
                def digitAngle(t):
                    flutter=sin(tau*(t*3-j*.12))*1.8
                    # Let the fingertips finish moving after the wrist reverses.
                    lag=(v(ang,clip(t-(1.3+j*.21)/m.last))-v(ang,t))*side
                    return fan*(.28 if cover else .95)+fan*(.14 if cover else .22)*bent(t)+flutter+.38*lag
                def digitLength(t):
                    return length*(.89 if cover else .99)*(1+(.09 if cover else .058)*bent(t))
                nodes.append(group(DIGIT,x=baseX,y=baseY,ang=digitAngle,sx=.98 if j==3 else 1,sy=digitLength))
            if cover:
                nodes.extend([group(THUMB,ang=7),group(BACK)])
            else:
                nodes.extend([group(PALM),group(THUMB,ang=lambda t:3.6*v(flex,t))])
            nodes.append(group(CUFF))
        elif mode=='rub':
            nodes.extend([group(RUB),group(CUFF)])
        else:
            nodes.append(group(CUP if mode=='cup' else GRIP))
        m.data['layers'][0]['shapes']=list(reversed(nodes))
    return hand
