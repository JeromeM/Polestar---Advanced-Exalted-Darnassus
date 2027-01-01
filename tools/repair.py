# repair.py <chapitre> : adapte route_<chapitre>.json à un asm.json corrigé SANS refaire l'itinéraire : quêtes sorties du chapitre retirées,
# buts mal placés (prérequis, ordre prise/buts/rendu) réinsérés là où le détour est le plus court. Le reste ne bouge pas.
import json,sys,math
A={int(k):v for k,v in json.load(open('asm.json')).items()};F={int(k):v for k,v in json.load(open('frames.json')).items()}
ch=sys.argv[1];fn=f'route_{ch}.json';R=[tuple(x) for x in json.load(open(fn))];CAP=38
def w(x):
    b=F[x[3]];return b['c'],b['top']+(b['bottom']-b['top'])*x[5]/100,b['left']+(b['right']-b['left'])*x[4]/100
def d(a,b):
    a,b=w(a),w(b);return math.dist(a[1:],b[1:]) if a[0]==b[0] else 30000
n0=len(R);R=[x for x in R if A[x[0]]['ch']==ch];print('buts retirés',n0-len(R));have={x[0] for x in R}
miss=[i for i,o in A.items() if o['ch']==ch and i not in have];assert not miss,miss
kind=lambda x:A[x[0]]['goals'][x[1]]['t']
need=lambda q:[p for p in A[q]['pre']+A[q]['any'] if p in have]
after={p:[q for q in have if p in need(q)] for p in have}
def bounds(x,pos):   # (dernier but à faire avant, premier but à faire après)
    q,k=x[:2];mine=[y for y in pos if y[0]==q and y!=x];lo,hi=-1,len(R)
    for p in need(q):lo=max([lo]+[n for y,n in pos.items() if y[0]==p])
    for y in mine:
        n=pos[y]
        if kind(y)=='accept' or kind(x)=='turnin':lo=max(lo,n)
        elif kind(x)=='accept' or kind(y)=='turnin':hi=min(hi,n)
    if kind(x)=='turnin':hi=min([hi]+[pos[y] for p in after[q] for y in pos if y[0]==p])
    return lo,hi
def late(pos):   # buts placés avant un prérequis
    return sorted({x for x in R for p in need(x[0]) for y in pos if y[0]==p and pos[y]>pos[x]},key=pos.get)
def load(R):
    h=m=0
    for x in R:
        h+=(kind(x)=='accept')-(kind(x)=='turnin' and A[x[0]]['goals'][0]['t']=='accept');m=max(m,h)
    return m
for tour in range(40):
    pos={x:n for n,x in enumerate(R)};L=late(pos)
    if not L:break
    q=L[0][0];mv=[x for x in L if x[0]==q];old={x:pos[x] for x in mv}
    R=[x for x in R if x not in mv]
    for x in mv:
        pos={y:n for n,y in enumerate(R)};lo,hi=bounds(x,pos);best=None
        for j in range(lo,min(hi,len(R))):
            a=R[j];b=R[j+1] if j+1<len(R) else None
            g=d(a,x)+(d(x,b)-d(a,b) if b else 0)
            if best is None or g<best[0]-1:
                T=R[:j+1]+[x]+R[j+1:]
                if load(T)<=CAP:best=(g,j)
        assert best,(x,lo,hi);R.insert(best[1]+1,x);print(x[0],A[x[0]]['title'],kind(x),'rang',old[x],'->',best[1]+1,'détour',round(best[0]),'m')
pos={x:n for n,x in enumerate(R)};assert not late(pos)
for x in R:
    lo,hi=bounds(x,pos);assert lo<pos[x]<hi,(x,lo,hi)
print('journal max',load(R),'buts',len(R));json.dump(R,open(fn,'w'))
