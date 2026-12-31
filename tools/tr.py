# tr.json : anglais -> français (Polestar_frFR) ; rec.json : sort -> composants (guides de métiers) ; ev.json : quêtes d'événement
import json,re,glob
from lupa import lua51
from pg import R,topy
from q import get,ids
src=open(R+'Polestar_frFR/Texts.lua',encoding='utf8').read()
L=lua51.LuaRuntime(unpack_returned_tuples=True,encoding='utf-8')
got=[]
L.globals().cb=lambda *a:got.extend(topy(x) for x in a if lua51.lua_type(x)=='table')
L.execute("Polestar=setmetatable({},{__index=function(_,k) return function(...) cb(...) end end}) ns=Polestar")
body=re.sub(r'\n(Polestar\S*\([^\n]*)\s*$','',src)
fn=L.eval('loadstring')(body+'\ncb(t)' if 'return t' not in body[-40:] else body)
r=fn('Polestar_frFR',L.globals().ns) if not isinstance(fn,tuple) else print(fn[1][:200])
tr={}
def walk(d):
    if callable(d):d=topy(d())
    if isinstance(d,dict):
        for k,v in d.items():
            if isinstance(k,str) and isinstance(v,str):tr[k]=v
            else:walk(v)
    elif isinstance(d,list):[walk(x) for x in d]
[walk(x) for x in got]
json.dump(tr,open('tr.json','w'),ensure_ascii=False)
rec={}
for g in json.load(open('pg.json')):
    for s in g['steps']:
        for o in s['goals']:
            if o['t']=='craft':rec[o['spell']]=dict(item=o.get('item'),re=[(x['item'],x.get('count',1)) for x in o['reagents']],sk=o['skillLine'])
json.dump(rec,open('rec.json','w'))
print('tr',len(tr),list(tr.items())[1500:1502],'rec',len(rec))
