#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <string.h>
#include "edge.h"
enum {N=4096};
typedef struct {U x[2],tie,explore,draw; int y[2];} Trial;
typedef struct {Trial t[N]; int lo,hi,r,q,rs,qs;} Tape;
static const char *arms[]={"dense","keep","scalar","pack","tiny"};
static const char *cases[]={"strong","weak","long","short","dual","dualshort","never","dualnever","noise","flip"};
static unsigned next(unsigned *r){
 unsigned x=*r;x^=x<<13;x^=x>>17;x^=x<<5;return *r=x;
}
/* Evaluator computes truth independently from the learner's feature code. */
static void prepare(Tape *d,unsigned seed,int mode){
 unsigned r=seed*2654435761u;
 int k=next(&r)%3; d->r=7+k;d->q=6-k;
 d->rs=next(&r)&1?1:-1;d->qs=next(&r)&1?1:-1;
 d->lo=1180+(int)(next(&r)%201);d->hi=2716+(int)(next(&r)%201);
 if(mode==3||mode==5)d->hi=d->lo+640;
 int dual=mode==4||mode==5||mode==7;
 int S=next(&r)&1?1:-1,until=0;
 for(int i=0;i<N;i++){
  Trial *t=&d->t[i];
  if(i==until){until+=48+(int)(next(&r)%81);S=-S;}
  int R=mode==0?22:mode==1?10:mode==8?0:
   i<d->lo?22:i<d->hi||mode==6||mode==7?0:mode==9?-22:22;
  for(int a=0;a<2;a++){
   int x=(int)(next(&r)>>28);t->x[a]=(U)x;
   int c=2*(x&1)-1,v[3]={2*((x>>1)&1)-1,2*((x>>2)&1)-1,2*((x>>3)&1)-1};
   int p=50+(mode==8?30:6)*S*c+R*d->rs*v[k==2?1:0]*v[k==0?1:2]+17*dual*d->qs*c*v[2-k];
   t->y[a]=((int)(next(&r)%100)<p)?1:-1;
  }
  t->tie=next(&r)&1;t->explore=(next(&r)%100)<10;t->draw=next(&r)&1;
 }
}
static int pick(Model *m,int a,const Trial *t){
 int delta=predict(m,a,t->x[1])-predict(m,a,t->x[0]);
 return t->explore?t->draw:delta?delta>0:t->tie;
}
static int live(Core *s,int j,int sign){
 return s->link[j]==sign&&!(s->asleep&(1u<<j));
}
static void run(Tape *d,unsigned seed,int mode,int a){
 Model m={0};int wins=0,early=0,late=0,gap=0,learn=0,sleep=0,woke=0,delay=-1,qkeep=0;
 int identity=1;
 int spurious=0,wrong=0,rest=0,links=0;
 Core *c=(a==SCALAR)?&m.s.c:&m.p.c;int dynamic=a!=TINY&&a!=DENSE;
 for(int i=0;i<N;i++){
  Trial *t=&d->t[i];
  if(dynamic){
   int active=live(c,d->r,d->rs);
   links+=c->count;
   if(i==d->lo){learn=active;qkeep=live(c,d->q,d->qs);}
   if(i>=d->lo && !live(c,d->q,d->qs))qkeep=0;
   if(i>=d->lo && c->link[d->r]!=d->rs)identity=0;
   if(i==d->hi)sleep=identity&&learn&&(c->asleep&(1u<<d->r))&&c->link[d->r]==d->rs;
   if(i>=d->hi&&active){
    if(delay<0)delay=i-d->hi;
    if(sleep)woke=1;
   }
   if(i>=d->hi&&!active&&woke)rest=1;
   if(i>=d->hi&&c->link[d->r]&&!(c->asleep&(1u<<d->r)))wrong=1;
   for(int j=4;j<10;j++)if(live(c,j,1)||live(c,j,-1))spurious=1;
  }
  int j=pick(&m,a,t),y=t->y[j];
  wins+=y>0;
  if(i>=d->hi&&i<d->hi+128)early+=y>0;
  if(i>=d->hi)late+=y>0;
  if(i>=d->lo&&i<d->hi)gap+=y>0;
  train(&m,a,t->x[j],y);
 }
 if(dynamic){qkeep=qkeep&&live(c,d->q,d->qs);if(!live(c,d->r,d->rs))rest=1;}
 int cycle=identity&&woke&&!rest;
 printf("%u,%s,%s,%.6f,%.6f,%.6f,%.6f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.6f\n",
 seed,cases[mode],arms[a],100.*wins/N,100.*early/128,100.*late/(N-d->hi),100.*gap/(d->hi-d->lo),
 dynamic?learn:-1,dynamic?sleep:-1,dynamic?cycle:-1,dynamic?qkeep:-1,dynamic?woke:-1,
 dynamic?wrong:-1,dynamic?spurious:-1,delay,dynamic?(qkeep&&cycle):-1,dynamic?(double)links/N:-1.);
}
static volatile unsigned sink;
static unsigned timed(Tape *d,int a){
 Model m={0};unsigned sum=0;
 for(int i=0;i<N;i++){Trial *t=&d->t[i]; int j=pick(&m,a,t);
  train(&m,a,t->x[j],t->y[j]);sum=sum*33u+(unsigned)(j+2*t->y[j]+2);
 }
 return sum;
}
static void speed(unsigned seed){
 static Tape d[16];
 for(int i=0;i<16;i++)prepare(&d[i],seed+i,2+(i%6));
 puts("pass,arm,ns_per_step,bytes,checksum");
 for(int r=-1;r<11;r++)for(int j=0;j<5;j++){
  int a=(j+r+5)%5; unsigned sum=0;
  clock_t start=clock();
  for(int b=0;b<8;b++)for(int i=0;i<16;i++)sum+=timed(&d[(i+b)%16],a);
  sink=sum;double ns=(double)(clock()-start)*1.e9/(CLOCKS_PER_SEC*128.*N);
  if(r>=0)printf("%d,%s,%.5f,%zu,%u\n",r,arms[a],ns,a==SCALAR?sizeof(Scalar):a==TINY||a==DENSE?sizeof(Dense):sizeof(Packed),sum);
 }
}
int main(int n,char **args){
 if(n<3)return 2;
 unsigned start=(unsigned)strtoul(args[2],0,10);
 if(!strcmp(args[1],"time")){speed(start);return 0;}
 if(n!=4)return 2;
 int count=atoi(args[3]); static Tape d;
 puts("seed,scene,arm,reward,early,late,gap,learn,sleep,cycle,qkeep,woke,anyreturn,pair,delay,both,active");
 for(int z=0;z<count;z++)for(int m=0;m<10;m++){
  if(!strcmp(args[1],"fixed")&&m>=2)continue;
  if(!strcmp(args[1],"return")&&m!=2&&m!=3)continue;
  if(!strcmp(args[1],"stress")&&m<4)continue;
  prepare(&d,start+z,m);
  for(int a=0;a<5;a++)run(&d,start+z,m,a);
 }
 return 0;
}
