"""Export one row per picture and one per caption. Frames are 0-based."""
from film import plan,subs,lines
from render import layout
from pathlib import Path as P
import json,csv,ast
actions="""Dantidurga and his Chalukya overlord face one another above the Deccan.
Dantidurga turns in the saddle to rally his men.
Krishna I inspects the work with a master carver.
Look down into the excavated court at Kailasa.
Dhruva leads his men north.
Govinda III directs his cavalry forward.
An army withdraws across the plain.
A local ruler receives envoys at Kannauj.
Amoghavarsha I presides at court.
A Jain teacher meets the ruler.
A poet and scribe work on a manuscript.
Mahaviracharya arranges counters.
A poet recites to his patrons.
A handler leads a horse past textiles on the quay.
Follow an irrigation channel through a farming village.
Sulaiman looks out over the water.
Krishna III and his ally survey the field.
The Chola prince falls in battle.
The successor faces an uncertain court.
A family flees through smoke in Manyakheta.
Tailapa II takes power.
A visitor stands before a carved Jina.
The empty seat and manuscript overlook the river at sunset.""".splitlines()
mix=json.loads(P('audio/mix.json').read_text('utf8'))['cues']
sections=ast.literal_eval(next(l.partition('=')[2] for l in P('production/mix.py').read_text('utf8').splitlines() if l.startswith('sections=')))
music={q[-1] for q in sections}
def write(file,table):
 with P('edit/'+file+'.csv').open('w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(table)
def join(text):return ' '.join(text.split())
rows=[['Scene','ID','Frame in','Frame out exclusive','Start seconds','End seconds','Duration','Incoming dissolve centre frame','Outgoing dissolve centre frame','Heading','Context','Spoken cues touching shot','Action','Camera','Map layers','Routes','Impact second','Caption numbers','Score section and entry second','Effects and ambience overlapping shot']]
beats=[['Cue','Frame in','Frame out exclusive','Start seconds','End seconds','Narration','Caption breaks','Picture IDs','Display']]
for i,(a,b,st) in enumerate(subs):
 ids=[s['id'] for s in plan if round(a*30)<s['end'] and round(b*30)>s['start']]
 beats.append([i+1,round(a*30),round(b*30),round(a,5),round(b,5),join(st),' / '.join(lines(st)),' + '.join(ids),'Opening title' if i<2 else 'Lower captions'])
mi=0
for s in plan:
 a,b=s['start'],s['end'];x,y=a/30,b/30
 cc=[q for q in beats[1:] if q[1]<b and q[2]>a]
 if s['painting']:
  action=actions[int(s['id'][1:])-1]
  cam=('Push in' if s['zoom']>0 else 'Pull out')+f" {abs(s['zoom'])*100:.1f}% around {s['focus']}"
 else:
  action=s['note']+(' / Rameswaram appears in royal claims' if s['id']=='M26' else '')
  cam=('Shared push' if s['id'] in ('M10','M11') else 'Pull out' if mi%2 else 'Push in')+(' 11.5% with drift 48 x 31 px' if s['id'] in ('M10','M11') else ' 7.3% with drift 36 x 25 px')
  mi+=1
  assert not layout(s)[1],s['id']
 score=' / '.join(f'{q[-1]} @ {q[0]}' for q in sections if q[0]<y and q[1]>x)
 fx=' / '.join(dict.fromkeys(q['sound'] for q in mix if q['sound'] not in music and q['at']<y and q['at']+q['duration']>x))
 rows.append([s['number'],s['id'],a,b,round(x,4),round(y,4),round(y-x,4),a if a else '',b if b!=5364 else '',s['title'],s['date'],' '.join(q[5] for q in cc),action,cam,' > '.join(s.get('layers',[])),' / '.join(s['routes']),round(x+s['battle'][1],3) if s['battle'] else '',', '.join(str(q[0]) for q in cc),score,fx])
for r in rows[1:]:
 for j in [2,3,7,8]:
  if r[j]!='':r[j]*=2
 if r[1]=='M23':r[12]='Indra III advances from Manyakheta. The clash changes the flag, city name and immediate occupation area to gold.'
for r in beats[1:]:
 r[1]*=2;r[2]*=2
write('Scene-timing',rows);write('Caption-timing',beats)
write('Audio-cues',[['Start seconds','Duration','Bus','Sound','Target dB before mix','Contact seconds']]+[[round(c['at'],5),c['duration'],'Music' if c['sound'] in music else 'Ambience' if c['sound'] in ['Market','Water','Wind','Harbour','Distant battle','Stone yard'] else 'Spot',c['sound'],c['target'],c.get('peak','')] for c in mix])
print(len(rows)-1,len(beats)-1,len(mix),mi)
for painting in (True,False):
 ds=[s['length'] for s in plan if s['painting']==painting];print(sum(ds)/30,min(ds)/30,max(ds)/30)
print([s['id'] for s in plan if s['length']==99])

