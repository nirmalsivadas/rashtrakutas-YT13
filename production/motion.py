from cut import *
import numpy as np,cv2,sys,subprocess as sp
fps=int(sys.argv[1]);src=sys.argv[2];r=fps//30
cap=sp.Popen(['ffmpeg','-v','error','-i',src,'-an','-vf','crop=960:760:60:395,scale=240:190:flags=area,format=gray','-f','rawvideo','-'],stdout=sp.PIPE)
old=None;dist=[]
for n in range(T*r):
 b=cap.stdout.read(240*190);assert len(b)==240*190
 z=np.frombuffer(b,dtype=np.uint8)
 if old is not None:dist.append(float(cv2.mean(cv2.absdiff(z,old))[0]))
 old=z
assert cap.wait()==0
print('Unchanged central frames',dist.count(0))
out={}
for s in plan:
 d=np.array(dist[(s['start']+12)*r:(s['end']-12)*r])*r
 out[s['id']]=[round(x,3) for x in np.percentile(d,[0,10,50,90,100])]
print(sorted(out.items(),key=lambda z:z[1][1])[:9])
P('qa/motion'+str(fps)+'.json').write_text(json.dumps(out,indent=2))

