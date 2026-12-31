# check_i18n.py <dossier addon> : vrai Core/GuideTexts.lua de Polestar, dans chaque langue ; aucun français dans la base
import sys,re,os,collections
from lupa import lua51
from pg import R
import i18n
D=sys.argv[1].rstrip('/');FR=re.compile(r"[éèêàçùœ]|\b(quêtes?|Rendez|Prenez|tuez|butin|vendu|avec|réputation|Environ|niv\.)\b")
files=[l.strip() for l in open(D+'/DarnassusRep_Polestar.toc',encoding='utf8') if l.strip().endswith('.lua') and l.strip()!='Flights.lua']
for loc in i18n.LANGS:
    L=lua51.LuaRuntime(unpack_returned_tuples=True,encoding='utf-8')
    L.execute('''LOC=...''' if 0 else f'LOC="{loc}"')
    L.execute('''G={} ns={L=setmetatable({},{__index=function(_,k) return k end}),EscapeText=function(s) return s end,Compat={GetMapName=function() end,GetSkillLineName=function() end},
    Names={Language=function() return LOC end,Localised=function() return LOC~="enUS" end,Native=function() return true end,Get=function() end,Cached=function() end},Data={Pack=function(n) ASK=n return true end}}
    Polestar={Names=ns.Names,RegisterPack=function(p) PACKN=p end,RegisterGuide=function(g) G[#G+1]=g end,RegisterGuideTexts=function(...) OKT=ns.RegisterGuideTexts(...) end}''')
    load=L.eval('function(s,n) local f,e=loadstring(s,n) if not f then error(e) end return f end')
    rd=lambda f:open(f.replace('\\','/'),encoding='utf8').read()
    load(rd(R+'Polestar/Core/GuideTexts.lua'),'GT')('Polestar',L.globals().ns)
    for f in files:load(rd(f'{D}/{f}'),f)('DarnassusRep_Polestar')
    assert L.globals().OKT is (None if loc=='enUS' else True),loc
    L.execute('Data=ns.Data ns.Data.Pack=function() return false,"missing" end ns.GuideTexts.Load("DarnassusRep_Polestar")')   # pas de dossier de langue
    r=L.eval('''function() local n,ch,tot,out=0,0,0,{} for _,g in ipairs(G) do local raw={} for i,s in ipairs(g.steps) do raw[i]=s.note end local t0=g.title ns.GuideTexts.Prepare(g,true)
      out[#out+1]=g.title out[#out+1]=g.folder out[#out+1]=g.why
      for i,s in ipairs(g.steps) do tot=tot+1 out[#out+1]=s.title if s.note then out[#out+1]=s.note end for _,o in ipairs(s.goals) do out[#out+1]=o.text out[#out+1]=o.note end end end return table.concat(out,"\\1"),tot end''')()
    out=r[0].split('\1');bad=[o for o in out if '{' in o and re.search(r'\{\w+:\d+\}',o)]
    en=[o for o in out if re.search(r'\b(dropped by|sold by|Accept the quests|Turn in|right-click|reputation|SPAWN|marked spot|auction house|OPTIONAL\.|you|the)\b',o)] if loc not in('enUS',) else [o for o in out if FR.search(o)]
    print(loc,'textes',len(out),'jetons bruts',len(bad),'suspects',len(en),[e[:90] for e in en[:3]],'|',out[0],'|',out[1],'| max',max(map(len,out)))
    if loc in('deDE','frFR','zhCN'):print('    ex:',out[25][:260].replace('\n',' / '))
