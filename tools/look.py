import json,re,sys,codex
from codex import L,R,C,topy
frames={}
for f in ('Polestar_Guides/MapFrames.lua','Polestar_Codex/Meta.lua','Polestar_QuestDB/MapFrames.lua'):
    t=open(R+f,encoding='utf8').read()
    for m in re.finditer(r'\[(\d+)\] = \{([^}]*)\}',t):
        d={k:float(v) for k,v in re.findall(r'(\w+) ?= ?(-?[\d.]+)',m[2])}
        if 'left' in d:frames[int(m[1])]=d
def solve(m,c,p,q):
    a=(q[0]-p[0])/(q[3]-p[3]);b=(q[1]-p[1])/(q[2]-p[2]);t=p[0]-a*p[3];l=p[1]-b*p[2]
    frames[m]=dict(c=c,top=t,bottom=t+100*a,left=l,right=l+100*b)
# wx,wy,x,y : points de vol de Nav/TravelData.lua (cartes absentes de MapFrames)
solve(2482,1.0,(5283.2,-3306.7,68.64,44.11),(4393.5,-2836.4,55.1,82.55))
solve(2548,0.0,(-7923.7,-4783,59.61,45.06),(-8232.3,-5800.8,80.6,54.61))
json.dump(frames,open('frames.json','w'))
def m2w(m,x,y,f=None):
    b=frames.get(m)
    if not b or x is None:return None
    return int(b['c']),b['top']+(b['bottom']-b['top'])*y/100,b['left']+(b['right']-b['left'])*x/100
L.globals().m2w=lambda m,x,y,f=None:m2w(m,x,y,f)
L.execute('''
wipe=function(t) for k in pairs(t) do t[k]=nil end return t end
GetTime=function() return 0 end
tinsert=table.insert
ns.Lookup={} ns.Hooks=setmetatable({},{__index=function() return function() end end}) rawset(ns,'QuestDB',false) ns.Guides={} ns.Engine={} rawset(ns,'UI',false) ns.Nav={}
local C=ns.Compat
rawset(C,"MapToWorld",function(m,x,y,f) return m2w(m,x,y,f) end)
rawset(C,"GetPlayerInfo",function() return {level=60,class="HUNTER",race="Dwarf",faction="Alliance"} end)
rawset(C,"GetPlayerFaction",function() return "Alliance" end)
rawset(C,"IsQuestCompleted",function() return false end)
rawset(C,"IsOnQuest",function() return false end)
rawset(C,"GetItemCount",function() return 0 end)
rawset(C,"GetSkillRank",function() return 300 end)
rawset(C,"Placeholder",function(x) return nil end)
ns.Quoted=function(s) return s end
ns.Get=function() return true end
ns.PlayerPoint=function() return nil end
local function d(a,b) local c1,x1,y1=m2w(a.map,a.x,a.y) local c2,x2,y2=m2w(b.map,b.x,b.y)
 if not c1 or not c2 then return a.map==b.map and 10 or 3600 end if c1~=c2 then return 3600 end return ((x1-x2)^2+(y1-y2)^2)^.5/7 end
ns.DirectTravelCost=d ns.TravelCost=d
ns.Dungeons=nil rawset(ns,"Dungeons",false)
Polestar.Codex=ns.Codex
setmetatable(ns.Names,{__index=function() return function() end end})
''')
for f in ('Sources','Guide'):
    fn=L.eval('loadstring')(open(R+f'Polestar/Lookup/{f}.lua',encoding='utf8').read())
    if isinstance(fn,tuple):sys.exit(fn[1])
    fn('Polestar',L.globals().ns)
run=L.eval('''function(id)
 local C=ns.Codex local q=C.Quest(id) if not q then return nil,"noq" end
 local function inside(kind,i) local r=kind=="npc" and C.Npc(i) or kind=="object" and C.Object(i) if not r or not r.instance then return nil end
  local n=C.Instance(r.instance) local e=n and n.entrance if not (e and e.map) then return nil end
  return {map=e.map,x=e.x,y=e.y,f=e.f,z=e.z,name=n.name} end
 local ok,s,e=pcall(ns.Lookup.QuestStep,q,nil,{inside=inside,entrances=true,direct=true}) if not ok then return nil,s end return s,e end''')
Q=json.load(open('Q.json'));out={};err={}
for i in Q:
    s,*e=(lambda r:r if isinstance(r,tuple) else (r,))(run(int(i)))
    if s is None:err[i]=str(e)[:160]
    else:out[i]=topy(s)
json.dump(out,open('steps.json','w'))
import collections
print(len(out),'err',collections.Counter(err.values()).most_common(5),list(err)[:20])
noloc=collections.Counter();ex=collections.defaultdict(list);unk=collections.Counter()
for i,s in out.items():
    for g in s['goals']:
        if g.get('x') is None:noloc[g['t']]+=1;ex[g['t']].append((i,g.get('itemName') or g.get('target') or g.get('text')))
        elif g['map'] not in frames:unk[g['map']]+=1
print(noloc,{k:v[:6] for k,v in ex.items()},unk)
print(json.dumps(out['1073'])[:900])
