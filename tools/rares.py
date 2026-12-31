# rares.json : buts dépendant d'un rare (rang Questie 2/4 ou liste Polestar) ou d'un monstre unique (1 à 3 points)
import re,base64,json,codex,functools
from q import R,dec
raw={}
for l in open(R+'QuestieDB/QuestieDB_Forever.toc',encoding='utf8'):
    m=re.match(r'## X-N[Pp][Cc]-(\d+)-S: (.*)',l)
    if m:raw[int(m[1])]=m[2].strip()
rl={int(x) for x in re.findall(r'\\n(\d+)\\t',open(R+'Polestar_Codex/Rares1.lua',encoding='utf8').read())}
def rank(i):
    try:
        v=dec(base64.b64decode(raw[i]))[0];return (v.get(6) if isinstance(v,dict) else v[5]) or 0
    except Exception:return 0
N=functools.lru_cache(None)(lambda i:codex.get('Npc',i) or {})
def rare(i):return bool(N(i).get('rare') or i in rl or rank(i) in(2,4))
if __name__=='__main__':
    A=json.load(open('asm.json'));out={'rare':[],'unique':[]};allr=set()
    for q,o in A.items():
        for k,g in enumerate(o['goals']):
            it=g['startFrom'][0] if g.get('startFrom') else g.get('item') if g['t']=='collect' else None
            if it:
                S=(codex.get('Item',it) or {}).get('sources') or []
                if any(s['type'] in('object','vendor','craft','world','container') for s in S):
                    if not any(s['type']=='drop' and rare(s['npc']) for s in S):continue
                    kind='mix'
                else:kind=''
                n=[s['npc'] for s in S if s['type']=='drop']
            elif g['t']=='kill' and g.get('npc'):n=[g['npc']];kind=''
            else:continue
            if not n:continue
            allr|={i for i in n if rare(i)}
            row=[int(q),k,g['t'],it,n[:4],kind]
            if not kind and all(map(rare,n)):out['rare'].append(row)
            elif not kind and all((N(i).get('spawnCount') or 99)<=3 for i in n) and o['ch']=='main':out['unique'].append(row)
    json.dump({**out,'ids':sorted(allr|{i for i in rl})},open('rares.json','w'))
    print('liste polestar',len(rl),'RARE');[print(r,A[str(r[0])]['title'],A[str(r[0])]['ch'],[(N(i).get('name'),rank(i),N(i).get('spawnCount')) for i in r[4]]) for r in out['rare']]
    print('UNIQUE',len(out['unique']));print([(r[0],N(r[4][0]).get('name'),N(r[4][0]).get('spawnCount'),rank(r[4][0])) for r in out['unique']])
