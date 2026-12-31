# reach.py [guides.json] : points des guides inaccessibles pour le moteur de marche de Polestar -> reach.json {"carte,x,y,z": "ok" | "z" (accessible sans z) | "non"}
# Reprend reach.json : seuls les points nouveaux sont mesurés. Recherche depuis le point accessible déjà connu le plus proche (griffons d'abord).
import json,math,re,sys,os,collections,time
from multiprocessing import Pool
R=__import__('os').environ.get('WOW_ADDONS','/mnt/d/Games/World of Warcraft/_forever_/Interface/AddOns').rstrip('/')+'/'
FR={int(k):v for k,v in json.load(open('frames.json')).items()}
def unpack(s):
    o=[]
    for q in s.split(';'):
        v=q.split(',');v+=['']*(3-len(v));o.append((float(v[0]),float(v[1]),float(v[2]) if v[2] else None))
    return o
def points(o):
    if o.get('x') is None or o.get('map') not in FR or FR[o['map']]['c'] not in(0,1):return []
    L=[(o['x'],o['y'],o.get('z'))]+[(p['x'],p['y'],p.get('z')) for p in o.get('spots') or []]
    if o.get('spotsPacked'):L+=unpack(o['spotsPacked'])
    return [(o['map'],)+p for p in L]
key=lambda p:','.join('' if v is None else format(float(v),'.10g') for v in p)
def world(p):
    b=FR[p[0]];return (b['top']+(b['bottom']-b['top'])*p[2]/100,b['left']+(b['right']-b['left'])*p[1]/100)+((p[3],) if p[3] is not None else ())
LOCAL=[(1438,56,58.5),(1457,63.7,22.7),(1457,38.4,16)]   # Dolanaar : Teldrassil n'est relié au reste que par portail
def job(a):
    m,P=a
    from walk import yards
    c=int(FR[m]['c']);t=open(R+'Polestar/Nav/TravelData.lua',encoding='utf8').read();i=t.index('taxi = {');T=[]
    z=dict(re.findall(r'\[(\d+)\] = (-?[\d.]+)',t[t.index('taxiZ = {'):t.index('flights = {')]))
    for x in re.finditer(r'\{(\d+),(\d),(-?[\d.]+),(-?[\d.]+),(\d+),([\d.]+),([\d.]+),(\d),"([^"]+)"([^}]*)\}',t[i:t.index('taxiZ')]):
        if int(x[8])&1 and not x[10] and int(x[2])==c:T.append((float(x[3]),float(x[4]))+((float(z[x[1]]),) if x[1] in z else ()))
    for a in LOCAL:
        if FR[a[0]]['c']==c:T.append(world(a+(None,)))
    ok=[];out={}
    P=sorted(P,key=lambda p:min(math.dist(world(p)[:2],q[:2]) for q in T))
    def reached(w):
        n=sorted(ok,key=lambda q:math.dist(q[:2],w[:2]))[:1]+sorted(T,key=lambda q:math.dist(q[:2],w[:2]))[:1 if ok else 3]
        return any(isinstance(yards(c,q,w)[0],(int,float)) for q in n)
    for p in P:
        w=world(p);s='non'
        if reached(w):s='ok';ok.append(w)
        elif len(w)==3 and reached(w[:2]):s='z'
        out[key(p)]=s
    return m,out
if __name__=='__main__':
    G=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'guides.json'))
    D=json.load(open('reach.json')) if os.path.exists('reach.json') else {}
    M=collections.defaultdict(set)
    for g in G:
        for s in g['steps']:
            for o in s['goals']:
                for p in points(o):
                    if key(p) not in D:M[p[0]].add(p)
    J=[(m,L[i:i+40]) for m,P in M.items() for L in [sorted(P,key=lambda p:(p[1]//12,p[2]))] for i in range(0,len(L),40)]
    print('à mesurer',sum(len(p) for _,p in J),'lots',len(J),flush=True);t=time.time()
    with Pool(10) as W:
        for i,(m,o) in enumerate(W.imap_unordered(job,J),1):
            D.update(o);json.dump(D,open('reach.json','w'),indent=0);print(i,m,round(time.time()-t),collections.Counter(o.values()),flush=True)
    print(collections.Counter(D.values()))
