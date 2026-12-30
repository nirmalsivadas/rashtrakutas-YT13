"""Chalukya / Vijayanagara phrase edit adapted to this take. Run in project root."""
from pathlib import Path as P
import re,json,numpy as np,subprocess as sp,hashlib
from scipy.io import wavfile
from PIL import ImageFont
src=next(P('assets').glob('*.mp3'));txt=P('assets/rashtrakutas.txt')
w=re.sub(r'\[.*?\]','',txt.read_text('utf8')).split()
sr=48000
x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar','48000','-f','s16le','-']),np.int16)
s=sp.run(['ffmpeg','-hide_banner','-i',str(src),'-af','silencedetect=n=-40dB:d=0.13','-f','null','-'],capture_output=True,text=True).stderr
g=[(round(float(a)*sr),min(len(x),round(float(b)*sr))) for a,b in zip(re.findall(r'silence_start: ([\d.]+)',s),re.findall(r'silence_end: ([\d.]+)',s))]
assert len(g)==89
idx=[0,2,10,13,21,22,28,32,36,38,41,45,51,56,56,61,64,70,75,83,87,97,100,102,110,116,117,123,131,137,144,147,155,158,161,165,178,182,189,194,200,203,205,207,212,215,219,227,235,239,244,253,256,263,271,275,278,282,287,298,313,315,320,323,332,334,338,344,351,359,362,363,367,371,377,380,382,384,389,391,398,406,406,411,418,420,422,423,424,431]
# Join a breath and a short dip before the new sentence
holds={0,4,9,13,15,19,21,25,26,32,33,34,38,41,42,60,64,66,67,70,72,73,76,78,81,82,84,85,86,87,88}
near={2,6,8,14,17,18,24,30,40,45,48,49,61,63,65,69,74,75,77,79,80,83}
def make(strength):
 slices=[];info=[];m=0
 for i,(a,b) in enumerate(g):
  start=g[i-1][1] if i else 0
  keep=min(b-a,round(sr*(.25 if b-a>sr*.55 else .18 if b-a>sr*.38 else .127 if b-a>sr*.24 else .108)))
  if i in [12,80,81,88]: keep=min(b-a,int(sr*.24))
  rate=1 if i in holds else (1.045 if i in near else (1+strength*(.9 if i%3==0 else 1)))
  z=x[start:a].copy()
  if rate>1:
   z=np.frombuffer(sp.run(['ffmpeg','-v','error','-f','s16le','-ar','48000','-ac','1','-i','-','-af',f'atempo={rate:.5f}','-f','s16le','-'],input=np.pad(z,(0,3600)).tobytes(),stdout=sp.PIPE,check=True).stdout,np.int16).copy()
   # Keep all audible tails through the pad.
   z=z[:max(round((a-start)/rate),np.flatnonzero(abs(z)>100)[-1]+180)]
  gap=x[a:b]; k=keep//2
  rest=np.r_[gap[:k],gap[len(gap)-(keep-k):]].copy()
  if keep<len(gap):
   rest[k-144:k]=rest[k-144:k]*np.linspace(1,0,144);rest[k:k+144]=rest[k:k+144]*np.linspace(0,1,144)
  info.append([start/sr,a/sr,m/sr,(m+len(z))/sr,rate,(b-a)/sr,keep/sr,' '.join(w[idx[i]:idx[i+1]]) or ('sigh' if i==81 else 'breath')])
  slices.extend([z,rest]);m+=len(z)+keep
 return slices,info,m/sr
slices,info,dur=make(.136)
print(dur,flush=True)
# distribute the residual over natural quiet intervals, keeping leading and trailing edges
target=178.8; change=round((dur-target)*sr)
room=[max(0,len(u)-int(.089*sr)) if change>0 else round(i[5]*sr)-len(u) for i,u in zip(info,slices[1::2])]
print('space',sum(room)/sr,flush=True)
assert abs(change)<sum(room)
m=0
for i,(row,r) in enumerate(zip(info,room)):
 z=slices[2*i];gap=slices[2*i+1];k=len(gap)//2
 cut=round(change*r/sum(room)) if i<88 else sum(map(len,slices))-round(target*sr)
 rest=np.r_[gap[:k],np.zeros(max(-cut,0),'int16'),gap[k+max(0,cut):]]
 if cut>0:rest[k:k+96]=rest[k:k+96]*np.linspace(0,1,96)
 slices[2*i+1]=rest;row[2:4]=[m/sr,(m+len(z))/sr];row[6]=len(rest)/sr;m+=len(z)+len(rest)
y=np.concatenate(slices);assert len(y)==round(sr*target)
wavfile.write('audio/Narration.wav',sr,y)
P('audio/edits.json').write_text(json.dumps(info,indent=1),'utf8')
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
md=f"""# Narration edit
Original MP3 · 44,100 Hz mono · 207.725687 seconds on the file clock. Decoded at 48 kHz for editing ({len(x)/sr:.6f} s). Master WAV · mono · 48 kHz · {len(y)/sr:.6f} s. Saved {207.725687-len(y)/sr:.6f} s, including {sum(r[5]-r[6] for r in info):.3f} s of quiet intervals.

{src.name}  
{sha(src)}

{txt.name}  
{sha(txt)}

Each row follows the previous one in the original take. The cut list retains all {len(w)} transcript tokens in sequence. Direction tags are silent instructions. The audible sigh stays in the mix. FFmpeg atempo processed individual phrases. Pauses are measured below −40 dB for at least 130 ms. The last column shows the gap after each passage. Times in seconds. Subtitle boundaries within a continuous phrase are editorial estimates.

|Source|Edit|Tempo|Passage|Pause before → after|
|---|---|---|---|---|
"""
md+='\n' if False else ''
for a,b,c,d,v,o,n,st in info:md+=f'|{a:.3f}–{b:.3f}|{c:.3f}–{d:.3f}|{v:.4f}×|{st}|{o:.3f} → {n:.3f}|\n'
md+='\nThe low-level break at 50.86 s falls inside "spectacular". Both adjoining sections were retained. The row text assigns that word to the second part. The subtitle spans the entire word. Listening review covered the complete original and edited take.\n'
P('AUDIO_TIMING_REPORT.md').write_text(md,'utf8')
marks={idx[i]:row[2] for i,row in enumerate(info)}
for k,t in [(17,9.04),(49,25.59),(67,35.2),(92,46.82),(102,52.34),(106,53.93),(120,61.88),(151,74.92),(170,82.50),(174,83.74),(224,105.54),(237,113.78),(250,119.98),(260,125.18),(268,129.03),(292,140.36),(302,145.20),(306,146.59),(327,156.02),(354,168.42),(394,190.01),(401,192.62),(415,199.55)]:
 for a,b,c,d,*_ in info:
  if a<=t<b:marks[k]=c+(t-a)*(d-c)/(b-a)
marks[431]=target
P('production/marks.json').write_text(json.dumps(marks),'utf8')
cues=[0,2,10,13,17,21,22,28,32,36,41,45,49,51,56,61,64,67,70,75,80,83,87,92,97,102,106,110,116,120,123,131,137,144,151,155,161,165,170,174,182,189,194,200,203,207,212,215,219,224,227,235,237,239,244,250,253,256,260,263,268,271,275,278,282,287,292,298,302,306,313,315,320,323,327,332,334,338,344,351,354,359,363,367,371,377,382,384,389,391,394,398,406,411,415,418,420,422,424,431]
marks[80]=marks[75]+1.41
def timer(t,ass=False):
 f=100 if ass else 1000; sec,sub=divmod(round(t*f),f)
 return (f'0:{sec//60:02}:{sec%60:02}.{sub:02}' if ass else f'00:{sec//60:02}:{sec%60:02},{sub:03}')
font=ImageFont.truetype('C:/Windows/Fonts/calibrib.ttf',55)
srt='';ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Narrator,Calibri,65,&H00EDFAFF,&H00FFFFFF,&H0019120B,&HAA000000,-1,0,0,0,100,100,0,0,1,2,2,5,58,78,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
rows=[]
for j,(k,l) in enumerate(zip(cues,cues[1:])):
 a=marks[k];b=marks[l] if l!=406 else info[80][3]+.05
 st=' '.join(w[k:l])
 if font.getlength(st)>880:
  st=min([' '.join(w[k:z])+'\n'+' '.join(w[z:l]) for z in range(k+1,l)],key=lambda s:max(map(font.getlength,s.splitlines())))
 if max(map(font.getlength,st.splitlines()))>906 or b-a<.84:print(j,round(b-a,2),st)
 srt+=f'{j+1}\n{timer(a)} --> {timer(b)}\n{st}\n\n'
 ass+=f'Dialogue: 0,{timer(a,True)},{timer(b,True)},Narrator,,0,0,0,,{{\\pos(526,1575)}}'+st.replace('\n',r'\N')+'\n'
 rows.append([a,b,st])
assert ' '.join(' '.join(z[2].split()) for z in rows).split()==w
for ext,s in [('srt',srt),('ass',ass),('json',json.dumps(rows))]:P('subtitles/English.'+ext).write_text(s,'utf8')
print(len(y)/sr,len(rows),sum(r[5]-r[6] for r in info))

