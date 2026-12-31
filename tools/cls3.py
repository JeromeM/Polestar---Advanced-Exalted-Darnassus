import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from cls2 import *
def active(txt):
    if not txt:return False
    t=txt.split('--')[0].strip().rstrip(',')
    o={'Era':1,'Tbc':2,'Wotlk':3,'Cata':4,'MoP':5}
    t=re.sub(r'Expansions\.(\w+)',lambda m:str(1 if m[1]=='Current' else o.get(m[1],9)),t)
    t=t.replace('Questie.IsForever','True').replace('Questie.IsClassic','True').replace('true','True').replace('false','False').replace('~=','!=').replace('HIDE_ON_MAP','True')
    t=re.sub(r'Questie\.Is\w+','False',t)
    try:return bool(eval(t))
    except Exception:return 'x '+t
full={int(m[1]):m[2] for m in re.finditer(r'^\s*\[(\d+)\]\s*=\s*([^\n]*)$',bl,re.M)} if 0 else {}
for m in re.finditer(r'^\s*\[(\d+)\]\s*=\s*([^\n]*)$',bl,re.M):full.setdefault(int(m[1]),[]).append(m[2])
fv=open(R+'Questie/Database/Corrections/ContentPhases/Forever.lua',encoding='utf8').read()
later={int(x) for x in re.findall(r'^\s*\[(\d{2,})\] = true',fv,re.M)}
area=dict((int(a),b) for a,b in re.findall(r'\["area:(\d+)"\] = "([^"]+)"',pg))
dun={}
ok=[];off=[]
for x in cat['candidate']:
    a=[active(t) for t in full.get(x[1],[])]
    (off if any(a) or x[1] in later else ok).append(x)
print('active candidates',len(ok),'rep',sum(x[0] for x in ok),'| hidden on Forever',len(off),sum(x[0] for x in off))
for i in (3803,7801,7800,7799,7798,7792,4183,1081):print(i,i in T,[x for x in full.get(i,[])])
buck=collections.Counter()
for x in ok:buck['>=100' if x[0]>=100 else '50-99' if x[0]>=50 else '25-49' if x[0]>=25 else '<25']+=1
print(buck)
z=collections.defaultdict(list)
for x in ok:z[x[5]].append(x)
for k,l in sorted(z.items(),key=lambda t:-sum(x[0] for x in t[1])):
    print(k,area.get(k,'?'),len(l),sum(x[0] for x in l),'max',max(x[0] for x in l))
print()
for x in sorted(ok,key=lambda x:(-x[0],x[1]))[:60]:
    print(x[:6],'pre',get(f'{x[1]}-13') or get(f'{x[1]}-12'),'start',get(f'{x[1]}-2'),'end',get(f'{x[1]}-3'),x[7])
print('off:',[(x[1],x[2],x[0]) for x in off][:30])
