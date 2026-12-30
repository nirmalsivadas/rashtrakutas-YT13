"""Motion handles extend 11 frames on each side. The voice is the master clock."""
from cut import *
import sys,math,os,subprocess as sp,functools,hashlib
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont,ImageColor
cv.setNumThreads(3)
W,H=1080,1920
ink='#091c1f';gold='#ffda8b';cream='#fff4d6';white='#fffaf1'
face={'bold':'C:/Windows/Fonts/palab.ttf','italic':'C:/Windows/Fonts/georgiai.ttf','sans':'C:/Program Files/PostgreSQL/18/pgAdmin 4/web/pgadmin/static/fonts/OpenSans-Bold.ttf'}
if not P(face['sans']).exists():face['sans']='C:/Windows/Fonts/seguisb.ttf'
for k,n in [('bold','CormorantGaramond-Bold.ttf'),('italic','Lora-Italic.ttf'),('sans','OpenSans-Bold.ttf')]:
 if P('fonts/'+n).exists():face[k]='fonts/'+n
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def bgr(hex):return ImageColor.getrgb(hex)[::-1]
@functools.lru_cache(190)
def font(what,sz):return ImageFont.truetype(face[what],sz)
def fit(st,f,size,w,ls=0):
 while font(f,size).getlength(st)+ls*(len(st)-1)>w and size>21:size-=1
 return font(f,size)
def letter(d,x,y,st,f,size,color,w=918,ls=0,sw=0):
 ft=fit(st,f,size,w,ls)
 if ls:
  xx=x-(ft.getlength(st)+ls*(len(st)-1))/2
  for ch in st:
   d.text((xx,y),ch,fill=color,font=ft,anchor='lm',stroke_width=sw,stroke_fill=ink)
   xx+=ft.getlength(ch)+ls
 else:
  bb=ft.getbbox(st,anchor='mm',stroke_width=sw);y=round(y-(bb[3]+bb[1])/2)
  d.text((x+1,y+3),st,fill=(0,10,12,160),font=ft,anchor='mm',stroke_width=sw+1,stroke_fill=(0,10,12,110))
  d.text((x,y),st,fill=color,font=ft,anchor='mm',stroke_width=sw,stroke_fill=ink)
def diamond(d,x,y,r,c):d.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],fill=c)
def rule(d,y):
 for a,b in [(355,518),(562,725)]:d.line((a,y,b,y),gold,2)
 diamond(d,540,y,8,gold)
def layer(img):
 box=img.getbbox()
 if not box:return None
 x,y,r,b=box;q=np.array(img.crop(box))
 a=np.repeat(q[:,:,3:],3,axis=2);fg=cv.multiply(q[:,:,2::-1].copy(),a,scale=1/255)
 return x,y,r,b,fg,a
def apply(im,ly,opacity=1.):
 if ly is None or opacity<=.001:return
 x,y,r,b,fg,a=ly
 roi=im[y:b,x:r]
 if opacity<.999:
  fg=cv.convertScaleAbs(fg,alpha=opacity);a=cv.convertScaleAbs(a,alpha=opacity)
 cv.multiply(roi,cv.bitwise_not(a),roi,scale=1/255);cv.add(roi,fg,roi)
def blank():
 img=Image.new('RGBA',(W,H));return img,ImageDraw.Draw(img)
def titles(s,late=False):
 im,d=blank()
 if s['id']=='P01':
  letter(d,540,1105,'THE DECCAN    ·    753–973 CE','sans',32,gold,925,4)
  letter(d,540,1210,s['title'],'bold',105,cream,956)
  rule(d,1300)
  letter(d,540,1374,'The Empire That Challenged','italic',48,cream)
  letter(d,540,1431,'North and South India','italic',48,cream)
 elif s['painting']:
  letter(d,540,1292,s['date'].upper(),'sans',31,gold,904,2.8)
  letter(d,540,1392,s['title'],'bold',82,cream,938)
 else:
  letter(d,540,80,s['date'].upper(),'sans',33,gold,900,3)
  letter(d,540,165,s['title'],'bold',80,cream,932)
  rule(d,240)
  entries=[(colors[polys[z[0]][0]],z[2:]) for z in s['legend'].split('|')]
  size=37
  while sum(font('sans',size).getlength(n)+54 for _,n in entries)>952:size-=1
  ft=font('sans',size)
  x=540-(sum(ft.getlength(n)+54 for _,n in entries)-22)/2
  for c,n in entries:
   diamond(d,x+10,1360,14,cream);diamond(d,x+10,1360,11,c)
   d.text((x+37,1358),n,font=ft,anchor='lm',fill=white);x+=ft.getlength(n)+54
  letter(d,540,1433,'Rameswaram appears in royal claims' if late else s['note'],'italic',38,gold,904)
 return layer(im)
def lines(st):
 a=st.split()
 if font('sans',52).getlength(' '.join(a))<=907:return [' '.join(a)]
 def cost(i):
  w1,w2=[font('sans',52).getlength(t) for t in (' '.join(a[:i]),' '.join(a[i:]))]
  return max(0,max(w1,w2)-909)*10+abs(w1-w2)*.65+(130 if a[i-1].lower() in ('the','an','a','of','to','and','in','his','with','for','at','under') else 0)-(65 if a[i-1][-1] in '.,' else 0)
 i=min(range(1,len(a)),key=cost)
 return [' '.join(a[:i]),' '.join(a[i:])]
subs=json.loads(P('subtitles/English.json').read_text('utf8'))
timing=np.full(T,-1)
for i,(a,b,st) in enumerate(subs):timing[round(a*30):round(b*30)]=i
@functools.lru_cache(6)
def caption(i):
 im,d=blank();text=lines(subs[i][2])
 for j,l in enumerate(text):letter(d,511,1593+(j-(len(text)-1)/2)*71,l,'sans',52,white,911,0,3)
 return layer(im)
def export_subs():
 def stamp(t,ass=False):
  k=100 if ass else 1000;s,p=divmod(round(t*k),k)
  return f'0:{s//60:02}:{s%60:02}.{p:02}' if ass else f'00:{s//60:02}:{s%60:02},{p:03}'
 head=P('subtitles/English.ass').read_text('utf8').split('Dialogue:')[0].replace('Calibri,65','Open Sans,71').replace('&H00EDFAFF','&H00F1FAFF')
 srt='';ass=head
 for i,(a,b,st) in enumerate(subs):
  ll=lines(st);txt='\n'.join(ll)
  srt+=f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{txt}\n\n'
  ass+=f'Dialogue: 0,{stamp(a,True)},{stamp(b,True)},Narrator,,0,0,0,,{{\\pos(511,1593)}}'+r'\N'.join(ll)+'\n'
 P('subtitles/Rashtrakutas.srt').write_text(srt,'utf8');P('subtitles/Rashtrakutas.ass').write_text(ass,'utf8')
def ui(frame,f):
 if f>=132 and timing[int(f)]>=0:apply(frame,caption(timing[int(f)]))
 x=91+round(898*f/(T-1))
 cv.line(frame,(91,1740),(989,1740),(85,99,94),2,cv.LINE_AA)
 cv.line(frame,(91,1740),(x,1740),bgr(gold),3,cv.LINE_AA)
 cv.fillConvexPoly(frame,np.int32([(x,1732),(x+8,1740),(x,1748),(x-8,1740)]),bgr(gold),cv.LINE_AA)
 if f>T-20:frame=cv.convertScaleAbs(frame,alpha=1-ease((f-T+20)/19.5))
 return frame
@functools.lru_cache(2)
def grad(isopening):
 y=np.arange(H)
 v=np.interp(y,[0,750,955,1060,1190,1292,1425,1510,H],[1,1,.97,.80,.45,.22,.035,0,0] if isopening else [1,1,1,.965,.71,.37,.078,0,0])
 v=np.uint8(np.round(np.broadcast_to(v[:1510,None,None],(1510,W,3))*255))
 bg=np.empty((H,W,3),'uint8');bg[:]=bgr(ink)
 cv.multiply(bg[:1510],cv.bitwise_not(v),bg[:1510],scale=1/255)
 return v,bg
class Shot:
 def __init__(self,s):
  self.s=s;self.alt=None
  self.note=None
  if s['id'] in ('M10','M11'):
   self.title=titles(dict(s,note=' '))
   nim,nd=blank();letter(nd,540,1433,s['note'],'italic',38,gold,904);self.note=layer(nim)
  else:self.title=titles(s)
  if s['id'] in ('M26','M23'):
   self.alt=titles(s,True) if s['id']=='M26' else titles(dict(s,title='Kannauj falls',note='The Rashtrakutas hold it briefly'))
  if s['painting']:
   self.art=cv.imread('art/'+s['id']+'.png');assert self.art is not None
   self.alpha,self.bg=grad(s['id']=='P01')
   self.x,self.y=s['focus']
  else:
   path='maps/'+s['id']+'.mp4'
   if os.getenv('WAIT_FOR_MAPS')=='1':
    import time
    for trial in range(70):
     if P(path).is_file() and P(path).stat().st_size>100000 and b'moov' in P(path).read_bytes()[-100000:]:break
     time.sleep(2)
   self.cap=cv.VideoCapture(path)
   assert self.cap.isOpened() and int(self.cap.get(cv.CAP_PROP_FRAME_COUNT))==2*(s['length']+22),(s['id'],self.cap.get(cv.CAP_PROP_FRAME_COUNT))
   self.idx=0
 def at(self,f):
  s=self.s;frame=f-s['start'];k=frame+11;dur=s['length']
  if s['painting']:
   h,w=self.art.shape[:2];u=k/(dur+21.5);q=.76*u+.24*ease(u)
   if s['id']=='P23':q=.72*u+.28*ease(u)
   z=1.017+abs(s['zoom'])*(q if s['zoom']>0 else 1-q)
   shift=(q-.5)*(1 if s['number']%2==0 else -1)*14.6
   scale=max(W/w,H/h)*z
   mat=np.float32([[scale,0,(W-w*scale)*self.x+shift],[0,scale,(H-h*scale)*self.y-4.2*(q-.5)]])
   im=cv.warpAffine(self.art,mat,(W,1510),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
   picture=self.bg.copy();cv.multiply(im,self.alpha,im,scale=1/255);cv.add(im,picture[:1510],picture[:1510])
  else:
   if self.idx!=2*k:self.cap.set(cv.CAP_PROP_POS_FRAMES,round(2*k))
   ok,picture=self.cap.read();self.idx=2*k+1
   assert ok,(s['id'],k)
  strength=ease(frame/13)*(1-ease((frame-dur+13)/13)) if s['end']<T else ease(frame/13)
  if s['id']=='M10':strength=ease(frame/13)
  if s['id']=='M11':strength=1-ease((frame-dur+13)/13)
  if self.note:
   fade=ease((frame-1)/10) if s['id']=='M11' else 1-ease((frame-dur+11)/10)
   apply(picture,self.note,fade*strength)
  if self.alt:
   q=ease((f-4417)/12) if s['id']=='M26' else ease((f-3898)/10)
   if q==1:apply(picture,self.alt,strength)
   elif q==0:apply(picture,self.title,strength)
   else:
    base=picture.copy()
    apply(picture,self.title if q<.5 else self.alt,strength)
    for y1,y2 in ([(112,224),(1392,1474)] if s['id']=='M23' else [(1392,1474)]):
     v=abs(1-2*q)
     cv.addWeighted(picture[y1:y2],v,base[y1:y2],1-v,0,picture[y1:y2])
  else:apply(picture,self.title,strength)
  return picture
 def close(self):
  if not self.s['painting']:self.cap.release()
def previews(keys):
 for s in plan:
  if keys and s['id'] not in keys:continue
  if s['painting'] and not P('art/'+s['id']+'.png').exists():continue
  if not s['painting'] and not P('maps/'+s['id']+'.mp4').exists():continue
  f=s['start']+round((s['battle'][1]*30) if s['battle'] else s['length']*.56)
  o=Shot(s);im=ui(o.at(f),f);o.close()
  cv.imwrite('qa/'+s['id']+'.jpg',cv.resize(im,(405,720),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,96])
def run():
 dest='../Rashtrakutas_Recut.mp4'
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','bgr24','-framerate','60','-i','-','-i','audio/Master.m4a','-map','0:v','-map','1:a','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','18','-b:v','0','-maxrate','16M','-bufsize','23M','-g','120','-bf','3','-spatial-aq','1','-aq-strength','7','-c:a','copy','-movflags','+faststart','-metadata','title=The Rashtrakutas — The Empire That Challenged North and South India',dest]
 if os.environ.get('ATLAS_CPU')=='1':
  cmd[cmd.index('h264_nvenc'):cmd.index('-c:a')]=['libx264','-preset','veryfast','-crf','17','-g','120']
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 handles={};i=0
 for tick in range(T*2):
  f=tick/2
  if f>=plan[i]['end']:i+=1
  indices=[i]
  if i and f<plan[i]['start']+11:indices.insert(0,i-1)
  if i+1<len(plan) and f>=plan[i]['end']-11:indices.append(i+1)
  for idx in list(handles):
   if idx not in indices:handles.pop(idx).close()
  ims=[]
  for idx in indices:
   if idx not in handles:
    print(f,plan[idx]['id'],flush=True);handles[idx]=Shot(plan[idx])
   ims.append(handles[idx].at(f))
  z=ims[0]
  if len(ims)>1:
   q=ease((f-plan[indices[1]]['start']+11)/22);cv.addWeighted(z,1-q,ims[1],q,0,z)
  proc.stdin.write(memoryview(ui(z,f)))
 proc.stdin.close();assert proc.wait()==0
if __name__=='__main__':
 export_subs()
 if 'preview' in sys.argv:previews(sys.argv[2:])
 else:run()

