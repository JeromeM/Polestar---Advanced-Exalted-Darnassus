# early.py [chapitre] : quêtes repoussées sans raison (signalé par Jérôme : 4510, prise et rendue dix guides après alors que les deux PNJ sont à côté).
# SUITE : proposée là où l'on vient de rendre la précédente, et faisable tout de suite presque sans détour. RENDU : on repasse devant le PNJ, objectifs finis, sans rendre.
# L'itinéraire ne compte que la distance : maintenant ou plus tard, c'est pareil pour lui. repair.py les avance, check.py vérifie qu'il n'en reste pas.
import json,math,sys
A={int(k):v for k,v in json.load(open('asm.json')).items()};F={int(k):v for k,v in json.load(open('frames.json')).items()}
SUITE,RENDU,GAP=400,100,20   # mètres de détour admis ; écart (en buts) à partir duquel on parle de retard
WAIT=(3785,3791)             # fibres d'aurore : poussent en chemin, rendues plus tard exprès
def w(x):
    b=F[x[3]];return b['c'],b['top']+(b['bottom']-b['top'])*x[5]/100,b['left']+(b['right']-b['left'])*x[4]/100
def d(a,b):
    a,b=w(a),w(b);return math.dist(a[1:],b[1:]) if a[0]==b[0] else 30000
def path(v):return sum(d(a,b) for a,b in zip(v,v[1:]))
def kind(x):return A[x[0]]['goals'][x[1]]['t']
def tied(a,b):return a[0]==b[0] and b[1]==a[1]+1 and b[1]<A[a[0]].get('tie',0)
def gain(R,ns):   # distance gagnée en retirant ces rangs
    S=set(ns);return path(R)-path([x for n,x in enumerate(R) if n not in S])
def find(R):
    R=[tuple(x) for x in R];pos={x:n for n,x in enumerate(R)};have={x[0] for x in R};Q={};out=[]
    for x in R:Q.setdefault(x[0],[]).append(x)
    for q,P in Q.items():
        P.sort(key=lambda x:x[1]);o=A[q]
        if q in WAIT or kind(P[0])!='accept' or kind(P[-1])!='turnin':continue
        pre=[pos[Q[p][-1]] for p in o['pre']+o['any'] if p in have];lo=max(pre+[-1]);a,t=pos[P[0]],pos[P[-1]]
        if pre and a-lo>12 and t-lo>GAP and lo+1<len(R) and d(R[lo],P[0])<=60 and not tied(R[lo],R[lo+1]):
            if d(R[lo],P[0])+path(P)+d(P[-1],R[lo+1])-d(R[lo],R[lo+1])-gain(R,[pos[x] for x in P])<=SUITE:out.append(('SUITE',q,lo,t));continue
        m=max([lo]+[pos[x] for x in P[:-1]]);g=gain(R,[t])
        for j in range(m,t-GAP):
            if not tied(R[j],R[j+1]) and d(R[j],P[-1])+d(P[-1],R[j+1])-d(R[j],R[j+1])-g<=RENDU:out.append(('RENDU',q,j,t));break
    return out
if __name__=='__main__':
    for c in sys.argv[1:] or ('main','donjon','pvp'):
        L=find(json.load(open(f'route_{c}.json')));print(c,len(L))
        for k,q,j,t in L:print('  ',k,q,A[q]['title'],'réputation',A[q]['rep'],'rang',t,'->',j)
