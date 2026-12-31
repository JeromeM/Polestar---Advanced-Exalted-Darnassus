# flights.py : guides_novol.json -> flights.json. Trajets longs mesurés avec le moteur de marche (walk.py) ; vol ajouté s'il fait gagner GAIN secondes.
import re,json,math,sys
from walk import yards,R
GAIN=120;RIDE=12.;FLY=30.
t=open(R+'Polestar/Nav/TravelData.lua',encoding='utf8').read();i=t.index('taxi = {');T={}
for m in re.finditer(r'\{(\d+),(\d),(-?[\d.]+),(-?[\d.]+),(\d+),([\d.]+),([\d.]+),(\d),"([^"]+)"([^}]*)\}',t[i:t.index('taxiZ')]):
    if int(m[8])&1 and not m[10]:T[int(m[1])]=dict(c=int(m[2]),p=(float(m[3]),float(m[4])),map=int(m[5]),x=float(m[6]),y=float(m[7]),name=m[9])
z=t[t.index('taxiZ = {'):t.index('flights = {')]
for a,b in re.findall(r'\[(\d+)\] = (-?[\d.]+)',z):
    if int(a) in T:T[int(a)]['p']+=(float(b),)
f=t[t.index('flights = {')+11:];n=list(map(int,re.findall(r'\d+',re.sub(r'--.*','',f[:f.index('}')]))))
INF=1e9;D={a:{b:0 if a==b else INF for b in T} for a in T}
for k in range(0,len(n)-2,3):
    if n[k] in T and n[k+1] in T:D[n[k]][n[k+1]]=n[k+2]
for k in T:
    for a in T:
        for b in T:D[a][b]=min(D[a][b],D[a][k]+D[k][b])
FR={int(k):v for k,v in json.load(open('frames.json')).items()}
def w(o):
    b=FR[o['map']];return b['c'],(b['top']+(b['bottom']-b['top'])*o['y']/100,b['left']+(b['right']-b['left'])*o['x']/100)+((o['z'],) if o.get('z') else ())
C={}
def walk(c,a,b):
    k=(c,a,b)
    if k not in C:
        d=math.dist(a[:2],b[:2]);r=(d,) if d<60 else yards(c,a,b)
        C[k]=r[0] if isinstance(r[0],(int,float)) else None
    return C[k]
G=json.load(open('guides_novol.json'));out={};last=None;tot=0;nm=0;fail=0
for g in G:
    if g['id'].endswith('repetables'):continue
    if g['id'][-2:]=='01':last=None
    for i,s in enumerate(g['steps'],1):
        o=next((o for o in s['goals'] if o.get('x') is not None and o.get('map') in FR),None)
        if not o or FR[o['map']]['c'] not in(0,1):last=None;continue
        c,p=w(o);q=last;last=(c,p)
        if not q or q[0]!=c or math.dist(q[1][:2],p[:2])<700:continue
        q=q[1];N=[k for k in T if T[k]['c']==c];d=lambda k,a:math.dist(T[k]['p'][:2],a[:2])
        A=sorted(N,key=lambda k:d(k,q))[:2];B=sorted(N,key=lambda k:d(k,p))[:2];nm+=1
        wd=walk(c,q,p);best=None
        for a in A:
            for b in B:
                if a==b or D[a][b]>=INF:continue
                low=(d(a,q)+d(b,p))/RIDE+D[a][b]/FLY+15
                if wd and low+GAIN>wd/RIDE or best and low>best[0]:continue
                x=walk(c,q,T[a]['p']);y=walk(c,T[b]['p'],p)
                if x is None or y is None:continue
                v=(x+y)/RIDE+D[a][b]/FLY+15
                if not best or v<best[0]:best=(v,a,b)
        if wd is None:fail+=1;continue   # trajet non mesuré : on laisse Polestar choisir
        if best and wd/RIDE-best[0]>=GAIN:
            sv=wd/RIDE-best[0];tot+=sv;_,a,b=best
            out.setdefault(g['id'],{})[i]=dict(a=a,b=b,am=T[a]['map'],ax=T[a]['x'],ay=T[a]['y'],an=T[a]['name'],bn=T[b]['name'],bm=T[b]['map'],gain=round(sv),near=round(walk(c,q,T[a]['p'])))
json.dump(out,open('flights.json','w'),indent=0)
print('trajets longs',nm,'non mesurés',fail,'vols',sum(map(len,out.values())),'gain min',round(tot/60))
for g,v in out.items():print(g,[(i,x['an'].split(',')[0]+'>'+x['bn'].split(',')[0],x['gain']) for i,x in v.items()])
