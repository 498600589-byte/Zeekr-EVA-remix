"""Large illustrated, animated context cues for the Liang Sheng EVA pack.

All drawings are local code assets. No font emoji, downloaded stickers or external
project imports are used. The public entry point is ``decorate(image, entry, t)``.
``t`` is normalized clip time; entry['phase'] controls entrances and exits.
"""
from functools import lru_cache
from math import sin, cos, pi, tau
from PIL import Image, ImageDraw

INK = '#17253c'
GOLD = '#ffd884'
CREAM = '#fff3d9'
BLUE = '#79d8f8'
NAVY = '#445c84'
PINK = '#ff97b5'
GREEN = '#9ce0af'
PURPLE = '#bba3f7'
RED = '#ff7e77'
ORANGE = '#efb270'

SUPPORTED_CUES = frozenset('''arrow-down arrow-up battery battery-full blue-orb
blush book cake check clap coffee comfort confetti cruise dance drum ellipsis
exclamation eyes fan focus fragrance frame fruit gamepad glint gold-beads halo
hands-back headphones heart heart-burst kite lantern leaf lens link link-off
listen-left listen-right magnifier megaphone mic moon mooncake navigation none
orange-beads orange-beads-star phone phone-ring plug point question rainbow
rub-hands sax seat seat-fan seatbelt shield silence speech-left speech-right speed
sport star star-orbit steam sun sunrise sweat tear tools warning wave wave-left
wave-right wheel-heat window woodfish yawn zzz'''.split())


def smooth(v):
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def bezier(a, b, c, d, n=18):
    return [tuple((1-u)**3*a[k] + 3*(1-u)**2*u*b[k]
                  + 3*(1-u)*u*u*c[k] + u**3*d[k] for k in (0, 1))
            for u in [i/n for i in range(n+1)]]


class Pen:
    """Small 160 × 120 illustration surface, rendered with 2× antialiasing."""
    def __init__(self):
        self.im = Image.new('RGBA', (320, 240))
        self.d = ImageDraw.Draw(self.im)

    def pts(self, points):
        return [(round(x*2), round(y*2)) for x, y in points]

    def line(self, points, color=GOLD, width=3):
        self.d.line(self.pts(points), fill=color, width=max(1, round(width*2)), joint='curve')

    def curve(self, points, color=GOLD, width=3):
        self.line(bezier(*points), color, width)

    def poly(self, points, fill, edge=INK, width=2.4):
        self.d.polygon(self.pts(points), fill=fill)
        if edge:
            self.line([*points, points[0]], edge, width)

    def ell(self, x, y, rx, ry=None, fill=GOLD, edge=INK, width=2.4):
        ry = rx if ry is None else ry
        self.d.ellipse(tuple(round(z*2) for z in (x-rx, y-ry, x+rx, y+ry)),
                       fill=fill, outline=edge, width=max(1, round(width*2)))

    def rr(self, box, radius=8, fill=NAVY, edge=GOLD, width=2.4):
        self.d.rounded_rectangle(tuple(round(z*2) for z in box), radius=round(radius*2),
                                 fill=fill, outline=edge, width=max(1, round(width*2)))

    def arc(self, box, start, end, color=GOLD, width=3):
        self.d.arc(tuple(round(z*2) for z in box), start=start, end=end,
                   fill=color, width=max(1, round(width*2)))

    def star(self, x, y, size, fill=GOLD, four=False):
        if four:
            pts = [(x, y-size), (x+size*.24, y-size*.24), (x+size, y),
                   (x+size*.24, y+size*.24), (x, y+size), (x-size*.24, y+size*.24),
                   (x-size, y), (x-size*.24, y-size*.24)]
        else:
            pts = [(x + sin(i*pi/5)*size*(1 if i%2 == 0 else .45),
                    y - cos(i*pi/5)*size*(1 if i%2 == 0 else .45)) for i in range(10)]
        self.poly(pts, fill, INK, 1.6)

    def arrow(self, x, y, dx, dy, fill=BLUE, width=7):
        self.line([(x, y), (x+dx, y+dy)], INK, width+4)
        self.line([(x, y), (x+dx, y+dy)], fill, width)
        length = max(1, (dx*dx+dy*dy)**.5)
        ux, uy = dx/length, dy/length
        nx, ny = -uy, ux
        self.poly([(x+dx+ux*5,y+dy+uy*5),
                   (x+dx-ux*12+nx*11,y+dy-uy*12+ny*11),
                   (x+dx-ux*12-nx*11,y+dy-uy*12-ny*11)], fill)

    def heart(self, x, y, size, fill=PINK):
        pts = bezier((x,y+size*.85),(x-size*1.7,y-size*.2),(x-size*.65,y-size*1.3),(x,y-size*.45))
        pts += bezier((x,y-size*.45),(x+size*.65,y-size*1.3),(x+size*1.7,y-size*.2),(x,y+size*.85))
        self.poly(pts, fill)
        self.curve([(x-size*.5,y-size*.27),(x-size*.5,y-size*.54),(x-size*.28,y-size*.58),(x-size*.14,y-size*.52)],CREAM,2.5)

    def drop(self, x, y, size, fill=BLUE):
        pts = bezier((x,y-size),(x-size*.25,y-size*.6),(x-size,y+size*.2),(x-size*.65,y+size*.6))
        pts += bezier((x-size*.65,y+size*.6),(x-size*.2,y+size*1.1),(x+size*.7,y+size*.9),(x+size*.7,y+size*.3))
        pts += bezier((x+size*.7,y+size*.3),(x+size*.75,y-size*.1),(x+size*.2,y-size*.7),(x,y-size))
        self.poly(pts,fill)
        self.ell(x-size*.23,y+size*.25,size*.15,size*.28,CREAM,None)

    def note(self,x,y,size=18,fill=BLUE,phase=0):
        self.ell(x,y,size*.36,size*.23,fill,INK,1.5)
        self.line([(x+size*.3,y),(x+size*.3,y-size*1.4)],INK,6)
        self.line([(x+size*.3,y),(x+size*.3,y-size*1.4)],fill,3.5)
        self.curve([(x+size*.3,y-size*1.4),(x+size*.7,y-size*1.1),(x+size*.9,y-size),(x+size*.72,y-size*.65)],fill,4)

    def finish(self):
        return self.im.resize((160, 120), Image.Resampling.LANCZOS)


def hand(p, x=80, y=66, scale=1, gesture='palm', flip=False):
    """Readable stylized gloved palm; finger silhouettes remain separated."""
    def pt(a,b):
        return (x+(-a if flip else a)*scale,y+b*scale)
    def poly(v,fill=CREAM): p.poly([pt(a,b) for a,b in v],fill)
    def line(v,c=INK,w=1.5): p.line([pt(a,b) for a,b in v],c,w*scale)
    if gesture in ('point','shush'):
        # Index extended; middle/ring/little finger curled to one side.
        poly([(-17,31),(-19,5),(-12,-2),(-9,-39),(-4,-45),(3,-44),(7,-38),
              (8,-4),(16,-8),(23,-5),(28,3),(30,25),(20,38),(-4,40)])
        line([(8,-2),(8,22)]); line([(18,0),(18,20)]);line([(25,5),(25,20)])
        line([(-15,11),(-5,4),(5,12),(5,19),(-4,23)])
    elif gesture=='thumb':
        poly([(-23,0),(-11,-8),(-5,-25),(-4,-38),(3,-44),(10,-39),(13,-25),
              (10,-7),(28,-7),(34,0),(29,29),(19,35),(-18,29)])
        line([(12,4),(29,5)]);line([(11,14),(28,15)]);line([(10,24),(26,24)])
    else:
        # Five fingers of different lengths, not a mitten.
        poly([(-19,28),(-27,15),(-35,0),(-36,-10),(-30,-14),(-24,-8),(-18,0),
              (-22,-29),(-18,-36),(-12,-33),(-8,-14),(-9,-42),(-3,-47),(3,-43),(4,-15),
              (8,-39),(14,-41),(20,-35),(16,-11),(23,-27),(30,-28),(34,-22),(29,0),
              (27,20),(17,35),(-5,38)])
        line([(-17,4),(-7,7),(1,14),(2,23)])
        line([(-6,-5),(9,-3),(18,2)])
    # Shirt cuff grounds it as a gesture instead of a disembodied blob.
    poly([(-20,29),(18,34),(16,47),(-22,43)],NAVY)
    line([(-18,34),(15,38)],GOLD,2.1)


def wave_lines(p, x, y, phase, side=1, color=BLUE):
    for i in range(3):
        bright = (phase*3-i)%3 < 1.8
        r=14+i*11
        if side>0:
            p.arc((x-r,y-r,x+r,y+r),-55,55,color if bright else NAVY,3.5)
        else:
            p.arc((x-r,y-r,x+r,y+r),125,235,color if bright else NAVY,3.5)


def sun(p,x,y,r,t):
    p.ell(x,y,r,fill=GOLD)
    p.ell(x-5,y-6,r*.32,r*.20,CREAM,None)
    for i in range(8):
        a=i*tau/8+t*.24
        p.line([(x+cos(a)*(r+6),y+sin(a)*(r+6)),
                (x+cos(a)*(r+14),y+sin(a)*(r+14))],GOLD,3.2)


def moon(p,x,y,r):
    # Closed crescent path avoids painting a black circle into transparent artwork.
    points=bezier((x+r*.35,y-r),(x-r*1.25,y-r),(x-r*1.3,y+r),(x+r*.45,y+r))
    points+=bezier((x+r*.45,y+r),(x-r*.35,y+r*.45),(x-r*.4,y-r*.4),(x+r*.35,y-r))
    p.poly(points,GOLD)


@lru_cache(maxsize=768)
def artwork(kind, frame):
    """Animated prop artwork. frame is 0..119; returned image is immutable RGBA."""
    t=(frame%120)/120
    s=sin(t*tau); c=cos(t*tau)
    p=Pen()
    if kind in ('book',):
        p.poly([(15,35),(35,25),(80,38),(125,25),(146,35),(146,96),(86,103),(79,108),(72,103),(15,96)],NAVY,GOLD,3)
        pts=bezier((22,31),(42,22),(62,26),(80,42))+bezier((80,42),(100,26),(122,22),(139,31))
        pts += [(139,87)]+bezier((139,87),(116,83),(96,92),(80,101))+bezier((80,101),(63,92),(42,83),(22,87))
        p.poly(pts,CREAM,'#aa826c',1.8)
        p.line([(80,43),(80,99)],'#aa826c',2)
        for yy in (47,58,69,80):
            p.curve([(32,yy),(46,yy-3),(59,yy),(69,yy+5)],'#9e8794',1.5)
            p.curve([(91,yy+5),(106,yy),(118,yy-3),(130,yy)],'#9e8794',1.5)
        # A full physical page swings about the central spine.
        turn=smooth((t-.15)/.7); ext=51*cos(turn*pi)
        xf=80+ext
        page=bezier((80,42),(80+ext*.3,25),(xf-ext*.1,18),(xf,25-11*sin(turn*pi)))
        page += [(xf,79)]+bezier((xf,79),(80+ext*.6,82),(80+ext*.2,93),(80,100))
        p.poly(page,'#fff9ec' if ext>0 else '#efd4aa','#c8a57e',1.6)
        p.poly([(110,91),(117,89),(117,111),(113,106),(110,112)],PINK,None)
    elif kind in ('mic',):
        p.rr((70,45,91,107),6,NAVY)
        p.line([(76,69),(76,99)],BLUE,2)
        p.ell(80,34,24,26,'#a5b9cf',GOLD,3)
        for yy in (19,27,35,43,51):p.curve([(61,yy),(74,yy+5),(88,yy+5),(100,yy)],'#516683',1.5)
        for xx in (70,80,90):p.curve([(xx,12),(xx-4,24),(xx-4,45),(xx,56)],'#60748c',1.2)
        p.ell(80,76,3,fill=BLUE,edge=None)
        p.note(123,45-10*s,15,GOLD);p.note(34,73+9*s,16,PURPLE)
    elif kind=='cake':
        p.ell(80,103,65,10,NAVY,GOLD)
        p.rr((26,56,134,99),10,'#be6a8e',GOLD)
        p.curve([(29,85),(55,94),(111,95),(131,85)],CREAM,3)
        pts=bezier((26,60),(20,43),(139,42),(134,60))+[(123,62),(116,70),(108,67),(98,61),(88,70),(77,64),(68,61),(59,70),(49,65),(38,68),(31,61)]
        p.poly(pts,CREAM,'#af806f',2)
        for xx,yy,col in [(53,28,PURPLE),(80,20,BLUE),(106,28,PINK)]:
            p.rr((xx-4,yy,xx+4,52),2,col,INK,1.8)
            p.line([(xx-3,yy+11),(xx+3,yy+7)],CREAM,1.8)
            p.line([(xx,yy),(xx,yy-5)],INK,1.5)
            if t<.64:
                flick=3*sin(t*tau*3+xx)
                p.drop(xx+flick,yy-13,7,GOLD)
                p.ell(xx+flick,yy-9,2,3,CREAM,None)
            else:
                rise=(t-.64)*42
                p.curve([(xx,yy-5),(xx-5,yy-12-rise*.3),(xx+5,yy-14-rise*.6),(xx,yy-20-rise)],'#c5d0de',1.5)
    elif kind=='kite':
        p.poly([(81,9),(124,44),(82,83),(37,43)],PURPLE,GOLD,3)
        p.poly([(81,12),(84,44),(40,43)],PINK,None)
        p.poly([(81,12),(121,44),(84,44)],GOLD,None)
        p.poly([(40,43),(84,44),(82,80)],BLUE,None)
        p.line([(38,44),(123,44)],CREAM,1.7);p.line([(81,11),(82,82)],CREAM,1.7)
        p.curve([(82,83),(91+10*s,97),(55+8*s,98),(75+8*s,116)],GOLD,2)
        p.poly([(72+8*s,98),(81+8*s,101),(73+8*s,106)],PINK,None)
        p.poly([(79+8*s,107),(71+8*s,110),(80+8*s,114)],BLUE,None)
    elif kind in ('sun','sunrise'):
        yy=64 if kind=='sun' else 82-28*smooth(t/.65)
        sun(p,80,yy,25,t)
        if kind=='sunrise':
            p.line([(22,103),(138,103)],BLUE,3)
            p.line([(33,111),(127,111)],NAVY,2)
    elif kind=='moon':
        moon(p,72,57,40)
        p.star(120,31+4*s,10,CREAM,True);p.star(117,78-4*s,7,BLUE,True)
    elif kind in ('heart','heart-burst'):
        p.heart(80,62,39+3*s,PINK)
        if kind=='heart-burst':
            for i in range(6):
                a=i*tau/6+t*.4;r=48+6*s
                p.star(80+cos(a)*r,61+sin(a)*r,5+sin(t*tau+i),GOLD,True)
    elif kind=='star':
        p.star(80,61,41+3*s,GOLD)
        p.star(28,29,7+2*s,BLUE,True);p.star(132,88,9-2*s,CREAM,True)
        p.line([(66,43),(73,32)],CREAM,4)
    elif kind in ('battery','battery-full'):
        p.rr((22,29,134,95),13,NAVY,GOLD,3)
        p.rr((134,47,145,76),3,GOLD,INK,2)
        level=4 if kind=='battery-full' else 1+int(t*4)%4
        for i in range(4):
            p.rr((32+i*24,40,49+i*24,85),3,GREEN if i<level else '#354460',None)
        if kind=='battery-full':
            p.line([(63,60),(75,72),(100,47)],INK,7)
            p.line([(63,60),(75,72),(100,47)],CREAM,4.3)
        else:
            p.poly([(89,35),(65,65),(80,65),(71,88),(100,55),(84,55)],GOLD,INK,2)
    elif kind=='plug':
        p.rr((22,36,61,91),9,NAVY,GOLD)
        p.rr((32,46,50,81),4,INK,None)
        dx=30*(1-smooth(t/.55))
        p.rr((79+dx,45,116+dx,83),7,BLUE,GOLD)
        p.line([(78+dx,53),(61+dx,53)],CREAM,6)
        p.line([(78+dx,74),(61+dx,74)],CREAM,6)
        p.curve([(116+dx,64),(137+dx,64),(116,112),(145,108)],GOLD,5)
        if t>.5:p.star(64,22,10*(.8+.2*s),GOLD,True)
    elif kind in ('question','exclamation'):
        if kind=='question':
            p.curve([(51,37),(50,7),(112,8),(111,39)],INK,18)
            p.curve([(111,39),(109,57),(79,54),(79,78)],INK,18)
            p.curve([(51,37),(50,7),(112,8),(111,39)],GOLD,12)
            p.curve([(111,39),(109,57),(79,54),(79,78)],GOLD,12)
        else:
            p.rr((69,13,91,78),8,GOLD,INK,3)
        p.ell(80,99,9,fill=GOLD,edge=INK,width=3)
    elif kind=='ellipsis':
        for i in range(3):
            yy=66-9*max(0,sin(t*tau-i*.8))
            p.ell(39+i*41,yy,10,fill=GOLD if (t*3)%3>=i else NAVY,edge=INK)
    elif kind in ('sweat','tear'):
        p.drop(80,60+13*s,36,BLUE)
        if kind=='tear':p.drop(126,86-5*s,13,'#a0ddeb')
    elif kind=='blush':
        for x in (43,116):
            p.ell(x,65,26,16,'#ad596f',None)
            for i in range(3):p.line([(x-13+i*10,61),(x-18+i*10,72)],PINK,3)
    elif kind in ('glint','halo'):
        if kind=='halo':
            p.ell(80,59,48,23,None,GOLD,5)
            p.ell(80,59,39,17,None,CREAM,1.5)
            for i in range(8):
                a=i*tau/8+t*.4
                p.line([(80+cos(a)*54,59+sin(a)*35),(80+cos(a)*64,59+sin(a)*46)],GOLD,2.5)
        else:
            p.star(80,58,33+7*s,CREAM,True)
            p.star(128,89,12,GOLD,True);p.star(30,29,10,BLUE,True)
    elif kind in ('zzz','yawn'):
        for i in range(3):
            xx=35+36*i; yy=84-22*i-7*sin(t*tau-i*.7);z=18+4*i
            p.line([(xx-z*.45,yy-z*.4),(xx+z*.45,yy-z*.4),(xx-z*.45,yy+z*.4),(xx+z*.45,yy+z*.4)],INK,8)
            p.line([(xx-z*.45,yy-z*.4),(xx+z*.45,yy-z*.4),(xx-z*.45,yy+z*.4),(xx+z*.45,yy+z*.4)],CREAM if kind=='zzz' else BLUE,4.5)
    elif kind in ('arrow-up','arrow-down'):
        p.arrow(80,88 if kind=='arrow-up' else 31,0,-55 if kind=='arrow-up' else 55,BLUE,12)
    elif kind in ('check',):
        p.ell(80,61,43,fill=GREEN,edge=GOLD,width=3)
        p.line([(55,61),(72,78),(106,43)],INK,10)
        p.line([(55,61),(72,78),(106,43)],CREAM,6)
    elif kind in ('warning','speed'):
        if kind=='warning':
            p.poly([(80,9),(145,103),(15,103)],RED,GOLD,3)
            p.rr((73,39,87,76),5,INK,None);p.ell(80,88,6,fill=INK,edge=None)
        else:
            p.arc((22,12,138,128),180,360,GOLD,9)
            for i in range(7):
                a=pi+i*pi/6
                p.line([(80+cos(a)*47,70+sin(a)*47),(80+cos(a)*37,70+sin(a)*37)],RED if i>4 else CREAM,3)
            a=pi+pi*(.85-.45*smooth(t/.7))
            p.line([(80,70),(80+cos(a)*40,70+sin(a)*40)],RED,6)
            p.ell(80,70,8,fill=GOLD)
            p.line([(37,96),(123,96)],BLUE,3)
    elif kind in ('listen-left','listen-right','speech-left','speech-right'):
        left=kind.endswith('left')
        if kind.startswith('listen'):
            p.curve([(87,90),(52,91),(46,24),(83,23)],GOLD,7)
            p.curve([(83,23),(119,20),(119,59),(95,66)],GOLD,7)
            p.curve([(95,66),(77,70),(86,45),(73,44)],BLUE,5)
            wave_lines(p,99 if left else 59,55,t,1 if left else -1)
        else:
            p.rr((35,27,126,88),20,NAVY,GOLD,3)
            p.poly([(55,86),(42,106),(75,87)],NAVY,GOLD,2)
            for i in range(5):
                h=8+19*(.5+.5*sin(t*tau*2+i*.9))
                p.line([(56+i*13,57-h/2),(56+i*13,57+h/2)],BLUE,5)
    elif kind in ('phone','phone-ring'):
        p.rr((48,13,111,108),12,NAVY,GOLD,3)
        p.rr((55,27,104,90),4,'#223b58',None)
        p.line([(69,21),(91,21)],CREAM,2.2)
        p.ell(80,99,3,fill=BLUE,edge=None)
        p.curve([(69,45),(58,59),(80,77),(92,65)],GREEN,7)
        p.line([(65,44),(73,52)],GREEN,8);p.line([(87,59),(95,67)],GREEN,8)
        if kind=='phone-ring':
            wave_lines(p,119,59,t,1,GOLD);wave_lines(p,40,59,t,-1,GOLD)
    elif kind in ('link','link-off'):
        gap=10 if kind=='link-off' else 18*(1-smooth(t/.7))
        p.rr((21-gap,39,85-gap,76),17,None,BLUE,7)
        p.rr((76+gap,39,140+gap,76),17,None,GOLD,7)
        if kind=='link-off':
            p.line([(62,22),(100,96)],INK,11);p.line([(62,22),(100,96)],RED,6)
        elif t>.65:p.star(80,19,8,CREAM,True)
    elif kind=='fan':
        p.rr((69,75,91,107),5,NAVY,GOLD)
        p.rr((44,104,117,114),5,NAVY,GOLD)
        p.ell(80,54,43,fill='#21344a',edge=GOLD,width=3)
        for i in range(3):
            a=t*tau*2+i*tau/3
            dx,dy=cos(a),sin(a);nx,ny=-dy,dx
            p.poly([(80+dx*6,54+dy*6),(80+dx*34+nx*12,54+dy*34+ny*12),
                    (80+dx*35-nx*10,54+dy*35-ny*10),(80-dx*4-nx*6,54-dy*4-ny*6)],BLUE,INK,2)
        p.ell(80,54,9,fill=GOLD)
        p.ell(80,54,37,fill=None,edge='#7894b1',width=1.2)
    elif kind in ('seat','seat-fan','comfort'):
        if kind=='comfort':
            p.rr((27,36,135,94),25,PURPLE,GOLD,3)
            p.curve([(35,49),(62,62),(104,62),(127,49)],'#775eaa',2)
            p.curve([(35,82),(64,74),(103,73),(128,83)],'#775eaa',2)
            p.star(136,29,8,GOLD,True)
        else:
            p.rr((47,9,84,28),8,NAVY,GOLD)
            p.poly([(44,28),(77,28),(87,70),(123,70),(130,90),(55,90),(42,39)],NAVY,GOLD,3)
            p.line([(53,39),(63,76),(118,79)],BLUE,4)
            p.line([(66,92),(60,109)],GOLD,4);p.line([(115,92),(120,109)],GOLD,4)
            if kind=='seat-fan':
                for i in range(3):
                    xx=91+i*17
                    p.curve([(xx,64),(xx+7,52),(xx-7,44),(xx,27-5*s)],BLUE,2.8)
    elif kind=='window':
        p.poly([(32,20),(120,20),(139,92),(21,92)],NAVY,GOLD,3)
        yy=31+36*(.5+.5*s)
        p.poly([(37,yy),(117+(yy-31)*.2,yy),(129,83),(32,83)],'#74a6c4',CREAM,1.7)
        p.line([(48,yy+9),(65,yy+2)],CREAM,2)
        p.arrow(145,34,0,46,BLUE,4)
    elif kind=='seatbelt':
        p.poly([(46,16),(91,16),(110,96),(33,96)],NAVY,GOLD,3)
        p.rr((51,3,88,20),6,NAVY,GOLD)
        p.line([(42,30),(100,81)],INK,18);p.line([(42,30),(100,81)],CREAM,10)
        p.rr((86,75,112,94),4,RED,GOLD,2)
        p.rr((94,79,104,87),2,INK,None)
    elif kind in ('navigation','cruise','sport'):
        if kind=='navigation':
            p.poly([(22,100),(36,23),(71,11),(104,27),(132,16),(140,96),(107,107),(72,93),(43,106)],'#29415c',GOLD,2.5)
            p.line([(52,86),(63,66),(94,66),(94,39)],BLUE,7)
            p.arrow(94,62,0,-28,BLUE,6)
            p.ell(52,86,6,fill=CREAM,edge=INK)
            p.ell(94,28,7+2*s,fill=GOLD,edge=INK)
        else:
            # Road perspective and a car icon are distinct from a plain speed arrow.
            p.poly([(51,114),(68,12),(93,12),(113,114)],'#293951',None)
            p.line([(50,114),(67,12)],CREAM,2);p.line([(113,114),(94,12)],CREAM,2)
            for i in range(4):
                yy=(i*32+t*50)%122
                p.line([(81,yy),(81,yy+13)],GOLD,3)
            p.rr((60,61,101,105),10,BLUE,GOLD,2)
            p.rr((65,68,96,81),4,NAVY,None)
            if kind=='cruise':
                p.rr((70,17,93,42),5,GREEN,GOLD,1.7)
                p.line([(69,52),(94,52)],BLUE,3)
            else:
                for x in (28,39,125,137):
                    yy=15+(t*70+x)%65;p.line([(x,yy),(x-3,yy+25)],RED,3)
    elif kind=='wheel-heat':
        p.ell(80,67,38,fill='#29405a',edge=GOLD,width=8)
        p.ell(80,67,11,fill=NAVY,edge=GOLD,width=3)
        p.line([(43,61),(68,65)],GOLD,6);p.line([(92,65),(116,61)],GOLD,6);p.line([(80,78),(80,103)],GOLD,6)
        for i in range(3):
            xx=54+i*26;p.curve([(xx,24),(xx-6,18),(xx+6,13),(xx,5+2*s)],RED,3)
    elif kind=='fragrance':
        p.rr((45,47,117,108),13,PURPLE,GOLD,3)
        p.rr((65,31,97,49),4,NAVY,GOLD,2)
        p.rr((68,21,94,32),3,GOLD,INK,2)
        p.heart(80,80,16,CREAM)
        for i in range(3):
            xx=48+i*31;p.curve([(xx,42),(xx-12,29),(xx+11,18),(xx+5*s,3)],BLUE,2)
    elif kind=='coffee':
        p.rr((27,47,112,101),15,CREAM,GOLD,3)
        p.ell(68,48,40,10,'#664737',GOLD,2)
        p.arc((97,53,139,91),-90,90,GOLD,8)
        p.ell(76,107,58,8,NAVY,GOLD,2)
        for xx in (48,70,92):p.curve([(xx,34),(xx-8,27),(xx+9,19),(xx+3*s,9)],CREAM,2.4)
    elif kind=='leaf':
        pts=bezier((42,94),(18,36),(85,13),(132,20))+bezier((132,20),(129,80),(85,103),(42,94))
        p.poly(pts,GREEN,GOLD,3)
        p.curve([(25,112),(49,84),(74,62),(117,33)],INK,3)
        for a,b,d in [(54,81,-1),(73,63,1),(91,48,-1)]:
            p.line([(a,b),(a+(18 if d==1 else -14),b-18)],'#3d8667',2)
    elif kind=='gamepad':
        pts=bezier((43,33),(18,33),(9,94),(30,103))+bezier((30,103),(44,110),(54,86),(66,84))
        pts += [(94,84)]+bezier((94,84),(108,86),(114,110),(130,103))+bezier((130,103),(151,92),(141,33),(118,33))
        p.poly(pts,NAVY,GOLD,3)
        p.rr((38,49,50,82),2,CREAM,INK,2);p.rr((27,60,61,71),2,CREAM,INK,2)
        for xx,yy,col in [(115,51,PINK),(126,64,BLUE),(115,77,GREEN),(104,64,GOLD)]:
            p.ell(xx,yy,6+1.5*sin(t*tau*3+xx),fill=col,edge=INK,width=1.5)
        p.rr((70,52,89,58),3,BLUE,None)
        p.curve([(81,33),(78,20),(94,14),(90,3)],GOLD,3)
    elif kind=='fruit':
        pts=bezier((79,36),(30,7),(9,62),(35,95))+bezier((35,95),(53,117),(67,101),(81,103))
        pts+=bezier((81,103),(98,112),(118,105),(129,81))+bezier((129,81),(155,33),(109,12),(79,36))
        p.poly(pts,RED,GOLD,3)
        p.curve([(80,38),(77,20),(82,16),(88,8)],INK,5)
        p.poly(bezier((85,20),(95,-1),(121,4),(118,14))+bezier((118,14),(108,24),(94,24),(85,20)),GREEN,INK,2)
        p.curve([(49,39),(36,44),(33,59),(38,68)],CREAM,5)
        # A stylized bite with a creamy scalloped silhouette, not a random notch.
        if t>.43:
            for xx,yy,rr in [(129,43,14),(131,60,13),(120,57,10)]:p.ell(xx,yy,rr,fill=CREAM,edge=None)
            p.ell(126,48,3,fill='#8b553d',edge=None)
    elif kind in ('headphones','dance'):
        if kind=='headphones':
            p.arc((37,13,124,105),180,360,GOLD,10)
            p.arc((42,18,119,100),180,360,NAVY,4)
            p.rr((28,54,53,98),9,NAVY,GOLD,3);p.rr((109,54,134,98),9,NAVY,GOLD,3)
            p.rr((36,61,51,91),5,BLUE,None);p.rr((111,61,126,91),5,BLUE,None)
        else:
            for xx,yy,col in [(40,70,BLUE),(81,56,GOLD),(120,84,PINK)]:p.note(xx,yy+7*sin(t*tau+xx),24,col)
            p.line([(25,104),(136,104)],GOLD,2)
        p.note(78,78-9*s,20,PINK)
    elif kind=='drum':
        p.rr((33,48,127,101),8,'#af586f',GOLD,3)
        p.ell(80,49,47,15,CREAM,GOLD,3)
        p.ell(80,50,35,10,None,'#b8a185',1.5)
        for x in (39,60,81,102,123):
            p.line([(x,60),(x+8 if x<100 else x-8,92)],GOLD,2.7)
        p.ell(80,100,47,10,None,GOLD,3)
        for i,xx in enumerate((57,101)):
            hit=max(0,sin(t*tau*2+i*pi));yy=13+hit*36
            p.line([(xx-19,yy-17),(xx,yy)],INK,8);p.line([(xx-19,yy-17),(xx,yy)],ORANGE,4)
            p.ell(xx,yy,6,4,ORANGE,INK,1.5)
            if hit>.85:p.star(xx,53,9,GOLD,True)
    elif kind=='sax':
        p.poly([(95,10),(112,10),(111,21),(102,24),(87,51),(84,85),(66,101),(43,96),(31,78),(29,62),(49,58),(49,75),(59,82),(66,73),(69,43)],GOLD,INK,3)
        p.poly([(29,61),(18,52),(20,41),(42,44),(49,59)],ORANGE,GOLD,3)
        p.ell(31,45,17,8,'#5a4535',GOLD,2.5)
        for i in range(4):p.ell(78+i*4,41+i*10,4,fill=CREAM,edge=INK,width=1.2)
        p.line([(94,11),(108,11)],INK,4)
        p.note(127,59-10*s,17,BLUE);p.note(119,102+6*s,14,PINK)
    elif kind=='woodfish':
        p.ell(78,92,57,12,NAVY,GOLD,2)
        pts=bezier((29,79),(20,33),(131,32),(131,79))+bezier((131,79),(121,107),(41,107),(29,79))
        p.poly(pts,'#bb7847',GOLD,3)
        p.curve([(43,73),(66,81),(96,75),(116,60)],INK,6)
        p.curve([(45,51),(67,40),(99,43),(113,51)],'#efb775',3)
        hit=max(0,sin(t*tau*2));yy=14+hit*37
        p.line([(124,10),(87,yy)],INK,9);p.line([(124,10),(87,yy)],ORANGE,5)
        p.ell(85,yy+1,12,8,GOLD,INK,2)
        if hit>.8:
            r=18+(hit-.8)*80;p.arc((79-r,54-r*.5,79+r,54+r*.5),185,355,CREAM,2.5)
    elif kind=='mooncake':
        moon(p,121,32,24)
        for i in range(14):
            a=i*tau/14;p.ell(66+cos(a)*32,72+sin(a)*28,10,9,ORANGE,INK,1.5)
        p.ell(66,72,33,29,ORANGE,GOLD,2)
        p.ell(66,72,25,21,None,'#98623c',2)
        for i in range(8):
            a=i*tau/8;p.ell(66+cos(a)*11,72+sin(a)*9,6,5,None,'#99613c',1.7)
        p.star(28,21+3*s,6,CREAM,True)
    elif kind=='lantern':
        p.line([(80,2),(80,19)],GOLD,3)
        p.rr((59,16,101,25),4,GOLD,INK,2)
        p.ell(80,61,45,36,RED,GOLD,3)
        p.ell(80,61,28,35,None,'#ffbb80',2)
        p.ell(80,61,12,35,None,'#ffbb80',2)
        p.rr((59,96,101,103),4,GOLD,INK,2)
        for i in range(5):p.line([(71+i*4,104),(68+i*5+3*s,117)],GOLD,2)
    elif kind=='tools':
        p.poly([(32,13),(43,17),(49,32),(104,86),(116,85),(128,99),(117,112),(103,99),(104,90),(48,39),(33,38),(20,25),(24,13),(31,25),(39,27),(42,20)],BLUE,GOLD,2.5)
        p.line([(117,26),(42,101)],INK,15);p.line([(117,26),(42,101)],ORANGE,10)
        p.poly([(105,13),(121,7),(141,28),(132,40),(118,32),(113,38),(97,22)],NAVY,GOLD,2.5)
        p.star(46,20,9,GOLD,True)
    elif kind=='shield':
        pts=[(80,10),(130,29),(126,69),(107,91),(80,110),(53,91),(34,69),(30,29)]
        p.poly(pts,NAVY,GOLD,3)
        p.line([(47,36),(80,23),(113,36)],BLUE,2)
        yy=33+57*t
        p.line([(51,yy),(109,yy)],GREEN,3)
        p.poly([(80,42),(95,50),(91,74),(80,84),(69,74),(65,50)],BLUE,CREAM,2)
    elif kind in ('magnifier','lens'):
        p.line([(99,82),(136,113)],INK,16);p.line([(99,82),(136,113)],GOLD,10)
        p.ell(70,52,40,fill='#306382',edge=GOLD,width=6)
        p.ell(70,52,32,fill='#77b3cb',edge=CREAM,width=1.5)
        p.curve([(48,38),(58,25),(76,23),(87,31)],CREAM,4)
        if kind=='magnifier':
            p.line([(54,55),(66,67),(88,43)],NAVY,4)
        else:
            p.ell(71,54,15,10,CREAM,INK,2)
            p.ell(71+5*s,54,7,fill=INK,edge=None)
    elif kind=='megaphone':
        p.poly([(40,47),(61,47),(126,19),(127,88),(61,65),(40,65)],PURPLE,GOLD,3)
        p.rr((28,44,49,69),5,NAVY,GOLD,2)
        p.poly([(57,65),(76,71),(68,107),(48,103)],NAVY,GOLD,2.5)
        p.line([(69,49),(116,32)],CREAM,3)
        p.ell(125,53,10,35,'#72579d',GOLD,3)
        p.ell(125,53,5,25,INK,None)
        p.line([(145,28),(155,22-2*s)],BLUE,3)
        p.line([(147,53),(159,53)],BLUE,3)
        p.line([(145,78),(155,84+2*s)],BLUE,3)
    elif kind in ('orange-beads','orange-beads-star','gold-beads'):
        col=GOLD if kind=='gold-beads' else ORANGE
        p.ell(80,61,47,38,None,'#91624c',3)
        for i in range(15):
            a=i*tau/15+t*.25
            xx,yy=80+cos(a)*47,61+sin(a)*38
            p.ell(xx,yy,9,fill=col,edge=INK,width=2)
            p.ell(xx-2,yy-3,2.2,fill=CREAM,edge=None)
        p.ell(80,103,10,fill=col,edge=INK)
        p.line([(80,112),(78+3*s,119)],PINK,3)
        if kind=='orange-beads-star':
            p.star(80+cos(t*tau)*51,61+sin(t*tau)*42,11,CREAM,True)
    elif kind in ('wave','wave-left','wave-right','hands-back','point','clap','rub-hands'):
        if kind=='point':
            hand(p,48,68,.7,'point');hand(p,112,68,.7,'point',True)
            p.star(81,19,9,GOLD,True)
        elif kind=='clap':
            d=10*(.5+.5*s)
            hand(p,57-d,70,.7,'palm');hand(p,105+d,70,.7,'palm',True)
            if s<-.2:
                p.star(81,24,9+4*(-s),GOLD,True)
                p.line([(38,20),(48,33)],GOLD,3);p.line([(123,20),(113,33)],GOLD,3)
        elif kind=='rub-hands':
            hand(p,62+7*s,67,.72,'palm');hand(p,103-7*s,72,.72,'palm',True)
            for yy in (31,96):p.curve([(40,yy),(60,yy-5),(99,yy+5),(121,yy)],BLUE,2)
        else:
            hand(p,80+7*s,65,.96,'palm',kind=='wave-right')
            if kind!='hands-back':
                p.arc((17,12,140,110),205,260,BLUE,3);p.arc((20,10,146,111),-77,-28,BLUE,3)
    elif kind=='blue-orb':
        hand(p,80,91,.63,'palm')
        p.ell(80,33+4*s,25,fill='#287caa',edge=GOLD,width=3)
        p.ell(80,33+4*s,19,fill=BLUE,edge=None)
        p.ell(73,25+4*s,7,4,CREAM,None)
        p.star(119,28,8,GOLD,True)
    elif kind=='silence':
        # The actual finger-to-lips gesture is in the face artwork. This icon only
        # reinforces silence and stays away from the character's mouth.
        p.poly([(29,49),(47,49),(73,28),(73,93),(47,73),(29,73)],BLUE,GOLD,3)
        wave_lines(p,82,61,t,1,NAVY)
        p.line([(113,26),(87,95)],INK,10);p.line([(113,26),(87,95)],RED,6)
    elif kind=='eyes':
        for xx in (49,111):
            p.ell(xx,61,28,23,CREAM,INK,3)
            p.ell(xx+9*s,62,11,fill=INK,edge=GOLD,width=1)
            p.ell(xx+9*s-3,58,3,fill=CREAM,edge=None)
    elif kind=='focus':
        for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
            x=80+sx*43;y=61+sy*37
            p.line([(x-sx*18,y),(x,y),(x,y-sy*16)],GOLD,4)
        p.ell(80,61,26,fill=None,edge=BLUE,width=3)
        p.ell(80+5*s,61,7,fill=CREAM,edge=INK)
    elif kind=='steam':
        for i in range(3):
            xx=44+i*36
            p.curve([(xx,100),(xx-27,76),(xx+30,51),(xx,21+8*s)],RED if i==1 else CREAM,7)
            p.poly([(xx-11,28+8*s),(xx,8+8*s),(xx+12,28+8*s)],GOLD,INK,2)
    elif kind=='rainbow':
        for r,col in [(55,PINK),(46,GOLD),(37,GREEN),(28,BLUE)]:
            p.arc((80-r,69-r,80+r,69+r),180,360,col,8)
        for xx in (26,133):
            p.ell(xx,76,19,12,CREAM,GOLD,2);p.ell(xx-8,66,12,12,CREAM,None);p.ell(xx+7,64,13,13,CREAM,None)
        p.star(80,98,10,CREAM,True)
    elif kind=='star-orbit':
        p.ell(80,60,62,26,None,NAVY,2)
        for i in range(4):
            a=t*tau+i*tau/4;p.star(80+cos(a)*57,60+sin(a)*26,12 if sin(a)>0 else 8,GOLD if i%2==0 else BLUE)
    elif kind=='confetti':
        for i in range(15):
            xx=16+(i*43)%132;yy=(i*19+t*73)%116
            col=(BLUE,PINK,GOLD,GREEN,PURPLE)[i%5]
            if i%3==0:p.star(xx,yy,6,col,True)
            else:p.poly([(xx,yy-4),(xx+7,yy),(xx+3,yy+6),(xx-4,yy+2)],col,None)
    elif kind=='frame':
        for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
            x=80+sx*56;y=60+sy*43
            p.line([(x-sx*23,y),(x,y),(x,y-sy*21)],PURPLE if sx*sy>0 else BLUE,5)
        p.star(80,59,14+3*s,CREAM,True)
    elif kind=='none':
        pass
    else:
        raise ValueError(f'Unsupported context cue: {kind}')
    return p.finish()


SIDE_CUES=frozenset('''question exclamation ellipsis sweat tear glint heart heart-burst
star zzz yawn arrow-up arrow-down check listen-left listen-right speech-left
speech-right eyes focus steam silence blush wave wave-left wave-right'''.split())


def _paste(canvas, prop, center, size=None, angle=0, opacity=1):
    if size:
        prop=prop.resize(size,Image.Resampling.LANCZOS)
    if angle:
        prop=prop.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    if opacity<.999:
        prop=prop.copy()
        prop.putalpha(prop.getchannel('A').point(lambda v: round(v*max(0,opacity))))
    x=round(center[0]-prop.width/2);y=round(center[1]-prop.height/2)
    canvas.alpha_composite(prop,(x,y))


def decorate(image, entry, t):
    """Composite a large meaningful cue while keeping brows/eyes/mouth clear.

    Full/loop clips retain the prop through their complete loop. Entrance and exit
    clips animate it from/to below the screen without changing face timing.
    """
    cue=entry.get('cue','none')
    if cue not in SUPPORTED_CUES:
        raise ValueError(f'Unknown cue {cue!r} for entry {entry.get("id")}')
    if cue=='none':return image.copy()
    t=max(0.0,min(1.0,float(t)))
    phase=entry.get('phase','full')
    frame=round(t*120)%120 if phase in ('loop','full') else round(t*119)
    envelope=1.0
    if phase=='enter':envelope=smooth(t/.6)
    elif phase=='exit':envelope=1-smooth((t-.25)/.65)
    out=image.convert('RGBA')
    # All character pose images use this upright 448 × 384 layout.
    if out.size!=(448,384):raise ValueError('decorate expects an upright 448 × 384 image')
    art=artwork(cue,frame)
    wave=sin(t*tau)
    if cue in SIDE_CUES:
        right=not cue.endswith('left')
        center=(389 if right else 59,244+5*wave)
        size=(110,83)
        if cue in ('question','exclamation','zzz','yawn','steam'):
            center=(393,164+5*wave);size=(105,90)
        elif cue in ('sweat','tear'):
            center=(391,244+10*wave);size=(84,92)
        elif cue=='ellipsis':
            center=(224,353);size=(145,85)
        elif cue in ('glint','star'):
            center=(393,209);size=(97,90)
        elif cue in ('listen-left','listen-right','speech-left','speech-right'):
            center=(61 if cue.endswith('left') else 387,233);size=(111,84)
        elif cue in ('wave','wave-left','wave-right'):
            center=(62 if cue=='wave-left' else 386,283);size=(115,105)
        elif cue in ('blush','eyes'):
            center=(224,345);size=(150,90)
        elif cue in ('heart','heart-burst'):
            center=(388,259-5*wave);size=(104,95)
        angle=5*wave if cue in ('wave','wave-left','wave-right','heart','heart-burst') else 0
        center=(center[0],center[1]+35*(1-envelope))
        _paste(out,art,center,size,angle,envelope)
    else:
        center=(224,327+2*wave+80*(1-envelope))
        size=(175,131)
        angle=0
        if cue in ('book','drum','cake','gamepad','woodfish'):
            size=(183,137);center=(224,324+2*wave+90*(1-envelope))
        elif cue in ('mic','megaphone','sax'):
            center=(271 if cue=='megaphone' else 255,322+90*(1-envelope));size=(160,120)
            angle=3*wave
        elif cue=='kite':
            center=(378+6*wave,260-5*cos(t*tau));size=(120,114);angle=7*wave
        elif cue in ('sun','sunrise','moon'):
            center=(386,271-4*wave);size=(108,101)
        elif cue in ('halo','frame','confetti','star-orbit'):
            center=(224,323);size=(203,135)
        elif cue in ('phone','phone-ring'):
            center=(387,282);size=(112,111);angle=5*sin(t*tau*4) if cue=='phone-ring' else 0
        elif cue in ('magnifier','lens'):
            center=(228+20*wave,327);size=(172,127);angle=4*wave
        elif cue in ('orange-beads','orange-beads-star','gold-beads'):
            center=(224,326);size=(178,134);angle=3*wave
        elif cue in ('rainbow','dance','headphones'):
            center=(224,330);size=(190,133);angle=3*wave if cue=='dance' else 0
        elif cue in ('hands-back',):
            center=(224,321+50*t);size=(160,120)
        _paste(out,art,center,size,angle,envelope)
    return out.convert('RGB')
