"""Verify the release copy after mux. Run from the project root."""
import subprocess as sp,numpy as np,re,json
from pathlib import Path as P
from scipy.signal import correlate
from film import subs,plan,lines,font,fit,T
movie='../Rashtrakutas_Recut.mp4'
def get(*a):return sp.check_output(list(a))
def run(args):
 return sp.run(['ffmpeg','-nostats','-hide_banner','-xerror','-i',movie]+args+['-f','null','-'],capture_output=True,check=True).stderr.decode('utf8','replace')
def mono(file):
 return np.frombuffer(get('ffmpeg','-v','error','-i',str(file),'-vn','-ac','1','-ar','8000','-f','f32le','-'),np.float32)
report={}
meta=json.loads(get('ffprobe','-v','error','-show_streams','-show_format','-of','json',movie))
v,a=meta['streams']
report['video']={k:v[k] for k in ['width','height','nb_frames','duration','codec_name','pix_fmt','r_frame_rate','avg_frame_rate','color_space']}
report['audio']={k:a[k] for k in ['duration','codec_name','sample_rate','channels','bit_rate']}
report['duration']=meta['format']['duration']
with open(movie,'rb') as stream:
 data=stream.read(1024*1024)
 report['fast_start']=0<data.find(b'moov')<data.find(b'mdat')
def words(txt):return re.sub(r'\[.*?\]','',txt).replace('’',"'").split()
story=words(P('assets/rashtrakutas.txt').read_text('utf-8-sig'))
said=words(' '.join(t for _,_,t in subs))
ll=[lines(t) for _,_,t in subs]
report.update(cues=len(subs),narration_tokens=len(story),text_equal=story==said,caption_lines=max(map(len,ll)),smallest_caption=min(fit(t,'sans',52,911).size for cue in ll for t in cue),contiguous=all(u['end']==w['start'] for u,w in zip(plan,plan[1:])))
if story!=said: print([(u,v) for u,v in zip(story,said) if u!=v][:10])
reference=mono('audio/Narration.wav')
heard=mono(movie)
def check(t):
 start=t*8000
 src=reference[start:start+40000]
 dest=heard[start-4000:start+44000]
 r=correlate(dest,src,'valid',method='fft')
 peak=int(np.argmax(r))
 return dict(start_sec=t,lag_ms=(peak-4000)/8,correlation=round(float(r[peak]/np.linalg.norm(src)/np.linalg.norm(dest[peak:peak+40000])),5))
report['sync']=[check(t) for t in [1,86,173]]
audio=run(['-vn','-af','ebur128=peak=true'])
report['loudness']=audio.split('Summary:')[-1].strip()
print(report,flush=True)
log=run(['-an','-vf','blackdetect=d=0.10:pix_th=0.08,freezedetect=n=-55dB:d=0.40,showinfo=checksum=1'])
checks=re.findall(r' checksum:([A-F0-9]+)',log)
report.update(frames_decoded=len(checks),distinct_checksums=len(set(checks)),holds=[s for s in log.splitlines() if 'black_start' in s or 'freeze_' in s])
P('qa/Export.json').write_text(json.dumps(report,indent=2),'utf8')
print(report['frames_decoded'],report['distinct_checksums'],report['holds'])
assert len(checks)==2*T and story==said and report['contiguous'] and all(abs(q['lag_ms'])<17 for q in report['sync'])

