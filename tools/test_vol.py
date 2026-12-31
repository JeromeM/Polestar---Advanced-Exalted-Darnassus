# test_vol.py <dossier addon> : vrai Nav.PlanRoute, au griffon d'Astranaar vers le Pic, sans puis avec Flights.lua
import sys
from lupa import lua51
from pg import R
L=lua51.LuaRuntime(unpack_returned_tuples=True,encoding='latin-1')
L.execute('''local S S=setmetatable({},{__index=function() return function() end end})
stub=function() return setmetatable({},{__index=function(t,k) return function() end end}) end
wipe=function(t) for k in pairs(t) do t[k]=nil end return t end tinsert=table.insert GetTime=function() return 0 end debugprofilestop=function() return 0 end CreateFrame=function() return stub() end
strsplit=function() end format=string.format ev={} NM=setmetatable({},{__index=function() return function() end end})
Nav={Transit={timetable={},Timetable={}}} Polestar=setmetatable({Nav=Nav,L=setmetatable({},{__index=function(_,k) return k end}),RegisterDefaults=function() end,RegisterEvent=function() end,On=function(m,f) ev[m]=ev[m] or {} table.insert(ev[m],f) end,Get=function() return true end,
Compat=setmetatable({GetPlayerWorldPosition=function() return 1,2827.3,-289.2 end,GetPlayerFaction=function() return "Alliance" end},{__index=function() return function() end end}),RegisterCommand=function() end,After=function() end,Print=function() end,Debug=function() end,Fire=function() end,Engine={GetGuide=function() return GUIDE end}},{__index=function(t,k) if k=="Names" then return NM end if type(k)=="string" and k:match("^%u%l+%u") then return function() end end return nil end})
Nav.RegisterModule=function() end''')
ld=L.eval('function(s,n) local f,e=loadstring(s,"@"..n) if not f then error(e) end return f("Polestar",Polestar) end')
rd=lambda p:open(p,encoding='latin-1').read()
ld(rd(R+'Polestar/Nav/Travel.lua'),'Travel');D=rd(R+'Polestar/Nav/TravelData.lua').split('\n')
try:ld('\n'.join(D),'Data')
except Exception as e:
    # horaires des bateaux inutiles ici : on coupe avant la ligne fautive
    n=549
    while True:
        try:ld('\n'.join(D[:n]),'Data');break
        except Exception:
            n-=1
            if n<500:raise
L.globals().FL=rd(sys.argv[1]+'/Flights.lua')
plan=L.eval('''function(hooks) local a,b=Nav.GetTaxiNode(28),Nav.GetTaxiNode(33) if not a then return "pas de noeud" end
 local r=Nav.PlanRoute({c=1,wx=a.wx,wy=a.wy,map=a.map,faction=1,speed=SPEED,known={[28]=true,[33]=true,[26]=true},target={c=1,wx=1604.4,wy=853,map=1442,x=49,y=40.3},walkHooks=hooks or {}})
 if type(r)~="table" then return tostring(r) end local o={} for _,l in ipairs(r) do o[#o+1]=l.kind..":"..tostring(l.seconds) end return table.concat(o," > ") end''')
for v in(7,11.2,13,14):
    L.globals().SPEED=v;print('vitesse',v,'sans :',plan(None),end=' | ')
    L.execute('''HK={} local real=Nav.travel.WalkCostHook Nav.travel.WalkCostHook=function(f) HK[#HK+1]=f end Nav.travel.Replan=function() N=(N or 0)+1 end ev={} loadstring(FL,"Flights")("DarnassusRep_Polestar")
    GUIDE={id="darnassus-exalte/quetes-05",steps={{goals={{t="goto"},{t="fly",node=33}}},{goals={{t="turnin",quest=1}}},{goals={{t="collect",quest=1134}}}}} ev.WAYPOINT_CHANGED[1]({kind="collect",stepIndex=3,goalIndex=1})''')
    print('avec :',plan(L.globals().HK),'| règles',L.eval('#HK'))
