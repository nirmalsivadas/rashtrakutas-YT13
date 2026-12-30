"""Picture lock. Frame in inclusive, frame out exclusive. All camera handles are live."""
from edit import scenes as base
from data import *
import csv, re,copy
T=5364;HOLD=11
plan=[];by={s['id']:s for s in base}
def add(t,key,date,title,fx=.5,fy=.32,zoom=.082,note='',legend=''):
 art=key.startswith('P')
 s=dict(routes=[],battle=None) if art else copy.deepcopy(by[key])
 f=round(t*30)
 if plan:plan[-1]['end']=f
 s.update(id=key,start=f,end=T,date=date,title=title,painting=art,focus=[fx,fy],zoom=zoom,note=note,legend=legend)
 plan.append(s)
 return s
def m(t,k,period,title,legend,note):
 return add(t,'M%02d'%k,period,title,note=note,legend=legend)
def p(t,k,period,title,x=.5,y=.32,z=.08):
 return add(t,'P%02d'%k,period,title,x,y,z)
p(0,1,'753 – 973 CE','The Rashtrakutas',.49,.28,.067)
s=m(4.40,2,'The Deccan  ·  753 CE','A feudatory rises','B Badami Chalukyas|b Rashtrakutas','Gold spreads from the upper Deccan')
s['cam']=(76.35,18.7,12.55);s['areas']=[('MAHARASHTRA',(76.6,19.04)),('Konkan',(73,17.26)),('Malwa',(76,23.1)),('CHALUKYAS',(76.12,15))]
p(9.59,2,'The break with Badami','Dantidurga',.48,.28,-.076)
s=m(13.83,4,'c. 753–774 CE','The Chalukyas fall','c Rashtrakutas|B Badami Chalukyas','Krishna I consolidates the south')
p(17.6,3,'A royal commission','Krishna I',.52,.30,.082)
p(21.30,4,'Ellora  ·  Cave 16','Kailasa',.48,.30,-.093)
p(25.04,5,'The first northern expedition','Dhruva Dharavarsha',.63,.27,.072)
s=m(29.15,6,'Late 8th century','Beyond the Narmada','d Rashtrakutas|P Pratiharas|D Palas','Vatsaraja retreats  ·  Schematic routes')
s['areas']=[('PRATIHARAS',(74.9,26.0)),('PALAS',(87.5,24.3)),('MALWA',(76.2,22.47)),('Narmada',(76.9,21.65)),('DECCAN',(76.1,19.3)),('Ganga',(83.5,25.95))]
p(33.94,6,'The northern campaigns','Govinda III',.49,.30,-.075)
s=m(37.37,7,'Early 9th century','The road to Kannauj','e Rashtrakutas|P Pratiharas|D Palas','Hatching shows campaign reach')
s['routes']=['govinda'];s['areas']=[('Nagabhata II',(74.7,26)),('Dharmapala',(87.4,24.3)),('MALWA',(76.3,22.62)),('Chakrayudha',(80.3,27.95)),('DECCAN',(76.5,19.05))]
p(42.25,7,'The Ganga plain','The return south',.53,.33,-.074)
s=m(47.6,10,'The Tripartite Struggle','Three rivals','d Rashtrakutas|P Pratiharas|D Palas','Dharmapala backs a ruler at Kannauj')
s['cam']=(80.46,22.06,22.75)
s=m(52.93,11,'The 9th century','The contest for Malwa','U Pratiharas|D Palas|f Rashtrakutas','Pratihara power recovers at Kannauj')
s['cam']=(80.46,22.06,22.75);s['layers']=['dhruva','court']
p(57.56,8,'The court of Kannauj','A local throne',.55,.31,.076)
s=m(61.95,12,'Govinda III  ·  c. 805 CE','The southern rivals','v Vengi|y Gangas|p Pallavas','Separate campaigns  ·  Schematic routes')
s['cam']=(77.89,14.12,14.65)
s=m(68.02,13,'The age of Govinda III','The reach of power','e Deccan core|P Pratiharas|D Palas','Hatched regions show temporary reach')
s['cam']=(78.75,19.4,23.22);s['layers']=['dhruva','peak']
p(76.43,9,'814–878 CE','Amoghavarsha I',.52,.25,.084)
s=m(80.59,14,'The western Deccan','Manyakheta','f Rashtrakutas|v Vengi|y Gangas','The imperial capital at modern Malkhed')
p(84.41,10,'Royal patronage','Faith at court',.52,.33,-.074)
p(88.68,11,'Kannada and Sanskrit','Kavirajamarga',.48,.35,.082)
p(94.89,12,'The science of calculation','Mahaviracharya',.51,.39,.107)
p(98.60,13,'The literary courts','Poets and patrons',.45,.3,-.069)
s=m(104.84,19,'Western Deccan  ·  9th–10th centuries','Fields and markets','g Rashtrakutas|v Vengi','Inland trade routes to the Konkan')
p(110.02,14,'The Konkan coast','The port of Sanjan',.45,.32,.074)
s=m(113.85,20,'Overseas trade','The Arabian Sea','g Rashtrakutas|V Pratiharas','Trading connections with Arabia and the Gulf')
p(117.7,15,'The village economy','Land and revenue',.5,.32,-.071)
p(122.04,16,'An Arabian account  ·  9th century','Sulaiman',.56,.24,.086)
s=m(126.56,23,'Indra III  ·  c. 916 CE','Kannauj falls','g Rashtrakutas|V Pratiharas','Mahipala loses the city for a time')
s['battle']=('Kannauj',(3903-s['start'])/30)
p(131.83,17,'The southern campaign','Krishna III',.49,.26,-.076)
s=m(135.05,25,'Tondaimandalam  ·  949 CE','Takkolam','h Rashtrakutas|x Ganga allies|o Cholas','Butuga II joins Krishna III  ·  Schematic approach')
s['battle']=('Takkolam',(4182-s['start'])/30)
p(140.24,18,'The Chola crown prince','Rajaditya falls',.5,.32,.088)
s=m(143.65,26,'After Takkolam  ·  949 CE','The southern limit','h Rashtrakutas|x Gangas|o Cholas','Hatching shows occupation near Kanchi')
s['cam']=(78.26,12.68,11.44);s['labels']=['Kanchi','Rameswaram','Takkolam','Thanjavur','Talakad'];s['areas']=[('TONDAIMANDALAM',(79.5,14.1)),('CHOLAS',(79.26,11.62)),('GANGAS',(76.4,13.26)),('DECCAN',(76.74,15.7))]
p(150.74,19,'After 967 CE','A fragile succession',.47,.33,.076)
p(154.52,20,'The Paramara invasion  ·  972 CE','Siyaka approaches',.5,.33,-.07)
s=m(157.84,29,'Malwa to the Deccan  ·  c. 972 CE','Manyakheta falls','r Paramaras|j Rashtrakutas','Siyaka II sacks Khottiga’s capital')
s['battle']=('Manyakheta',(4791-s['start'])/30)
p(161.8,21,'The overthrow of Karka II  ·  973 CE','Tailapa II',.5,.32,.088)
s=m(165.37,30,'The Deccan  ·  973 CE','Western Chalukyas','j Rashtrakutas|u Western Chalukyas','Kalyani becomes the capital in the 11th century')
p(170.20,22,'Ellora  ·  Indra Sabha','The Jain caves',.48,.3,-.073)
p(174.11,23,'The legacy of the Rashtrakutas','The Deccan endures',.52,.36,-.072)
maps=[s for s in plan if not s['painting']]
for s in plan:
 s['length']=s['end']-s['start']
 assert s['length']>=96
 s['number']=plan.index(s)+1
s=next(s for s in maps if s['id']=='M20');s['legend']='g Rashtrakutas|U Pratiharas'
index={s['id']:s for s in plan}
for name in ['M10','M11']:
 s=index[name];s.update(cam=(80.45,22.35,22.45),labels=['Kannauj','Ujjain'],areas=[('PRATIHARAS',(74.55,25.65)),('PALAS',(87.1,23.85)),('MALWA',(76.2,22.49)),('RASHTRAKUTAS',(76.9,18.55)),('Ganga',(84.6,26.35))],date='The Tripartite Struggle',title='Who held Kannauj?',legend='d Rashtrakutas|P Pratiharas|D Palas')
index['M10'].update(routes=['pala'],note='Dharmapala backs Chakrayudha at Kannauj')
index['M11'].update(routes=['pala','recover'],note='Pratihara power spreads across the north')
index['M06'].update(note='Dhruva drives Vatsaraja back')
index['M07'].update(note='Dharmapala and Chakrayudha submit',areas=[('Nagabhata II',(74.5,26)),('Dharmapala',(87.1,24)),('MALWA',(76.5,22.4)),('DECCAN',(76.25,19.45))])
index['M13'].update(routes=['govinda','pallava'],note='Hatching shows the reach of separate campaigns')
index['M23'].update(cam=(78.65,22.33,16.35),title='Indra III marches north',note='Kannauj is the Pratihara capital',areas=[('PRATIHARAS',(75.2,26.3)),('MALWA',(76.4,23.55)),('DECCAN',(76.6,19.4)),('Ganga',(83.8,25.85))])
index['M29']['cam']=(76.47,19.35,11.05)
index['M26']['note']='Krishna III takes northern Tamil territory'
for s in plan:
 if s['painting']:s['zoom']*=1.24 if s['length']>150 else 1.13
index['M23']['battle']=('Kannauj',(3903-index['M23']['start'])/30)
if __name__=='__main__':
 print(len(plan),len(maps),sum(s['length'] for s in maps)/30,min(s['length'] for s in plan)/30)
 P('edit/Picture.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False),'utf8')
 P('production/timeline.json').write_text(json.dumps(maps,indent=2,ensure_ascii=False),'utf8')

