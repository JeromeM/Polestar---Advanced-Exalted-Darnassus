# test_escales.py <dossier addon> logique|vide|utile1|utile2 [processus] (parties indépendantes, à lancer en parallèle) : conditions des étapes de vol. 1) parcours normal, dans l'ordre : chaque vol est montré. 2) escale déjà faite : le vol est sauté.
# 3) vol sauté, joueur au griffon ou à l'étape précédente : le vrai PlanRoute vole-t-il vers la suite, avant puis après la mesure des marches ?
import sys,json,math
from multiprocessing import Pool
NV={}
def added(g,s):   # étape ajoutée après les vols (achats, rappels, rendu anticipé : build.py growing) : absente de guides_novol.json, donc hors du décompte de serve.json
    if not NV:NV.update({h['id']:{json.dumps(z['goals'],sort_keys=True) for z in h['steps']} for h in json.load(open('guides_novol.json'))})
    return not any(o['t']=='fly' for o in s['goals']) and json.dumps(s['goals'],sort_keys=True) not in NV[g['id']]
def holds(w,T,C):   # T : rendues, C : quêtes en cours -> prêtes ou non
    for p in w or []:
        v=p['q'] in T if p['k']=='turnedin' else p['q'] in C and C[p['q']] if p['k']=='complete' else any(q in C and q not in T for q in p['q'])
        if bool(v)==bool(p.get('neg')):return False
    return True
def play(s,T,C,later):
    for o in s['goals']:
        q=o.get('quest')
        if not q:continue
        if o['t']=='accept':C.setdefault(q,False)
        elif o['t']=='turnin':T.add(q);C.pop(q,None)
        elif q not in T and not any(x.get('quest')==q and x['t'] not in('accept','turnin') for z in later for x in z['goals']):C[q]=True
def logic(G,F,V):
    bad=[];n=0
    for ch in('quetes','donjons','jcj'):
        S=[(g['id'],i,s) for g in G if f'/{ch}-' in g['id'] for i,s in enumerate(g['steps'],1) if not added(g,s)];T,C=set(),{}
        for k,(gid,i,s) in enumerate(S):
            if any(o['t']=='fly' for o in s['goals']):
                n+=1
                if not holds(s.get('when'),T,C):bad.append(('caché à tort',gid,i,s['when']))
                T2,C2=set(T),dict(C);m=V[gid,i]
                for j in range(k+1,k+1+m):play(S[j][2],T2,C2,[z[2] for z in S[j+1:]])
                if holds(s.get('when'),T2,C2):bad.append(('montré pour rien',gid,i,s['when']))
            play(s,T,C,[z[2] for z in S[k+1:k+400]])
    return n,bad
def job(J):
    src=open('test_vol.py').read().split('plan=L.eval')[0];g={'sys':sys,'__name__':'x'};sys.argv=['x',J[0][0]];exec(src,g);L=g['L']
    from flights import T,w,walk,RIDE,FLY,D,INF
    L.execute('Nav.travel.WalkCostHook=function(f) HK[#HK+1]=f end Nav.travel.Replan=function() end')
    plan=L.eval('''function(b,back,c,px,py,pz,pmap,tc,wx,wy,z,map,x,y,mes) Polestar.Compat.GetPlayerWorldPosition=function() return c,px,py end
     HK={} ev={} loadstring(FL,"Flights")("DarnassusRep_Polestar") local st={{goals={{t="goto"},{t="fly",node=b}}}} for i=1,back do st[#st+1]={goals={{t="collect",quest=1}}} end GUIDE={id=GID,steps=st} ev.WAYPOINT_CHANGED[1]({kind="collect",stepIndex=back+1,goalIndex=1})
     local function go(m) local wc=m and function(_,qx,qy) local v=mes(qx,qy) if v==false then return false,nil,true end if v==nil then return nil end return v*1.05,v,{} end or nil
      local r=Nav.PlanRoute({c=c,wx=px,wy=py,wz=pz,map=pmap,faction=1,speed=13,known=KN,walkCost=wc,places={},target={c=tc,wx=wx,wy=wy,z=z,map=map,x=x,y=y},walkHooks=HK})
      if type(r)~="table" then return tostring(r) end local o={} for _,l in ipairs(r) do o[#o+1]=l.kind..":"..math.floor(l.seconds or 0) end return table.concat(o," > ") end
     return go(false),go(true) end''')
    L.execute('KN={}')
    for k in T:L.globals().KN[k]=True
    out=[]
    for _,gid,n,a,b,back,sv,where,q,o in J:
        c,p=w(o);L.globals().GID=gid;memo={};me=(c,T[a]['p']) if q is None else w(q)
        if me[0]!=c:continue
        def mes(x,y):
            k=min(T,key=lambda k:(T[k]['p'][0]-x)**2+(T[k]['p'][1]-y)**2 if T[k]['c']==c else 9e18)
            if math.dist(T[k]['p'][:2],(x,y))>30:
                if math.dist(me[1][:2],(x,y))<30:k='me'
                else:return None
            if k not in memo:memo[k]=walk(c,me[1] if k=='me' else T[k]['p'],p)
            return False if memo[k] is None else float(memo[k])
        u,v=plan(b,back,int(c),me[1][0],me[1][1],None,T[a]['map'] if q is None else q['map'],int(c),p[0],p[1],p[2] if len(p)>2 else None,o['map'],o['x'],o['y'],mes)
        foot=walk(c,me[1],p);foot=foot and foot/RIDE
        out.append((gid.split('/')[1],n,n+back,sv,where,u,v,foot and round(foot)))
    return out
if __name__=='__main__':
    Dd,part=sys.argv[1:3];F=json.load(open('flights.json'));SV=json.load(open('serve.json'));G=json.load(open('guides.json'));J=[];V={}
    from flights import w
    for g in G:
        fl=sorted((int(i),x) for i,x in F.get(g['id'],{}).items());at=[n for n,s in enumerate(g['steps'],1) if any(o['t']=='fly' for o in s['goals'])];assert len(at)==len(fl)
        for (i,x),n,e in zip(fl,at,at[1:]+[len(g['steps'])+1]):
            m=SV[g['id']][str(i)];V[g['id'],n]=m
            P=lambda s:next((o for o in g['steps'][s-1]['goals'] if o.get('x') is not None),None);prev=next((P(s) for s in range(n-1,0,-1) if P(s)),None)
            X=lambda s:added(g,g['steps'][s-1]);K=[s for s in range(n+1,e) if not X(s)];nb={s:r for r,s in enumerate(K,1)};K=[s for s in K if P(s)];seen=[]
            K=[s for s in K if nb[s]>m][:1] if part=='vide' else [s for s in K if nb[s]<=m]
            for s in K:
                c,p=w(P(s));late=s-n>8   # une position par groupe de 400 m, avant et après la limite de Flights.lua (8 étapes)
                if any(c==d and late==l and math.dist(p[:2],q[:2])<400 for d,q,l in seen):continue
                seen.append((c,p,late))
                for where,q in(('griffon',None),('avant',prev)):
                    if where=='griffon' or q:J.append((Dd,g['id'],n,x['a'],x['b'],s-n,nb[s]<=m,where,q,P(s)))
    if part=='logique':
        n,bad=logic(G,F,V);print('vols',n,'conditions fausses',len(bad));[print('  ',*b) for b in bad];sys.exit(bool(bad))
    B={}   # un lot par vol : les deux départs partagent leurs mesures de marche (flights.walk garde ses résultats)
    for j in J:B.setdefault((j[1],j[2]),[]).append(j)
    B=sorted(B.values(),key=lambda v:-len(v))
    if part!='vide':B=B[part=='utile2'::2]
    with Pool(int(sys.argv[3]) if len(sys.argv)>3 else 10) as W:R=[r for p in W.imap_unordered(job,[c for b in B for c in([b] if len(b)<13 else [b[i:i+12] for i in range(0,len(b),12)])]) for r in p]
    for wh in('griffon','avant'):
        Q=[r for r in R if r[4]==wh]
        if Q:print(part,'| départ',wh,'| cas',len(Q),'| sans vol avant mesure',sum('fly' not in r[5] for r in Q),'| après',sum('fly' not in r[6] for r in Q))
    for r in sorted(R):
        if 'fly' not in r[6] or 'fly' not in r[5]:print('  ',r)
