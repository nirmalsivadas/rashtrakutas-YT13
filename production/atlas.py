# Run with QGIS LTR python, from project root
import os,sys
from data import *
from qgis.core import *
from qgis.PyQt.QtCore import QSize,Qt
from qgis.PyQt.QtGui import QColor
from shapely.geometry import shape,mapping,Polygon,box
from shapely.ops import unary_union
from shapely import make_valid
app=QgsApplication([],False);app.initQgis()
g=P('geo').resolve();plates=P('plates');p=QgsProject.instance()
def save(n,f):
 (g/(n+'.geojson')).write_text(json.dumps(dict(type='FeatureCollection',features=f)),encoding='utf8')
def feat(k,v,**props):return dict(type='Feature',geometry=dict(type=k,coordinates=v),properties=props)
def parts(z):
 if z.geom_type=='Polygon' and z.area>.00003:yield z
 elif hasattr(z,'geoms'):
  for u in z.geoms: yield from parts(u)
def curve(pts):
 for i in range(2):
  pts=[(a[0]*r+b[0]*(1-r),a[1]*r+b[1]*(1-r)) for a,b in zip(pts,pts[1:]+pts[:1]) for r in (.76,.24)]
 import math
 # Small, repeatable cartographic variation along schematic regional margins
 boundary=[]
 for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
  for i in range(1,max(2,int(math.hypot(c-a,d-b)*35))+1):
   t=i/max(2,int(math.hypot(c-a,d-b)*35));x=a+(c-a)*t;y=b+(d-b)*t
   u=sum(amp*math.sin(k*x+0.6*k*y)*math.cos(k*y-.5*k*x) for k,amp in [(3,.102),(7,.048),(19,.021),(45,.009)])
   v=sum(amp*math.cos(k*y-.4*k*x)*math.cos(k*x+.44*k*y) for k,amp in [(3,.102),(7,.048),(19,.021),(45,.009)])
   boundary.append((x+u,y+v))
 return Polygon(boundary)
if '--export' not in sys.argv and '--check' not in sys.argv:
 sea=unary_union([shape(f['geometry']) for f in json.loads((g/'sea.geojson').read_text())['features']])
 land=box(48,-2,102,40).difference(sea)
 save('places',[feat('Point',[x,y],name=n,kind=k) for n,(x,y,k) in sites.items()])
 save('campaigns',[feat('LineString',z,name=k,actor=c,meaning='Schematic direction only') for k,(c,z) in routes.items()])
 for epoch,order in epochs.items():
  fs=[];mask=land
  for key in order.split():
   name,pts,role=polys[key];z=make_valid(curve(pts)).intersection(land if role in ('tribute','campaign','uncertain') else mask)
   if role not in ('campaign','tribute','uncertain'):mask=mask.difference(z)
   for a in parts(z):
    fs.append(feat('Polygon',mapping(a)['coordinates'],name=name,status=role,key=key,epoch=epoch,certainty='Approximate historical envelope'))
  if fs:save(epoch,fs)
 p.setCrs(QgsCoordinateReferenceSystem('EPSG:4326'));p.setFilePathStorage(Qgis.FilePathType.Relative)
 def add(n,group=None):
  l=QgsVectorLayer(str(g/(n+'.geojson')),n,'ogr');assert l.isValid(),n
  p.addMapLayer(l,group is None)
  if group:group.addLayer(l)
  return l
 dem=QgsRasterLayer(str(g/'relief.tif'),'Parchment relief');p.addMapLayer(dem)
 ocean=add('sea');ocean.renderer().setSymbol(QgsFillSymbol.createSimple(dict(color='#5C919B',outline_color='#375d62',outline_width='0.56')))
 group=p.layerTreeRoot().insertGroup(0,'Political periods | select one')
 for epoch,order in epochs.items():
  if not order:continue
  l=add(epoch,group);cats=[]
  for k in order.split():
   n,_,role=polys[k];col=QColor(colors[n]);edge=col.darker(152)
   col.setAlpha(202 if role=='core' else 140 if role in ('ally','feudatory','valley') else 20 if role in ('tribute','campaign','uncertain') else 90)
   sym=QgsFillSymbol.createSimple(dict(color=col.name(),outline_color=edge.name(),outline_width='0.64',outline_style='solid' if role in ('core','valley') else 'dash'))
   sym.symbolLayer(0).setFillColor(col)
   if role not in ('core','valley','ally'):
    pat=QgsSimpleFillSymbolLayer();pat.setStrokeStyle(Qt.NoPen);pat.setBrushStyle({'occupation':Qt.DiagCrossPattern,'campaign':Qt.BDiagPattern,'tribute':Qt.Dense6Pattern,'feudatory':Qt.FDiagPattern,'contested':Qt.DiagCrossPattern,'uncertain':Qt.Dense7Pattern}[role]);edge.setAlpha(142);pat.setFillColor(edge);sym.appendSymbolLayer(pat)
   cats.append(QgsRendererCategory(k,sym,n+' · '+role))
  l.setRenderer(QgsCategorizedSymbolRenderer('key',cats))
  group.findLayer(l.id()).setItemVisibilityChecked(epoch=='peak')
 group.setIsMutuallyExclusive(True,list(epochs).index('peak'))
 rivers=add('rivers');rivers.renderer().setSymbol(QgsLineSymbol.createSimple(dict(line_color='#3a747e',line_width='0.64',capstyle='round')))
 for n in ('campaigns','places'):
  l=add(n);p.layerTreeRoot().findLayer(l.id()).setItemVisibilityChecked(False)
  if n=='places':
   lab=QgsPalLayerSettings();lab.fieldName='name';l.setLabeling(QgsVectorLayerSimpleLabeling(lab));l.setLabelsEnabled(True)
  else:l.renderer().setSymbol(QgsLineSymbol.createSimple(dict(line_color='#762824',line_width='0.6',line_style='dash')))
 p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(71,8,85,25),p.crs()))
 p.setTitle('The Rashtrakutas | Deccan political atlas')
 assert p.write(str(g/'Rashtrakutas.qgz'))
 group.setIsMutuallyExclusive(True,list(epochs).index('high'));p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(75,9,82,17),p.crs()));p.setTitle('Krishna III and the Tamil frontier');assert p.write(str(g/'Takkolam.qgz'))
for name in ['Takkolam','Rashtrakutas']:
 p.clear();assert p.read(str(g/(name+'.qgz')))
 layers={l.name():l for l in p.mapLayers().values()};assert all(l.isValid() for l in layers.values())
 print(name,len(layers),'reopened',flush=True)
 if name=='Rashtrakutas':
  report={k:l.featureCount() for k,l in layers.items() if l.type()==QgsMapLayer.VectorLayer}
  assert all(f.geometry().isGeosValid() for k in epochs if k in layers for f in layers[k].getFeatures())
  P('reports/layers.json').write_text(json.dumps(report,indent=2))
if '--check' not in sys.argv:
 ms=QgsMapSettings();ms.setDestinationCrs(p.crs());ms.setExtent(QgsRectangle(65,3,95,33));ms.setOutputSize(QSize(4200,4200));ms.setOutputDpi(148)
 for n in list(epochs)+['ocean','field']:
  if '--changes' in sys.argv and n not in ('peak','legacy'):continue
  if n=='ocean':ms.setExtent(QgsRectangle(46,4,84,42))
  if n=='field':ms.setExtent(QgsRectangle(77.7,11,81.7,15))
  state={'ocean':'letters','field':'allies'}.get(n,n)
  ms.setLayers([layers[k] for k in ['rivers',state,'sea','Parchment relief'] if k in layers])
  job=QgsMapRendererParallelJob(ms);job.start();job.waitForFinished();assert not job.errors()
  assert job.renderedImage().save(str(plates/(n+'.jpg')),'JPG',96);print(n,flush=True)
p.clear()
os._exit(0)
