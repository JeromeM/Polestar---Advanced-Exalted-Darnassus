// recuit simulé : déplacement de blocs sous contraintes de précédence et de journal. opt <graine> <secondes> < probleme > ordre
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <string.h>
#include <stdint.h>
#define M 2600
static int n,CAP,o[M],pos[M],lg[M],np[M],ns[M],*pr[M],*su[M],best[M],t[M],mark[M],TT[M];static float D[M][M];
static uint64_t s;static inline uint32_t rn(){s^=s<<13;s^=s>>7;s^=s<<17;return s>>32;}
static double u(){return rn()/4294967296.0;}
#define E(a,b) (((a)<0||(b)<0)?0.f:D[a][b])
static double now(){struct timespec x;clock_gettime(CLOCK_MONOTONIC,&x);return x.tv_sec+x.tv_nsec*1e-9;}
int main(int c,char**v){s=88172645463325252ULL^(atoll(v[1])*2654435761ULL);double lim=atof(v[2]),T0=c>3?atof(v[3]):120;
 double CR;if(scanf("%d %d %lf",&n,&CAP,&CR)!=3)return 1;static double X[M],Y[M];static int C[M];
 for(int i=0;i<n;i++){if(scanf("%d %lf %lf %d %d",&C[i],&X[i],&Y[i],&lg[i],&np[i])!=5)return 1;pr[i]=malloc(4*(np[i]+1));for(int k=0;k<np[i];k++)if(scanf("%d",&pr[i][k])!=1)return 1;}
 for(int i=0;i<n;i++)for(int k=0;k<np[i];k++)ns[pr[i][k]]++;
 for(int i=0;i<n;i++){su[i]=malloc(4*(ns[i]+1));ns[i]=0;}
 for(int i=0;i<n;i++)for(int k=0;k<np[i];k++){int p=pr[i][k];su[p][ns[p]++]=i;}
 for(int i=0;i<n;i++)if(scanf("%d",&o[i])!=1)return 1;
 for(int a=0;a<n;a++)for(int b=0;b<n;b++){double d=hypot(X[a]-X[b],Y[a]-Y[b]);D[a][b]=C[a]!=C[b]?CR:fmin(d*1.2/11,200+d/28)+(d>40?4:0);}
 double cost=0;for(int i=0;i<n;i++){pos[o[i]]=i;if(i)cost+=D[o[i-1]][o[i]];}
 double bc=cost;memcpy(best,o,sizeof o);double t0=now(),T=T0;long it=0;
 for(;;it++){
  if(!(it&4095)){double f=(now()-t0)/lim;if(f>=1)break;T=T0*pow(0.4/T0,f);}
  int L=1+(rn()%4?rn()%4:rn()%40);int i=rn()%n;if(i+L>n)continue;
  // cible : près d'un noeud proche dans l'espace (parmi quelques tirages), sinon au hasard
  int j;{int a=o[i],bi=-1;float bd=1e9;for(int k=0;k<8;k++){int q=(rn()%3)?i+(int)(rn()%301)-150:(int)(rn()%n);if(q<0||q>=n||(q>=i&&q<i+L))continue;float d=D[a][o[q]];if(d<bd){bd=d;bi=q;}}if(bi<0)continue;j=bi+(rn()&1);}
  if(j>=i&&j<=i+L)continue; // j : insertion avant l'indice j
  int A=i?o[i-1]:-1,B=i+L<n?o[i+L]:-1,P=j?o[j-1]:-1,N=j<n?o[j]:-1,h=o[i],e=o[i+L-1];
  double d=E(A,B)+E(P,h)+E(e,N)-E(A,h)-E(e,B)-E(P,N);
  if(d>0&&u()>=exp(-d/T))continue;
  int ok=1;
  if(j<i){for(int k=i;k<i+L&&ok;k++)for(int m=0;m<np[o[k]];m++){int p=pos[pr[o[k]][m]];if(p>=j&&p<i){ok=0;break;}}}
  else for(int k=i;k<i+L&&ok;k++)for(int m=0;m<ns[o[k]];m++){int p=pos[su[o[k]][m]];if(p>=i+L&&p<j){ok=0;break;}}
  if(!ok)continue;
  int lo=j<i?j:i,hi=j<i?i+L:j,m=0; // [lo,hi) réordonné
  if(j<i){memcpy(t,o+i,4*L);memcpy(t+L,o+j,4*(i-j));}else{memcpy(t,o+i+L,4*(j-i-L));memcpy(t+j-i-L,o+i,4*L);}
  m=hi-lo;static int H[M+1];
  int b=H[lo]; if(it==0||1){static int init=0;if(!init){init=1;H[0]=0;for(int k=0;k<n;k++)H[k+1]=H[k]+lg[o[k]];b=H[lo];}}
  int x=b;for(int k=0;k<m;k++){x+=lg[t[k]];if(x>CAP){ok=0;break;}}
  if(!ok)continue;
  x=b;for(int k=0;k<m;k++){o[lo+k]=t[k];pos[t[k]]=lo+k;x+=lg[t[k]];H[lo+k+1]=x;}
  cost+=d;if(cost<bc-1e-6){bc=cost;memcpy(best,o,sizeof o);}
 }
 fprintf(stderr,"essais %ldM cout %.0f\n",it/1000000,bc);for(int i=0;i<n;i++)printf("%d ",best[i]);return 0;}
