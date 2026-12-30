from data import *
import numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont,ImageColor
def col(c):return ImageColor.getrgb(c)[::-1]
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def place(dst,src,a):
 cv2.addWeighted(src,a,dst,1-a,0,dst)
def point(p):return tuple(map(round,p))
def contour(s,n,geo,M,w,h,keys):
 mask=np.zeros((h,w),'uint8')
 for f in json.loads(P('geo/'+n+'.geojson').read_text('utf8'))['features']:
  if f['properties']['key'] not in keys:continue
  paths=[np.int32([np.add(geo(s,p),M) for p in row]) for row in f['geometry']['coordinates']]
  cv2.fillPoly(mask,paths,255)
 return mask
def tint(im,mask,co,power,line):
 shade=np.empty_like(im);shade[:]=col(co)
 bright=cv2.addWeighted(im,1-power,shade,power,0)
 cv2.copyTo(bright,mask,im)
 contours,_=cv2.findContours(mask,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
 cv2.drawContours(im,contours,-1,col('#482916'),6,cv2.LINE_AA)
 cv2.drawContours(im,contours,-1,col(line),3,cv2.LINE_AA)
class Front:
 def __init__(self,s,images,geo,M,items):
  self.id=i=s['id'];self.s=s;self.images=images
  self.xy=lambda st:point(np.add(geo(s,sites[st] if isinstance(st,str) else st),M))
  self.box={a[0]:np.rint(np.add(a[5],M)).astype(int) for a in items}
  h,w=images[0].shape[:2]
  self.dur=s['length']/30;self.battle=s['battle'][1] if s['battle'] else 0
  for im in images:
   mono=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
   cv2.addWeighted(im,1.25,mono,-.25,0,im)
  self.start,self.end,origin={
  'M02':(.38,3.52,'Ellora'),'M04':(.35,2.9,(76.2,17.65)),
  'M07':(.16,2.92,(76,20)),'M11':(.14,3.53,(74.2,25.6)),
  'M13':(.55,5.36,(77,19.0)),'M14':(.3,2.85,'Manyakheta'),
  'M23':(self.battle,self.battle+.49,'Kannauj'),'M26':(.52,2.68,'Takkolam'),
  'M29':(self.battle-.1,self.battle+1.55,'Manyakheta'),'M30':(.36,3.58,(76.2,16.1))}.get(i,(0,1,'Ellora'))
  if len(images)>1:
   x,y=self.xy(origin);yy,xx=np.ogrid[0:h,0:w];dist=np.hypot(xx-x,yy-y)
   if i=='M07':dist=np.hypot(xx-x,yy-y)+np.maximum(0,yy-y)*2
   if i=='M13':dist=np.where(yy>y,(dist+640),dist)
   self.span={'M02':448,'M04':460,'M07':428,'M11':518,'M13':1050,'M14':552,'M23':67,'M26':282,'M29':375,'M30':669}[i]
   self.radius=np.uint8(np.minimum(240,dist*233/self.span))
   if i in ['M02','M04','M07','M13','M23','M26','M30']:
    keys={'M02':'b','M04':'c','M07':'NM','M13':'NMS','M23':'T','M26':'K','M30':'u'}[i]
    mask=contour(s,s['layers'][-1],geo,M,w,h,keys)
    tint(images[-1],mask,'#00a9a4' if i=='M30' else '#ffc022',.38 if i not in ['M23','M26'] else .52,'#ffe381')
   if i=='M11':
    mask=contour(s,'court',geo,M,w,h,'U')
    tint(images[-1],mask,'#c44019',.28,'#ffc298')
   self.delta=cv2.threshold(cv2.cvtColor(cv2.absdiff(*images),cv2.COLOR_BGR2GRAY),17,255,cv2.THRESH_BINARY)[1]
   self.delta=cv2.morphologyEx(self.delta,cv2.MORPH_CLOSE,np.ones((7,7),'uint8'))
  self.lut=np.arange(256,dtype='f')
  self.labels={}
 def paint(self,t):
  if len(self.images)==1 or t<=self.start:return self.images[0].copy()
  if t>=self.end:return self.images[-1].copy()
  p=(t-self.start)/(self.end-self.start)
  cut=(.60*p+.40*ease(p))*272-16
  v=self.lut-cut
  ramp=np.uint8(np.clip(127-v*10,0,255))
  alpha=cv2.cvtColor(cv2.LUT(self.radius,ramp),cv2.COLOR_GRAY2BGR)
  im=cv2.add(cv2.multiply(self.images[0],cv2.bitwise_not(alpha),scale=1/255),cv2.multiply(self.images[-1],alpha,scale=1/255))
  edge=cv2.bitwise_and(cv2.LUT(self.radius,np.uint8(np.maximum(0,1-abs(v)/7)*131)),self.delta)
  cv2.add(im,cv2.merge([cv2.convertScaleAbs(edge,alpha=.58),edge,edge]),im)
  return im
 def route(self,j,start,end,t):
  a,b,off={
  'M06':[(.10,3.96,4.35),(1.53,3.33,4.3)],
  'M07':[(.1,2.68,3.67)],
  'M10':[(.38,2.84,9)],
  'M11':[(-4.95,-2.49,0),(.15,1.86,2.24)],
  'M13':[(.29,2.7,4.14),(3.45,5.25,6.76)],
  'M23':[(.2,self.battle, self.battle+.16)],
  'M12':[(.22,2.02,2.65),(1.68,3.55,4.26),(2.97,4.88,5.49)]}.get(self.id,[(start,end,end+.16)]*4)[j]
  return a,b,1-ease((t-off)/.51)
 def badge(self,im,key,t,color,fg,q,flag=True):
  if q<.002:return
  x,y=self.xy(key)
  l,top,r,b=self.box[key];sz=r-l;ht=b-top
  k=(key,color)
  if k not in self.labels:
   z=Image.new('RGB',(sz,ht),color);d=ImageDraw.Draw(z)
   d.rounded_rectangle((1,1,sz-2,ht-2),8,fill=color,outline=fg,width=3)
   d.text((sz//2,ht//2-2),key,font=ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',44),fill=fg,anchor='mm')
   self.labels[k]=np.asarray(z)[:,:,::-1].copy()
  dst=im[top:b,l:r];place(dst,self.labels[k],q)
  roi=im[y-126:y+72,x-93:x+114];z=roi.copy();X,Y=93,126
  phase=t*3.8
  cv2.circle(z,(X,Y),round(36+5*math.sin(phase)),col('#49240e'),8,cv2.LINE_AA)
  cv2.circle(z,(X,Y),round(36+5*math.sin(phase)),col(color),5,cv2.LINE_AA)
  if flag:
   direction=-1 if self.id in ['M07','M10','M11'] else 1
   if self.id=='M23':direction=1
   fx=X+direction*24;fy=Y-100 if self.id!='M23' else Y-78
   for c,width in [('#37261a',7),('#fff0c6',3)]:cv2.line(z,(fx,Y-4),(fx,fy),col(c),width,cv2.LINE_AA)
   wave=[(fx+direction*j,fy+6+int(4*math.sin(.095*j-5.5*t))) for j in range(0,62,2)]
   pts=np.int32(wave+[(a,b+37) for a,b in wave[::-1]])
   cv2.fillPoly(z,[pts],col(color),cv2.LINE_AA);cv2.polylines(z,[pts],True,col('#302415'),3,cv2.LINE_AA)
   a,b2=wave[14];cv2.fillConvexPoly(z,np.int32([[a,b2+7],[a+10,b2+18],[a,b2+29],[a-10,b2+18]]),col(fg),cv2.LINE_AA)
  cv2.circle(z,(X,Y),17,col('#1a2526'),-1,cv2.LINE_AA);cv2.circle(z,(X,Y),13,col(color),-1,cv2.LINE_AA);cv2.circle(z,(X,Y),6,col(fg),-1,cv2.LINE_AA)
  place(roi,z,q)
 def mark(self,im,t):
  i=self.id;gold=('#ffc337','#271702');rust=('#a42d10','#fff4cb');green=('#006041','#fff6d1')
  if i in ('M10','M11'):
   at=t+(160/30 if i=='M11' else 0)
   self.badge(im,'Kannauj',at,*green,ease((at-2.35)/.54)*(1-ease((at-6.8)/.4)))
   self.badge(im,'Kannauj',at,*rust,ease((at-6.8)/.42))
  if i=='M23':
   dt=t-self.battle
   self.badge(im,'Kannauj',t,*rust,ease((t-.25)/.45)*(1-ease((dt+.47)/.35)))
   self.badge(im,'Kannauj',t,*gold,ease((dt+.02)/.31))
  if i=='M07':self.badge(im,'Kannauj',t,*gold,ease((t-2.22)/.56))
  if i=='M26':
   self.badge(im,'Kanchi',t,*gold,ease((t-1.38)/.6),False)
   if t>3.68:
    x,y=self.xy('Rameswaram');r=round(33+7*math.sin(t*4))
    cv2.circle(im,(x,y),r,col('#fff4cb'),7,cv2.LINE_AA);cv2.circle(im,(x,y),r,col('#7d3023'),4,cv2.LINE_AA)
  if i=='M30':self.badge(im,'Manyakheta',t,'#00656b','#fff6d1',ease((t-1.2)/.61),False)
  if i=='M04':self.badge(im,'Badami',t,*gold,ease((t-1.47)/.49),False)

