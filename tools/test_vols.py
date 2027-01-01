# test_vols.py <dossier addon> : chaque vol des guides, joué par le vrai PlanRoute avec Flights.lua, joueur au griffon de départ et étape suivante active,
# avant puis après la mesure des marches. Un vol perdu après la mesure = retour à pied et traits droits sur la minimap (bug d'Astranaar).
import sys,json,math,re
from multiprocessing import Pool
def job(J):
    src=open('test_vol.py').read().split('plan=L.eval')[0];g={'sys':sys,'__name__':'x'};sys.argv=['x',J[0][0]];exec(src,g);L=g['L']
    from flights import T,w,walk
    L.execute('''Nav.travel.WalkCostHook=function(f) HK[#HK+1]=f end Nav.travel.Replan=function() end''')
    plan=L.eval('''function(a,b,tc,wx,wy,z,map,x,y,mes) Polestar.Compat.GetPlayerWorldPosition=function() return tc,a_x,a_y end
     local A=Nav.GetTaxiNode(a) a_x,a_y=A.wx,A.wy Polestar.Compat.GetPlayerWorldPosition=function() return A.c,A.wx,A.wy end
     HK={} ev={} loadstring(FL,"Flights")("DarnassusRep_Polestar") GUIDE={id=GID,steps={{goals={{t="goto"},{t="fly",node=b}}},{goals={{t="collect",quest=1}}}}} ev.WAYPOINT_CHANGED[1]({kind="collect",stepIndex=2,goalIndex=1})
     local function go(measured) local wc=measured and function(c,px,py) local v=mes(px,py) if v==false then return false,nil,true end if v==nil then return nil end return v*1.05,v,{} end or nil
      local r=Nav.PlanRoute({c=A.c,wx=A.wx,wy=A.wy,map=A.map,faction=1,speed=13,known=KN,walkCost=wc,places={},target={c=tc,wx=wx,wy=wy,z=z,map=map,x=x,y=y},walkHooks=HK})
      if type(r)~="table" then return tostring(r) end local o={} for _,l in ipairs(r) do o[#o+1]=l.kind..":"..math.floor(l.seconds or 0) end return table.concat(o," > ") end
     return go(false),go(true) end''')
    KN=L.eval('function() KN={} return KN end')()
    for k in T:KN[k]=True
    out=[]
    for _,gid,n,a,b,o in J:
        c,p=w(o);L.globals().GID=gid;memo={}
        def mes(x,y):
            k=min(T,key=lambda k:(T[k]['p'][0]-x)**2+(T[k]['p'][1]-y)**2 if T[k]['c']==c else 9e18)
            if math.dist(T[k]['p'][:2],(x,y))>30:return None
            if k not in memo:memo[k]=walk(c,T[k]['p'],p)
            return False if memo[k] is None else float(memo[k])
        u,v=plan(a,b,int(c),p[0],p[1],p[2] if len(p)>2 else None,o['map'],o['x'],o['y'],mes)
        out.append((gid.split('/')[1],n,T[a]['name'].split(',')[0],T[b]['name'].split(',')[0],o.get('npcName') or o.get('itemName') or o.get('title') or o['t'],o['map'],u,v))
    return out
if __name__=='__main__':
    D=sys.argv[1];F=json.load(open('flights.json'));J=[]
    for g in json.load(open('guides.json')):
        v={x['b']:x for x in F.get(g['id'],{}).values()};fl=sorted((int(i),x) for i,x in F.get(g['id'],{}).items())
        k=0
        for n,s in enumerate(g['steps'],1):
            f=next((o for o in s['goals'] if o['t']=='fly'),None)
            if f:
                x=fl[k][1];k+=1;assert x['b']==f['node'],(g['id'],n)
                J.append((D,g['id'],n,x['a'],x['b'],next(o for z in g['steps'][n:] for o in z['goals'] if o.get('x') is not None)))
    with Pool(10) as W:R=[r for p in W.imap(job,[J[i::10] for i in range(10)]) for r in p]
    bad=[r for r in R if 'fly' not in r[7]]
    print('vols testés',len(R),'perdus avant mesure',sum('fly' not in r[6] for r in R),'perdus après mesure',len(bad))
    for r in sorted(bad):print('  ',r)
