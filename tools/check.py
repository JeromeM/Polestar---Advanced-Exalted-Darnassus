# check.py <dossier addon> : vrai Guides.Validate + contrôle indépendant (prérequis, journal, flèche, jetons)
import sys,json,re,glob,collections
from lupa import lua51
from pg import R,topy
D=sys.argv[1]
L=lua51.LuaRuntime(unpack_returned_tuples=True,encoding='utf-8')
L.execute('''local function any() return setmetatable({},{__index=function(t,k) return function() end end}) end
stub=any() ns=setmetatable({L=setmetatable({},{__index=function(_,k) return k end}),Compat=any(),Names=any(),RegisterDefaults=function() end,On=function() end,RegisterEvent=function() end},{__index=function() return function() end end}) Polestar=setmetatable({},{__index=function() return function() end end}) strsplit=function() end wipe=function(t) for k in pairs(t) do t[k]=nil end return t end tinsert=table.insert CreateFrame=function() return any() end''')
fn=L.eval('loadstring')(open(R+'Polestar/Core/Guides.lua',encoding='utf8').read())
if isinstance(fn,tuple):sys.exit(fn[1])
try:fn('Polestar',L.globals().ns)
except Exception as e:print('chargement partiel',str(e)[:200])
V=L.globals().ns.Guides.Validate;G=[];packs=[]
L.globals().Polestar.RegisterPack=lambda m:packs.append(topy(m))
def reg(d):
    e=V(d);G.append(topy(d));
    if e:print('REFUS',d['id'],e)
L.globals().Polestar.RegisterGuide=reg
fs=[l.strip() for l in open(D+'/DarnassusRep_Polestar.toc',encoding='utf8') if l.strip().endswith('.lua') and l.strip() not in('Flights.lua','Planting.lua') and not l.startswith('Locales')]
for f in fs:
    r=L.eval('loadstring')(open(f'{D}/{f}',encoding='utf8').read())
    if isinstance(r,tuple):sys.exit((f,r[1]))
    r('DarnassusRep_Polestar')
A={int(k):v for k,v in json.load(open('asm.json')).items()}
print('packs',packs,'guides',len(G),'étapes',sum(len(g['steps']) for g in G))
ids={g['id'] for g in G};print('next cassés',[g['id'] for g in G if g.get('next') and g['next'] not in ids])
done=set();held=set();mx=0;bad=[];noxy=[];last=None;cross=0;ac=set();F=json.load(open('frames.json'));miss=set();lens=[]
for g in G:
    rp=g['id'].endswith('repetables')
    for n,s in enumerate(g['steps']):
        lens.append(len(s.get('note','')))
        for t in re.findall(r'\{(\w+:\d+)\}',s.get('note','')+s.get('title','')):
            if t not in g['names']:miss.add(t)
        if s.get('along') or any(p['k']=='complete' and not p.get('neg') for p in s.get('when') or []):continue   # rappel « en chemin », rendu anticipé facultatif
        for o in s['goals']:
            if o.get('x') is None and not o.get('candidates'):noxy.append((g['id'],n+1,o['t']))
            if o.get('map') and not rp:
                c=F[str(o['map'])]['c'];cross+=last is not None and c!=last and 'quetes' in g['id'];last=c
            q=o.get('quest')
            if rp or q not in A:continue
            if q not in ac and q not in done and (o['t']=='accept' or o['t']=='turnin' or o['t'] not in('accept',)):
                a=A[q];p=[x for x in a['pre'] if x not in done]
                if p or a['any'] and not any(x in done for x in a['any']):bad.append((q,p))
                if o['t']!='accept' and any(z['t']=='accept' for z in a['goals']):bad.append((q,'sans prise'))
                ac.add(q);held.add(q);mx=max(mx,len(held))
            if o['t']=='turnin':done.add(q);held.discard(q)
rq={q for q,a in A.items() if a['ch']!='rep'}
print('non rendues',rq-done,'encore en cours',held,'ordre fautif',bad[:10],len(bad));print('journal max',mx,'traversées (quêtes)',cross)
print('sans flèche',noxy[:10],len(noxy),'jetons sans nom',sorted(miss)[:10],len(miss),'note max',max(lens))

# quêtes chronométrées et escortes (asm.py : tie, limit) : buts collés, dans l'ordre ; 1395 (une heure) : trois buts au plus entre prise et rendu
TIE={q:a['tie'] for q,a in A.items() if a.get('tie')};bt=[];seq=[]
for g in G:
    seq+=[(o.get('quest'),o['t'],o.get('limit'),o.get('escort')) for s in g['steps'] if not s.get('along') for o in s['goals'] if o['t'] not in('goto','fly','task') and o.get('quest')]
at={};[at.setdefault(x[0],[]).append(n) for n,x in enumerate(seq)]
for q,k in TIE.items():
    p=at[q][:k]
    if p!=list(range(p[0],p[0]+k)):bt.append((q,A[q]['title'],p))
    if A[q]['goals'][0].get('limit') and not seq[p[0]][2] or A[q]['goals'][0].get('escort') and not seq[p[0]][3]:bt.append((q,'limit/escort absent'))
if at[1395][1]-at[1395][0]>4:bt.append((1395,at[1395]))
print('chronos et escortes',len(TIE)+1,'séparés',bt)
import early
L=[z for c in('main','donjon','pvp') for z in early.find(json.load(open(f'route_{c}.json')))]
print('quêtes repoussées sans raison',[(k,q,A[q]['title']) for k,q,*_ in L])
