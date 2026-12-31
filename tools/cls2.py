from q import *
import io,contextlib
g=open(R+'Guidelime_ThPi_DarnassusRepGuide/Guidelime_ThPi_DarnassusRepGuide.lua',encoding='utf8').read()
T={int(x) for x in re.findall(r'\[QT(\d+)',g)}
bl=open(R+'Questie/Database/Corrections/QuestieQuestBlacklist.lua',encoding='utf8').read()
pd=open(R+'Polestar_QuestDB/Quests.lua',encoding='utf8').read()
pg=open(R+'Polestar_Guides_Alliance/Guides.lua',encoding='utf8').read()+open(R+'Polestar_Guides/Guides.lua',encoding='utf8').read()
cat=collections.defaultdict(list)
for i in ids:
    v=sum(e[1] for e in (get(f'{i}-26') or []) if e[0]==69)
    if v<=0 or i in T:continue
    s=get(f'{i}-S') or {};st=get(f'{i}-2');en=get(f'{i}-3');ex=get(f'{i}-16') or []
    m=re.search(r'^\s*\[%d\]\s*=\s*(.*)$'%i,bl,re.M)
    race=(s.get(6) or 0)
    if not st or not en:c='no start/end'
    elif (s.get(17) or 0)<0 and s[17] in(-22,-284,-366,-369,-370,-364,-41,-374,-375,-376):c='event'
    elif race and not race&(1|4|8|64):c='horde'
    elif s.get(7):c='class'
    elif any(e in T for e in ex):c='exclusive with guide quest'
    elif (s.get(24) or 0)&1:c='repeatable'
    elif v<=15:c='tiny(<=15)'
    else:c='candidate'
    cat[c].append((v,i,s.get(1),s.get(4),s.get(5),s.get(17),m and m[1][:40],'P' if re.search(r'quest = %d\b|quest = \{?%d\b'%(i,i),pg) else '',ex[:3]))
for c,l in cat.items():print(c,len(l),round(sum(x[0] for x in l)),'| blacklisted:',sum(bool(x[6]) for x in l),'| used in Polestar guides:',sum(bool(x[7]) for x in l))
for c in('candidate','repeatable','exclusive with guide quest'):
    print('==',c)
    for x in sorted(cat[c],key=lambda x:(-x[0],x[1])):print(*x,sep=' | ')
