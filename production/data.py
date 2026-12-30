from pathlib import Path as P
import json
sites={}
for row in """Badami 75.671 15.914 C
Ellora 75.179 20.023 T
Malkhed 77.15883 17.19545 R
Manyakheta 77.15883 17.19545 C
Kalyani 76.949 17.875 R
Kannauj 79.92 27.055 C
Ujjain 75.788 23.176 R
Dhar 75.30 22.60 C
Pataliputra 85.17 25.595 R
Nalanda 85.446 25.137 T
Vikramashila 87.285 25.326 T
Kanchi 79.70 12.837 C
Takkolam 79.72583 13.01306 B
Vengi 81.11 16.77 R
Talakad 77.03 12.19 C
Thanjavur 79.137 10.786 C
Madurai 78.12 9.92 C
Rameswaram 79.316 9.287 ?
Sanjan 72.81 20.20 P
Chinchani 72.69 19.874 P
Bharuch 72.99 21.70 P
Paithan 75.38 19.478 R
Pattadakal 75.816 15.949 T
Aihole 75.88 16.02 T
Shravanabelagola 76.49 12.86 T
Vemulavada 78.87 18.465 T
Raichur 77.355 16.21 F
Siraf 52.342 27.667 P
Sohar 56.74 24.35 P
Devagiri 75.21 19.94 F
Urayur 78.67 10.83 R
Melpadi 79.31 13.05 R""".splitlines():
 n,x,y,k=row.split();sites[n]=(float(x),float(y),k)
polys={};colors={}
def poly(k,n,c,pts,role='core'):
 colors[n]='#'+c;polys[k]=(n,[tuple(map(float,z.split(','))) for z in pts.split()],role)
def R(k,pts,role='core'):poly(k,'Rashtrakutas','CD8B16',pts,role)
poly('B','Badami Chalukyas','487B80','71,20 76,21.2 79,20 80.2,17 77.5,13.6 74,13.8 72,15')
R('a','74,20.5 75,21.3 77.5,20 76,18 74,19','feudatory')
R('b','72,20 75,22 78,21.6 79,19 78,16.7 75,16.1 72,17')
R('c','71,20 74,21.6 78,21.8 80,19 79.3,16 77,14.2 73,14.4 72,17')
R('d','71,20.5 74,22 78.6,21.8 80.6,19 79.6,15.6 77,13.65 73,14.1')
R('e','71,21 75,22.4 78.6,22 81,19 80,16 77,13.7 73,13.5')
R('f','71,20.4 74,21.3 78.6,21.5 80.6,19.6 79,16 77,14.3 73,14')
R('g','71,20.6 75,22 78,21.6 80.8,19.4 79.7,16 77,13.7 73,14')
R('h','71,20.5 75,21.83 78,22.1 80.4,19 80.6,15.4 78.7,13.7 75.4,13.65 72,14')
R('i','72,19.9 75,21.3 78,21 80,19 79.6,15.5 77.5,14 74,14.6')
R('j','73,19 76,20 79,19.7 79,16 76.4,14.7 74.3,15.7')
R('L','71,22 73,22.8 75.2,22 74,20.4 71,19.8','feudatory')
R('M','73.4,22 75.4,24.5 78.7,24 79,21.1 76,21.3','tribute')
R('N','74.7,23.7 77.4,25.9 80.5,28.1 82.3,25.8 78,23.3 76,22','campaign')
R('S','76,14 79,15 81,13.5 79,10.8 77,11.9','campaign')
R('K','78,14.4 80.6,14.5 81,12 79.5,11.45 78.4,12 77.7,13.3','occupation')
R('T','79.35,27.5 80.59,27.5 80.7,26.57 79.15,26.51','occupation')
R('Z','71,20.5 74,22 78,21.8 81,19 80,15.4 77,13.7 73,14.1','uncertain')
for k,pts in [('P','70,25 72,28 75,28.3 78,26 78,22 74,21.7 71,23'),('Q','70,24 72,28 76,29 81,28.8 82,26 79,23 75,22 72,22'),('U','69,24 72,29 78,30 84.7,27 84,25 81,23.5 76,22 72,21'),('V','71,25 74,29 79,29 82,27 81,24 77,23 73,23')]:poly(k,'Gurjara-Pratiharas','A24224',pts)
for k,pts in [('A','83,26 85,27.5 89,27 92,25 91,21.7 87,21 84,23'),('D','81.7,26 84,27.7 89,27.3 92,26 91,21 87,20.8 84,23.2'),('E','84.7,26.5 89,27 91,24 89,21.5 86,22')]:poly(k,'Palas','236947',pts)
poly('v','Eastern Chalukyas','34538D','79.8,18.7 84.6,18.75 82.8,15.6 80,14.3 79.2,16')
for k,role in [('w','core'),('x','ally'),('y','feudatory')]:poly(k,'Western Gangas','795099','75,13.7 76,14.4 78.7,13.7 78.4,11.4 76.2,11.3 75,12',role)
poly('p','Pallavas','18776C','78.3,14.8 80.8,15.2 81,11 79,10.6 77.7,11.8')
poly('o','Cholas','B4283A','78.4,14.4 81.1,14.4 81,8 77,8.3 76.9,11 77.9,12')
poly('m','Pandyas','AA633C','76,10.9 79.7,11.5 80,8 77,7.5')
poly('l','Kerala powers','466442','73.5,13 76,12 77.6,8.35 75,8')
poly('r','Paramaras','643773','73,23.4 75.6,25 78.8,24.5 79,21.6 75,21.2 73.5,22')
poly('t','Tailapa II','0C6577','75,17 76,17.2 77,16.4 76,15 74.8,15.6','feudatory')
poly('u','Western Chalukyas','0C6577','72,19.6 75,20.9 78.1,20.7 80,18 79.6,14.8 76,13.7 73,14.6')
poly('z','Western Chalukyas','0C6577','71,20.5 75,21.8 78,21.5 80.5,18.5 79.6,14 76,13.1 73,13.4')
epochs={'origin':'a B v w p m l A','rise':'b B v w p m l A','united':'L c v w p m l P A','dhruva':'L d v y p m l P D','peak':'L e v y p m l P D M N S','recovery':'Q A f v y p m l','court':'L f v y p m l U D','letters':'L g v y p m l U A','indra':'L g v y o m l V A','capture':'T L g v y o m l V A','allies':'h x o v m l V E','high':'K h x o v m l V E','loss':'i w o v m l r V E','sack':'t j w o v m l r V E','transfer':'u w o v m l r V E','legacy':'z w o v m l r V E Z'}
routes={}
def path(k,actor,*a):routes[k]=(actor,[sites[t][:2] if isinstance(t,str) else t for t in a])
def army(k,*a):path(k,'Rashtrakutas',*a)
army('dhruva',(76,19.5),(75.5,21.55),(75.9,23.5),(77.5,25),(80.9,26.2))
army('govinda',(76.9,18.2),(75.6,21.5),(76.6,23.7),(78.4,25.4),'Kannauj')
path('withdraw','Pratiharas',(77,24.7),(75.9,25.8),(74,26.5))
path('pala','Palas','Pataliputra',(83,26.2),'Kannauj')
path('recover','Pratiharas',(74.8,25.4),(77,26.8),'Kannauj')
army('vengi',(77.6,17.2),(79.4,17.1),'Vengi')
army('ganga',(76,16.4),(76.5,14.4),'Talakad')
army('pallava',(77.2,16.4),(78.5,14.4),'Kanchi')
army('indra','Manyakheta',(75.8,20.5),'Ujjain',(77.2,25.4),'Kannauj')
army('south','Manyakheta',(78,15.2),(78.9,14),'Takkolam')
army('strike',(78.64,13.96),(79.15,13.66),'Takkolam')
path('ally','Gangas',(78.44,12.8),(79.04,12.94),'Takkolam')
path('chola','Cholas',(79.98,12.05),(79.83,12.45),'Takkolam')
path('raid','Paramaras','Dhar',(75.9,20.4),'Manyakheta')
path('inland','Caravan','Manyakheta','Paithan','Sanjan')
path('port','Caravan','Paithan',(74,19.55),'Chinchani')
path('west','Ship','Sanjan',(68.2,19.5),(61,22.3),'Sohar')
path('gulf','Ship','Siraf',(56.8,26.7),(59,23.6),(66,20.8),'Sanjan')
path('study','Letters','Manyakheta',(78,17.9),'Vemulavada')
path('grain','Caravan','Pattadakal',(76.45,16.71),'Manyakheta')

