# compte les rendus/prises faisables tout près (<150 m) que l'itinéraire quitte pour y revenir plus tard ; longueur à pied par zone
import json,math,sys
A={int(k):v for k,v in json.load(open('asm.json')).items()};F={int(k):v for k,v in json.load(open('frames.json')).items()}
def w(m,x,y):
    b=F[m];return b['c'],b['top']+(b['bottom']-b['top'])*y/100,b['left']+(b['right']-b['left'])*x/100
def ana(R,show=0):
    P=[w(*r[3:6]) for r in R];pos={(r[0],r[1]):k for k,r in enumerate(R)};last={q:pos[q,len(A[q]['goals'])-1] for q in {r[0] for r in R}}
    ready=[]
    for k,r in enumerate(R):
        o=A[r[0]];p=[pos[r[0],0]] if r[1] and (r[0],0) in pos and o['goals'][0]['t']=='accept' else []
        if r[1]==len(o['goals'])-1:p+=[pos[r[0],j] for j in range(r[1]) if (r[0],j) in pos]
        p+=[last[x] for x in o['pre']+o['any'] if x in last];ready.append(max(p,default=-1))
    n=0;ex=[];run=0;km=0
    for a,b in zip(P,P[1:]):
        if a[0]==b[0]:km+=math.dist(a[1:],b[1:])
    for k,r in enumerate(R):
        g=A[r[0]]['goals'][r[1]]
        if g['t']!='turnin' or k-ready[k]<2:continue
        # premier passage à portée une fois prêt
        for j in range(max(ready[k],0),k-1):
            if P[j][0]==P[k][0] and math.dist(P[j][1:],P[k][1:])<150:
                far=max(math.dist(P[j][1:],P[z][1:]) if P[z][0]==P[j][0] else 9e9 for z in range(j,k))
                if far>300:n+=1;ex.append((r[0],A[r[0]]['title'],round(min(far,99999)),k-j))
                break
    print('détours inutiles',n,'| distance totale km',round(km/1000),'|',ex[:show]);return n
if __name__=='__main__':
    for c in sys.argv[1:] or('main','donjon','pvp'):print(c,end=' ');ana(json.load(open(f'route_{c}.json')),4)
