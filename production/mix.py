# Adapted from the Vijayanagara mix and the Tripartite Sound reel cue list.
import numpy as np,subprocess as sp,os,json
from scipy.io import wavfile
from scipy import signal,ndimage
from pathlib import Path as P
os.chdir(P(__file__).resolve().parents[1]/"audio")
sr,v=wavfile.read('Narration.wav');N=len(v);v=v.astype('f')/32768
def read(pattern):return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(next(P('.').glob(pattern))),'-ar',str(sr),'-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
def rms(z):return np.sqrt(np.mean(z*z,dtype='d'))
def db(z):return round(float(20*np.log10(max(1.e-8,rms(z)))),3)
fx=np.zeros((N,2),'f');atmos=fx.copy();music=fx.copy();reel=read('foley.wav');score=read('original_score.wav')
log=[]
def place(bus,z,t,level,attack,release,pan,name):
 i=round(sr*t);z=z[:N-i].copy();z-=z.mean(0);z*=min(24,10**(level/20)/(rms(z)+1e-9),10**((level+13)/20)/max(.0001,np.max(abs(z))))
 a,b=[min(len(z)//2,round(u*sr)) for u in (attack,release)]
 z[:a]*=np.sin(np.linspace(0,1.5708,a))[:,None]**2;z[-b:]*=np.cos(np.linspace(0,1.5708,b))[:,None]**2
 bus[i:i+len(z)]+=z*np.array([1-pan,1+pan]);log.append(dict(at=t,sound=name,duration=round(len(z)/sr,3),target=level))
sections=[(0,25,0,-30,'Dantidurga'),(23.85,48.23,33,-28.5,'Northern expedition'),(47,62.6,18,-30,'Kannauj'),(61.4,77.2,76,-29,'Southern power'),(75.9,96.3,95,-32,'Manyakheta'),(95,106.8,108,-32,'Poetics'),(105.55,127.5,61,-31,'Ports'),(126.35,135.82,120,-29,'Indra III'),(134.61,151.43,132,-27.5,'Takkolam'),(150.13,168.62,147,-30,'Sack'),(167.28,178.8,165.48,-31,'Legacy')]
for t,e,off,dbv,n in sections:
 place(music,score[round(off*sr):round((off+e-t)*sr)],t,dbv,.58 if t else .09,.58 if e<178 else 1.58,0,n)
def sample(t,s,d,level,n,rate=1,pan=0,a=.035,b=.19):
 k=np.arange(0,d*sr*rate,rate)+round(s*sr)
 place(atmos if n in ['Market','Water','Wind','Harbour','Distant battle','Stone yard'] else fx,reel[np.minimum(len(reel)-1,k.astype(int))],t,level,a,b,pan,n)
rng=np.random.default_rng(23)
timeline=json.loads(P('../production/timeline.json').read_text('utf8'))
for s in timeline:
 t=s['start']/30;end=s['end']/30
 if t:sample(t-.11,80.57,.54,-41,'Map reveal',1.13,.01,.02,.21)
 if s['routes'] and s['routes'][0] not in ['west','study','gulf','grain','pala']:
  mounted=s['id'] in ['M06','M07','M23','M24','M25','M29']
  for k in np.arange(t+.23,t+.76*(end-t),.34 if mounted else .48):
   sample(float(k),28+rng.choice([.13,.55,1.22,2,2.33,3.14]) if mounted else 20+rng.choice([.002,.496,1,1.51,1.99,2.49]),.265,-37 if mounted else -36,'Hooves' if mounted else 'Footsteps',1,-.12,.009,.05)
  for k in np.arange(t+.46,t+.79*(end-t),1.22):sample(float(k),78.1,.26,-40,'Armour',1.4,.18,.008,.08)
 if s['battle']:
  at=t+round(float(s['battle'][1])*30)/30
  sample(at-1.69,44.08,2.2,-38,'Distant battle',1,.09,.3,.4)
  blade=reel[round(48.04*sr):round(48.485*sr)]
  peak=np.argmax(np.max(abs(blade),axis=1))/sr
  sample(at-peak,48.04,.445,-24,'Blade contact',1,.06,min(.003,peak/2+.00003),.1)
  log[-1]['peak']=at
  sample(at-.008,52.225,.46,-32,'Shield',1,-.12,.004,.13)
  sample(at+.023,55.71,.9,-34,'Metallic ring',1.26,.1,.002,.3)
for t in [25.6,43,81.6,110.1,113.9,117.4,122.5,174.1]:sample(t,.05,3.47,-39,'Water',.92,.1,.39,.87)
for t in [21.23,80.58,88.84,100.2,170.14]:sample(t,55.71,2.13,-39,'Temple chime',.89,.12,.009,.81)
for t in [.1,12.8,26.1,45.9,69.5,151.1,164.3]:sample(t,8.18,3.45,-41,'Wind',.95,.07,.44,.47)
for t in [9.6,25.3,34.1,131.75]:
 for q in range(6):sample(t+.36*q,28.1+.46*q,.28,-39,'Hooves',1.02,-.1,.01,.06)
for t in [20.99,21.65,22.2,22.98,23.7]:sample(t,80.31,.28,-39,'Stone yard',1.13,.16,.006,.14)
sample(109.72,36.34,3.58,-38,'Market',1,-.08,.19,.4)
sample(121.65,36.21,3.6,-42,'Harbour',.91,.12,.23,.39)
sample(159.72,52.19,1.48,-32,'City falls',.68,.1,.07,.48)
for at,pan in [(31.5,-.25),(39.4,.25),(49.8,.16),(54.38,-.14),(71.45,-.18),(129.55,.12),(145.78,.20),(166.24,-.14)]:
 sample(at-.26,80.51,.78,-35,'Frontier movement',.87,pan,.06,.24)
for at in [30.0,37.85,53.18,127.89,136.03,158.21]:
 sample(at,44.04,2.03,-39,'Distant battle',1,.06,.36,.4)
for at in [48.4,55.2,107.7,115.8,171.4]:sample(at,.12,3.1,-41,'Water',.94,-.05,.41,.7)
for at in [4.21,16.16,39.98,54.71,130.16,145.85,167.37]:
 sample(at,52.22,.56,-33,'Standard raised',.79,.03,.02,.25)
env=np.clip((np.sqrt(np.mean(v.reshape(-1,480)**2,axis=1))-.002)*48,0,1)
duck=np.repeat(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(env,20),6),480).astype('f')
music*=1-.395*duck[:,None];fx*=1-.165*duck[:,None];atmos*=1-.165*duck[:,None]
# Clear the centre for consonants. This filter affects only the original instrumental.
mid=music.mean(axis=1);band=signal.sosfilt(signal.butter(2,[850,4200],fs=sr,btype='bandpass',output='sos'),mid)
music-=.245*band[:,None]
lead=v*(.133/rms(v))
music*=.0525/rms(music);fx*=.0185/rms(fx);atmos*=.0100/rms(atmos)
mix=lead[:,None]+music+fx+atmos
# Linked stereo look-ahead limiter, quick attack then slow recovery.
envelope=ndimage.maximum_filter1d(abs(mix).max(1),int(.016*sr))
limit=np.minimum(1,.805/(envelope+.000001))
limit=np.minimum(limit,ndimage.uniform_filter1d(ndimage.minimum_filter1d(limit,1600,origin=730),680))
mix*=limit[:,None]
for n,z in [('Score',music),('Spots',fx),('Ambience',atmos),('Voice',lead),('Mix',mix)]:wavfile.write(n+'.wav',sr,np.int16(np.clip(z,-1,1)*32767))
stats=dict(voiceRms=db(lead),scoreRms=db(music),effectsRms=db(fx+atmos),masterRms=db(mix),peak=float(abs(mix).max()))
print(stats)
P('mix.json').write_text(json.dumps(dict(levels=stats,cues=sorted(log,key=lambda d:d['at'])),indent=2))
