from q import *
g=open(R+'Guidelime_ThPi_DarnassusRepGuide/Guidelime_ThPi_DarnassusRepGuide.lua',encoding='utf8').read()
T={int(x) for x in re.findall(r'\[QT(\d+)',g)};A={int(x) for x in re.findall(r'\[QA(\d+)',g)}
idset=set(ids)
HORDE=2|16|32|128
rep={}
for i in ids:
    r=get(f'{i}-26') or []
    v=sum(e[1] for e in r if e[0]==69)
    if v:rep[i]=v
print('guide: accepts',len(A),'turnins',len(T),'not in Questie',sorted((A|T)-idset))
print('Questie quests with faction 69 !=0:',len(rep),'positive',sum(v>0 for v in rep.values()))
bl=open(R+'Questie/Database/Corrections/QuestieQuestBlacklist.lua',encoding='utf8').read()
hid={int(x) for x in re.findall(r'^\s*\[(\d+)\]\s*=\s*(?:true|QuestieCorrections\.HIDE)',bl,re.M)}
miss=[i for i in rep if rep[i]>0 and i not in T]
print('missing from guide',len(miss),'sum',sum(rep[i] for i in miss))
print('in guide sum', sum(rep.get(i,0) for i in T))
diff=[(i,rep.get(i,0)) for i in sorted(T) if rep.get(i,0)==0];print('turnins w/o rep69 in Questie',len(diff))
for i in sorted(miss,key=lambda i:-rep[i]):
    s=get(f'{i}-S') or {}
    print(i,rep[i],s.get(1),'min',s.get(4),'lvl',s.get(5),'race',(s.get(6) or 0)&0xffff,'cls',s.get(7),'zone',s.get(17),'spec',s.get(24),'start',get(f'{i}-2'),'end',get(f'{i}-3'),'excl',get(f'{i}-16'),'minrep',get(f'{i}-19'),'BL' if re.search(r'\[%d\]'%i,bl) else '')
