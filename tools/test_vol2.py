# test_vol2.py <dossier addon> : vrai PlanRoute + marches mesurées par le vrai moteur (ce qui arrive après 3-5 s), au griffon d'Astranaar
import sys,re
src=open('test_vol.py').read().split('plan=L.eval')[0];exec(src)
from walk import yards
import json
b=json.load(open('frames.json'))['1442'];PIC=(2681.1,1461.7,232.9);AST=(2827.3,-289.2,107.2)
G=json.load(open('guides.json'));o=next(g for g in G if g['id'].endswith('quetes-05'))['steps'][2]['goals'][0]
sp=[dict(zip('x y z r n alt lvl'.split(),s.split(',')+['']*7)) for s in o['spotsPacked'].split(';')]
print('points principaux du guide installé :',[(s['x'],s['y'],s['z']) for s in sp if not s['alt']])
L.execute('''HK={} Nav.travel.WalkCostHook=function(f) HK[#HK+1]=f end Nav.travel.Replan=function() end ev={} loadstring(FL,"Flights")("DarnassusRep_Polestar")
GUIDE={id="darnassus-exalte/quetes-05",steps={{goals={{t="goto"},{t="fly",node=33}}},{goals={{t="turnin",quest=1}}},{goals={{t="collect",quest=1134}}}}} ev.WAYPOINT_CHANGED[1]({kind="collect",stepIndex=3,goalIndex=1})''')
L.globals().mes=lambda wx,wy:MES(wx,wy)
plan=L.eval('''function(wx,wy,z,x,y,hooks,measured) local a=Nav.GetTaxiNode(28)
 local wc=measured and function(c,px,py,start,pz) local v,d=mes(px,py) if v==false then return false,nil,true end return v,d,{} end or nil
 local r=Nav.PlanRoute({c=1,wx=a.wx,wy=a.wy,map=a.map,faction=1,speed=13,known={[28]=true,[33]=true,[26]=true},walkCost=wc,places={},target={c=1,wx=wx,wy=wy,z=z,map=1442,x=x,y=y},walkHooks=hooks or {}})
 if type(r)~="table" then return tostring(r) end local o={} for _,l in ipairs(r) do o[#o+1]=l.kind..":"..math.floor(l.seconds or 0) end return table.concat(o," > ") end''')
for x,y,z in((49,40.3,146.2),(50.6,44.2,149.7)):
    t=(b['top']+(b['bottom']-b['top'])*y/100,b['left']+(b['right']-b['left'])*x/100,z);memo={}
    def MES(wx,wy):
        n=min((AST,PIC),key=lambda p:(p[0]-wx)**2+(p[1]-wy)**2)
        if (n[0]-wx)**2+(n[1]-wy)**2>900:return None,None
        if n not in memo:
            r=yards(1,n,t);memo[n]=(float(r[1]),float(r[0])) if isinstance(r[0],(int,float)) else (False,None)
        return memo[n]
    for nm,h in(('sans règle',None),('avec règle',L.globals().HK)):
        print((x,y),nm,'| estimation :',plan(*t,x,y,h,False),'| après mesure :',plan(*t,x,y,h,True))
