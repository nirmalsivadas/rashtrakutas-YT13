import subprocess as sp,json,sys
from pathlib import Path as P
movie='../Rashtrakutas_Recut.mp4'
packets=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts_time,duration_time','-of','json',movie]))['packets']
pts=sorted(float(row['pts_time']) for row in packets)
assert len(pts)==10728
err=max(abs(p-i/60) for i,p in enumerate(pts))
assert err<.000002
print('Uniform PTS',len(pts),err,flush=True)
P('qa/Cadence.json').write_text(json.dumps(dict(frames=len(pts),maximum_pts_error_seconds=err,frame_rate=60,first=pts[0],last=pts[-1]),indent=2))
times=[1.91,4.45,7.18,16.07,29.86,40.85,48.63,51.68,53.16,55.76,56.77,70.78,73.98,92.74,111.16,129.1,130.1,130.96,139.4,146.24,159.43,159.71,167.59,177.85]
filt="select='"+'+'.join('eq(n,'+str(round(60*t))+')' for t in times)+"',scale=242:430:flags=area,tile=6x4:padding=3:color=#091c1f"
sp.run(['ffmpeg','-v','error','-y','-i',movie,'-an','-vf',filt,'-frames:v','1','-q:v','2','qa/Review.jpg'],check=True)

