# snap.py : corrige les buts à cible inaccessible (reach.json, 'non') hors capitales -> snap.json {"carte,x,y,z": [x,y]} : point accessible le plus proche (60 m max)
import json,math,os
from multiprocessing import Pool
from reach import FR,points,key,world,R
import re
CITY=(1453,1455,1457)
def near(a):
    k,p,refs=a
    from walk import yards
    b=FR[p[0]];c=int(b['c']);w=world(p)
    for d in(5,10,15,20,30,40,50,60):
        for i in range(8):
            q=(w[0]+d*math.cos(i*math.pi/4),w[1]+d*math.sin(i*math.pi/4))
            if any(isinstance(yards(c,r,q)[0],(int,float)) for r in refs):
                return k,[round((b['left']-q[1])/(b['left']-b['right'])*100,2),round((b['top']-q[0])/(b['top']-b['bottom'])*100,2)],d
    return k,None,0
if __name__=='__main__':
    D=json.load(open('reach.json'));G=json.load(open('guides_brut.json'));J={};OK={}
    un=lambda k:tuple(None if v=='' else float(v) for v in k.split(','))
    for k,v in D.items():
        if v=='ok':p=un(k);OK.setdefault(int(p[0]),[]).append(world((int(p[0]),)+p[1:]))
    for g in G:
        for n,s in enumerate(g['steps'],1):
            for o in s['goals']:
                P=points(o);S=[D.get(key(p)) for p in P]
                if 'non' not in S or o['map'] in CITY or o['map']==1414:continue
                print(g['id'][17:],n,o['t'],key(P[0]),o.get('npcName') or o.get('itemName') or o.get('target'),S[0],'points',len(P)-1,'dont bloqués',S[1:].count('non'),'alt' if ',1' in (o.get('spotsPacked') or '') else '')
                if all(x=='non' for x in S):
                    p=P[0];w=world(p);J[key(p)]=(key(p),p,sorted(OK[p[0]],key=lambda q:math.dist(q[:2],w[:2]))[:1])
    out=json.load(open('snap.json')) if os.path.exists('snap.json') else {}   # les points déjà calés sont gardés
    with Pool(8) as W:
        for k,q,d in W.imap_unordered(near,J.values()):print(k,'->',q,d,'m',flush=True);out.update({k:q} if q else {})
    json.dump(out,open('snap.json','w'),indent=0)
