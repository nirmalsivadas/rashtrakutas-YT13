from cut import *
import subprocess as sp
out=[]
for s in maps:
 name=s['id']
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames,avg_frame_rate','-of','json','maps/'+name+'.mp4']))['streams'][0]
 assert int(meta['nb_frames'])==2*(s['length']+22) and meta['avg_frame_rate']=='60/1',name
 out.append([name,meta['nb_frames'],meta['avg_frame_rate']])
print(out)
P('qa/maps.json').write_text(json.dumps(out,indent=2))

