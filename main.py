"""THE WORLD IN ONE FRAME — original, deterministic, stdlib-only artwork.

Python 3.13+. No assets, font files, input files, dependencies or network.
The original monoline vector alphabet below is drawn as coordinate paths,
not bitmap glyphs. All illustration geometry is authored here.
Local development: python3 main.py --direction A (also B and C).
"""
import math
import os
import struct
import sys
import zlib
from pathlib import Path

W = H = 1024
SS = 2
N = W * SS
INK = (10, 23, 39)
PANEL = (17, 35, 52)
IVORY = (245, 235, 211)
MUTED = (165, 186, 192)
GOLD = (224, 177, 91)
RED = (239, 108, 90)
BLUE = (94, 178, 207)
TEAL = (93, 151, 143)

# Original geometric monoline alphabet, in an 8 x 12 em. Each tuple is
# one continuous pen stroke; multiple tuples lift the pen. CC0 dedication
# for these glyph coordinates, independently drawn for this artwork.
FONT = {
 'A': [[(0,12),(4,0),(8,12)],[(1.5,8),(6.5,8)]],
 'B': [[(0,12),(0,0),(5,0),(7,1),(8,3),(7,5),(5,6),(0,6)],[(5,6),(7,7),(8,9),(7,11),(5,12),(0,12)]],
 'C': [[(8,2),(6,0),(2,0),(0,2),(0,10),(2,12),(6,12),(8,10)]],
 'D': [[(0,12),(0,0),(4,0),(7,2),(8,4),(8,8),(7,10),(4,12),(0,12)]],
 'E': [[(8,0),(0,0),(0,12),(8,12)],[(0,6),(6,6)]],
 'F': [[(0,12),(0,0),(8,0)],[(0,6),(6,6)]],
 'G': [[(8,2),(6,0),(2,0),(0,2),(0,10),(2,12),(6,12),(8,10),(8,7),(4.5,7)]],
 'H': [[(0,0),(0,12)],[(8,0),(8,12)],[(0,6),(8,6)]],
 'I': [[(1,0),(7,0)],[(4,0),(4,12)],[(1,12),(7,12)]],
 'J': [[(0,9),(0,10),(2,12),(5,12),(7,10),(7,0)],[(3,0),(8,0)]],
 'K': [[(0,0),(0,12)],[(8,0),(0,7)],[(3,4.5),(8,12)]],
 'L': [[(0,0),(0,12),(8,12)]],
 'M': [[(0,12),(0,0),(4,7),(8,0),(8,12)]],
 'N': [[(0,12),(0,0),(8,12),(8,0)]],
 'O': [[(2,0),(6,0),(8,2),(8,10),(6,12),(2,12),(0,10),(0,2),(2,0)]],
 'P': [[(0,12),(0,0),(5,0),(8,2),(8,4),(6,6),(0,6)]],
 'Q': [[(2,0),(6,0),(8,2),(8,10),(6,12),(2,12),(0,10),(0,2),(2,0)],[(5,9),(9,13)]],
 'R': [[(0,12),(0,0),(5,0),(8,2),(8,4),(6,6),(0,6)],[(4,6),(8,12)]],
 'S': [[(8,2),(6,0),(2,0),(0,2),(0,4),(2,6),(6,6),(8,8),(8,10),(6,12),(2,12),(0,10)]],
 'T': [[(0,0),(8,0)],[(4,0),(4,12)]],
 'U': [[(0,0),(0,10),(2,12),(6,12),(8,10),(8,0)]],
 'V': [[(0,0),(4,12),(8,0)]],
 'W': [[(0,0),(1.5,12),(4,7),(6.5,12),(8,0)]],
 'X': [[(0,0),(8,12)],[(8,0),(0,12)]],
 'Y': [[(0,0),(4,6),(8,0)],[(4,6),(4,12)]],
 'Z': [[(0,0),(8,0),(0,12),(8,12)]],
 '0': [[(2,0),(6,0),(8,2),(8,10),(6,12),(2,12),(0,10),(0,2),(2,0)],[(2,10),(6,2)]],
 '1': [[(1,3),(4,0),(4,12)],[(1,12),(7,12)]],
 '2': [[(0,2),(2,0),(6,0),(8,2),(8,4),(0,12),(8,12)]],
 '3': [[(0,1),(2,0),(6,0),(8,2),(8,4),(6,6),(3,6)],[(6,6),(8,8),(8,10),(6,12),(2,12),(0,11)]],
 '4': [[(6,12),(6,0),(0,8),(8,8)]],
 '5': [[(8,0),(0,0),(0,6),(6,6),(8,8),(8,10),(6,12),(2,12),(0,10)]],
 '6': [[(8,2),(6,0),(2,0),(0,3),(0,10),(2,12),(6,12),(8,10),(8,8),(6,6),(0,6)]],
 '7': [[(0,0),(8,0),(2,12)]],
 '8': [[(2,0),(6,0),(8,2),(8,4),(6,6),(2,6),(0,4),(0,2),(2,0)],[(2,6),(0,8),(0,10),(2,12),(6,12),(8,10),(8,8),(6,6)]],
 '9': [[(8,6),(2,6),(0,4),(0,2),(2,0),(6,0),(8,2),(8,9),(6,12),(2,12)]],
 '+': [[(0,6),(8,6)],[(4,2),(4,10)]],
 '-': [[(0,6),(8,6)]],
 '/': [[(0,12),(8,0)]],
 ':': [[(4,3),(4,3.4)],[(4,9),(4,9.4)]],
 '.': [[(4,11.6),(4,12)]],
 ',': [[(4,11),(3,14)]],
 '%': [[(0,12),(8,0)],[(1,0),(3,0),(3,3),(1,3),(1,0)],[(5,9),(7,9),(7,12),(5,12),(5,9)]],
 '(': [[(6,0),(3,3),(3,9),(6,12)]],
 ')': [[(2,0),(5,3),(5,9),(2,12)]],
 "'": [[(4,0),(3,3)]],
 ' ': [],
}


class Canvas:
    def __init__(self):
        self.p = bytearray(bytes((*INK,255)) * (N*N))

    def span(self, y, a, b, color):
        if y < 0 or y >= N:
            return
        a,b=max(0,int(a)),min(N,int(b))
        if b<=a:
            return
        off=(y*N+a)*4
        self.p[off:off+4*(b-a)] = bytes((*color,255))*(b-a)

    def rect(self,x,y,w,h,c):
        for yy in range(round(y*SS),round((y+h)*SS)):
            self.span(yy,round(x*SS),round((x+w)*SS),c)

    def circle(self,x,y,r,c):
        x,y,r=x*SS,y*SS,r*SS
        for yy in range(math.floor(y-r),math.ceil(y+r)+1):
            dy=yy+0.5-y
            if abs(dy)<=r:
                dx=math.sqrt(max(0,r*r-dy*dy))
                self.span(yy,math.ceil(x-dx-0.5),math.floor(x+dx-0.5)+1,c)

    def poly(self,pts,c):
        pts=[(x*SS,y*SS) for x,y in pts]
        for yy in range(max(0,math.floor(min(p[1] for p in pts))),min(N,math.ceil(max(p[1] for p in pts)))):
            sy=yy+0.5
            xs=[]
            for a,b in zip(pts,pts[1:]+pts[:1]):
                if (a[1]<=sy<b[1]) or (b[1]<=sy<a[1]):
                    xs.append(a[0]+(sy-a[1])*(b[0]-a[0])/(b[1]-a[1]))
            xs.sort()
            for a,b in zip(xs[::2],xs[1::2]):
                self.span(yy,math.ceil(a-0.5),math.ceil(b-0.5),c)

    def line(self,x0,y0,x1,y1,c,width=1):
        # A filled stroke body with circular joins is a continuous raster path.
        dx,dy=x1-x0,y1-y0
        length=math.hypot(dx,dy)
        if length:
            nx,ny=-dy*width/(2*length),dx*width/(2*length)
            self.poly([(x0+nx,y0+ny),(x1+nx,y1+ny),(x1-nx,y1-ny),(x0-nx,y0-ny)],c)
        self.circle(x0,y0,width/2,c)
        self.circle(x1,y1,width/2,c)

    def path(self,pts,c,width=1,closed=False):
        for a,b in zip(pts,pts[1:]):
            self.line(*a,*b,c,width)
        if closed:
            self.line(*pts[-1],*pts[0],c,width)

    def arc(self,x,y,rx,ry,a,b,c,width=1):
        count=max(16,int(abs(b-a)*max(rx,ry)/55))
        pts=[(x+rx*math.cos(math.radians(a+(b-a)*i/count)),y+ry*math.sin(math.radians(a+(b-a)*i/count))) for i in range(count+1)]
        self.path(pts,c,width)

    def text(self,s,x,y,size,c=IVORY,width=None,align='left',tracking=0.13):
        s=s.upper()
        advance=size*(8/12+tracking)
        extent=max(0,len(s)*advance-size*tracking)
        if width is not None and extent>width:
            raise ValueError('Text exceeds layout: '+s+' '+str(extent)+' > '+str(width))
        if align=='center': x-=extent/2
        if align=='right': x-=extent
        stroke=max(0.8,size*0.073)
        for ch in s:
            if ch not in FONT:
                raise ValueError('Missing vector glyph: '+ch)
            for path in FONT[ch]:
                pts=[(x+a*size/12,y+b*size/12) for a,b in path]
                self.path(pts,c,stroke)
            x+=advance
        return extent

    def png(self):
        # 2x2 box antialiasing, deterministic integer arithmetic.
        raw=bytearray()
        p=self.p
        for y in range(H):
            raw.append(0)  # PNG filter NONE
            for x in range(W):
                a=((y*2)*N+x*2)*4
                b=a+N*4
                for channel in range(3):
                    raw.append((p[a+channel]+p[a+4+channel]+p[b+channel]+p[b+4+channel]+2)//4)
                raw.append(255)
        def chunk(name,data):
            return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
        return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')


# Deliberately simplified coastlines in longitude/latitude, not political
# boundaries. Orthographic projection, north up, central meridian 20 E.
# No downloaded vector assets or code are embedded.
LAND = [
 [(-17,37),(-5,36),(10,37),(25,32),(33,31),(35,22),(44,12),(51,11),(45,0),(40,-11),(35,-20),(28,-34),(18,-35),(12,-18),(9,-1),(1,5),(-8,5),(-17,15)],
 [(-10,36),(-9,44),(-2,49),(5,52),(9,56),(5,59),(15,70),(28,71),(32,62),(43,68),(60,69),(80,73),(110,73),(135,68),(160,60),(150,50),(140,45),(128,39),(123,30),(120,22),(109,20),(106,9),(100,1),(98,12),(88,22),(80,8),(75,9),(69,25),(59,26),(50,30),(45,14),(40,16),(34,29),(28,39),(20,41),(15,38),(9,44),(1,43)],
 [(-168,68),(-145,70),(-130,65),(-125,50),(-124,40),(-115,30),(-106,24),(-97,18),(-87,16),(-83,9),(-77,8),(-80,22),(-82,29),(-76,35),(-65,48),(-55,51),(-64,60),(-80,70),(-100,75),(-130,73)],
 [(-81,12),(-70,11),(-61,7),(-50,0),(-35,-7),(-39,-20),(-49,-28),(-58,-38),(-68,-55),(-75,-45),(-73,-30),(-79,-12)],
 [(-54,60),(-43,61),(-23,75),(-30,83),(-50,83),(-62,75)],
 [(113,-22),(122,-14),(137,-12),(145,-16),(153,-28),(146,-39),(131,-33),(116,-35)],
 [(47,-13),(50,-16),(48,-25),(44,-24)],
 [(-8,50),(-4,51),(0,56),(-4,59),(-6,55)],
 [(130,31),(136,34),(141,41),(145,44),(142,35)],
 [(96,5),(106,-6),(115,-8),(120,-8),(111,-3),(109,5)],
]


def project(lon,lat,cx,cy,r):
    la=math.radians(lat);lo=math.radians(lon-20)
    return cx+r*math.cos(la)*math.sin(lo),cy-r*math.sin(la),math.cos(la)*math.cos(lo)


def globe(c,cx,cy,r):
    for rr in range(int(r+14),int(r),-1):
        v=(r+14-rr)/14
        c.circle(cx,cy,rr,(int(12+v*7),int(28+v*20),int(44+v*22)))
    c.circle(cx,cy,r,(25,66,86))
    # Ocean bands provide gentle illumination without noise or external assets.
    for yy in range(int(cy-r),int(cy+r)):
        dy=(yy-cy)/r;dx=r*math.sqrt(max(0,1-dy*dy))
        c.rect(cx-dx,yy,dx*2,1,(int(24+10*(1-dy)/2),int(58+19*(1-dy)/2),int(77+23*(1-dy)/2)))
    for lat in [-60,-30,0,30,60]:
        pts=[]
        for lon in range(-70,111,3):
            x,y,z=project(lon,lat,cx,cy,r)
            if z>=0:pts.append((x,y))
        c.path(pts,(55,96,111),0.6)
    for lon in [-40,-10,20,50,80]:
        c.path([project(lon,lat,cx,cy,r)[:2] for lat in range(-88,89,3)],(55,96,111),0.6)
    for land in LAND:
        # Clip in geographic coordinates to the visible hemisphere. Never
        # project back-facing vertices onto arbitrary positions on the rim.
        clipped=list(land)
        for boundary,sign in [(-70,1),(110,-1)]:
            new=[]
            for a,b in zip(clipped,clipped[1:]+clipped[:1]):
                inside_a=(a[0]-boundary)*sign>=0
                inside_b=(b[0]-boundary)*sign>=0
                if inside_a:new.append(a)
                if inside_a!=inside_b:
                    t=(boundary-a[0])/(b[0]-a[0])
                    new.append((boundary,a[1]+t*(b[1]-a[1])))
            clipped=new
        if len(clipped)<3:continue
        pts=[]
        for a,b in zip(clipped,clipped[1:]+clipped[:1]):
            steps=max(1,math.ceil(max(abs(b[0]-a[0]),abs(b[1]-a[1]))/3))
            for i in range(steps):
                t=i/steps
                lon,lat=a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
                pts.append(project(lon,lat,cx,cy,r)[:2])
        c.poly(pts,(111,153,140))
        c.path(pts,(153,181,156),0.7,True)
    c.arc(cx,cy,r,r,0,360,BLUE,1.2)
    for lon,lat,col in [(30.5,50.4,RED),(116.4,39.9,GOLD),(77.2,28.6,GOLD),(34.5,31.5,BLUE),(24.9,12.1,RED)]:
        x,y,z=project(lon,lat,cx,cy,r)
        if z>0:
            c.circle(x,y,4,col);c.circle(x,y,1.5,INK)


def person(c,x,y,s=1,kim=False,coat=BLUE):
    def p(pts,col):c.poly([(x+a*s,y+b*s) for a,b in pts],col)
    c.circle(x,y,9*s,GOLD)
    p([(-9,-1),(-10,-8),(-5,-12),(6,-12),(10,-6),(9,-1)],INK)
    if kim:p([(-10,-5),(-10,-12),(7,-12),(10,-8),(9,-4)],INK)
    p([(-9,12),(0,17),(9,12),(17,43),(-17,43)],coat)
    p([(-4,12),(0,17),(4,12),(2,30),(-2,30)],IVORY)
    c.line(x-4*s,y+3*s,x-1*s,y+3*s,INK,0.7*s)
    c.line(x+3*s,y+3*s,x+6*s,y+3*s,INK,0.7*s)


def ukraine(c,x,y,w,h):
    # Editorial reconstruction, not a claim to depict the precise facade.
    c.rect(x,y,w,h,(24,41,56))
    c.circle(x+w*.78,y+h*.22,h*.17,(72,61,59))
    for xx,hh in [(0.04,.35),(.16,.5),(.32,.4),(.70,.53),(.86,.43)]:
        c.rect(x+w*xx,y+h*(1-hh),w*.1,h*hh,(35,51,64))
    bx=x+w*.12;by=y+h*.33;bw=w*.69;bh=h*.53
    c.poly([(bx-8,by),(bx+bw/2,by-22),(bx+bw+8,by)],(161,165,147))
    c.rect(bx,by,bw,bh,(122,141,143))
    c.rect(bx+bw*.13,by+9,bw*.74,7,(187,191,171))
    for row in range(3):
        for col in range(5):
            wx=bx+10+col*bw*.18;wy=by+28+row*bh*.25
            c.rect(wx,wy,bw*.11,bh*.15,INK)
            if (row+col)%3==0:
                c.path([(wx,wy+bh*.15),(wx+5,wy+5),(wx+12,wy+10)],IVORY,1)
    c.path([(bx+bw*.78,by),(bx+bw*.69,by+22),(bx+bw*.77,by+41),(bx+bw*.62,by+63)],INK,2)
    c.line(bx+bw+10,by-22,bx+bw+10,by+65,IVORY,1.2)
    for i,col in enumerate([(36,42,46),RED,GOLD]):c.rect(bx+bw+11,by-21+i*8,27,8,col)
    c.rect(x,y+h*.88,w,h*.12,(14,27,39))
    for dx in [.2,.56]:
        xx=x+w*dx;yy=y+h*.83
        c.poly([(xx,yy),(xx+9,yy-9),(xx+30,yy-9),(xx+39,yy),(xx+44,yy+10),(xx-4,yy+10)],(77,83,82))
        c.circle(xx+5,yy+10,5,INK);c.circle(xx+32,yy+10,5,INK)
        c.poly([(xx+4,yy),(xx+10,yy-24),(xx+16,yy-9),(xx+23,yy-31),(xx+29,yy)],RED)
        c.poly([(xx+10,yy),(xx+16,yy-17),(xx+21,yy),(xx+24,yy-9),(xx+28,yy)],GOLD)
        for i in range(4):c.circle(xx+17-i*3,yy-36-i*13,8+i*2,(62+i*5,66+i*3,69+i*2))


def diplomacy(c,x,y,w,h):
    c.rect(x,y,w,h,(35,42,51))
    # Beijing palace roof, flags and homebound train, not a new signed pact.
    c.poly([(x+9,y+h*.35),(x+w*.5,y+h*.16),(x+w-9,y+h*.35)],GOLD)
    c.rect(x+25,y+h*.35,w-50,h*.24,(121,72,58))
    for xx in range(5):c.rect(x+34+xx*(w-65)/4,y+h*.35,5,h*.25,GOLD)
    for fx,nk in [(x+24,False),(x+w-69,True)]:
        c.line(fx,y+17,fx,y+h*.50,MUTED,1)
        c.rect(fx,y+17,45,29,RED)
        if nk:
            c.rect(fx,y+17,45,5,BLUE);c.rect(fx,y+41,45,5,BLUE)
            c.circle(fx+14,y+31,7,IVORY);star(c,fx+14,y+31,5,RED)
        else:star(c,fx+10,y+26,6,GOLD)
    person(c,x+w*.37,y+h*.43,1.5,False,BLUE)
    person(c,x+w*.64,y+h*.43,1.5,True,(66,83,91))
    c.line(x+w*.44,y+h*.65,x+w*.57,y+h*.65,GOLD,5)
    ty=y+h*.79
    c.rect(x+17,ty,w-34,h*.15,(71,104,96))
    c.rect(x+17,ty+h*.10,w-34,3,GOLD)
    for i in range(8):c.rect(x+27+i*(w-52)/8,ty+5,12,9,(160,193,183))
    c.line(x+10,y+h*.98,x+w-10,y+h*.98,MUTED,1)


def star(c,x,y,r,col):
    c.poly([(x+math.sin(i*math.pi/5)*r*(1 if i%2==0 else .43),y-math.cos(i*math.pi/5)*r*(1 if i%2==0 else .43)) for i in range(10)],col)


def icon(c,kind,x,y,size=64):
    # A compact, unique editorial scene in a nominal 80-unit square.
    s=size/80
    def rect(a,b,w,h,col):c.rect(x+a*s,y+b*s,w*s,h*s,col)
    def line(a,b,d,e,col=GOLD,width=2):c.line(x+a*s,y+b*s,x+d*s,y+e*s,col,width*s)
    def poly(pts,col):c.poly([(x+a*s,y+b*s) for a,b in pts],col)
    def circle(a,b,r,col):c.circle(x+a*s,y+b*s,r*s,col)
    if kind=='india':
        poly([(5,33),(40,13),(75,33)],GOLD)
        rect(10,34,60,31,(89,121,123))
        for a in [17,29,41,53,65]:rect(a,36,4,26,IVORY)
        rect(6,65,68,5,GOLD);line(40,13,40,3)
        rect(41,3,18,4,RED);rect(41,7,18,4,IVORY);rect(41,11,18,4,TEAL)
        for i in range(3):circle(22+18*i,54,4,GOLD);rect(18+18*i,59,8,7,GOLD)
    elif kind=='gaza':
        for a,b in [(3,16),(39,23)]:
            poly([(a,b+39),(a+17,b),(a+35,b+39)],IVORY)
            poly([(a+17,b),(a+35,b+39),(a+20,b+39)],(147,158,149))
            poly([(a+12,b+39),(a+17,b+24),(a+23,b+39)],INK)
        for i in range(4):line(0,59+i*5,80,59+i*5,BLUE,2)
        for a in [10,31,57,72]:line(a,3,a-4,12,BLUE,1)
    elif kind=='sudan':
        rect(8,27,64,40,(105,135,136));rect(3,22,73,7,IVORY)
        for a in [17,35,54]:rect(a,37,11,14,INK)
        poly([(52,22),(47,34),(55,39),(43,52),(51,67),(61,67),(57,49),(66,38),(58,29)],INK)
        rect(12,54,21,16,TEAL);line(22,56,22,67,IVORY);line(17,61,27,61,IVORY)
        line(52,5,67,11,RED);line(60,1,58,16,RED)
    elif kind=='brazil':
        rect(7,41,65,30,TEAL)
        poly([(7,41),(25,27),(25,41),(44,27),(44,41),(62,27),(62,41)],MUTED)
        rect(9,10,8,31,IVORY);rect(13,7,10,4,MUTED)
        for a in [17,32,47,62]:rect(a,53,7,9,INK)
        line(37,6,67,23,RED,3);poly([(67,23),(56,22),(65,13)],RED)
    elif kind=='bitcoin':
        circle(24,30,21,GOLD);c.text('B',x+16*s,y+17*s,25*s,INK)
        line(19,12,19,47,INK,1);line(26,12,26,47,INK,1)
        c.path([(x+38*s,y+24*s),(x+48*s,y+39*s),(x+59*s,y+33*s),(x+75*s,y+64*s)],RED,3*s)
        rect(8,58,21,16,BLUE);c.arc(x+18*s,y+58*s,7*s,11*s,180,360,IVORY,2*s)
    elif kind in ('china','euro'):
        rect(12,12,54,61,IVORY);rect(18,19,42,9,TEAL)
        for i,b in enumerate([12,19,25,28]):rect(20+i*10,64-b,6,b,BLUE)
        line(18,67,60,67,INK,1)
        if kind=='china':star(c,x+66*s,y+17*s,10*s,RED)
        else:
            for i in range(12):circle(66+10*math.sin(i*math.pi/6),17+10*math.cos(i*math.pi/6),1.6,GOLD)
    elif kind=='haiti':
        rect(7,29,66,40,TEAL);rect(22,11,36,58,(137,166,154))
        rect(33,18,14,5,IVORY);rect(37,14,5,14,IVORY)
        rect(33,48,14,21,INK)
        for a in [13,57]:rect(a,39,10,10,BLUE)
        circle(13,64,5,GOLD);rect(9,70,8,10,IVORY)
        circle(66,64,5,GOLD);rect(62,70,8,10,BLUE)
    elif kind=='clipper':
        circle(60,54,20,(35,87,114));c.arc(x+60*s,y+54*s,26*s,25*s,160,320,BLUE,1*s)
        rect(30,27,16,21,GOLD);circle(38,29,8,IVORY)
        rect(2,30,26,14,BLUE);rect(48,30,29,14,BLUE)
        for a in [8,16,24,55,63,71]:line(a,31,a,43,INK,.7)
        line(38,19,38,4,IVORY,1);line(38,48,38,63,IVORY,1)


# Short labels are intentionally constrained. Dates and qualifications are in
# the image, with the complete claim-to-source ledger in NEWS_RESEARCH.md.
STORIES = [
 ('india','INDIA','WOMEN\'S QUOTA','BILLS PASS','33% SEATS / 2029 PLAN',GOLD),
 ('gaza','GAZA','FLOODS WORSEN','CHILD DROWNS','AUTHORITIES REPORT',BLUE),
 ('sudan','SUDAN','AID HOUSE HIT','UN REPORTS','NYALA / DRONE STRIKE',RED),
 ('brazil','BRAZIL','FACTORY OUTPUT','FALLS 0.2%','OCTOBER DATA RELEASE',TEAL),
 ('bitcoin','MARKETS','BITCOIN SLIDES','RISK WARNING','ENCRYPTION CONCERNS',GOLD),
 ('china','CHINA','SERVICES GROW','HIRING FALLS','NOVEMBER SURVEY',BLUE),
 ('euro','EUROZONE','SERVICES GROW','BUT SLUGGISH','NOVEMBER PMI 51.4',BLUE),
 ('haiti','HAITI','HOSPITAL CARE','RETURNS','DEC 2 / REPORT DEC 3',TEAL),
 ('clipper','SPACE','EUROPA CLIPPER','EARTH FLYBY','20:14 UTC / PLANNED',GOLD),
]


def masthead(c):
    c.rect(30,27,964,3,GOLD)
    c.text('THE WORLD',512,48,66,IVORY,align='center')
    c.text('IN ONE FRAME',512,128,27,IVORY,align='center')
    c.rect(30,171,964,37,GOLD)
    c.text('THURSDAY, DECEMBER 3, 2026',512,180,23,INK,align='center')


def card(c,story,x,y,w=312,h=105):
    kind,region,head1,head2,sub,accent=story
    c.rect(x,y,w,h,PANEL)
    c.rect(x,y,3,h,accent)
    icon(c,kind,x+8,y+27,69)
    c.text(region,x+89,y+9,14,accent,width=w-99)
    c.text(head1,x+89,y+30,21,IVORY,width=w-99,tracking=0.04)
    c.text(head2,x+89,y+56,21,IVORY,width=w-99,tracking=0.04)
    c.text(sub,x+89,y+85,14,MUTED,width=w-99,tracking=0.04)


def timeline(c):
    c.line(48,958,976,958,GOLD,1)
    for xx,time,label in [(48,'00:01','HAITI / REUTERS'),(285,'03:10','CHINA PMI REPORT'),(522,'09:00','EUROZONE PMI'),(759,'20:14','CLIPPER PLANNED')]:
        c.circle(xx,958,3,GOLD)
        c.text(time+' UTC',xx,969,14,GOLD)
        c.text(label,xx,990,13,MUTED)


def atlas(c):
    masthead(c)
    # Three distinct dominant story treatments, connected by one globe.
    c.text('01 / UKRAINE',37,228,18,RED)
    ukraine(c,32,263,276,191)
    c.text('KYIV EMBASSY',37,470,24)
    c.text('DAMAGE',37,502,24)
    c.text('GERMANY SUMMONS',37,539,14,MUTED)
    c.text('RUSSIAN ENVOY TODAY',37,559,14,MUTED)
    c.text('02 / CHINA + DPRK',706,228,18,GOLD)
    diplomacy(c,716,263,276,191)
    c.text('KIM HEADS HOME',718,470,23)
    c.text('AFTER XI TALKS',718,502,23)
    c.text('STATE VISIT CONCLUDES',718,539,13,MUTED)
    c.text('REPORTED DECEMBER 3',718,559,13,MUTED)
    globe(c,512,369,157)
    # Heat arcs and a thermometer make the climate hero visual, not just text.
    c.arc(512,369,162,162,32,68,RED,4)
    c.arc(512,369,168,168,32,55,GOLD,1.5)
    c.circle(650,478,9,RED)
    c.line(650,471,650,432,IVORY,8)
    c.line(650,474,650,442,RED,4)
    for yy in [439,449,459]:c.line(657,yy,661,yy,GOLD,1)
    c.text('03 / CLIMATE',512,460,14,RED,align='center')
    # Quiet backing prevents pale glyphs crossing pale projected coastlines.
    c.rect(393,480,238,51,INK)
    c.text('+2.05 C',512,486,37,IVORY,align='center')
    c.text('NOVEMBER / DEC 2 ANALYSIS',512,535,11.5,GOLD,align='center')
    c.text('VS 1850-1900 BASELINE',512,552,11.5,MUTED,align='center')
    c.text('WMO: EL NINO TO PERSIST',512,570,11.5,MUTED,align='center')
    c.line(31,591,993,591,GOLD,1)
    for i,story in enumerate(STORIES):
        col=i%3;row=i//3
        card(c,story,32+col*324,610+row*113)
    timeline(c)


def newspaper(c):
    masthead(c)
    c.rect(32,225,960,340,(33,48,58))
    globe(c,512,387,145)
    ukraine(c,45,240,285,180)
    diplomacy(c,694,240,285,180)
    for xx,head,sub in [(46,'KYIV EMBASSY DAMAGE','GERMANY SUMMONS ENVOY'),(698,'KIM HEADS HOME','CHINA STATE VISIT ENDS')]:
        c.text(head,xx,445,18)
        c.text(sub,xx,479,12,GOLD)
    c.text('NOVEMBER: +2.05 C',512,515,25,IVORY,align='center')
    c.text('ERA5 ANALYSIS / WMO EL NINO WARNING',512,549,12,GOLD,align='center')
    for i,story in enumerate(STORIES):card(c,story,32+(i%3)*324,585+(i//3)*117,312,108)
    timeline(c)


def cinema(c):
    masthead(c)
    globe(c,820,389,170)
    for yy,col in [(229,RED),(339,GOLD),(449,BLUE)]:c.rect(32,yy,7,94,col)
    ukraine(c,50,229,146,94)
    diplomacy(c,50,339,146,94)
    c.text('KYIV EMBASSY DAMAGE',216,238,27)
    c.text('GERMANY SUMMONS RUSSIAN ENVOY',216,284,14,RED)
    c.text('KIM HEADS HOME',216,349,30)
    c.text('CHINA STATE VISIT CONCLUDES',216,397,14,GOLD)
    c.text('+2.05 C / NOVEMBER',55,463,32)
    c.text('ERA5 ANALYSIS / WMO EL NINO WARNING',55,513,14,BLUE)
    for i,story in enumerate(STORIES):card(c,story,32+(i%3)*324,585+(i//3)*117,312,108)
    timeline(c)


def main():
    direction='A'
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--direction' or sys.argv[2] not in ('A','B','C'):
            raise SystemExit('Usage: python3 main.py [--direction A|B|C]')
        direction=sys.argv[2]
    c=Canvas()
    {'A':atlas,'B':newspaper,'C':cinema}[direction](c)
    data=c.png()
    if len(data)>1048576:raise ValueError('PNG exceeds competition limit')
    os.umask(0o022)
    out=Path(os.environ.get('MAKEFUN_OUTPUT_DIR','./out'))
    out.mkdir(parents=True,exist_ok=True)
    target=out/'entry.png'
    target.write_bytes(data)
    target.chmod(0o644)
    print(str(target)+' / '+str(W)+'x'+str(H)+' / '+str(len(data))+' bytes / direction '+direction)


if __name__=='__main__':
    main()
