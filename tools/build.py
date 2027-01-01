# build.py : route.json + asm.json -> addon DarnassusRep_Polestar (anglais) + un addon de textes par langue (i18n.py), dossier donné en argument
import json,re,sys,os,math,collections
import codex,i18n
J=lambda f:json.load(open(f))
A={int(k):v for k,v in J('asm.json').items()};R={c:J(f'route_{c}.json') for c in('main','donjon','pvp')};F={int(k):v for k,v in J('frames.json').items()}
rec=J('rec.json');PG=J('pg.json');IQ=J('Q.json')
PAIR=r'\["((?:[^"\\]|\\.)*)"\] = "((?:[^"\\]|\\.)+)"';UE=lambda x:re.sub(r'\\(.)',lambda m:'\n' if m[1]=='n' else m[1],x)
def pairs(f,p=''):return {UE(a):UE(b) for a,b in re.findall(p+PAIR,open(codex.R+f,encoding='utf8').read())}
LOCS=i18n.LANGS[1:];LOC='enUS'
TX={l:pairs(f'Polestar_{l}/Texts.lua') for l in LOCS};IF={l:pairs(f'Polestar_{l}/Interface.lua','L') for l in LOCS};MISS=collections.defaultdict(set)
def M(k,*a):return i18n.fmt(k,LOC,*a)
def X(t):   # texte de Polestar dans la langue courante, sinon l'anglais
    if LOC=='enUS' or not t:return t
    v=TX[LOC].get(t) or IF[LOC].get(t)
    if v:return v
    m=re.fullmatch(r'(.+) leaves your bags (\d+) (hour|minutes) after you get it\.',t)
    if m:return M('vanish',m[1],M('hour' if m[3]=='hour' else 'min',m[2]))
    if t.startswith('{quest:7801}: 50 reputation for 20'):return M('cloth','{quest:7801}','{item:14047}')
    MISS[LOC].add(t);return t
CLASSIC={2161:[(2318,8),(2320,5)],2162:[(2318,5),(2320,2)],2329:[(2449,1),(765,1),(3371,1)],2658:[(2775,1)],2738:[(2840,6),(2880,1),(2589,1)],2661:[(2840,6)],2666:[(2840,10)],3760:[(2319,5),(2321,2)],3450:[(3355,1),(3821,1),(3372,1)],7408:[(2840,12),(2880,2)],17187:[(12359,1),(12363,1)],17180:[(12359,1),(11176,3)]}
for k,v in CLASSIC.items():rec.setdefault(str(k),{'re':v,'classic':1})
PACK='darnassus-exalte';VER='1.6.7';C=codex.get;import functools
C=functools.lru_cache(None)(C)
names={}
for h in PG:names.update(h.get('names') or {})


def tok(k,i,en=None):
    key=f'{k}:{i}'
    if key not in names:
        n=en or (C({'npc':'Npc','item':'Item','quest':'Quest','object':'Object'}[k],i) or {})
        n=n if isinstance(n,str) else n.get('name') or n.get('title')
        if not n:return None
        names[key]=n
    return '{%s}'%key
def money(c):
    return ' '.join(M(u,v) for v,u in((c//10000,'g'),(c//100%100,'s'),(c%100,'c')) if v)
def where(r):
    sp=r.get('spawns') or []
    if sp:return f' ({{zone:{sp[0]["map"]}}})' if f'zone:{sp[0]["map"]}' in names else ''
    if r.get('instance'):
        n=(C('Instance',r['instance']) or {}).get('name');return f' ({n})' if n else ''
    return ''
_r=J('rares.json');RIDS=set(_r['ids']);UNI={(x[0],x[1]):x[4] for x in _r['unique']}
def lvl(r):
    a,b=r.get('level'),r.get('levelMax');s=M('lvl',f'{a}-{b}') if a and b and a!=b else M('lvl',a) if a else ''
    return ', '.join(x for x in(M('RARE') if r.get('rare') or r.get('id') in RIDS else '',s,M('elite') if r.get('elite') else '') if x)
def sources(it,g={}):
    r=C('Item',it) or {};S=r.get('sources') or [];o=[]
    v=[s for s in S if s['type']=='vendor'];v.sort(key=lambda s:(s['npc']!=g.get('vend'),(C('Npc',s['npc']) or {}).get('faction')=='H'))
    b=[]
    for s in v:
        n=C('Npc',s['npc']) or {}
        if n.get('faction')=='H' or not n.get('spawns'):continue
        b.append(f"{tok('npc',s['npc'])}{where(n)}"+(f" {money(s['cost'])}" if s.get('cost') else ''))
        if len(b)==3:break
    if b:o.append(M('sold',', '.join(b)))
    for s in [s for s in S if s['type']=='craft'][:1]:
        x=rec.get(str(s.get('spell')));t=M('craft',X(s.get('profession'))+(f" {s['skill']}" if s.get('skill') else ''))
        if x:t+=M('with',' + '.join(f"{c} {tok('item',i)}" for i,c in x['re'] if tok('item',i)))+(M('classic') if x.get('classic') else '')
        o.append(t+M('orah'))
    d=sorted((s for s in S if s['type']=='drop'),key=lambda s:(g.get('fromKind')!='npc' or s['npc']!=g.get('fromId'),not any(p['map']==g.get('map') for p in (C('Npc',s['npc']) or {}).get('spawns') or []),-(s.get('chance') or 0)))
    if d and not (v and b):
        b=[]
        for s in d[:3]:
            n=C('Npc',s['npc']) or {};c=s.get('chance');k=tok('npc',s['npc'])
            if not k:continue
            q=', '.join(x for x in(lvl(n),M('pct','%g'%round(c,1 if c<10 else None)) if c else '') if x);b.append(f"{k}{where(n)}"+(f' [{q}]' if q else ''))
        if b:o.append(M('drop',M('semi').join(b)))
    ob=[s for s in S if s['type']=='object' and s['object'] not in{x.get('npc') for x in S}][:2]   # même numéro qu'un monstre : erreur des bases
    b=[t for t in (tok('object',s['object'])for s in ob) if t]
    if b:o.append(M('pick',', '.join(b)))
    if not o:
        for s in S:
            if s['type']=='quest' and tok('quest',s['quest']):o.append(M('fromq',tok('quest',s['quest'])));break
            if s['type']=='container' and tok('item',s['item']):o.append(M('incont',tok('item',s['item'])));break
    return M('semi').join(o)
SPELLS={97979:[(1259799,"Elune's Light"),(20580,'Shadowmeld')]}   # objectif = lancer ces sorts
HAND=(11040,6717,13755)
for i in(11022,11018,11020,11024,11040):tok('item',i)
for i in(4217,7879):tok('npc',i)
GROW=(3785,3791)   # fibres d'aurore : 10 par quête, une plantation toutes les 10 min (voir growing et Planting.lua)
def detail(q,g):   # texte d'un but, sans le nom de la quête
    t=g['t'];n=g.get('count') or 1;en=g.get('note');nt=X(en) if g.get('item')!=11040 else None;s=''
    if t=='kill' and g.get('npc') and tok('npc',g['npc'],g.get('target')):
        r=C('Npc',g['npc']) or {};s=M('kill',n,tok('npc',g['npc']))+(where(r) if r.get('instance') and not r.get('spawns') else '')+(f" [{lvl(r)}]" if lvl(r) else '')
    elif t=='kill':s=M('kill',n,X(g['target']))
    elif t in('collect','buy'):
        s=f"{n} × {tok('item',g['item'],g['itemName'])}";x=M(f"h{g['item']}") if g['item'] in HAND else sources(g['item'],g);s+=M('colon')+x if x else ''
    elif t=='use':s=M('use',tok('item',g['item'],g['itemName']))
    elif t=='talk':s=M('talk',tok('npc',g['npc'],g['npcName']))
    elif t=='interact':s=M('click',tok('object',g['object'],g['objName']))+(M('times',n) if n>1 else '')
    elif t=='complete' and q in SPELLS:s=M('cast',' + '.join(tok('spell',i,e) for i,e in SPELLS[q]))
    elif t=='complete':s=M('escort' if g.get('escort') or re.search('Escort|Protect|Help |Rescue |safely|Jail Break',' '.join(x.get('text') or '' for x in (C('Quest',q) or {}).get('objectives') or [] if isinstance(x,dict))) else 'objective')
    elif t=='accept':
        if g.get('startFrom'):
            it,sr=g['startFrom'];s=M('start',tok('item',it),sources(it))
        else:return nt
    elif t=='turnin':return nt if nt and not re.search(r'\+\d',en) else None
    return s+DOT()+(f' {nt}' if nt and len(en)<400 else '')
def DOT():return '。' if LOC[:2]=='zh' else '.'
def clean(q,g):
    g={k:v for k,v in g.items() if k not in('ah','vend','approx','startFrom','note','group','candidates','gather')}
    if g['t']=='collect' and g.get('x') is None:g['ah']=1
    if 'spotsPacked' in g:g.pop('spots',None)
    if g.get('spread') and not(g.get('spots') or g.get('spotsPacked')):g.pop('spread')
    if g['t'] in('accept','turnin','complete'):g.pop('target',None)
    if g.get('pre') is not None and not isinstance(g['pre'],list):g['pre']=[]
    if g.get('preTitles'):g['preTitles']={'__int':{int(k):v for k,v in g['preTitles'].items()}} if g['preTitles'] else None
    for k in('x','y'):g[k]=round(g[k],2) if k in g else None
    n=A[q].get('only')
    if n:g['only']=n
    return {k:v for k,v in g.items() if v is not None and v!={} and v!=[]}
def W(m,x,y):
    b=F[m];return b['c'],b['top']+(b['bottom']-b['top'])*y/100,b['left']+(b['right']-b['left'])*x/100
def fmt(r):return '%g'%round(r,2)
# quêtes lancées par un butin de rare ou de faible chance : étape à choix (prise OU case à cocher) ; suites conditionnelles
LUCK={}
for q,o in A.items():
    g=o['goals'][0]
    if g['t']!='accept' or not g.get('startFrom') or o['ch']=='rep':continue
    S=[x for x in (C('Item',g['startFrom'][0]) or {}).get('sources') or [] if x['type']!='world']
    if not S or any(x['type']!='drop' for x in S):continue
    if all((C('Npc',x['npc']) or {}).get('rare') for x in S):LUCK[q]='rare'
    elif max(x.get('chance') or 0 for x in S)<20 and not(len(S)==1 and (C('Npc',S[0]['npc']) or {}).get('spawnCount',99)<10):LUCK[q]='chance'
AFTER=dict.fromkeys(LUCK)
more=True
while more:
    more=False
    for q,o in A.items():
        if q in AFTER:continue
        p=[x for x in o['pre'] if x in AFTER] or (o['any'] if o['any'] and all(x in AFTER for x in o['any']) else [])
        if p:AFTER[q]=p[0];more=True
def cond(q,t,g=None):
    if g is not None and not g.get('quest'):return [dict(k='turnedin',q=q,neg=True)]   # but sans quête : masqué une fois la quête rendue
    if q not in AFTER or (q in LUCK and t=='accept'):return None
    return [dict(k='turnedin',q=AFTER[q])] if t=='accept' else [dict(k='onquest',q=[q])]
def rp(q):
    v=A[q]['rep'];return M('rep',fmt(v)) if v else M('norep')
def steps(ch):
    out=[];cur=None
    for q,k,c,m,x,y in ch:
        o=A[q];g0=o['goals'][k];g=clean(q,g0);ah=g.pop('ah',None) or g0.get('ah')
        if g.get('x') is None:g.update(map=m,x=round(x,2),y=round(y,2));m!=1453 and g.update(f='e')
        kind='O' if g['t'] not in('accept','turnin') else 'N';p=W(m,x,y);wn=(o.get('when') or [])+(cond(q,g['t'],g) or []) or None;luck=q in LUCK and g['t']=='accept';wh=json.dumps([wn,q if luck else 0])
        ok=cur and cur['m']==m and cur['kind']==kind and cur['wh']==wh and len(cur['goals'])<(8 if kind=='N' else 4) and math.dist(p[1:],cur['p'][1:])<(70 if kind=='N' else 220)
        if ok and kind=='N' and any(z.get('quest') in o['pre']+o['any'] and z['t']=='accept' for z in cur['goals']):ok=False
        if (q,k) in CUT:ok=False
        if not ok:
            cur=dict(first=[q,k],m=m,c=c,kind=kind,wh=wh,p=p,goals=[],notes=[],rep=0,when=wn,qs=[]);out.append(cur)
        cur['goals'].append(g);cur['qs'].append(q)
        d=detail(q,g0);qt=tok('quest',q);d=d and f'{qt} ({rp(q)})'+M('colon')+d
        if g['t'] in('accept','turnin') and not d:d=qt+M('colon')+rp(q)+DOT()
        if (q,k) in UNI and not luck:
            u=[t for t in (tok('npc',i) for i in UNI[q,k]) if t];nb=max((C('Npc',i) or {}).get('spawnCount') or 1 for i in UNI[q,k])
            cur.setdefault('uni',[]).extend(t for t in u if t not in cur.get('uni',[]))
            cur['notes'].append(M('uni1' if nb==1 else 'uniN',M('or').join(u),nb))
        if luck:
            sr=C('Npc',g0['startFrom'][1].get('npc')) or {};g['either']=True
            if LUCK[q]=='rare':
                sp=[z for z in sr.get('spawns') or [] if z['map']==g['map'] and z.get('f')==g.get('f')]
                if len(sp)>1:g['spots']=[dict(x=round(z['x'],2),y=round(z['y'],2),r=30,n=1) for z in sp]
            cur['goals'].append({**{k:g[k] for k in('map','x','y','z','f','only') if k in g},'t':'task','text':M('taskrare',tok('npc',g0['startFrom'][1]['npc'])) if LUCK[q]=='rare' else M('taskluck'),'either':True})
            cur['notes'].insert(0,(M('optrare',tok('item',g0['startFrom'][0]),tok('npc',g0['startFrom'][1]['npc'])) if LUCK[q]=='rare' else M('optluck'))+M('sequel'))
        if g0.get('ah') or ah:d=(d or '')+M('ah')
        if q in GROW and g['t']=='accept':d=(d or '')+('\n' if d else '')+tok('item',11040)+M('colon')+M('h11040')+DOT()+' '+M('growhow')
        if q==3764 and g['t']=='collect':d=(d or '')+'\n'+M('soilx')
        if d and d not in cur['notes']:cur['notes'].append(d)
        if g['t']=='accept':
            if g.get('limit'):cur['notes'].append(qt+M('colon')+M('timed',g['limit']//60))
            if o.get('how'):cur['notes'].append(qt+M('colon')+X(o['how']))
            if o['kind'] in('group-elite','dungeon','raid'):cur['notes'].append(qt+M('colon')+M({'group-elite':'elites'}.get(o['kind'],o['kind'])))
            if o.get('repneed'):cur['notes'].append(qt+M('colon')+M('repneed','{faction:%d}'%o['repneed'][0],M(f"r{o['repneed'][1]}")))
        if g['t']=='turnin':cur['rep']+=o['rep']
    return out
names['skill:186']='Mining'
FACT={72:'Stormwind',730:'Stormpike Guard',69:'Darnassus'}
for k,v in FACT.items():names[f'faction:{k}']=v
def final(s):
    if f"zone:{s['m']}" not in names:raise SystemExit(('zone',s['m']))
    gs=s['goals'];z='{zone:%d}'%s['m'];a=any(g['t']=='accept' for g in gs);t=any(g['t']=='turnin' for g in gs)
    who=next((g for g in gs if g.get('npc') and g['t'] in('accept','turnin')),None);w=(' - {npc:%d}'%who['npc']) if who and tok('npc',who['npc'],who['npcName']) else ''
    ti=z+w if s['kind']=='N' and w else tok('quest',s['qs'][0]) or z
    if any(g.get('either') for g in gs):ti=z+' - '+tok('quest',s['qs'][0])+(M('topt',tok('npc',A[s['qs'][0]]['goals'][0]['startFrom'][1]['npc'])) if LUCK.get(s['qs'][0])=='rare' else M('toptluck'))
    n=[]
    if s['kind']=='N':n.append(M('both' if a and t else 'turn' if t else 'acc')+(M('gain',fmt(s['rep'])) if s['rep'] else DOT()))
    n+=s['notes'];d=dict(title=ti,note='\n'.join(n),goals=gs)
    if s['when']:d['when']=s['when']
    return d
guides=[]
# cuts.json : premier but de chaque guide de la route principale, figé depuis la 1.6.5 pour ne pas décaler la progression des joueurs (à supprimer après un nouveau route.py main)
CUTS=J('cuts.json') if os.path.exists('cuts.json') else {}
def cutset(ch,pre):
    """Le but d'origine a pu être déplacé ou retiré : on coupe alors au but suivant qui reste à sa place."""
    at={(q,k):n for n,(q,k,*_) in enumerate(ch)};out=[];last=-1
    for alt in CUTS.get(pre,[]):
        n=next((at[tuple(x)] for x in alt if tuple(x) in at and at[tuple(x)]>last),None)
        if n is not None:out.append(tuple(ch[n][:2]));last=n
    return out
CUT=set();LIMITS={}
def emit(ch,folder,pre):
    global CUT
    cut=cutset(ch,pre);CUT=set(cut)
    S=steps(ch);parts=[];MAX=70
    for s in S if cut else ():
        if not parts or tuple(s['first']) in CUT:parts.append([])
        parts[-1].append(s)
    for s in S if not cut else ():
        if not parts or parts[-1][-1]['c']!=s['c'] or len(parts[-1])>=MAX and s['m']!=parts[-1][-1]['m'] or len(parts[-1])>=MAX+30:parts.append([])
        parts[-1].append(s)
    k=1
    while not cut and k<len(parts):   # morceau trop court du même continent : recollé au précédent
        if len(parts[k])<20 and parts[k][0]['c']==parts[k-1][0]['c']:parts[k-1]+=parts.pop(k)
        else:k+=1
    LIMITS[pre]=[p[0]['first'] for p in parts]
    for n,p in enumerate(parts,1):
        zs=[z for z,_ in collections.Counter(s['m'] for s in p if s['m'] not in(1414,1415)).most_common(2)]
        guides.append(dict(id=f'{PACK}/{pre}-{n:02d}',title=f"{{faction:69}} {n:0{len(str(len(parts)))}d}/{len(parts)} · "+', '.join('{zone:%d}'%z for z in zs)+' · '+M('reps',fmt(round(sum(s['rep'] for s in p)))),folder=M(folder),rep=sum(s['rep'] for s in p),steps=[final(s) for s in p]))



FLY={} if os.environ.get('SANSVOL') else J('flights.json')
SERVE={} if os.environ.get('SANSVOL') else J('serve.json')
def stop(S,later,gid,i):
    """Condition d'une étape de vol : il reste à faire à l'escale. S = étapes servies par l'escale (serve.py). Polestar ne combine les conditions que par ET :
    on suit la quête qui s'y termine en dernier. Elle est faite -> plus d'étape de vol, le planificateur vole droit vers la suite (Feathermoon puis Thalanaar, guide 05)."""
    L=[(s,o) for s in S for o in s['goals'] if o.get('quest') and not o.get('optional')]
    ends=lambda o:o['t'] in('accept','turnin') or not any(x.get('quest')==o['quest'] and x['t'] not in('accept','turnin') for z in later for x in z['goals'])
    L=[x for x in L if ends(x[1])] or L   # un objectif qui se poursuit ailleurs ne dit pas que l'escale est finie
    for ok in(lambda s,o:not(s.get('when') or o.get('only') or o.get('either')),lambda s,o:not s.get('when'),lambda s,o:True):
        v=[x for x in L if ok(*x)]
        if v:break
    else:raise SystemExit(('escale sans quête',gid,i))
    s,o=v[-1];q=o['quest'];w=[dict(k='turnedin',q=q,neg=True)]
    if o['t']=='accept':w.append(dict(k='onquest',q=[q],neg=True))
    elif o['t']!='turnin':w.append(dict(k='complete',q=q,neg=True))
    return [x for x in s.get('when') or [] if x not in w]+w
def growing(guides):
    """Fibres d'aurore (3785, 3791) : la sacoche ne sert qu'une fois toutes les 10 min, donc on continue le guide en plantant. Étapes ajoutées après les vols
    (elles ne comptent pas dans flights.json) : achat si quelque chose manque, humus à Un'Goro, rappel « en chemin », rendu anticipé si la quête est prête."""
    Gq={g['id'].split('-')[-1]:g for g in guides if '/quetes-' in g['id']}
    at=lambda g,q,t:next(n for n,s in enumerate(g['steps']) if any(o.get('quest')==q and o['t']==t for o in s['goals']))
    it=lambda i:dict(item=i,itemName=C('Item',i)['name']);on=lambda *q:dict(k='onquest',q=list(q));T=lambda q,t:next(clean(q,o) for o in A[q]['goals'] if o['t']==t)
    where=lambda q:{k:v for k,v in T(q,'turnin').items() if k in('npc','npcName','map','x','y','z')}
    along=lambda *q:dict(title=M('growt'),along=True,when=[on(*q)],goals=[dict(t='use',**it(11020)),dict(t='collect',count=10,**it(11040))])
    for q,seeds,text in((3785,1,'growbuy'),(3791,10,'growseed')):   # 3781 donne 10 pochettes et 3785 la sacoche : de quoi faire la première quête
        g=Gq['06'];i=at(g,q,'accept')+1
        g['steps'][i:i]=[dict(title=tok('quest',q),note=M(text),when=[on(q),dict(k='complete',q=q,neg=True)],goals=[dict(t='buy',**where(q),**it(11020)),dict(t='buy',count=seeds,**where(q),**it(11022))])]+([along(*GROW)] if q==3785 else [])
    g=Gq['06'];i=at(g,4507,'collect');h=next(o for o in g['steps'][i]['goals'] if o.get('quest')==4507);p={k:h[k] for k in('map','x','y','f') if k in h}
    g['steps'].insert(i+1,dict(title=tok('item',11018),note=M('soiln')+'\n'+tok('item',11018)+M('colon')+sources(11018)+DOT(),when=[on(*GROW)],goals=[dict(t='collect',count=36,either=True,**p,**it(11018)),dict(t='task',text=M('soilok'),either=True,**p)]))
    i=at(g,4508,'turnin');g['steps'].insert(i+1,dict(title='{zone:1457} - {npc:4217}',note=M('turn')+M('gain',fmt(A[3785]['rep'])),when=[dict(k='complete',q=3785)],goals=[T(3785,'turnin')]))
    for n in('07','08','09','10','11','12','13','14','15','17'):Gq[n]['steps'].insert(1,along(*GROW))
    i=at(Gq['16'],3785,'turnin');Gq['16']['steps'].insert(i+1,along(3791))
def gen(loc):
    global LOC,guides
    LOC=loc;guides=[]
    emit(R['main'],'quests','quetes');emit(R['donjon'],'dungeons','donjons');emit(R['pvp'],'pvp','jcj')
    # répétables : dons et étoffes, à partir du guide Darnassus de Polestar
    dg=next(g for g in PG if g['id']=='forever/reputation/darnassus');rs=[]
    for i in(2747,2748,2749,2750,7735,3792,3803):
        q=A[i];gs=[clean(i,g) for g in q['goals']];[g.pop('ah',None) for g in gs]
        rs.append(dict(title='{quest:%d}'%i if tok('quest',i) else q['title'],note=M('repnote',fmt(q['rep']))+'\n'+'\n'.join(tok('quest',i)+M('colon')+x for x in(detail(i,g) for g in q['goals']) if x),goals=[dict(g,optional=True) for g in gs]))
    for s in dg['steps']:
        if any(g.get('quest')==7801 for g in s['goals']):
            s={k:v for k,v in s.items() if k in('title','note','goals')};s['note']=X(s.get('note'));s['title']=X(s['title'])
            s['goals']=[{**{k:v for k,v in g.items() if k!='note'},**({'note':X(g['note'])} if g.get('note') else {})} for g in s['goals']]
            rs.append(s)
    guides.append(dict(id=f'{PACK}/repetables',title='{faction:69} · '+M('reptitle'),folder=M('repeat'),rep=0,steps=rs))
    for g in guides:   # vols (flights.py), index = étapes sans vol ; SANSVOL=1 : base pour flights.py
        for i,v in sorted(((int(i),v) for i,v in FLY.get(g['id'],{}).items()),reverse=True):
            t=g['steps'][i-1];a,z='{zone:%d}'%v['am'],'{zone:%d}'%v['bm'];assert a[1:-1] in names and z[1:-1] in names,(a,z)
            on=[json.dumps(o.get('only'),sort_keys=True) for o in t['goals']];on={'only':t['goals'][0]['only']} if len(set(on))==1 and t['goals'][0].get('only') else {}
            x=dict(title=M('flyt',z),note=M('flyn',a,z,round(v['gain']/60)),goals=[{'t':'goto','map':v['am'],'x':v['ax'],'y':v['ay'],'text':a,**on},{'t':'fly','node':v['b'],'location':v['bn'].split(',')[0],**on}])
            n=i-1+SERVE[g['id']][str(i)];x['when']=stop(g['steps'][i-1:n],g['steps'][n:]+[s for h in guides if h['id'][:-2]==g['id'][:-2] and h['id']>g['id'] for s in h['steps']],g['id'],i)
            g['steps'].insert(i-1,x)
    if FLY:growing(guides)
    for g in guides:
        g['why']=M('why',fmt(round(g['rep']))) if g['rep'] else None
    return guides
def lua(v):
    if isinstance(v,bool):return 'true' if v else 'false'
    if isinstance(v,(int,float)):return repr(int(v)) if float(v).is_integer() else repr(round(v,4))
    if isinstance(v,str):return '"'+v.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
    if isinstance(v,(list,tuple)):return '{'+','.join(map(lua,v))+'}'
    if '__int' in v:v=v['__int']
    return '{'+','.join((k if isinstance(k,str) and re.fullmatch(r'[a-z_A-Z]\w*',k) and k not in('end','next','in','or','and','not') else '['+(lua(int(k)) if not isinstance(k,str) or k.isdigit() else lua(k))+']')+'='+lua(x) for k,x in v.items())+'}'
print('facultatives',LUCK,'suites',{q:p for q,p in AFTER.items() if p})
def fields(g):   # mêmes champs que Polestar/Core/GuideTexts.lua
    yield g['title'];yield g.get('why')
    for s in g['steps']:
        yield s['title'];yield s.get('note')
        for o in s['goals']:
            yield o.get('note');yield o.get('text')
            if o['t']=='kill' and not o.get('npc'):yield X(o.get('target'))
TR={}
EN=gen('enUS');EF=[list(fields(g)) for g in EN]
for l in LOCS:
    G=gen(l);TR[l]={}
    for g,e,h in zip(EN,EF,G):
        f=list(fields(h));assert len(f)==len(e) and g['id']==h['id'],(l,g['id'])
        TR[l][g['id']]=m={}
        for a,b in zip(e,f):
            if a and b and a!=b:
                if m.setdefault(a,b)!=b:print('CONFLIT',l,a[:80])
    TR[l]['pack']={i18n.S[k]['enUS']:i18n.S[k][l] for k in('quests','dungeons','pvp','repeat','pack','packnote') if i18n.S[k]['enUS']!=i18n.S[k][l]}
LOC='enUS';guides=EN
# Points inaccessibles pour le moteur de marche de Polestar (reach.py, snap.py) : il abandonne le trajet, vol compris, et trace des lignes droites.
json.dump(EN,open('guides_brut.json','w'))
from reach import key as rkey,points as rpoints
RE=J('reach.json');SN={k:v for k,v in J('snap.json').items() if not k.startswith('1423,26.5,10.4')};nfix=0   # Stratholme : entrée d'instance, on garde
def unz(o):   # altitude fausse : Polestar conclut « inaccessible » et ne réessaie pas sans elle (Nav/Walk.lua, batch)
    if o['map'] in(1453,1455,1457):return 0
    bad=lambda x,y,z:z is not None and RE.get(rkey((o['map'],x,y,z)))=='z';n=0
    if bad(o['x'],o['y'],o.get('z')):o.pop('z');n=1
    if o.get('spotsPacked'):
        v=[q.split(',') for q in o['spotsPacked'].split(';')]
        for q in v:
            if len(q)>2 and q[2] and bad(float(q[0]),float(q[1]),float(q[2])):q[2]='';n=1
        o['spotsPacked']=';'.join(map(','.join,v))
    for p in o.get('spots') or []:
        if bad(p['x'],p['y'],p.get('z')):p.pop('z');n=1
    return n
def unblock(o):
    P=rpoints(o)
    if o['map'] in(1453,1455,1457) or not any(RE.get(rkey(p))=='non' for p in P):return False
    no=lambda x,y,z:RE.get(rkey((o['map'],x,y,z)))=='non'
    if o.get('spotsPacked'):
        S=[(q.split(',')+['']*7)[:7] for q in o['spotsPacked'].split(';')]
        S=[[float(v[0]),float(v[1]),float(v[2]) if v[2] else None]+v[3:] for v in S]
    else:S=[[p['x'],p['y'],p.get('z'),p] for p in o.get('spots') or []]
    alt=lambda v:v[5] if o.get('spotsPacked') else v[3].get('alt')
    if any(not no(*v[:3]) for v in S):   # camp principal bloqué à quelques mètres près : décalé plutôt que retiré
        for v in S:
            q=SN.get(rkey((o['map'],*v[:3])))
            if q and no(*v[:3]):
                if not o.get('spotsPacked'):v[3]={**{k:x for k,x in v[3].items() if k!='z'},'x':q[0],'y':q[1]}
                v[:3]=[*q,None]
    ok=[v for v in S if not no(*v[:3])];bx,by=o['x'],o['y']
    if S and ok:
        if all(alt(v) for v in ok):
            v=min(ok,key=lambda v:math.dist(v[:2],(bx,by)))
            if o.get('spotsPacked'):v[5]=''
            else:v[3]={k:x for k,x in v[3].items() if k!='alt'}
        if o.get('spotsPacked'):
            f=lambda x:'' if x is None else format(x,'.10g') if isinstance(x,float) else x
            o['spotsPacked']=';'.join(','.join(map(f,v)).rstrip(',') if v[3] else ','.join(map(f,v[:4])) for v in ok)
        else:o['spots']=[v[3] for v in ok]
        if no(bx,by,o.get('z')):
            v=min((v for v in ok if not alt(v)),key=lambda v:math.dist(v[:2],(bx,by)));o['x'],o['y']=v[:2];o.pop('z',None)
            if v[2] is not None:o['z']=v[2]
        return True
    q=SN.get(rkey(P[0]))
    if not q:return False
    o['x'],o['y']=q;o.pop('z',None);o.pop('spotsPacked',None)
    if S:o['spots']=[dict(x=q[0],y=q[1],r=30,n=1)]
    return True
for g in EN:
    for n,s in enumerate(g['steps'],1):
        for o in s['goals']:
            if o.get('x') is not None and unblock(o):nfix+=1;print('point corrigé',g['id'].split('/')[1],n,o['t'],o['x'],o['y'])
nz=sum(unz(o) for g in EN for s in g['steps'] for o in s['goals'] if o.get('x') is not None and o.get('map') in F)
print('buts corrigés',nfix,'altitudes retirées',nz)
D=sys.argv[1].rstrip('/');os.makedirs(D,exist_ok=True);files=[]
for f in os.listdir(D):
    if re.fullmatch(r'Guide\d\d\.lua',f):os.remove(os.path.join(D,f))
for n,g in enumerate(guides):
    rep=g.pop('rep');txt=json.dumps(g['steps'],ensure_ascii=False)+g['title']+(g.get('why') or '')+' '.join(v for l in LOCS for v in TR[l][g['id']].values())
    used={k:names[k] for k in sorted(set(re.findall(r'\{((?:quest|npc|item|zone|area|faction|object|spell|skill):\d+)\}',txt))) if k in names}
    g.update(pack=PACK,faction='Alliance',category='Reputation',minLevel=55,maxLevel=60,names=used)
    if not g['id'].endswith('repetables'):g['kind']='misc'   # sinon Polestar affiche sa carte de remise répétable, même pour une quête déjà faite
    if not rep:g.pop('why',None)
    if n+1<len(guides):g['next']=guides[n+1]['id']
    fn=f'Guide{n+1:02d}.lua';files.append(fn)
    head={k:v for k,v in g.items() if k not in('steps','next')};nx=f',["next"]={lua(g["next"])}' if 'next' in g else ''
    open(f'{D}/{fn}','w',encoding='utf8').write('-- Generated file. License: GPL-3.0-only.\nPolestar.RegisterGuide('+lua(head)[:-1]+nx+',steps={\n'+',\n'.join(map(lua,g['steps']))+'\n}})\n')
P=i18n.S['pack'];N=i18n.S['packnote'];W=lambda f,t:open(f,'w',encoding='utf8').write(t)
W(D+'/Pack.lua',f'local ADDON = ...\nPolestar.RegisterPack({{ addon = ADDON, id = "{PACK}", format = 13, title = {lua(P["enUS"])}, author = "Grommey", version = "{VER}", license = "GPL-3.0-only", notes = {lua(N["enUS"])} }})\n')
W(D+'/DarnassusRep_Polestar.toc','## Interface: 16001\n## Title: Polestar: '+P['enUS']+'\n## Notes: '+N['enUS']+'\n'+''.join(f'## Title-{l}: Polestar: {P[l]}\n## Notes-{l}: {N[l]}\n' for l in LOCS)+f'''## Author: Grommey
## Version: {VER}
## Dependencies: Polestar
## X-Polestar-Pack: {PACK}
## X-Polestar-Format: 13
## X-Polestar-Needs: 0.5.1
## X-License: GPL-3.0-only

Pack.lua
Flights.lua
Planting.lua
'''+''.join(f'Locales\\{l}.lua\n' for l in LOCS)+'\n'.join(files)+'\n')
FT={}
for g,v in FLY.items():
    for x in v.values():FT.setdefault(f"{g}:{x['b']}",{})[x['a']]=1
W(D+'/Flights.lua','''-- Generated file. License: GPL-3.0-only.
-- While one of this pack's flight steps leads, or one of the steps after it leads while the player still stands near its flight master, a long walk costs the travel planner more: its first
-- estimate of a walk is a straight line, which can beat the flight although the road is far longer.
-- Uses Polestar's planner rule (Travel.WalkCostHook). Costs only; never a time.
local ns = Polestar
local T = ns and ns.Nav and ns.Nav.travel
if not (T and type(T.WalkCostHook) == "function" and type(ns.On) == "function") then return end
local FROM = {
'''+''.join(f'["{k}"]={{{",".join(map(str,a))}}},\n' for k,a in FT.items())+'''}
local NEAR, SHORT, EXTRA, LANDED = 100, 60, 1200, 900 -- yards round the flight master; seconds of walk left alone; seconds added; yards round the landing left alone
local BACK, START = 8, 400 -- steps looked back for a flight; yards round its flight master the player stands in
local live, dest, hooked, later -- later: a step after the flight leads, not the flight itself
local function within(id, p, r)
	local n = ns.Nav.GetTaxiNode(id)
	return n and n.c == p.c and (n.wx - p.wx) ^ 2 + (n.wy - p.wy) ^ 2 <= r * r
end
local function nearStart(from)
	local C = ns.Compat
	local c, x, y
	if C and C.GetPlayerWorldPosition then c, x, y = C.GetPlayerWorldPosition() end
	if not (c and x and y) then return false end
	for _, id in ipairs(from) do
		if within(id, { c = c, wx = x, wy = y }, START) then return true end
	end
	return false
end
local function rule(walk, cost)
	if not live or (walk.seconds or 0) <= SHORT or within(dest, walk.from, LANDED) then return cost end
	if later and not nearStart(live) then return cost end
	for _, id in ipairs(live) do
		if within(id, walk.to, NEAR) then return cost end
	end
	return cost + EXTRA
end
local function flight(g, s) -- step s's flight, when it is one of ours
	local step = g.steps[s]
	for _, goal in ipairs(step and step.goals or {}) do
		if goal.t == "fly" and goal.node then return FROM[tostring(g.id) .. ":" .. goal.node], goal.node end
	end
end
local function update(wp)
	local g = ns.Engine and ns.Engine.GetGuide and ns.Engine.GetGuide()
	local want, to
	if type(wp) == "table" and type(wp.stepIndex) == "number" and g and g.steps then
		want, to = flight(g, wp.stepIndex)
		later = not want
		local s = wp.stepIndex - 1
		while not want and s >= 1 and s >= wp.stepIndex - BACK do
			local from, d = flight(g, s)
			if from then
				if nearStart(from) then want, to = from, d end
				break
			end
			s = s - 1
		end
	end
	if want == live and to == dest then return end
	dest = to
	live = want
	if live and not hooked then
		hooked = true
		T.WalkCostHook(rule)
	end
	if type(T.Replan) == "function" then T.Replan() end
end
ns.On("WAYPOINT_CHANGED", function(wp) pcall(update, wp) end)
''')
W(D+'/Planting.lua','-- Generated file. License: GPL-3.0-only.\n-- Growing Morrowgrain: the Evergreen Pouch works once every 10 minutes. While one of the two quests still needs some and the player carries what a planting\n-- takes, says when the pouch is ready (Polestar\'s banner, its sound, a chat line), then again every 10 minutes until it is used.\nlocal READY = {\n'+''.join(f'{l}={lua(i18n.S["potready"][l])},\n' for l in ['enUS']+list(LOCS))+'''}
local ns = Polestar
local C = ns and ns.Compat
if not (C and C.GetItemCooldown and C.GetItemCount and C.IsOnQuest and C_Timer and C_Timer.NewTicker) then return end
local QUESTS, EACH = { 3785, 3791 }, 10 -- each asks for 10 Morrowgrain
local POUCH, SEEDS, SOIL, GRAIN = 11020, 11022, 11018, 11040
local EVERY, FIRST, AGAIN = 5, 30, 600 -- seconds: between two looks, before the first reminder, before the next one
local due
local function lacking()
	local want = 0
	for _, q in ipairs(QUESTS) do
		if C.IsOnQuest(q) then want = want + EACH end
	end
	if want == 0 then return nil end
	local have = C.GetItemCount(GRAIN) or 0
	if have >= want or (C.GetItemCount(POUCH) or 0) < 1 or (C.GetItemCount(SEEDS) or 0) < 1 or (C.GetItemCount(SOIL) or 0) < 2 then return nil end
	return have, want
end
local function name(id) return ns.Names and ns.Names.Item and ns.Names.Item(id) or "" end
local function tell(have, want)
	local lang = ns.Names and ns.Names.Language and ns.Names.Language()
	local title, line = name(POUCH), (READY[lang] or READY.enUS) .. " \\194\\183 " .. name(GRAIN) .. " " .. have .. "/" .. want
	local alerts = ns.Nav and ns.Nav.alerts
	if alerts and alerts.ShowNotice then alerts.ShowNotice(title, line, 12) end
	if ns.PlaySound then ns.PlaySound((SOUNDKIT and SOUNDKIT.IG_QUEST_LIST_COMPLETE) or 878, "SFX") end
	if ns.Print then ns.Print(title .. ": " .. line) end
end
local function look()
	local have, want = lacking()
	if not have then due = nil return end
	local now = GetTime()
	local start, duration = C.GetItemCooldown(POUCH)
	local left = duration > 1.5 and start + duration - now or 0 -- 1.5: the global cooldown
	if left > 0 then due = now + left return end
	due = due or now + FIRST
	if now < due or C.InCombat() then return end
	due = now + AGAIN
	tell(have, want)
end
C_Timer.NewTicker(EVERY, function() pcall(look) end)
''')
CR='# Credits\n\nLicense: GPL-3.0-only.\n\n- Polestar (0xFitz and the Polestar Guides Team): guide format, data, quest notes and their translations.\n- Guidelime_ThPi_DarnassusRepGuide (ThPi): the starting point of this guide.\n- Questie / QuestieDB: quest and reputation data.\n'
W(D+'/CREDITS.md',CR)
os.makedirs(D+'/Locales',exist_ok=True)
for l in LOCS:   # textes dans l'addon principal, avant les guides ; un fichier ne garde rien si Polestar affiche une autre langue
    pk=TR[l].pop('pack');q=lambda m:'{\n'+''.join(f'[{lua(a)}]={lua(b)},\n' for a,b in m.items())+'}'
    W(f'{D}/Locales/{l}.lua',f'-- Generated file. License: GPL-3.0-only.\nif Polestar.Names.Language() ~= "{l}" then return end\nlocal t = {{ guides = {{}} }}\nt.pack = '+q(pk)+'\n'+''.join(f't.guides["{i}"] = (function() return {q(m)} end)()\n' for i,m in TR[l].items())+f'Polestar.RegisterGuideTexts("{l}", "{PACK}", t)\n')
print('non traduits (restent en anglais)',{l:len(v) for l,v in MISS.items()})
json.dump({l:sorted(v) for l,v in MISS.items()},open('miss.json','w'),ensure_ascii=False)
json.dump(guides,open('guides.json','w'),ensure_ascii=False);json.dump(LIMITS,open('limits.json','w'))
for g in guides:print(g['id'],len(g['steps']),g['title'],g.get('why','')[:40])
