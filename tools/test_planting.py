# test_planting.py <dossier addon> : rappel de la sacoche (Planting.lua), horloge simulée par pas de 5 s.
import sys
from lupa import lua51
src=open(sys.argv[1]+'/Planting.lua',encoding='utf8').read()
def run(events,until,lang='frFR',**st):
    L=lua51.LuaRuntime(encoding='utf8',unpack_returned_tuples=True);S=dict(t=0,quests={3785},bag={11020:1,11022:10,11018:20,11040:0},cd=(0,0),combat=False);S.update(st);out=[]
    g=L.globals();g.GetTime=lambda:S['t'];g.now=S
    L.execute('SOUNDKIT={} tick=nil C_Timer={NewTicker=function(s,f) EV=s tick=f end}')
    C=L.table_from({});g.C=C
    C.GetItemCooldown=lambda i:S['cd'] if i==11020 else (0,0);C.GetItemCount=lambda i:S['bag'].get(i,0);C.IsOnQuest=lambda q:q in S['quests'];C.InCombat=lambda:S['combat']
    g.say=lambda a,b,s:out.append((S['t'],a,b));g.LANG=lang
    L.execute('''Polestar={Compat=C,Names={Item=function(i) return ({[11020]="Sacoche",[11040]="Fibre"})[i] end,Language=function() return LANG end},Nav={alerts={ShowNotice=function(a,b,s) say(a,b,s) end}},PlaySound=function() SND=(SND or 0)+1 end,Print=function() CH=(CH or 0)+1 end}''')
    L.execute('pcall=function(f,...) return true,f(...) end');L.execute(src);ev=dict(events)
    for t in range(0,until+1,5):
        S['t']=t
        if t in ev:ev[t](S)
        g.tick()
    assert (g.SND or 0)==(g.CH or 0)==len(out);return out
def use(S):S['cd']=(S['t'],600);S['bag'][11022]-=1;S['bag'][11018]-=2
def bag(i,n):return lambda S:S['bag'].__setitem__(i,n)
def check(name,got,want):
    ok=[x[0] for x in got]==want;print('OK ' if ok else 'ÉCHEC',name,[x[0] for x in got],got[0][1:] if got else '');return ok
R=[check('utilisée à 20 s : rappel 10 min après',run([(20,use)],700),[620]),
 check('ignoré : redit toutes les 10 min',run([(20,use)],1900),[620,1220,1820]),
 check('replantée à chaque rappel',run([(20,use),(625,use),(1230,use)],1900),[620,1225,1830]),
 check('en combat : attend la fin',run([(20,use),(600,lambda S:S.update(combat=True)),(700,lambda S:S.update(combat=False))],800),[700]),
 check('10 fibres pour une quête : silence',run([(20,use),(300,bag(11040,10))],1900),[]),
 check('deux quêtes, 10 fibres : continue',run([(20,use),(300,bag(11040,10))],700,quests={3785,3791}),[620]),
 check('humus insuffisant : silence',run([(20,use),(300,bag(11018,1))],1900),[]),
 check('plus de graines : silence',run([(20,use),(300,bag(11022,0))],1900),[]),
 check('quête absente : silence',run([(20,use)],1900,quests=set()),[]),
 check('recharge globale de 1,5 s ignorée',run([(5,lambda S:S.update(cd=(5,1.5)))],40),[30]),
 check('connexion pendant la recharge',run([],400,cd=(-300,600)),[300]),
 check('langue inconnue : anglais',run([],40,lang='xxXX'),[30])]
sys.exit(not all(R))
