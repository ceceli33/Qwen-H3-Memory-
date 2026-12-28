/* Reuse the original task generator and reference decisions verbatim. */
#define main previous_arena_main
#include "arena.c"
#undef main
#include "fast.h"
enum {OFF=5,FAST,RANKKEEP};
static const char *names[]={"dense","keep","","pack","","off","fast","rankkeep"};
static const int ids[]={DENSE,KEEP,PACK,OFF,FAST,RANKKEEP};
static inline int choose_fast(const Fast *s,unsigned x0,unsigned x1,int tie,int explore,int draw){
 int d=rank_score(s,x1)-rank_score(s,x0);
 return explore?draw:d?d>0:tie;
}
static int ison(const Fast *s,int j,int sign){
 return (s->primary==j+1||s->secondary==j+1)&&s->link[j]==sign;
}
static void assess(Tape *d,unsigned seed,int mode,int a){
 Model m={0};Fast f={0};int dw=0,early=0,late=0,gap=0,learn=0,sleep=0,woke=0,delay=-1,qkeep=0;
 int identity=1,wrong=0,rest=0,probes=0,changed=0,earlychanges=0,gapchanges=0,flip=0;
 Core *c=&m.p.c;int dyn=a!=DENSE;
 for(int i=0;i<N;i++){
  const Trial *t=&d->t[i];
  int post=i>=d->hi,first=post&&i<d->hi+128,between=i>=d->lo&&!post;
  if(dyn){
   int r=d->r,q=d->q;
   int active=a>=OFF?ison(&f,r,d->rs):live(c,r,d->rs);
   int reverse=a>=OFF?ison(&f,r,-d->rs):live(c,r,-d->rs);
   int carry=a>=OFF?ison(&f,q,d->qs):live(c,q,d->qs);
   int link=a>=OFF?f.link[r]:c->link[r],mask=a>=OFF?f.asleep:c->asleep;
   if(i==d->lo){learn=active;qkeep=carry;}
   if(i>=d->lo&&!carry)qkeep=0;
   if(i>=d->lo&&link!=d->rs)identity=0;
   if(i==d->hi)sleep=identity&&learn&&(mask&(1u<<r))&&link==d->rs;
   if(post&&active){
    if(delay<0)delay=i-d->hi;
    if(sleep)woke=1;
   }
   if(post&&!active&&woke)rest=1;
   if(post&&link&&!(mask&(1u<<r)))wrong=1;
   if(post&&reverse)flip=1;
  }
  int j=a>=OFF?choose_fast(&f,t->x[0],t->x[1],t->tie,t->explore,t->draw):pick(&m,a,t);
  if(a==FAST&&f.transient){
   Fast mute=f;mute.lo=0;
   int ref=choose_fast(&mute,t->x[0],t->x[1],t->tie,t->explore,t->draw);
   probes+=post&&!t->explore;changed+=post&&j!=ref;
   earlychanges+=first&&j!=ref;gapchanges+=between&&j!=ref;
  }
  int y=t->y[j];
  dw+=y>0;early+=first&&y>0;late+=post&&y>0;gap+=between&&y>0;
  if(a>=OFF)fast_update(&f,t->x[j],y,a-OFF);
  else train(&m,a,t->x[j],y);
 }
 if(dyn){
  qkeep=qkeep&&(a>=OFF?ison(&f,d->q,d->qs):live(c,d->q,d->qs));
  if(!(a>=OFF?ison(&f,d->r,d->rs):live(c,d->r,d->rs)))rest=1;
 }
 int cycle=identity&&woke&&!rest;
 printf("%u,%s,%s,%.8f,%.8f,%.8f,%.8f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
 seed,cases[mode],names[a],100.*dw/N,100.*early/128,100.*late/(N-d->hi),100.*gap/(d->hi-d->lo),
 dyn?learn:-1,dyn?sleep:-1,dyn?cycle:-1,dyn?qkeep:-1,dyn?(cycle&&qkeep):-1,
 dyn?wrong:-1,delay,probes,changed,earlychanges,gapchanges,dyn?flip:-1);
}
static unsigned timed_fast(Tape *d,int use){
 Fast f={0};unsigned sum=0;
 for(int i=0;i<N;i++){
  Trial *t=&d->t[i];
  int j=choose_fast(&f,t->x[0],t->x[1],t->tie,t->explore,t->draw);
  int y=t->y[j];
  fast_update(&f,t->x[j],y,use);
  sum=sum*33u+(unsigned)(j+2*y+2);
 }
 return sum;
}
static unsigned once(Tape *d,int a){
 switch(a){
  case DENSE:return timed(d,DENSE);
  case PACK:return timed(d,PACK);
  case KEEP:return timed(d,KEEP);
  case OFF:return timed_fast(d,0);
  case FAST:return timed_fast(d,1);
  default:return timed_fast(d,2);
 }
}
static void bench_return(unsigned seed){
 static Tape d[16];
 for(int i=0;i<16;i++)prepare(&d[i],seed+i,2+(i%6));
 puts("pass,arm,ns_per_step,bytes,checksum");
 for(int r=-1;r<11;r++)for(int j=0;j<6;j++){
  int a=ids[(j+r+6)%6];unsigned sum=0;
  clock_t begin=clock();
  for(int b=0;b<8;b++)for(int i=0;i<16;i++)sum+=once(&d[(i+b)%16],a);
  sink=sum;
  double ns=(double)(clock()-begin)*1.e9/(CLOCKS_PER_SEC*128.*N);
  if(r>=0)printf("%d,%s,%.5f,%zu,%u\n",r,names[a],ns,a>=OFF?sizeof(Fast):a==DENSE?sizeof(Dense):sizeof(Packed),sum);
 }
}
#ifndef QHM_ABLATE
int main(int n,char **args){
 if(n<3)return 2;
 unsigned start=(unsigned)strtoul(args[2],0,10);
 for(int j=0;j<10;j++)for(int x=0;x<16;x++)for(int s=-1;s<=1;s+=2)
  if(((route(j,s)>>x)&1u)!=(unsigned)(s==feature(x,j)))return 3;
 if(!strcmp(args[1],"time")){bench_return(start);return 0;}
 if(n!=4||strcmp(args[1],"eval"))return 2;
 int count=atoi(args[3]);static Tape d;
 puts("seed,scene,arm,reward,early,late,gap,learn,sleep,cycle,qkeep,both,anyreturn,delay,probes,changes,earlychanges,gapchanges,reverse");
 for(int z=0;z<count;z++)for(int m=2;m<10;m++){
  prepare(&d,start+z,m);
  for(int a=0;a<6;a++)assess(&d,start+z,m,ids[a]);
 }
 return 0;
}
#endif
