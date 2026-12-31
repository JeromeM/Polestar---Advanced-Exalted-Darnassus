# route.py -> route.json : ordre des noeuds par chapitre. Contraintes : prérequis, journal, continents.
import json,sys,random,math,collections
import numpy as np
A={int(k):v for k,v in json.load(open('asm.json')).items()};F={int(k):v for k,v in json.load(open('frames.json')).items()}
SECS=float(sys.argv[4]) if len(sys.argv)>4 else 60;SEEDS=int(sys.argv[5]) if len(sys.argv)>5 else 6
CAP=36;CROSS=1500.  # journal : 40 sur Forever, 4 places libres ; traversée en secondes équivalentes
AH=[(1453,60.85,71.52),(1455,25.81,75.55),(1457,56.37,51.82)]
def w(m,x,y):
    b=F[m];return b['c'],b['top']+(b['bottom']-b['top'])*y/100,b['left']+(b['right']-b['left'])*x/100
def travel(d):return np.minimum(d/11,75+d/28)
def route(ids,start,seed=0,rounds=6,held=(),at=None):
    held=set(held);CAP=globals()['CAP']-len(held&set(ids))
    ids=set(ids);N=[];first={};last={}
    for i in ids:
        gs=A[i]['goals'];mine=[]
        for k,g in enumerate(gs):
            if k==0 and i in held and g['t']=='accept':continue
            n=len(N);kind='A' if g['t']=='accept' else 'T' if g['t']=='turnin' else 'O'
            if g.get('ah'):
                ref=w(*[gs[-1][q] for q in('map','x','y')]) # hôtel des ventes : même continent que le rendu
                c=[a for a in AH if w(*a)[0]==ref[0]];a=min(c,key=lambda a:math.dist(w(*a)[1:],ref[1:]));p=w(*a);g=dict(g,map=a[0],x=a[1],y=a[2])
            else:p=w(g['map'],g['x'],g['y'])
            N.append((i,k,kind,p,g['map'],g['x'],g['y']));mine.append(n)
        first[i]=mine[0];last[i]=mine[-1]
        A[i]['_n']=mine
    if at:N.append((None,0,'S',w(*at),*at))
    n=len(N);pred=[set() for _ in N];succ=[set() for _ in N]
    def E(a,b):
        if a!=b:pred[b].add(a);succ[a].add(b)
    for i in ids:
        m=A[i]['_n']
        if N[m[0]][2]=='A':
            for k in m[1:]:E(m[0],k)
        for k in m[:-1]:E(k,m[-1])
        for p in A[i]['pre']+A[i]['any']:
            if p in ids:E(last[p],m[0]);[E(last[p],k) for k in m]
    if at:
        for a in range(n-1):E(n-1,a)
    if at:   # finir le journal actuel du continent de départ avant de traverser
        c0=N[n-1][3][0];desc=set();hl=[last[i] for i in held&ids if all(N[a][3][0]==c0 for a in A[i]['_n'])]
        for b in range(n-1):
            if N[b][3][0]!=c0:
                for a in hl:E(a,b)
    if at:   # et d'abord ce qui se termine autour du point de départ
        s0=N[n-1][3];pr={i for i in held&ids if all(N[a][3][0]==s0[0] and math.dist(N[a][3][1:],s0[1:])<2500 for a in A[i]['_n'])}
        print(' en premier',[A[i]['title'] for i in pr])
        for i in pr:
            for b in range(n-1):
                if N[b][0] not in pr:E(last[i],b)
    # une quête d'introduction se rend avant de prendre celle qui la ferme (sauf cycle)
    def reach(a,b):
        st=[a];seen=set()
        while st:
            x=st.pop()
            if x==b:return True
            if x in seen:continue
            seen.add(x);st+=succ[x]
        return False
    soft=0
    for i in ids:
        for c in A[i]['closed']:
            if c in ids and not (A[i].get('only') and A[c].get('only')):
                if reach(first[c],last[i]):soft+=1;continue
                E(last[i],first[c])
    P=np.array([x[3][1:] for x in N]);C=np.array([x[3][0] for x in N])
    D=np.zeros((n,n),np.float32)
    for a in range(n):
        d=np.hypot(P[:,0]-P[a,0],P[:,1]-P[a,1]);D[a]=np.where(C==C[a],travel(d),CROSS)
    log=np.array([(1 if x[2]=='A' else -1 if x[2]=='T' and (x[0] in held or N[first[x[0]]][2]=='A') else 0) for x in N])
    # profondeur restante en changements de continent (à emporter en priorité)
    import functools
    sys.setrecursionlimit(20000)
    @functools.lru_cache(None)
    def depth(a):return max([depth(b)+(C[a]!=C[b]) for b in succ[a]],default=0)
    def greedy(c0,rng,noise):
        np_=[len(p) for p in pred];av={a for a in range(n) if not np_[a]};o=[];held=0;c=c0;cur=None
        def ext(a): # prise dont la suite immédiate est ailleurs
            return N[a][2]=='A' and any(C[b]!=C[a] for b in A[N[a][0]]['_n'])
        def do(a):
            nonlocal held,cur
            av.discard(a);o.append(a);held+=log[a];cur=a
            for b in succ[a]:
                np_[b]-=1
                if not np_[b]:av.add(b)
        turn=0
        while av:
            loc=[a for a in av if C[a]==c]
            cl=[a for a in loc if not ext(a)];ex=[a for a in loc if ext(a)]
            cand=[a for a in cl if log[a]<=0 or held<CAP]
            if not cand:
                cand=sorted((a for a in ex if held<CAP),key=lambda a:-depth(a))[:max(1,CAP-held)]
            if not cand:
                turn+=1
                if turn>6:raise SystemExit('bloqué %d %d'%(len(av),held))
                oth=[C[a] for a in av if C[a]!=c]
                if not oth:raise SystemExit('bloqué %d %d'%(len(av),held))
                c=collections.Counter(oth).most_common(1)[0][0];cur=None;continue
            turn=0
            if cur is None:
                ports=np.array([[-8800,-900],[-3800,-800]]) if c==0 else P[cand] if c not in(0,1) else np.array([[6500,700],[-3800,-4500],[8600,900]])
                q=np.array(cand);dd=np.min([travel(np.hypot(P[q,0]-p[0],P[q,1]-p[1])) for p in ports],0)
            else:q=np.array(cand);dd=D[cur][q]
            s=dd+rng.random(len(q))*noise+np.array([0 if N[a][2]=='A' else 8 if N[a][2]=='O' else 4 for a in q])
            do(int(q[np.argmin(s)]))
        assert len(o)==n
        return o
    def cost(o):return float(D[o[:-1],o[1:]].sum())
    def improve(o,W=450):
        o=list(o);pos=np.empty(n,int);pos[o]=range(n);tot=0
        oa=np.array(o)
        for a in rng.permutation(n):
            i=pos[a]
            for L in (1,2,4,7):
                if i+L>n:break
                seg=oa[i:i+L];ss=set(seg.tolist())
                lo=max([pos[p] for s in ss for p in pred[s] if p not in ss],default=-1);hi=min([pos[q] for s in ss for q in succ[s] if q not in ss],default=n)
                lo=max(lo,i-W);hi=min(hi,i+L+W)
                # insertion entre rest[j-1] et rest[j]
                rest=np.concatenate([oa[lo+1:i],oa[i+L:hi]])
                left=oa[lo] if lo>=0 else -1;right=oa[hi] if hi<n else -1
                if len(rest)<1:continue
                pl=np.concatenate([[left],rest]);pr=np.concatenate([rest,[right]])
                f=lambda x,y:np.where((x<0)|(y<0),0,D[x,y])
                add=f(pl,seg[0])+f(np.full(len(pr),seg[-1]),pr)-f(pl,pr)
                k0=i-lo-1;j=int(np.argmin(add));g=add[k0]-add[j]
                if g>0.5 and j!=k0:
                    new=np.concatenate([rest[:j],seg,rest[j:]])
                    base=log[oa[:lo+1]].sum()
                    if (base+np.cumsum(log[new])).max()>CAP:continue
                    oa[lo+1:hi]=new;pos[new]=np.arange(lo+1,hi);tot+=g;break
        return oa.tolist(),tot
    import subprocess,os,re
    def solve(o,secs,T0,seeds):
        txt=f'{n} {CAP} {CROSS}\n'+'\n'.join(f'{C[a]:.0f} {P[a,0]} {P[a,1]} {log[a]} {len(pred[a])} '+' '.join(map(str,pred[a])) for a in range(n))+'\n'+' '.join(map(str,o))
        ps=[]
        for s in range(seeds):
            f=open(f'/tmp/opt_{os.getpid()}_{s}','w+');q=subprocess.Popen(['./opt',str(s+1),str(secs),str(T0)],stdin=subprocess.PIPE,stdout=f,stderr=subprocess.PIPE,text=True);q.stdin.write(txt);q.stdin.close();ps.append((q,f))
        res=[]
        for q,f in ps:
            e=q.stderr.read();q.wait();f.seek(0);res.append((float(re.search(r'cout (\d+)',e)[1]),list(map(int,f.read().split()))));f.close();os.remove(f.name)
        res.sort(key=lambda r:r[0]);print(' coûts',[r[0] for r in res],flush=True);return res[0]
    def spotpos(a):
        if N[a][2]!='O':return []
        #   # points possibles d'un objectif : on retient celui qui coûte le moins sur le trajet
        g=A[N[a][0]]['goals'][N[a][1]]
        if N[a][2]!='O' or g.get('ah'):return []
        z=[(s['x'],s['y'],s.get('n') or 1) for s in g['spots']] if g.get('spots') else [tuple(float(v or 0) for v in (t.split(',')+['','','1'])[:5:1])[0:2]+(float((t.split(',')+['','','','1'])[4] or 1),) for t in g['spotsPacked'].split(';')] if g.get('spotsPacked') else []
        if len(z)<2:return []
        m=max(t[2] for t in z);return [w(N[a][4],x,y)[1:] for x,y,k in z if k>=m/2]
    o=greedy(start,np.random.default_rng(seed),0)
    c,o=solve(o,SECS*.6,150,SEEDS)
    for k,a in enumerate(o):
        z=spotpos(a)
        nb=[P[o[j]] for j in(k-1,k+1) if 0<=j<n and C[o[j]]==C[a]]
        if z and nb:P[a]=min(z,key=lambda p:sum(math.dist(p,q) for q in nb))
    c,o=solve(o,SECS*.4,25,SEEDS)

    def dd(a,b):
        if C[a]!=C[b]:return CROSS
        x=math.dist(P[a],P[b]);return min(x*1.2/11,200+x/28)+(4 if x>40 else 0)
    def length(o):return sum(dd(a,b) for a,b in zip(o,o[1:]))
    # quête entière faisable sur place : tout enchaîner dès qu'elle est disponible
    loc=[i for i in ids if len({C[a] for a in A[i]['_n']})==1 and max(math.dist(P[a],P[A[i]['_n'][0]]) for a in A[i]['_n'])<250 and any(N[p][0] not in (i,None) for p in pred[A[i]['_n'][0]])]
    def blocs(o):
        moved=0
        for i in sorted(loc,key=lambda i:o.index(A[i]['_n'][0])):
            b=A[i]['_n'];ix={a:k for k,a in enumerate(o)};bs=set(b);b=sorted(b,key=ix.get)
            r=max((ix[p] for a in b for p in pred[a] if p not in bs),default=-1);k0=ix[b[0]]
            if ix[b[-1]]-r==len(b):continue
            rest=[a for a in o if a not in bs]
            h=np.cumsum(log[rest])
            for j in range(rest.index(o[r]) if r>=0 else 0,min(k0,len(rest)-1)):
                x,y=rest[j],rest[j+1]
                if C[x]!=C[b[0]] or dd(x,b[0])>40 or log[b[0]]>0 and h[j]+1>CAP:continue
                if C[y]!=C[x]:y=x
                if dd(x,b[0])+length(b)+dd(b[-1],y)-dd(x,y)>length(b)+60:continue
                z=rest[:j+1]+b+rest[j+1:]
                if length(z)-length(o)>30:continue
                o=z;moved+=1;break
        return o,moved
    # rendre (et prendre) dès que c'est faisable pour un petit crochet
    import detours,io,contextlib
    def note(o):
        with contextlib.redirect_stdout(io.StringIO()):k=detours.ana([(N[a][0],N[a][1],0)+tuple(N[a][4:7]) for a in o if N[a][2]!='S'])
        return length(o)+400*k,k
    top=None
    for tour in range(6):
        o,moved=blocs(o)
        for a in sorted((a for a in range(n) if N[a][2] in 'AT'),key=o.index):
            k=o.index(a);r=max((o.index(p) for p in pred[a]),default=-1)
            if k-r<2:continue
            for j in range(max(r,0),k-1):
                x,y=o[j],o[j+1]
                if C[x]!=C[a] or dd(x,a)>40:continue
                if dd(x,a)+(dd(a,y)-dd(x,y) if C[y]==C[x] else 0)>40:continue
                if log[a]>0:
                    h=np.cumsum(log[o])
                    if h[j:k].max()+1>CAP or k-j>150:continue
                o.pop(k);o.insert(j+1,a);moved+=1;break
        print(' rapprochés',moved,'coût',round(length(o)))
        z=note(o)
        if top is None or z[0]<top[0]:top=(*z,list(o))
        if not moved:break
    o=top[2];print(' détours',top[1])
    c=length(o)
    best=(c,o,int((C[o[:-1]]!=C[o[1:]]).sum()))
    o=best[1];pos={a:k for k,a in enumerate(o)}
    assert all(pos[p]<pos[a] for a in range(n) for p in pred[a])
    h=np.cumsum(log[o]);assert h.max()<=CAP
    print('coût',round(best[0]),'traversées',best[2],'journal max',h.max(),'introductions en cycle',soft,'noeuds',n)
    return [(N[a][0],N[a][1],int(C[a]),N[a][4],N[a][5],N[a][6]) for a in o if N[a][2]!='S']
if __name__=='__main__':   # python3 route.py <chapitre> <continent de départ> <essais>
    ch,c0,r=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    p=len(sys.argv)>6 and json.load(open('perso.json'))   # 6e argument : carte,x,y de départ -> itinéraire personnel
    ids=[i for i,o in A.items() if o['ch']==ch and (not p or i in p['left'])]
    if p:
        m,x,y=sys.argv[6].split(',');R=route(ids,c0,held=[i for i in p['log'] if i in ids],at=(int(m),float(x),float(y)));ch='perso_'+ch
    else:R=route(ids,c0)
    json.dump(R,open(f'route_{ch}.json','w'))
