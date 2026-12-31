import re,json,collections
from lupa import lua51
R=__import__('os').environ.get('WOW_ADDONS','/mnt/d/Games/World of Warcraft/_forever_/Interface/AddOns').rstrip('/')+'/'
def topy(v):
    if lua51.lua_type(v)!='table':return v
    d={k:topy(x) for k,x in v.items()}
    n=len(d)
    if n and all(isinstance(k,int) for k in d) and set(d)==set(range(1,n+1)):return [d[i] for i in range(1,n+1)]
    return d
def load(path):
    L=lua51.LuaRuntime(unpack_returned_tuples=True,encoding='utf-8')
    out=[]
    L.globals().cb=lambda d:out.append(topy(d))
    L.execute('''Polestar=setmetatable({RegisterGuide=function(d) if d.stepsSrc then d.steps=loadstring(d.stepsSrc)(); d.stepsSrc=nil end cb(d) end,IsPlayerFaction=function() return true end,IsPlayerRace=function() return true end},{__index=function() return function() end end})''')
    src=open(path,encoding='utf-8').read()
    fn=L.eval('loadstring')(src)
    if isinstance(fn,tuple):print(fn[1]);return out
    fn('Polestar_X')
    return out
if __name__=='__main__':
    g=load(R+'Polestar_Guides_Alliance/Guides.lua')+load(R+'Polestar_Guides/Guides.lua')
    json.dump(g,open('pg.json','w'))
    print(len(g),sum(len(x['steps']) for x in g))
