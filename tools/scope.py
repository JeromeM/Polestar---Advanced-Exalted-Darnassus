import json,io,contextlib,collections,re
with contextlib.redirect_stdout(io.StringIO()):
    from cls3 import *
import codex
pq={int(k):v for k,v in json.load(open('pq.json')).items()}
ALL=1|4|8|64
def info(i):
    s=get(f'{i}-S') or {}
    if isinstance(s,list):s={k+1:v for k,v in enumerate(s)}
    return dict(id=i,rep=sum(e[1] for e in (get(f'{i}-26') or []) if e[0]==69),name=s.get(1),min=s.get(4),lvl=s.get(5),race=s.get(6) or 0,cls=s.get(7),zone=s.get(17),spec=s.get(24) or 0,st=get(f'{i}-2'),en=get(f'{i}-3'),pg=get(f'{i}-12'),ps=get(f'{i}-13'),ex=get(f'{i}-16'),skill=get(f'{i}-18'),cx=codex.get('Quest',i))
def hidden(i):return any(active(t)==True for t in full.get(i,[])) or i in later
def horde(d):return bool(d['race']) and not d['race']&ALL and d['race']<2**32
Q={}
why=collections.defaultdict(list)
for i in ids:
    d=info(i)
    if d['rep']<=0:continue
    if hidden(i):why['hidden'].append(i);continue
    if not d['cx']:why['no codex'].append(i)
    if (d['cx'] or {}).get('faction')=='H':why['horde'].append(i);continue
    if not d['st'] or not d['en']:why['nostart'].append(i);continue
    Q[i]=d
print(len(Q),sum(d['rep'] for d in Q.values()),{k:(len(v),v[:12]) for k,v in why.items()})
# closure
todo=list(Q);miss=set();add=[]
while todo:
    i=todo.pop();d=Q[i];c=d['cx'] or {}
    pre=list(c.get('pre') or [])
    pa=list(c.get('preAny') or [])
    if pa and not any(p in Q for p in pa):pre.append(('any',pa))
    for p in pre:
        if isinstance(p,tuple):
            cand=[x for x in p[1] if x in idset2] if 0 else p[1]
            p=next((x for x in cand if x in set(ids) and not hidden(x)),None)
            if p is None:miss.add((i,tuple(cand)));continue
        if p in Q:continue
        if p not in ids:miss.add((i,p));continue
        e=info(p)
        if not e['st'] or not e['en'] or hidden(p):miss.add((i,p))
        Q[p]=e;add.append(p);todo.append(p)
print('prereqs added',len(add),'missing',miss)
print(collections.Counter((d['cx'] or {}).get('kind') for d in Q.values()))
print('covered by polestar guides',sum(i in pq for i in Q),'with turnin',sum('turnin' in pq.get(i,[]) for i in Q))
print('races',collections.Counter(d['race']&0xffffffff for d in Q.values()),'classes',collections.Counter(d['cls'] for d in Q.values()),'skill',collections.Counter(str(d['skill']) for d in Q.values()))
print('repeat',[(i,Q[i]['name'],Q[i]['rep']) for i in Q if Q[i]['spec']&1 or (Q[i]['cx'] or {}).get('repeatable')])
json.dump(Q,open('Q.json','w'))
