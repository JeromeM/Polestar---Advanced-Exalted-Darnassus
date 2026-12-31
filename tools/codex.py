import json,re,sys
from lupa import lua51
from pg import R,topy
L=lua51.LuaRuntime(unpack_returned_tuples=True,encoding='utf-8')
L.execute('''
stub=setmetatable({},{__index=function(t,k) return function() end end})
ns=setmetatable({Compat=setmetatable({Readable=function(x) return x end},{__index=function() return function() end end}),
 Names={Cached=function() return nil end,Get=function() return nil end,Localised=function() return false end,Language=function() return "enUS" end},
 Data={Pack=function() return "loaded" end},L=setmetatable({},{__index=function(_,k) return k end}),
 RegisterDefaults=function() end,RegisterEvent=function() end,Fire=function() end,On=function() end,Debug=function() end},{__index=function() return function() end end})
Polestar=setmetatable({},{__index=function() return function() end end})
strsplit=function() end
''')
f=L.eval('loadstring')(open(R+'Polestar/Lookup/Codex.lua',encoding='utf8').read())
if isinstance(f,tuple):sys.exit(f[1])
f('Polestar',L.globals().ns)
C=L.globals().ns.Codex
L.globals().Polestar.Codex=C
import glob
for p in ['Meta']+[x.split('/')[-1][:-4] for x in sorted(glob.glob(R+'Polestar_Codex/*.lua')) if 'Meta' not in x and 'Dungeons' not in x]:
    f=L.eval('loadstring')(open(R+f'Polestar_Codex/{p}.lua',encoding='utf8').read())
    if isinstance(f,tuple):print(p,f[1]);continue
    try:f('Polestar_Codex')
    except Exception as e:print(p,str(e)[:200])
def get(fn,i):
    try:v=C[fn](i)
    except Exception as e:return {'err':str(e)[:200]}
    return topy(v) if v is not None and v is not False else None
if __name__=='__main__':
    for q in (1073,1074,1581,5102,3803,7492,86758):print(q,json.dumps(get('Quest',q),ensure_ascii=False)[:1800])
    for i in (2455,2458,11040,2592,12207):print(i,json.dumps(get('Item',i),ensure_ascii=False)[:1500])
    print(json.dumps(get('Npc',4081))[:500]); print(get('Spell',2331)); print(sorted(k for k,v in C.items()))
