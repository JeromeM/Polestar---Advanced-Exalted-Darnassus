import re,base64,struct,sys,json,zlib,collections
R=__import__('os').environ.get('WOW_ADDONS','/mnt/d/Games/World of Warcraft/_forever_/Interface/AddOns').rstrip('/')+'/'
def dec(b,i=0):
    c=b[i];i+=1;m=c>>5;a=c&31
    if m==7:
        if a==20:return False,i
        if a==21:return True,i
        if a in(22,23):return None,i
        if a==25:
            h=struct.unpack('>H',b[i:i+2])[0];e=(h>>10)&31;f=h&1023
            v=(f/1024*2**-14 if e==0 else (1+f/1024)*2**(e-15));return (-v if h>>15 else v),i+2
        if a==26:return struct.unpack('>f',b[i:i+4])[0],i+4
        if a==27:return struct.unpack('>d',b[i:i+8])[0],i+8
        raise ValueError(c)
    if a<24:n=a
    elif a==31:raise ValueError('indef')
    else:
        l=1<<(a-24);n=int.from_bytes(b[i:i+l],'big');i+=l
    if m==0:return n,i
    if m==1:return -1-n,i
    if m in(2,3):return b[i:i+n].decode('utf8','replace'),i+n
    if m==4:
        o=[]
        for _ in range(n):v,i=dec(b,i);o.append(v)
        return o,i
    if m==5:
        o={}
        for _ in range(n):
            k,i=dec(b,i);v,i=dec(b,i);o[k]=v
        return o,i
    return dec(b,i)
raw={}
for line in open(R+"QuestieDB/QuestieDB_Forever.toc",encoding='utf8'):
    m=re.match(r'## X-(Quest|Npc|NPC)-(\S+?): (.*)',line)
    if m and m[1]=='Quest':raw[m[2]]=m[3].strip()
def get(k):
    v=raw.get(k)
    if v is None:return None
    if v.startswith('~'):
        n=int(re.search(r'\d+',v)[0]);v=''.join(raw[f'{k}-{j}'] for j in range(1,n+1))
    return dec(base64.b64decode(v))[0]
ids=sorted({int(k.split('-')[0]) for k in raw if re.match(r'\d+-S$',k)})
