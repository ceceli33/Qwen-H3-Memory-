#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define main red30_main
#include "red30.c"
#undef main
#include "evidence.h"
#include "fastclock.h"
enum {TESTS=8, PASSES=16, SAMPLE=16};
static Stream data[TESTS][SAMPLE];
static volatile unsigned sink;
/* Same paired 15/16 distribution as evidence.c. */
static void prepare40(Stream *w,int scene,int seed,int i){
 int c=scene>=SCENES?scene-2:scene;
 generate(w,c,seed,i);
 if(scene<SCENES)return;
 unsigned r=((unsigned)seed+(unsigned)i)*1664525u+1013904223u;
 for(int t=w->hi;t<N;t++)for(int a=0;a<2;a++){
  Row *u=w->row+t;
  unsigned x=u->x[a];int q=truth(x,w->q)*w->h,z=truth(x,w->r)*w->s;
  unsigned hide=rnd(&r)>>31;
  if(q!=z&&hide)x^=1u<<pairs[w->r-4][0];
  int p=50+19*q+(c==TRUE_PROXY?22*truth(x,w->r)*w->s:0);
  u->x[a]=(U)x;u->p[a]=(U)p;u->y[a]=rnd(&r)%100<(unsigned)p?1:-1;
 }
}
typedef struct {unsigned ever,final,keep,wins,steps,changed,check;} Stats;
static int verify(const Stream *w,Stats *s){
 Gate g={0},f={0},online={0};
 int any=0,keep=1;
 for(int t=0;t<N;t+=8){
  unsigned word=fc_word(&f),xx=0,yy=0;
  for(int j=0;j<8;j++){
   const Row *u=w->row+t+j;
   int a=pick(&g,u),b=fc_choose(word,u->x[0],u->x[1],u->tie,u->ex,u->draw);
   if(a!=b||a!=fc_choose(fc_word(&online),u->x[0],u->x[1],u->tie,u->ex,u->draw))return 2;
   if(t+j>=w->hi){
    any|=rankdir(&f.f,w->r)!=0;
    keep&=rankdir(&f.f,w->q)==w->h;
    s->wins+=u->y[b]>0;s->steps++;
    s->changed+=b!=g_choose(&f.f,u->x[0],u->x[1],u->tie,u->ex,u->draw,0);
   }
   s->check=33u*s->check+(unsigned)b;
   evidence_step(&g,u->x[a],u->y[a]);
   fc_online(&online,u->x[b],u->y[b]);
   if(!same(&online,&g))return 5;
   xx=(xx<<1)|fc_expand(u->x[b]);yy=2u*yy+(u->y[b]>0);
   if(j<7){
    Gate copy=f;fc_append(&copy.f,xx,yy,(unsigned)j+1u);
    if(!same(&copy,&g))return 6;
    online=copy;
   }
  }
  fc_finish8(&f,xx,yy);
  if(!same(&g,&f))return 3;
 }
 s->ever+=any;s->final+=rankdir(&f.f,w->r)==w->s;
 s->keep+=keep&&rankdir(&f.f,w->q)==w->h;
 return 0;
}
static unsigned normal(const Stream *w){
 Gate g={0};unsigned h=1;
 for(int t=0;t<N;t++){
  const Row *u=w->row+t;int a=pick(&g,u);
  evidence_step(&g,u->x[a],u->y[a]);
  h=h*33u+(unsigned)a;
 }
 return h+g.f.lo;
}
static unsigned quick(const Stream *w){
 Gate f={0};unsigned h=1;
 for(int t=0;t<N;t+=8){
  unsigned word=fc_word(&f),xx=0,yy=0;
  for(int j=0;j<8;j++){
   const Row *u=w->row+t+j;
   int b=fc_choose(word,u->x[0],u->x[1],u->tie,u->ex,u->draw);
   xx=(xx<<1)|fc_expand(u->x[b]);yy=2u*yy+(u->y[b]>0);
   h=h*33u+(unsigned)b;
  }
  fc_finish8(&f,xx,yy);
 }
 return h+f.f.lo;
}
static unsigned ablation(const Stream *w,int online){
 Gate g={0};unsigned h=1;
 for(int t=0;t<N;t+=8){
  unsigned word=fc_word(&g);
  for(int j=0;j<8;j++){
   const Row *u=w->row+t+j;
   int b=fc_choose(online?fc_word(&g):word,u->x[0],u->x[1],u->tie,u->ex,u->draw);
   if(online)fc_online(&g,u->x[b],u->y[b]);
   else evidence_step(&g,u->x[b],u->y[b]);
   h=h*33u+(unsigned)b;
  }
 }
 return h+g.f.lo;
}
static double med(double *v){
 for(int i=0;i<PASSES;i++)for(int j=i+1;j<PASSES;j++)if(v[j]<v[i]){
  double t=v[i];v[i]=v[j];v[j]=t;
 }
 return (v[PASSES/2-1]+v[PASSES/2])/2.;
}
static double elapsed[TESTS+1][4][PASSES];
static void speed(void){
 for(int pass=-1;pass<PASSES;pass++){
  unsigned checksum[TESTS]={0};
  for(int k=0;k<TESTS;k++){
   int c=(k+pass+TESTS)%TESTS;
   for(int a=0;a<4;a++){
    static const int order[4]={0,1,3,2};
    int arm=(pass+order[a]+c+4)%4;unsigned h=0;
    clock_t t=clock();
    for(int i=0;i<SAMPLE;i++){
     const Stream *w=&data[c][(i+pass+SAMPLE)%SAMPLE];
     h+=arm==0?normal(w):arm==1?quick(w):arm==2?ablation(w,0):ablation(w,1);
    }
    sink=h;
    double ns=(double)(clock()-t)*1e9/((double)CLOCKS_PER_SEC*SAMPLE*N);
    if(!a)checksum[c]=h;else if(h!=checksum[c])exit(4);
    if(pass>=0){
     elapsed[c][arm][pass]=ns;
     elapsed[TESTS][arm][pass]+=ns/TESTS;
    }
   }
  }
 }
}
int main(int argc,char **argv){
 if(argc!=2)return 1;
 int seed=atoi(argv[1]);
 Stats v[TESTS+1]={{0}};
 for(int c=0;c<TESTS;c++)for(int i=0;i<ROOTS;i++){
  Stream extra,*w=i<SAMPLE?&data[c][i]:&extra;
  prepare40(w,c,seed,i);
  int result=verify(w,&v[c]);if(result){fprintf(stderr,"Mismatch %d %d %d\n",c,i,result);return result;}
 }
 speed();
 puts("seed,scene,roots,choices,state_checks,differences,ever,final_same,qkeep,post_reward_pct,changes,clock_ns,quick_ns,ratio,bytes,checksum,word_ns,online_ns");
 for(int c=0;c<=TESTS;c++){
  Stats s=v[c];
  if(c==TESTS)for(int j=0;j<TESTS;j++)s.check=33u*s.check+v[j].check;
  double ref=med(elapsed[c][0]),fast=med(elapsed[c][1]);
  const char *name=c<SCENES?names[c]:c==6?"proxy15":c==7?"real_proxy15":"total";
  unsigned n=(c==TESTS?TESTS:1)*ROOTS;
  printf("%d,%s,%u,%u,%u,0,",seed,name,n,n*N,n*N);
  if(c!=TESTS)printf("%u,%u,%u,%.5f,%u,",s.ever,s.final,s.keep,100.*s.wins/s.steps,s.changed);
  else printf(",,,,,");
  printf("%.5f,%.5f,%.6f,%zu,%u,%.5f,%.5f\n",ref,fast,fast/ref,sizeof(Gate),s.check,med(elapsed[c][2]),med(elapsed[c][3]));
 }
 return 0;
}
