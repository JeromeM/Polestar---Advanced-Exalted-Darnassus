# serve.py : pour chaque vol (flights.json) -> serve.json : nombre d'étapes qui suivent, à partir de la première, pour lesquelles l'escale est le meilleur atterrissage
# depuis le griffon de départ. Au-delà, mieux vaut voler ailleurs (Thalanaar plutôt que Feathermoon). Sert à build.py : plus rien à faire à l'escale -> pas d'étape de vol.
import json,math,sys
from flights import T,D,INF,RIDE,FLY,FR,w,walk
TOL=60   # secondes : à égalité ou presque, l'escale convient
def best(c,a,p,b):
    """(temps en atterrissant en b, meilleur temps en atterrissant ailleurs, où)"""
    d=lambda k:math.dist(T[k]['p'][:2],p[:2]);N=[k for k in T if T[k]['c']==c and k!=a and D[a][k]<INF]
    f=lambda k:(lambda x:None if x is None else x/RIDE+D[a][k]/FLY)(walk(c,T[k]['p'],p))
    tb=f(b);to=None;wh=None
    for k in sorted((k for k in N if k!=b),key=lambda k:d(k)/RIDE+D[a][k]/FLY)[:3]:
        if tb is not None and d(k)/RIDE+D[a][k]/FLY+TOL>tb:continue
        t=f(k)
        if t is not None and(to is None or t<to):to,wh=t,k
    return tb,to,wh
def job(j):
    gid,i,a,b,P=j;n=0;why=None
    for s,c,p in P:
        if c!=T[a]['c']:why=(s,'continent');break
        tb,to,wh=best(c,a,p,b)
        if to is not None and(tb is None or to+TOL<tb):why=(s,T[wh]['name'].split(',')[0],tb and round(tb),round(to));break
        n=s-i+1
    return gid,i,n,len(P),why
if __name__=='__main__':
    from multiprocessing import Pool
    F=json.load(open('flights.json'));J=[]
    for g in json.load(open('guides_novol.json')):
        fl={int(i):v for i,v in F.get(g['id'],{}).items()}
        for i,v in fl.items():
            end=min([k for k in fl if k>i]+[len(g['steps'])+1]);P=[]
            for s in range(i,end):
                o=next((o for o in g['steps'][s-1]['goals'] if o.get('x') is not None and o.get('map') in FR),None)
                if o:P.append((s,)+w(o))
            J.append((g['id'],i,v['a'],v['b'],P))
    J.sort(key=lambda j:-len(j[4]));out={}
    with Pool(10) as W:
        for gid,i,n,m,why in W.imap_unordered(job,J):out.setdefault(gid,{})[i]=n;print(gid.split('/')[1],i,T[F[gid][str(i)]['a']]['name'].split(',')[0],'>',T[F[gid][str(i)]['b']]['name'].split(',')[0],f'{n}/{m}',why or '',flush=True)
    json.dump({g:dict(sorted(out[g].items())) for g in sorted(out)},open('serve.json','w'),indent=0)
