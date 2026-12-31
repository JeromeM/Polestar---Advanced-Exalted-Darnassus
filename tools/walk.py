# walk.py : moteur de marche de Polestar hors jeu. yards(carte 0|1, (nord,ouest[,z]), (nord,ouest[,z])) -> yards réels
import zlib,re,os,sys,time
from lupa import luajit21 as lj
R=__import__('os').environ.get('WOW_ADDONS','/mnt/d/Games/World of Warcraft/_forever_/Interface/AddOns').rstrip('/')+'/'
L=lj.LuaRuntime(unpack_returned_tuples=True,encoding='latin-1')
def dec(s,m=None):
    b=s.encode('latin-1')
    for w in(15,-15):
        try:return zlib.decompress(b,w).decode('latin-1')
        except zlib.error:pass
L.globals().pydec=dec
L.globals().pyb64=lambda s:__import__('base64').b64decode(s).decode('latin-1')
L.globals().pyclock=lambda:time.perf_counter()*1000
L.execute('''local function fr() return setmetatable({},{__index=function() return function() end end}) end
CreateFrame=function() return fr() end debugprofilestop=pyclock GetTime=function() return pyclock()/1000 end
C_EncodingUtil={DecodeBase64=function(s) return pyb64(s) end,DecompressString=function(s) return pydec(s) end} Enum={CompressionMethod={Zlib=1,Deflate=0}}
C_Timer={After=function() end} UnitFactionGroup=function() return "Alliance","Alliance" end InCombatLockdown=function() return false end
strsplit=function(sep,s) local o={} for x in (s..sep):gmatch("(.-)"..sep) do o[#o+1]=x end return unpack(o) end
wipe=function(t) for k in pairs(t) do t[k]=nil end return t end tinsert=table.insert tremove=table.remove strmatch=string.match strfind=string.find strsub=string.sub strbyte=string.byte format=string.format floor=math.floor
UnitOnTaxi=function() return false end IsInInstance=function() return false end geterrorhandler=function() return print end securecallfunction=function(f,...) return f(...) end
NS={} LOADED=nil''')
ld=L.eval('function(s,n,a) local f,e=loadstring(s,"@"..n) if not f then error(e) end return f(a,NS) end')
def load(addon,f=None,seen=None):
    f=f or addon+'.toc';d=R+addon+'/'
    for l in open(d+f,encoding='latin-1'):
        l=l.strip().replace('\\','/')
        if l and not l.startswith('#'):one(addon,l)
def one(addon,l):
    p=R+addon+'/'+l
    if l.lower().endswith('.xml'):
        for x in re.findall(r'<(?:Script|Include) file="([^"]+)"',open(p,encoding='latin-1').read()):one(addon,os.path.dirname(l)+'/'+x.replace('\\','/'))
    else:ld(open(p,encoding='latin-1',newline='').read(),l,addon)
def lod(n):load(n);return True
L.globals().pyload=lod
L.execute('C_AddOns={LoadAddOn=function(n) return pyload(n) end,IsAddOnLoaded=function() return false end,DoesAddOnExist=function() return true end,GetAddOnMetadata=function() end}')
load('Polestar_Nav')
find=L.eval('''function(m,ax,ay,az,bx,by,bz,lv) local P=NS.Path local ok,pts,cost,n,job=pcall(P.FindSync,m,{x=ax,y=ay,z=az},{x=bx,y=by,z=bz},{profile=PROF}) if not ok then return "err",tostring(pts) end
 if not pts then return "none",tostring(cost) end local d=0 local o={} for i=1,#pts do local p=pts[i] if i>1 then local q=pts[i-1] d=d+math.sqrt((p.x-q.x)^2+(p.y-q.y)^2) end o[#o+1]=string.format("%d,%d,%d",p.x,p.y,p.z or 0) end return d,cost,table.concat(o," ") end''')
def yards(m,a,b):
    a=tuple(a)+(None,)*(3-len(a));b=tuple(b)+(None,)*(3-len(b));return find(m,*a,*b,60)
if __name__=='__main__':
    P=(2655.8,1437.5,232.9);A={'Astranaar 37,52':(2682.2,-449.2),'fin guide 4 (22,53)':(2637.3,421),'étape 38':(2622.3,447.5)}
    for k,a in A.items():
        r=yards(1,a,P);print(k,r[0],r[1],str(r[2])[:900] if len(r)>2 else '')
    print('Astranaar griffon depuis 22,53',yards(1,(2637.3,421),(2827.3,-289.2,107.2))[:2])
