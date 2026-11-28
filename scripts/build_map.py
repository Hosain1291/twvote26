import json,math,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
from shapely.geometry import shape, mapping
from shapely import affinity
NAME2C3={'Keelung':'KEE','Taipei':'TPE','New Taipei':'NWT','Taoyuan':'TAO','Hsinchu County':'HSQ','Hsinchu':'HSZ','Miaoli County':'MIA','Taichung':'TXG','Changhua County':'CHA','Nantou County':'NAN','Yunlin County':'YUN','Chiayi County':'CYQ','Chiayi':'CYI','Tainan':'TNN','Kaohsiung':'KHH','Pingtung County':'PIF','Yilan County':'ILA','Hualien County':'HUA','Taitung County':'TTT','Penghu':'PEN','Kinmen':'KIN','Matsu Islands':'LIE'}
cands=json.load(open(R+'/data/candidates.json'))
c3to5={r['c3']:r['code'] for r in cands['races']}
g=json.load(open(R+'/geoBoundaries-TWN-ADM1_simplified.geojson'))
K=math.cos(math.radians(23.7))
INSET={'KIN':((119.05,24.95),1.7),'LIE':((119.95,25.75),2.2)}
out=[]
for f in g['features']:
    c3=NAME2C3[f['properties']['shapeName']]
    geo=shape(f['geometry']).buffer(0)
    if c3 in INSET:
        (tx,ty),sc=INSET[c3]
        c=geo.centroid
        geo=affinity.scale(geo,sc,sc,origin=c)
        geo=affinity.translate(geo,tx-c.x,ty-c.y)
    geo=geo.simplify(0.0015,preserve_topology=True)
    polys=[geo] if geo.geom_type=='Polygon' else list(geo.geoms)
    polys=[p for p in polys if p.area>1.5e-6 or c3 in('KIN','LIE','PEN')]
    P=lambda x,y:[round((x-120.9)*K*100,2),round(-(y-23.7)*100,2)]
    shp=[]
    for p in polys:
        rings=[p.exterior]+list(p.interiors)
        shp.append([[v for xy in r.coords[:-1] for v in P(*xy)] for r in rings])
    rp=max(polys,key=lambda p:p.area).representative_point()
    out.append({'code':c3to5[c3],'c3':c3,'polys':shp,'label':P(rp.x,rp.y),'inset':c3 in INSET})
json.dump({'note':'geoBoundaries TWN ADM1 — 진먼·롄장은 위치를 옮기고 확대한 인셋','proj':'equirect lon0=120.9 lat0=23.7 x100','counties':out},open(R+'/data/map.json','w'),separators=(',',':'))
print(os.path.getsize(R+'/data/map.json'), sum(len(r) for c in out for p in c['polys'] for r in p)//2)
