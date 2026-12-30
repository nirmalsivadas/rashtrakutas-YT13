from cut import *
scenes=maps
import figures
from PIL import Image,ImageDraw,ImageFont,ImageColor,ImageFilter
import numpy as np,cv2,subprocess as sp,os,sys,math,functools
from scipy.interpolate import PchipInterpolator
cv2.setNumThreads(1)
W,H=1080,1920;M=70;Y=788
ink='#091C1F';ivory='#FFF4D6';gold='#FFDA8B';brown='#462719';red='#a03c26'
@functools.lru_cache(None)
def font(f,s):return ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',s)
def fit(st,f,s,w):
 while s>17 and font(f,s).getlength(st)>w:s-=1
 return font(f,s)
def label(d,xy,st,f,s,col,w=1000,sw=0,sc=ink):
 ft=fit(st,f,s,w);d.text(xy,st,font=ft,anchor='mm',fill=col,stroke_width=sw,stroke_fill=sc)
def rgba(c,a=255):return (*ImageColor.getrgb(c),a)
def bgr(c):return ImageColor.getrgb(c)[::-1]
def diamond(d,x,y,r,c,o=None):
 d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=c,outline=o,width=2)
def ring(d,x,y,r,c,o,w=2):d.ellipse((x-r,y-r,x+r,y+r),c,o,w)
def geo(s,pt):
 x,y,w=s['cam'];return (540+(pt[0]-x)*1080/w,Y-(pt[1]-y)*1122/w)
def inside(a,b):return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])
def layout(s):
 pts={n:geo(s,sites[n]) for n in s['labels']}
 reserved=[(x-21,y-21,x+21,y+21) for x,y in pts.values()]+[]
 if s['id'] in ['M08','M25']:reserved.append((718,320,997,612))
 if s['battle']:
  x,y=pts[s['battle'][0]];reserved.append((x-87,y-87,x+87,y+87))
 items=[];bad=[]
 def add(n,xy,kind,idx):
  x,y=xy;cap=kind=='C';city=kind!='';reg=not city and n.isupper()
  name=n
  if n=='Manyakheta' and s['id']=='M14':name='Manyakheta'
  if n=='Malkhed':name='Malkhed region'
  f='georgiab' if cap else 'seguisb' if city else 'palab' if reg else 'georgiai'
  fs=44 if cap else 41 if city else (45 if len(n)<12 else 36) if reg else 35
  if n=='DECCAN':fs=59
  for shrink in [0,4,8]:
   ft=fit(name,f,fs-shrink,466 if cap else 432 if city else 445)
   w=math.ceil(ft.getlength(name))+ (36 if cap else 22);h=ft.size+(24 if cap else 14)
   opts=[]
   if city:
    for sign in ([1,-1] if x<560 else [-1,1]):
     for ext in [0,46,110]:
      for dy in [0,56,-56,100,-100,160,-160,210,-210]:
       opts.append((sign*(w/2+31+ext),dy))
    for t in [1,-1]:
     for dx in [0,60,-60,110,-110]:
      for dist in [39,90,150,220]:opts.append((dx,t*(h/2+dist)))
   else:opts=[(a,b) for a in (0,30,-30,70,-70,110,-110,150,-150) for b in (0,-35,35,-70,70,-105,105,-140,140)]
   valid=[]
   for dx,dy in opts:
    xx,yy=x+dx,y+dy
    box=(xx-w/2,yy-h/2,xx+w/2,yy+h/2)
    if box[0]<79 or box[2]>984 or box[1]<303 or box[3]>1256 or any(inside(box,b) for b in reserved):continue
    edge=(min(box[2],max(box[0],x)),min(box[3],max(box[1],y)))
    penalty=0
    if city:
     for k in (.28,.54,.8):
      a=x+(edge[0]-x)*k;b=y+(edge[1]-y)*k
      if any(inside((a-2,b-2,a+2,b+2),v) and not (v[0]<x<v[2] and v[1]<y<v[3]) for v in reserved):penalty+=900
    valid.append((math.hypot(*[x-edge[0],y-edge[1]])+.19*abs(dy)+.07*abs(dx)+penalty,box,edge))
   if valid:break
  if not valid:bad.append(n);return
  _,box,edge=min(valid,key=lambda t:t[0]);l,t,r,b=box;reserved.append((l-6,t-7,r+6,b+7));items.append((n,name,kind,xy,edge,box,ft))
 for i,(n,p) in enumerate(pts.items()):add(n,p,sites[n][2],i)
 for i,(n,pt) in enumerate(s['areas']):add(n,geo(s,pt),'',i)
 return items,bad
def lettering(s,items):
 im=Image.new('RGBA',(W+M*2,1520+2*M));d=ImageDraw.Draw(im)
 for n,name,kind,(x,y),(xx,yy),box,ft in items:
  if not kind:continue
  x+=M;y+=M;xx+=M;yy+=M
  if abs(xx-x)+abs(yy-y)>20:
   d.line((x,y,xx,yy),ivory,5);d.line((x,y,xx,yy),ink,2)
  if kind=='C':
   ring(d,x,y,16,ink,ivory,3);diamond(d,x,y,10,gold);ring(d,x,y,3,ink,None)
  elif kind=='P':ring(d,x,y,13,'#146478',ivory,3);d.line((x-6,y,x+6,y),ivory,3);d.line((x,y-7,x,y+7),ivory,3)
  elif kind=='T':diamond(d,x,y,15,ivory,ink);diamond(d,x,y,8,red)
  else:ring(d,x,y,10,red if kind in '?B' else ink,ivory,3)
 for n,name,kind,xy,edge,box,ft in reversed(items):
  l,t,r,b=[round(v+M) for v in box];a=(l+r)/2;c=(t+b)/2
  if kind=='C':
   d.rounded_rectangle((l+3,t+5,r+3,b+5),10,(14,25,25,85))
   d.rounded_rectangle((l,t,r,b),9,ink,gold,2)
   d.text((a,c-2),name,ivory,ft,anchor='mm')
  elif kind:
   d.text((a,c-2),name,ink,ft,anchor='mm',stroke_width=4,stroke_fill=ivory)
  else:
   reg=n.isupper()
   d.text((a,c),name,ivory if reg else '#184653',ft,anchor='mm',stroke_width=3 if reg else 3,stroke_fill='#332b20' if reg else '#faeaca')
 return im
def mapped(s,n):
 im=cv2.imread('plates/'+n+'.jpg');x,y,w=s['cam']
 west,top,px={'ocean':(46,42,4200/38),'field':(77.7,15,1050)}.get(n,(65,33,140))
 r=px*w/1080;v=r*1080/1122
 mat=np.array([[r,0,(x-west)*px-(540+M)*r],[0,v,(top-y)*px-(Y+M)*v]])
 plate=cv2.warpAffine(im,mat,(W+M*2,1520+M*2),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
 rng=np.random.default_rng(625);ny,nx=plate.shape[:2]
 noise=rng.normal(0,3.2,(ny,nx)).astype('f')+cv2.resize(rng.normal(0,3,(53,47)).astype('f'),(nx,ny),interpolation=cv2.INTER_CUBIC)
 grid=plate.copy()
 step=2 if w>=10 else 1 if w>=5 else .2 if w>=1 else .1 if w>.35 else .05
 for val in np.arange(x//step*step-w,x+w,step):
  a=round(geo(s,(val,y))[0]+M);cv2.line(grid,(a,0),(a,ny),bgr(ink),1)
 for val in np.arange(y//step*step-w,y+w,step):
  b=round(geo(s,(x,val))[1]+M);cv2.line(grid,(0,b),(nx,b),bgr(ink),1)
 plate=cv2.addWeighted(plate,.84,grid,.16,0)
 # Strong, zoom-independent archival overprint on soft authority zones.
 if n not in ['ocean','field']:
  for ft in json.loads(P('geo/'+n+'.geojson').read_text('utf8'))['features']:
   props=ft['properties'];role=props['status']
   if role not in ['occupation','campaign','feudatory','uncertain','tribute']:continue
   path=np.int32([[np.add(geo(s,p),M) for p in ring] for ring in ft['geometry']['coordinates'][:1]])[0]
   if cv2.contourArea(path)<100:continue
   stencil=np.zeros((ny,nx),'uint8');cv2.fillPoly(stencil,[path],255)
   for hole in ft['geometry']['coordinates'][1:]:cv2.fillPoly(stencil,[np.int32([np.add(geo(s,p),M) for p in hole])],0)
   pattern=np.zeros_like(stencil)
   if role in ('tribute','uncertain'):pattern[::16,::16]=255;pattern=cv2.dilate(pattern,np.ones((5,5),'uint8'))
   else:
    for off in range(-ny,nx,19):
     cv2.line(pattern,(off,ny),(off+ny,0),255,3,cv2.LINE_AA)
     if role=='occupation':cv2.line(pattern,(off,0),(off+ny,ny),255,3,cv2.LINE_AA)
   a=cv2.bitwise_and(pattern,stencil).astype('f')[:,:,None]*.53/255
   plate=np.uint8(plate*(1-a)+np.float32(bgr('#ffdf8c' if role=='uncertain' else '#643d14'))*a)
 return np.clip(plate.astype('f')+noise[:,:,None],0,255).astype('uint8')
def overlay(s):
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 if s['id'] in ['M08','M25']:
  mini=Image.open('plates/'+('allies' if s['id']=='M25' else 'dhruva')+'.jpg').crop((560,420,3640,3500)).resize((218,218))
  p,q=748,346
  d.rectangle((p-5,q-5,p+223,q+223),ink,gold,2);im.paste(mini,(p,q))
  a,b=sites[s['labels'][0]][:2];x=p+218*(a-69)/22;y=q+218*(30-b)/22
  ring(d,x,y,13,None,red,3);ring(d,x,y,6,red,ivory)
  d.rectangle((p-4,q+219,p+222,q+261),ink);label(d,(p+109,q+238),s['labels'][0].upper(),'seguisb',23,gold,180)
 return im
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def sword(im,x,y,t):
 if abs(t)>.68:return
 q=smooth(1-max(0,-t)/.52);p=smooth(max(0,t-.29)/.38);fl=math.exp(-abs(t)*10)
 for r in range(65,0,-5):
  if fl>.05:cv2.circle(im,(x,y),round(r*fl),bgr('#ffc54b' if r>35 else '#fff5ce'),-1,cv2.LINE_AA)
 for side in (-1,1):
  a=side*(.75*q-.32*(1-q)-.3*p);u=np.array([math.sin(a),-math.cos(a)]);v=np.array([math.cos(a),math.sin(a)]);o=np.array([x+side*(120*(1-q)+115*p),y+125*(1-q)+138*p])
  def pt(a,b):return np.rint(o+u*a+v*b).astype('i')
  def poly(ps,c,ed=3):
   z=np.array([pt(*a) for a in ps]);cv2.fillConvexPoly(im,z,bgr(c),cv2.LINE_AA)
   if ed:cv2.polylines(im,[z],True,bgr(ink),ed,cv2.LINE_AA)
  poly([(-54,-7),(-54,7),(-98,7),(-98,-7)],'#904a26')
  poly([(-53,-13),(64,-10),(90,0),(64,10),(-53,13)],'#fcfaf1')
  poly([(-49,0),(84,0),(62,8),(-49,10)],'#93b4bc',0)
  poly([(-60,-31),(-50,-31),(-48,31),(-60,31)],gold)
  cv2.circle(im,pt(-97,0),10,bgr(ink),-1,cv2.LINE_AA);cv2.circle(im,pt(-97,0),7,bgr(gold),-1,cv2.LINE_AA)
 if 0<=t<.33:
  for k in range(13):
   v=np.array([math.cos(k*2.4),math.sin(k*2.4)])*(45+240*t)*(1+k%3*.23)
   cv2.line(im,np.int32([x,y]+v*.71),np.int32([x,y]+v),bgr('#fff1a0'),3,cv2.LINE_AA)
@functools.lru_cache(240)
def infantry(f,side,flag,team):
 return cv2.resize(cv2.cvtColor(np.asarray(figures.man(f,side,flag,team)),cv2.COLOR_RGBA2BGRA),(76,98),interpolation=cv2.INTER_AREA)
@functools.lru_cache(1)
def fort():return cv2.resize(cv2.cvtColor(np.asarray(figures.city(True)),cv2.COLOR_RGBA2BGRA),(137,115),interpolation=cv2.INTER_AREA)
def paste(im,z,x,y):
 x=int(x-z.shape[1]/2);y=int(y-z.shape[0])
 roi=im[y:y+z.shape[0],x:x+z.shape[1]]
 if roi.shape[:2]==z.shape[:2]:
  a=z[:,:,3:4].astype('f')/255;roi[:]=roi*(1-a)+z[:,:,:3]*a
def horse(im,x,y,side,col,t):
 def pt(a,b):return int(x+side*a),int(y+b)
 for k in [-1,1]:
  u=10*math.sin(t*11)*k
  for i in [-1,1]:cv2.line(im,pt(i*15,-12),pt(i*17+u,10),bgr(ink),5,cv2.LINE_AA)
 arr=np.int32([pt(a,b) for a,b in [(-37,-9),(-28,-25),(6,-24),(18,-41),(22,-48),(25,-40),(40,-29),(36,-23),(25,-26),(19,-6),(-18,-6),(-24,-19)]])
 cv2.fillPoly(im,[arr],bgr('#814229'),cv2.LINE_AA);cv2.polylines(im,[arr],True,bgr(ivory),2,cv2.LINE_AA)
 cv2.line(im,pt(-8,-19),pt(0,-45),bgr(ink),14,cv2.LINE_AA);cv2.circle(im,pt(2,-52),9,bgr(ink),-1,cv2.LINE_AA);cv2.circle(im,pt(-5,-27),11,bgr(col),-1,cv2.LINE_AA);cv2.circle(im,pt(-5,-27),11,bgr(gold),2,cv2.LINE_AA)
def render(idx,preview=False):
 s=scenes[idx];dur=s['end']-s['start'];items,bad=layout(s)
 print(s['id'],bad,flush=True)
 maps=[mapped(s,n) for n in s['layers']]
 from frontier import Front
 front=Front(s,maps,geo,M,items)
 def alpha(im):
  a=np.array(im);return (a[:,:,3:]/255).astype('f'),a[:,:,2::-1]
 # Stationary header and subtitle panel
 a,c=alpha(overlay(s));y=np.arange(H)
 trans=np.interp(y,[0,138,186,246,313,1190,1250,1348,1465,H],[.015,.04,.13,.5,1,1,.84,.095,0,0])
 dark=np.array([bgr(ink)],'f')+np.interp(y,[0,500,1400,1900],[0,0,0,0])[:,None]
 grad=np.broadcast_to(dark[:,None,:],(H,W,3))
 vignette=np.minimum(1,1.06-.19*((np.arange(W)-540)/540)**4)
 tr=(trans[:,None]*vignette[None,:]).astype('f')[:,:,None]
 base=np.uint8((grad*(1-tr))*(1-a)+c*a)
 mul=np.repeat(np.uint8((1-a[:1480])*tr[:1480]*255),3,axis=2)
 a,c=alpha(lettering(s,items))
 def stamp(m):return np.uint8(m*(1-a)+c*a)
 # Draw georeferenced annotations on top of moving troops.
 ma=np.repeat(np.uint8((1-a)*255),3,axis=2);mb=np.uint8(c*a)
 xy=np.indices(maps[0].shape[:2],dtype='f')
 focus=geo(s,sites[s['labels'][0]])
 radial=np.sqrt((xy[0]-focus[1]-M)**2+(xy[1]-focus[0]-M)**2)
 radial=np.uint8(np.clip(radial/max(1,radial.max())*247,0,247))
 shade=cv2.GaussianBlur(cv2.cvtColor(maps[-1],cv2.COLOR_BGR2GRAY),(0,0),5)
 shade=cv2.subtract(shade,cv2.GaussianBlur(shade,(0,0),13))
 paths=[]
 for j,r in enumerate(s['routes']):
  actor,coords=routes[r];p=np.array([geo(s,pt) for pt in coords])+M
  ar=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()];paths.append((PchipInterpolator(ar,p)(np.linspace(0,ar[-1],max(2,int(ar[-1]*2)))).astype('i'),{'Cholas':'#aa1b29','Gangas':'#562694','Pratiharas':'#843618','Palas':'#00512c','Rashtrakutas':'#801831','Paramaras':'#511753','Caravan':'#805018','Ship':'#054D5E','Letters':'#4b5528'}[actor]))
 if not preview:
  P('review').mkdir(exist_ok=True)
  dest=P(os.getenv('MAP_FOLDER','maps'));dest.mkdir(exist_ok=True)
  encoder=['libx264','-preset','veryfast','-crf','16','-threads','3'] if os.getenv('ATLAS_CPU')=='1' else ['h264_nvenc','-preset','p3','-cq','15','-b:v','0']
  proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v',*encoder,'-pix_fmt','yuv420p',str(dest/(s['id']+'.mp4'))],stdin=sp.PIPE)
 for frame in ([round(float(s['battle'][1])*30) if s['battle'] else int(dur*.72)] if preview else (n*.5 for n in range(-22,2*dur+22))):
  u=(frame+11)/(dur+21.5);t=frame/30;z=.69*u+.31*smooth(u)
  dt=t-float(s['battle'][1]) if s['battle'] else 10
  scale=1+.073*(z if idx%2==0 else 1-z)
  xx=36*(z-.5);yy=25*(z-.5)
  if s['id'] in ('M10','M11'):
   z=(s['start']+frame-1417)/320.5;scale=1+.115*z;xx=48*(z-.5);yy=31*(z-.5)
  if 0<dt<.28:yy+=2.4*math.sin(dt*35)*math.exp(-dt*11)
  mat=np.float32([[scale,0,540+xx-(540+M)*scale],[0,scale,Y+yy-(Y+M)*scale]])
  im=front.paint(t)
  # A moving highlight follows the mapped river, independent of the camera.
  rel=np.roll(shade,(round(yy*.18),round(xx*.23)),(0,1))
  cv2.subtract(im,cv2.cvtColor(rel,cv2.COLOR_GRAY2BGR),im)
  water={'M01':'Krishna','M03':'Krishna','M04':'Godavari','M05':'Tapi','M06':'Narmada','M07':'Ganges','M08':'Yamuna','M09':'Ganges','M11':'Ganges','M13':'Tungabhadra','M14':'Godavari','M15':'Krishna','M16':'Godavari','M17':'Krishna','M21':'Krishna','M26':'Kaveri','M28':'Narmada','M31':'Krishna','M32':'Godavari','M33':'Tungabhadra'}
  if s['id'] in water:
   if frame==-11 or preview:
    river=water[s['id']]
    strands=[]
    for ft in json.loads(P('geo/rivers.geojson').read_text('utf8'))['features']:
     if ft['properties']['name']!=river:continue
     for line in ([ft['geometry']['coordinates']] if ft['geometry']['type']=='LineString' else ft['geometry']['coordinates']):
      pts=np.array([geo(s,a) for a in line])+M
      if len(pts)<2:continue
      if river=='Malaprabha':
       for k in range(3):pts=np.array([a*r+b*(1-r) for a,b in zip(pts,pts[1:]) for r in (.79,.21)])
      strands.append(pts.astype('i'))
   for pts in strands:
    window=(pts[:,0]>(1-u)*1500-280)&(pts[:,0]<(1-u)*1500+35) if river=='Narmada' else (pts[:,0]>u*1500-280)&(pts[:,0]<u*1500+35)
    for ip in np.split(np.flatnonzero(window),np.where(np.diff(np.flatnonzero(window))!=1)[0]+1):
     if len(ip)>1:cv2.polylines(im,[pts[ip]],False,bgr('#79d4e6'),3,cv2.LINE_AA)
  for j,(p,col) in enumerate(paths):
   end=float(s['battle'][1]) if s['battle'] else dur/30*.84
   start=.16+j*.18
   actor=routes[s['routes'][j]][0]
   if actor=='Pratiharas' and j:start=dur/30*.45;end=dur/30*.94
   start,end,fade=front.route(j,start,end,t)
   if fade<=.005:continue
   v=.4*np.clip((t-start)/(end-start),0,1)+.6*smooth((t-start)/(end-start))
   if v<=0:continue
   n=min(len(p)-1,max(1,int(v*(len(p)-1))))
   if fade<1:under=im.copy()
   for h in range(0,n,60):
    q=p[h:min(n,h+43)+1:4].copy()
    for co,width in ([(ink,11),(gold,6)] if actor in ['Ship','Caravan'] else [(ivory,12),(col,7)]):cv2.polylines(im,[q],False,bgr(co),width,cv2.LINE_AA)
   f=p[n];direction=f-p[max(0,n-48)];d=direction/max(1,np.linalg.norm(direction));norm=d[::-1]*[1,-1]
   tri=np.int32([f+d*14,f-d*21+norm*16,f-d*16,f-d*21-norm*16])
   cv2.fillPoly(im,[tri],bgr(col),cv2.LINE_AA);cv2.polylines(im,[tri],True,bgr(ivory),2,cv2.LINE_AA)
   if actor in ['Ship','Letters','Caravan']:
    cx,cy=p[max(n-60,0)]
    if actor=='Ship':
     cy+=round(4*math.sin(4*t));tip=1 if p[-1][0]>p[0][0] else -1
     def sail(pts,co):
      pts=np.int32([(cx+tip*x,cy+y) for x,y in pts]);cv2.fillConvexPoly(im,pts,bgr(co),cv2.LINE_AA);cv2.polylines(im,[pts],True,bgr(ink),3,cv2.LINE_AA)
     sail([(-42,-9),(45,-10),(26,9),(-29,9)],'#98431E')
     sail([(-30,-15),(-10,-69),(29,-18)],ivory)
     sail([(0,-67),(35,-29),(21,-23)],gold)
    else:
     for off in [24,72,120,168]:
      if n>off:
       cv2.circle(im,p[n-off],10,bgr(ink),-1,cv2.LINE_AA);cv2.circle(im,p[n-off],7,bgr(gold),-1,cv2.LINE_AA)
    if fade<1:cv2.addWeighted(im,fade,under,1-fade,0,im)
    continue
   if s['id'] not in ['M10','M11','M13'] and n>30 and (not s['battle'] or dt<-.22):
    side=1 if p[-1][0]>p[0][0] else -1
    if actor!='Pratiharas' or j==0:
     for unit in [2,1,0]:
      if n<30+unit*60:continue
      bx,by=p[n-30-unit*60]
      bx+=int(norm[0]*(unit-1)*25);by+=int(norm[1]*(unit-1)*25)
      sprite=infantry((frame+unit*7)%24,side,unit==0,'R' if actor in ['Gangas','Paramaras'] else 'P' if actor=='Palas' else 'C' if actor=='Cholas' else 'G')
      paste(im,sprite,bx,by)
    if n>150 and j<2:
     cx,cy=p[n-150];horse(im,cx,cy+13,side,col,t)
   if n>300 and (dt<-.22 or not s['battle']) and s['id'] in ['M06','M07','M23','M24','M25'] and j==0:
    # A conventional elephant counter, independent of the number of troops.
    cx,cy=p[n-264];cy-=9
    cv2.circle(im,(cx,cy),26,bgr(ink),-1,cv2.LINE_AA);cv2.circle(im,(cx,cy),25,bgr(gold),2,cv2.LINE_AA)
    cv2.ellipse(im,(cx-3,cy-2),(13,9),0,0,360,bgr(ivory),-1,cv2.LINE_AA)
    cv2.circle(im,(cx+10,cy-5),7,bgr(ivory),-1,cv2.LINE_AA)
    for off in [-11,3]:cv2.line(im,(cx+off,cy),(cx+off,cy+11),bgr(ivory),4,cv2.LINE_AA)
    cv2.polylines(im,[np.int32([[cx+14,cy-3],[cx+15,cy+7],[cx+18,cy+5]])],False,bgr(ivory),3,cv2.LINE_AA)
    cv2.circle(im,(cx+11,cy-7),1,bgr(ink),-1)
   if fade<1:cv2.addWeighted(im,fade,under,1-fade,0,im)
  for j,k in enumerate(s['labels']):
   if j>0 and sites[k][2] not in 'CT':continue
   x,y=np.int32(np.array(geo(s,sites[k]))+M)
   if s['id']=='M29' and k=='Manyakheta' and 0<dt<1.24:
    for j2 in range(3):
     if 0<dt-.18*j2<.82:cv2.circle(im,(x,y),round(22+96*(dt-.18*j2)),bgr('#aa3824'),max(1,round(5*(1-(dt-.18*j2)))),cv2.LINE_AA)
   if s['id']=='M14' and not j:
    paste(im,fort(),x,y-12)
   r=round(24+6*math.sin(t*3+j))
   if s['id']=='M25' and j==0 and dt>.6:
    cv2.circle(im,(x,y),round(44+7*math.sin(dt*5)),bgr('#721E19'),6,cv2.LINE_AA)
   cv2.circle(im,(x,y),r,bgr('#fff2b8'),3,cv2.LINE_AA)
  if t<.86 and s['id']!='M11':
   current=im.copy();cv2.multiply(im,ma,im,scale=1/255);cv2.add(im,mb,im)
   for j in range(4):
    q=smooth((t+.07-j*.105)/.46)
    rows=slice(j*im.shape[0]//4,(j+1)*im.shape[0]//4)
    cv2.addWeighted(im[rows],q,current[rows],1-q,0,im[rows])
  else:
   cv2.multiply(im,ma,im,scale=1/255);cv2.add(im,mb,im)
  front.mark(im,t)
  if -.52<dt<.67:
   x,y=np.int32(np.array(geo(s,sites[s['battle'][0]]))+M)
   if s['id']=='M23':
    sub=im[y-250:y+300,x-250:x+250];before=sub.copy();sword(sub,250,250,dt);q=smooth((dt+.52)/.23)*(1-smooth((dt-.06)/.31));cv2.addWeighted(sub,q,before,1-q,0,sub)
   else:
    prev=im.copy();sword(im,x,y,dt);q=smooth((dt+.52)/.17)*(1-smooth((dt-.26)/.4));cv2.addWeighted(im,q,prev,1-q,0,im)
    if s['id']=='M29':
     l,top,r,b=front.box['Manyakheta']
     im[top-2:b+3,l-2:r+3]=prev[top-2:b+3,l-2:r+3]
  out=base.copy();im=cv2.warpAffine(im,mat,(W,1480),flags=cv2.INTER_CUBIC)
  cv2.multiply(im,mul,im,scale=1/255);cv2.add(im,out[:1480],out[:1480])
  if False:
   message='Rajaditya falls'
   m=Image.new('RGBA',(460,80));d=ImageDraw.Draw(m);d.rounded_rectangle((3,3,456,77),12,'#71251F',gold,2);label(d,(230,39),message,'georgiab',43,ivory,423)
   paste(out,cv2.cvtColor(np.asarray(m),cv2.COLOR_RGBA2BGRA),540,1262)
  if preview or frame==(round(float(s['battle'][1])*30) if s['battle'] else int(dur*.72)):
   P('review').mkdir(exist_ok=True);cv2.imwrite('review/'+s['id']+'.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,95])
  if not preview:proc.stdin.write(out.tobytes())
 if not preview:
  proc.stdin.close();assert proc.wait()==0
def test(i):render(i,True)
if __name__=='__main__':
 from multiprocessing import Pool
 ids=[int(i)-1 for i in sys.argv[2:]] or list(range(len(scenes)))
 with Pool(2) as pool:pool.map(test if sys.argv[1]=='preview' else render,ids,chunksize=1)

