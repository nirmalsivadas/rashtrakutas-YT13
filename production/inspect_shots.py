from film import *
for key in sys.argv[1:]:
 s=index[key];shot=Shot(s);timeline={'M23':[.9,2.9,3.53,4.44],'M07':[1,2.15,2.91,3.93],'M13':[1.3,3.5,5.52,7.74],'M10':[.75,1.8,3.03,4.85]}.get(key,[s['length']*u/30 for u in [.15,.4,.68,.85]])
 samples=[]
 for t in timeline:
  f=s['start']+round(t*60)/2;im=ui(shot.at(f),f);samples.append(cv.resize(im,(315,560),interpolation=cv.INTER_AREA))
 shot.close();cv.imwrite('qa/'+key+'seq.jpg',cv.hconcat(samples))

