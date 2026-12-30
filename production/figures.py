"""Gait and architectural map symbols adapted from the Wars, edition 5."""
from PIL import Image,ImageDraw,ImageFilter
from math import sin,cos,pi
import math,numpy as np
from functools import lru_cache
def cubic(t):return t*t*(3-2*t)
ink='#211A17'
def P(x,y):return (round(x*2),round(y*2))
def circ(d,x,y,r,col,border=None,th=1):
 d.ellipse([P(x-r,y-r),P(x+r,y+r)],fill=col,outline=border,width=round(2*th))
def path(d,ps,col=ink,w=2):d.line([P(*p) for p in ps],fill=col,width=round(w*2),joint='curve')
def poly(d,ps,col,border=None,w=1.5):
 d.polygon([P(*p) for p in ps],fill=col)
 if border:path(d,ps+[ps[0]],border,w)
def relief(z):
 alpha=z.getchannel('A')
 shadow=Image.new('RGBA',z.size,'#241506')
 shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(4)).point(lambda a:a*.76))
 rim=Image.new('RGBA',z.size,'#F8E6BD');rim.putalpha(alpha.filter(ImageFilter.MaxFilter(5)))
 r=Image.new('RGBA',z.size);r.alpha_composite(shadow,(3,5));r.alpha_composite(rim);r.alpha_composite(z)
 return r
@lru_cache(240)
def man(frame,side,banner,west=False):
 z=Image.new('RGBA',(232,300));d=ImageDraw.Draw(z)
 phase=frame/24
 edge='#211A17';metal='#788787';silver='#E0E2D6';bronze='#DFAF58';cloth={'C':'#B11D2A','G':'#B85A0E','P':'#087975','R':'#453586'}[west];trim='#D78745' if west else '#F1B743'
 def p(pts,col,b=edge,w=1):poly(d,pts,col,b,w)
 def stroke(a,b,w,c):
  for col,r in [(edge,w+2),(c,w)]:
   path(d,[a,b],col,r);circ(d,*a,r/2,col);circ(d,*b,r/2,col)
 def steel(a,b,w):
  stroke(a,b,w,'#41474A')
  path(d,[a,b],metal,w*.68);path(d,[(a[0]+2,a[1]),(b[0]+2,b[1])],silver,1.6)
 # Heel strike, support, lift and passing. Solve the knee from two rigid lengths.
 x=55;y=79+1.55*cos(4*pi*phase)
 for j in [0,1]:
  u=(phase+.5*(1-j))%1
  v=max(0,(u-.56)/.44);lift=sin(v*pi)**1.35
  foot=18-36*u/.56 if u<=.56 else -18+36*cubic(v)
  ankle=np.array([x+foot,131-12*lift]);hip=np.array([x-2,y+3])
  delta=ankle-hip;l=np.linalg.norm(delta)
  knee=.5*(hip+ankle)+np.array([delta[1],-delta[0]])/l*math.sqrt(max(0,27**2-l**2/4))
  stroke(hip,knee,12,'#44312A' if not j else '#66432D')
  stroke(knee,ankle,8,'#362622')
  steel(knee,knee+.73*(ankle-knee),8 if j else 6)
  circ(d,*knee,5,metal if j else '#484340',edge)
  a,b=ankle
  p([(a-5,b-3),(a+3,b-5),(a+6,b),(a+13,b+3+4*lift),(a+12,b+6+4*lift),(a-5,b+6)],'#34241E')
  path(d,[(a-4,b+4),(a+11,b+4+4*lift)],'#AC7753',1.3)
 sway=cos(2*pi*phase)
 arm=(x+23+sway*4,y-13+sway*3)
 stroke((x+5,y-24),(x+12,y-5),8,'#633722');steel((x+12,y-5),arm,7)
 tip=(arm[0]+(4 if banner else 14),16+sway*2)
 stroke((arm[0]-(5 if banner else 18),122),tip,2.8,'#A46B32')
 if banner:
  a,b=tip
  clothline=[(a-j,b+2.3*sin(j*.13+phase*2*pi)+j*.04) for j in range(0,59,2)]
  p(clothline+[(a-45,b+13)]+[(u,v+22) for u,v in clothline[::-1]],cloth)
  for o in [2,19]:path(d,[(u,v+o) for u,v in clothline[:24]],trim,1.6)
  for j in [6,15]:path(d,[clothline[j],(clothline[j][0],clothline[j][1]+20)],'#BD7645',1)
  circ(d,a-19,b+10,5,trim);circ(d,a-18,b+10,3,cloth)
  circ(d,a,b-5,3,bronze,edge)
 else:
  a,b=tip
  p([(a-4,b+9),(a+5,b-11),(a+5,b+4),(a+1,b+10)],silver)
  path(d,[(a,b+7),(a+4,b-6)],'#414852',2)
 circ(d,*arm,5,'#754125',edge)
 # Leather coat with fitted scale panels and metal collar
 p([(x-12,y-28),(x+9,y-31),(x+15,y-20),(x+10,y-3),(x+17,y+14),(x+4,y+18),(x-22,y+13),(x-14,y-3)],'#713A20',edge,2)
 p([(x-11,y-29),(x+10,y-32),(x+15,y-23),(x+11,y-13),(x-10,y-13)],'#494F50')
 for row in range(4):
  for i in range(4):
   a,b=x-10+i*5,y-29+row*4
   p([(a,b),(a+5,b),(a+5,b+3),(a+2,b+5),(a,b+3)],['#5D696C','#9AA7A3','#D5D4BB','#768184'][i],edge,.5)
 for i in range(6):
  a=x-13+i*4
  p([(a,y),(a+4,y),(a+5+(i-3)*1.9,y+14),(a+(i-3)*1.8,y+13)],'#643C29')
  circ(d,a+2+(i-3)*1.55,y+10,1.2,bronze)
 path(d,[(x-13,y-5),(x+11,y-6)],cloth,6);path(d,[(x-13,y-3),(x+11,y-4)],trim,1)
 # Profile enclosed by a pointed helmet with cheek guards
 a=x+5;b=y-41
 p([(a-9,b-5),(a+8,b-3),(a+11,b+2),(a+8,b+3),(a+7,b+10),(a-6,b+9)],'#915035')
 p([(a-9,b),(a+1,b+5),(a+8,b+5),(a+6,b+12),(a-6,b+9)],'#261C17')
 path(d,[(a+4,b),(a+8,b)],edge,1.7)
 p([(a-13,b-1),(a-10,b-10),(a-4,b-14),(a,b-21),(a+3,b-14),(a+9,b-9),(a+11,b-2),(a+1,b-1),(a-1,b+8),(a-10,b+10)],'#40484B',edge,1.7)
 p([(a-6,b-5),(a,b-18),(a+6,b-10),(a+8,b-5)],'#AEBBB8',None)
 path(d,[(a-12,b-2),(a+11,b-4)],bronze,2.5);path(d,[(a,b-16),(a+2,b-5)],silver,1.6)
 path(d,[(a-6,b),(a-5,b+7)],metal,3)
 path(d,[(x-9,y-31),(x+11,y-32)],cloth,5)
 p([(x-12,y-31),(x-7,y-25),(x-28,y-12),(x-39,y-14-3*sway),(x-26,y-17)],cloth)
 sh=x-9-4*sway
 steel((x-9,y-24),(sh,y-5),10)
 circ(d,x-9,y-23,8,metal,edge);path(d,[(x-15,y-25),(x-11,y-29),(x-5,y-28)],silver,2)
 # Convex hide shield with metal rim, bosses and central reinforcement
 b=y-3
 for r,col,dx,dy in [(19,edge,0,0),(17,bronze,0,0),(15,'#211D1D',0,0),(13,'#492B23',1,-1),(10,'#6D4430',2,-2),(6,edge,0,0),(5,metal,0,0),(3,silver,1,-1)]:circ(d,sh+dx,b+dy,r,col)
 for i in range(4):circ(d,sh+10*cos(i*pi/2+.7),b+10*sin(i*pi/2+.7),2,bronze,edge,.5)
 z=relief(z)
 return z if side==1 else z.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
@lru_cache(6)
def city(south):
 z=Image.new('RGBA',(316,270));d=ImageDraw.Draw(z)
 sun,shade,light,roof,black=('#C89256','#71412A','#F2CD8F','#954329','#39211A') if south else ('#B39A79','#695143','#E4CF9E','#784737','#332323')
 def shape(pts,col,b=black,w=.8):poly(d,pts,col,b,w)
 def wall(x,y,w,h,openings=True):
  l=x-w*.55;r=x+w*.35;u=w*.145
  shape([(l,y-u),(x,y),(x,y-h),(l,y-u-h)],sun)
  shape([(x,y),(r,y-u),(r,y-u-h),(x,y-h)],shade)
  for j in range(3,int(h),3):
   path(d,[(l,y-u-j),(x,y-j),(r,y-u-j)],shade,.52)
  if openings:
   for i in range(1,5):
    a=x-w*.113*i;b=y-u*i/5
    path(d,[(a,b-2),(a,b-h+2)],black,w*.052)
    path(d,[(a+w*.036,b),(a+w*.036,b-h)],light,w*.028)
  path(d,[(l,y-u-h),(x,y-h),(r,y-u-h)],light,1.35)
  path(d,[(x,y),(x,y-h)],light,.9)
 def eaves(x,y,w):
  q=w*.16
  shape([(x-w*.62,y-q),(x-w*.45,y-q-5),(x,y-6),(x+w*.27,y-q-5),(x+w*.42,y-q),(x,y)],roof)
  path(d,[(x-w*.62,y-q),(x,y),(x+w*.42,y-q)],light,1.15)
 def tower(x,y,w,n):
  wall(x,y,w,16);b=y-16
  for i in range(n):
   s=w*(1-.66*i/n)
   eaves(x,b,s);wall(x,b-4,s*.83,5,True)
   for j in [0,-.19,-.39,.23]:
    a=x+j*s;t=b-6-abs(j)*s*.29
    shape([(a-2,t),(a,t-4),(a+2,t)],light)
   b-=8
  shape([(x-10,b-1),(x-8,b-9),(x-2,b-14),(x+3,b-13),(x+8,b-8),(x+9,b-2),(x,b+1)],sun)
  path(d,[(x-1,b-13),(x+4,b-7),(x+5,b-1)],shade,2)
  path(d,[(x-2,b-13),(x-5,b-4)],light,2)
  path(d,[(x-1,b-13),(x-1,b-21)],black,1.3);circ(d,x-1,b-16,2,gold,black,.6)
 # Court viewed from a high oblique angle
 shape([(7,107),(49,77),(143,83),(152,106),(96,128),(41,120)],shade)
 for x,y,w,h in [(39,93,35,15),(117,85,37,14),(136,99,30,15),(29,101,30,12)]:
  wall(x,y,w,h);eaves(x,y-h,w)
 tower(47,93,30,3 if south else 4)
 tower(112,89,29,3 if south else 5)
 tower(81,93,49,7 if south else 5)
 wall(93,124,141,20,False)
 for j in range(12):
  a=19+6*j;b=85+1.58*j
  wall(a,b,5,4,False)
 for j in range(7):wall(94+j*6.7,104-2.8*j,6,4,False)
 for x,y in [(25,109),(139,108),(93,125)]:
  wall(x,y,25,23);eaves(x,y-23,26)
 wall(69,122,35,27);eaves(69,95,39);wall(69,91,26,8);eaves(69,83,28)
 shape([(53,117),(53,101),(64,104),(64,121)],black)
 for j in range(4):
  path(d,[(52-j*2,117+2*j),(65-j*2,121+2*j)],light,1.4)
 return relief(z)


gold='#E5BD70'
