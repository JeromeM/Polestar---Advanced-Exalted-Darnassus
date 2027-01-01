# asm.py -> asm.json : par quête, buts complets et localisés (steps.json enrichi par pg.json), chapitre, conditions, prérequis
import json,collections,re,sys
import codex
J=lambda f:json.load(open(f))
Q={int(k):v for k,v in J('Q.json').items()};S={int(k):v for k,v in J('steps.json').items()}
F={int(k):v for k,v in J('frames.json').items()};tr=J('tr.json')
pg=collections.defaultdict(list)
for g in J('pg.json'):
    for s in g['steps']:
        for o in s['goals']:
            if o.get('quest') in Q:pg[o['quest']].append(o)
FULL=(4294967373,0,None)
RACE={1:'Human',4:'Dwarf',8:'NightElf',64:'Gnome',2**32:'Skyborne'}
CLS={1:'WARRIOR',2:'PALADIN',4:'HUNTER',8:'ROGUE',16:'PRIEST',64:'SHAMAN',128:'MAGE',256:'WARLOCK',1024:'DRUID'}
PROF={185:'Cooking',164:'Blacksmithing',356:'Fishing',171:'Alchemy',165:'Leatherworking',197:'Tailoring',202:'Engineering',333:'Enchanting',182:'Herbalism',186:'Mining',393:'Skinning',129:'First Aid'}
def races(m):return None if m in FULL or m&77==77 and m>>32 else [n for b,n in RACE.items() if m&b]
# exclusives réciproques accessibles à une même race : une seule gardée
PREF=[324,994,3763,3788,5090,5249,7670,99435]
drop={}
for i,d in Q.items():
    for e in d['ex'] or []:
        if e in Q and i in (Q[e]['ex'] or []) and races(d['race'])==races(Q[e]['race']) and i not in PREF:
            if e in PREF or (e<i and e not in drop):drop[i]=e
drop[7638]=7670
W=lambda g:g.get('x') is not None and g.get('map') in F
C=codex.get
def spots(kind,i):
    r=C('Npc' if kind=='npc' else 'Object',i) or {}
    return [s for s in (r.get('spawns') or []) if s.get('map') in F],r
def itemplace(it):
    r=C('Item',it) or {};b=None
    for s in sorted(r.get('sources') or [],key=lambda s:-(s.get('chance') or (99 if s['type'] in('object','vendor') else 0))):
        k='npc' if s.get('npc') else 'object' if s.get('object') else None
        if not k:continue
        sp,n=spots(k,s[k])
        if sp:return dict(map=sp[0]['map'],x=sp[0]['x'],y=sp[0]['y'],f=sp[0].get('f'),z=sp[0].get('z')),s,n
        if n.get('instance') and not b:
            e=(C('Instance',n['instance']) or {}).get('entrance')
            if e and e.get('map') in F:b=(dict(map=e['map'],x=e['x'],y=e['y'],f=e.get('f'),z=e.get('z')),s,n)
    return b
def at(m,x,y,f=None):return dict(map=m,x=x,y=y,f=f)
# positions posées à la main : (quête, but) ou objet
PLACE={(95262,'turnin'):at(1445,76.5,18.5),(95263,'accept'):at(1445,76.5,18.5)}
ITEMAT={6717:at(1439,40.6,73.7),12352:at(1428,25.58,21.61)}
# prérequis et étiquettes de Questie : complètent le Codex, qui en oublie
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):from q import get as QG,R as QR
def QP(i,k):
    v=QG(f'{i}-{k}') or [];return v if isinstance(v,list) else [v[x] for x in sorted(v)]
TAG={int(a):b for a,b in re.findall(r'\[(\d+)\] = \{\d+, l10n\("([^"]+)"\)',open(QR+'Questie/Database/Corrections/questTagInfoCorrections.lua',encoding='utf8').read())}
def origin(g):   # monstres et objets qui donnent le but
    if g['t']=='kill' and g.get('npc'):return [C('Npc',g['npc']) or {}]
    if g['t']!='collect' or not g.get('item'):return []
    S=(C('Item',g['item']) or {}).get('sources') or []
    return [C('Npc',s['npc']) or {} if s['type']=='drop' else C('Object',s['object']) or {} if s['type']=='object' else {} for s in S]
def inside(g):
    r=origin(g);return bool(r) and all(x.get('instance') and not x.get('spawns') for x in r)
def alite(g):
    r=origin(g);return bool(r) and all(x.get('elite') for x in r)
bad=[];out={};enn=collections.Counter()
KEEP={'t','map','x','y','z','f','spotsPacked','spots','spread','npc','npcName','object','objName','item','itemName','count','oi','title','quest','target','lvl','from','fromId','fromKind','fromNpcs','fromNpcsAt','fromAlso','fromAlsoId','fromMore','fromRank','fromFaction','objs','escort','startItem','startItemName','text','pre','preTitles','closedBy','minLevel','qlvl','direct','note','repeatable','npcFaction','logLine','gather','group','candidates','r','endNpcs','profName','profRank','profLine'}
for i,d in Q.items():
    if i in drop:continue
    c=d['cx'];gs=[dict(g) for g in S[i]['goals'] if g['t']!='note']
    def ends(t,k):
        e=c[k];q=d['st' if k=='start' else 'en'] or []
        if isinstance(q,dict):q=[q.get('1') or q.get(1),q.get('2') or q.get(2)]
        e={'npc':e.get('npc') or (q[0] if len(q)>0 else None) or [],'object':e.get('object') or (q[1] if len(q)>1 else None) or []}
        for kind,a,b in (('npc','npc','npcName'),('object','object','objName')):
            for n in e.get(kind) or []:
                sp,r=spots(kind,n)
                if not sp and (i,t) in PLACE:sp=[PLACE[i,t]];r=r if r.get("name") else {"name":"Perfumed Note"}
                if sp:return dict(t=t,quest=i,title=c['title'],**{a:n,b:r.get('name') or '?'},map=sp[0]['map'],x=sp[0]['x'],y=sp[0]['y'],f=sp[0].get('f'),z=sp[0].get('z'))
        return None
    if not gs:gs=[x for x in (ends('accept','start'),ends('turnin','end')) if x]
    for n,g in enumerate(gs):
        P=[p for p in pg[i] if p['t']==g['t'] and W(p) and (g['t'] in('accept','turnin') or p.get('oi')==g.get('oi'))]
        if g['t'] in('accept','turnin'):P=[p for p in P if p.get('npc')==g.get('npc') and p.get('object')==g.get('object')] or ([] if W(g) else P)
        if W(g):P=[p for p in P if F[p['map']]['c']==F[g['map']]['c'] and p['map']==g['map']]
        if P:
            p=max(P,key=lambda p:(p.get('note') in tr,'z' in p));m=dict(p)
            for k in ('pre','closedBy','count','direct'):
                if k in g:m[k]=g[k]
            gs[n]=g=m
        if not g.get('note') in tr:
            if g.get('note'):enn[g['note'][:60]]+=1
            for p in pg[i]:
                if p['t']==g['t'] and p.get('oi')==g.get('oi') and p.get('note') in tr:g['note']=p['note'];break
            else:g.pop('note',None)
    end=next((g for g in gs if g['t']=='turnin' and W(g)),None)
    for g in gs:   # objet vendu : viser le vendeur (Alliance ou neutre) du continent du but ou du rendu
        if g['t'] not in('collect','buy'):continue
        for s in (C('Item',g['item']) or {}).get('sources') or []:
            if s['type']!='vendor':continue
            sp,r=spots('npc',s['npc'])
            if not sp or r.get('faction')=='H':continue
            co={F[z['map']]['c'] for z in (g,end) if z and W(z)}
            if co and F[sp[0]['map']]['c'] not in co:continue
            for k in ('spots','spotsPacked','spread','z','f'):g.pop(k,None)
            g.update({k:sp[0][k] for k in('map','x','y','f','z') if sp[0].get(k) is not None});g['vend']=s['npc'];break
    acc=next((g for g in gs if g['t']=='accept'),None);trn=next((g for g in gs if g['t']=='turnin'),None)
    for g in gs:
        if W(g):continue
        pl=None
        if g['t']=='accept':
            for it in c['start'].get('item') or []:
                r=itemplace(it)
                if r:pl=r[0];g['startFrom']=[it,r[1]];break
            if not pl:
                e=ends('accept','start');pl=e and {k:e[k] for k in('map','x','y','f','z')}
        elif g['t']=='collect':
            r=itemplace(g['item'])
            src=(C('Item',g['item']) or {}).get('sources') or []
            if g['item'] in ITEMAT:pl=ITEMAT[g['item']]
            elif not any(s['type']in('craft','drop','object','vendor') for s in src):
                for s in src:
                    if s['type']=='quest' and Q.get(s['quest'],{}).get('st'):
                        st=(C('Quest',s['quest']) or {}).get('start') or {}
                        for kk in('npc','object'):
                            for n in st.get(kk) or []:
                                sp,_=spots(kk,n)
                                if sp and not pl:pl={k:sp[0].get(k) for k in('map','x','y','f','z')}
                if not pl:pl={k:trn.get(k) for k in('map','x','y','f','z')}
            ok=[s for s in (C('Item',g['item']) or {}).get('sources') or [] if s['type'] in('drop','object','vendor')]
            if pl:pass
            elif r and ok:pl=r[0]
            else:g['ah']=1
        if not pl and not g.get('ah'):
            o=next((x for x in gs if x.get('oi') and W(x)),None) or (acc if acc and W(acc) else None) or trn
            if o and W(o):pl={k:o.get(k) for k in('map','x','y','f','z')}
        if pl:g.update({k:v for k,v in pl.items() if v is not None});g['approx']=1
        elif not g.get('ah'):bad.append((i,g['t'],g.get('title')))
    gs=[{k:v for k,v in g.items() if k in KEEP|{'ah','vend','approx','startFrom'} and v is not None} for g in gs]
    for g in gs:   # étoffes des dons : hôtel des ventes, plutôt que des heures de chasse
        if g.get('item') in(2592,4306,4338,14047) and not g.get('quest'):
            for k in('map','x','y','z','f','spots','spotsPacked','spread','vend','approx'):g.pop(k,None)
            g['ah']=1
    for g in gs:
        for k in('spots','spotsPacked'):
            if g.get('approx'):g.pop(k,None);g.pop('spread',None)
    o=out[i]=dict(id=i,rep=d['rep'],title=c['title'],kind=c['kind'],goals=gs,pre=sorted({*(c.get('pre') or []),*(p for p in QP(i,12) if p>0)}),any=[p for p in QP(i,13) if p in Q and p not in drop] or list(c.get('preAny') or []),closed=list(c.get('closedBy') or []),how=c.get('how'))
    r=races(d['race'] or c.get('races'));cl=[CLS[b] for b in CLS if (c.get('classes') or d['cls'] or 0)&b]
    if r or cl:o['only']={**({'races':r} if r else {}),**({'classes':cl} if cl else {})}
    if c.get('skill'):o['when']=[dict(k='skill',name=PROF[c['skill']],n=c.get('skillRank') or 1,skillLine=c['skill'])]
    if c.get('acceptRep'):o['repneed']=[c['repFaction'],c['repStanding']]
    acq=next((g for g in gs if g['t']=='accept'),None)   # prérequis que le Codex ignore : indiqués à Polestar (pre : un des, preAll : tous)
    if acq:
        if set(QP(i,13))-set(c.get('preAny') or []) and o['any']:acq['pre']=list(o['any'])
        if len([p for p in QP(i,12) if p>0])>len(c.get('pre') or []):acq['preAll']=[p for p in o['pre'] if p in Q and p not in drop]
    o['repeat']=bool(c.get('repeatable') or d['spec']&1)
    if c['kind']=='class' and not cl:o['kind']='solo'
    if o['kind'] not in('dungeon','raid','pvp','repeatable'):   # le Codex laisse en « solo » des quêtes de donjon ou d'élite
        if TAG.get(i) in('Dungeon','Raid') or any(inside(g) for g in gs):o['kind']='raid' if TAG.get(i)=='Raid' else 'dungeon'
        elif TAG.get(i)=='Elite' or any(alite(g) for g in gs):o['kind']='group-elite'
for i,o in out.items():
    o['pre']=[p for p in o['pre'] if p in out];o['any']=[p for p in o['any'] if p in out]
    k=o['kind'];o['ch']='donjon' if k in('dungeon','raid') else 'pvp' if k=='pvp' else 'rep' if o['repeat'] else 'main'
    if o['kind']=='repeatable':o['ch']='rep'
    if any(g.get('map')==1459 for g in o['goals']):o['ch']='pvp'
ch=1
while ch:   # un successeur ne peut pas précéder son prérequis d'un chapitre plus tardif
    ch=0
    for o in out.values():
        for p in o['pre']+([] if any(out[x]['ch']=='main' for x in o['any']) else o['any']):
            a,b=out[p]['ch'],o['ch']
            if b=='main' and a in('donjon','pvp') or b=='donjon' and a=='pvp':o['ch']=a;ch=1
            if b=='main' and a=='rep':out[p]['ch']='main';ch=1
# Quêtes chronométrées (secondes ; LimitTime de CMaNGOS classic-db, 1395 = durée de la caisse) et escortes : elles démarrent dès la prise. Polestar lit `limit` et `escort`
# sur la prise (avertit, ne prend jamais en avance, presse le rendu) ; `tie` = nombre de buts à garder collés dans l'itinéraire (repair.py, contrôlé par check.py).
LIMIT={212:1800,647:900,938:540,1395:3600,2969:360,3522:300,3843:3600,5321:1500}
for i,o in out.items():
    g=o['goals'];c=next((k for k,x in enumerate(g) if x['t']=='complete'),None)
    if g[0]['t']!='accept':continue
    if i in LIMIT:
        g[0]['limit']=LIMIT[i]
        if i!=1395:o['tie']=3 if i==5321 else c+1 if c is not None else len(g)   # 1395 : une heure, deux arrêts sur la même route sont permis (check.py) ; 5321 : l'escorte finit chez le PNJ du rendu
    if i==4322 or any(x.get('escort') for x in g):
        g[0]['escort']=True
        if c is not None:o['tie']=max(o.get('tie',0),c+1)
for q in(3785,3791):   # fibres d'aurore : elles poussent n'importe où ; but placé chez le PNJ du rendu, pas au point d'un enregistrement (Carmines)
    c,r=out[q]['goals'][1:3];assert c['item']==11040 and r['t']=='turnin'
    for k in('f','note','z'):c.pop(k,None)
    c.update({k:r[k] for k in('map','x','y','z') if k in r})
json.dump(out,open('asm.json','w'),ensure_ascii=False)
print('gardées',len(out),'écartées',drop,'chap',collections.Counter(o['ch'] for o in out.values()),'rep',{k:sum(o['rep'] for o in out.values() if o['ch']==k) for k in('main','donjon','pvp','rep')})
print('bad',bad);print('ah',[(i,g['itemName']) for i,o in out.items() for g in o['goals'] if g.get('ah')])
print('notes en perdues',sum(enn.values()),enn.most_common(5));print('notes fr',sum('note' in g for o in out.values() for g in o['goals']))
print('manque A/T',[(i,[g['t'] for g in o['goals']]) for i,o in out.items() if not o['goals'] or o['goals'][-1]['t']!='turnin' or (o['goals'][0]['t']!='accept' and not o['goals'][-1].get('direct'))])
print('rep',[(i,o['title']) for i,o in out.items() if o['ch']=='rep']);print('approx',sum(1 for o in out.values() for g in o['goals'] if g.get('approx')))
