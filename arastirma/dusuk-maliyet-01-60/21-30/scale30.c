/* Hosted CPU fixture for gate.h. Local learner sees one address, two
   4-bit values, a shared coin and only the chosen reward after its choice. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "gate.h"
enum {MAX_G=64, STEPS=131072, PASSES=7};
enum {SCAN,DIRECT,SLOT,BRIDGE,ARMS};
enum {LOCAL,SPARSE,CROSS,FLIP};
static const char *methods[]={"scan","direct","slot","bridge"};
static const char *tasks[]={"local","sparse","cross","flip"};
typedef struct {
 U x[2][MAX_G/2],address,tie,explore,draw;
 signed char reward[2];
} Event;
static Event stream[STEPS];
static U choices[STEPS];
static Gate reference[MAX_G];
static volatile unsigned sink;
typedef struct {unsigned wins,diff,checksum,used,transient,opened,changes;} Result;
static unsigned rng(unsigned *seed){
 unsigned x=*seed;
 x^=x<<13;x^=x>>17;x^=x<<5;
 return *seed=x;
}
static inline unsigned read4(const U *v,unsigned g){
 return (v[g>>1]>>((g&1u)*4u))&15u;
}
static inline unsigned read_bridge(const U *v,unsigned g,unsigned groups){
 unsigned b=read4(v,(g+1u)&(groups-1u))&1u;
 return (read4(v,g)&13u)|(b<<1);
}
/* Candidate sets and outcomes are generated before all runs.
   The learner receives neither generation parameters nor address counters. */
static void build(unsigned seed,unsigned groups,unsigned task,unsigned capacity){
 unsigned order[MAX_G],seen[MAX_G]={0};
 int sign[MAX_G];
 for(unsigned i=0;i<groups;i++){
  sign[i]=(rng(&seed)&1u)?1:-1;
  order[i]=i;
 }
 for(unsigned i=groups-1;i;i--){
  unsigned j=rng(&seed)%(i+1u),t=order[i];order[i]=order[j];order[j]=t;
 }
 for(unsigned t=0;t<STEPS;t++){
  Event *e=&stream[t];
  unsigned g=order[rng(&seed)%capacity];
  e->address=(U)g;
  e->tie=(U)(rng(&seed)&1u);e->explore=(U)(rng(&seed)%10u==0u);
  e->draw=(U)(rng(&seed)&1u);
  unsigned k_local=seen[g]++,step=k_local%2048u;
  int polarity=(task==FLIP&&(((k_local/2048u)+(step>=1408u))&1u))?-1:1;
  int active=step<768||step>=1408;
  for(unsigned j=0;j<2;j++){
   U *v=e->x[j];
   for(unsigned k=0;k<(groups+1u)/2;k++)v[k]=(U)(rng(&seed)>>24);
   unsigned a=read4(v,g)&1u;
   unsigned b=task==CROSS?(read4(v,(g+1u)%groups)&1u):((read4(v,g)>>1)&1u);
   int p=50+(active?22:0)*polarity*sign[g]*(a==b?1:-1);
   e->reward[j]=(signed char)((int)(rng(&seed)%100u)<p?1:-1);
  }
 }
}
/* A cap is a declared resource ceiling, not a list of active addresses.
   A new ID cannot silently evict an old one or exceed the arena. */
static inline Gate *slot(Gate *pool,U *map,U *used,unsigned cap,unsigned g){
 if(!map[g]){
  if(*used>=cap)return NULL;
  map[g]=++*used;
 }
 return pool+(map[g]-1u);
}
static inline Result simulate(unsigned method,unsigned groups,unsigned cap,int audit){
 unsigned slots=method==SLOT?cap:groups;
 Gate state[slots];
 U map[method==SLOT?groups:1],used=0;
 memset(state,0,sizeof state);
 memset(map,0,sizeof map);
 Result out={0};
 for(unsigned t=0;t<STEPS;t++){
  const Event *e=&stream[t];
  unsigned g=e->address;
  Gate *s=NULL;
  if(method==SCAN){
   for(unsigned k=0;k<groups;k++)if(k==g)s=&state[k];
  }else if(method==SLOT)s=slot(state,map,&used,cap,g);
  else s=&state[g];
  if(!s){fputs("Address capacity exceeded\n",stderr);exit(3);}
  unsigned x0=method==BRIDGE?read_bridge(e->x[0],g,groups):read4(e->x[0],g);
  unsigned x1=method==BRIDGE?read_bridge(e->x[1],g,groups):read4(e->x[1],g);
  int a=g_pick(s,x0,x1,e->tie,e->explore,e->draw);
  if((unsigned)a>1u)exit(4);
  if(audit&&!e->explore&&s->f.transient){
   out.transient++;
   if(g_open(s)){
    out.opened++;
    out.changes+=a!=g_choose(&s->f,x0,x1,e->tie,0,e->draw,0);
   }
  }
  int y=e->reward[a];
  g_train(s,a?x1:x0,y);
  out.wins+=y>0;
  out.checksum=out.checksum*33u+(unsigned)(2*a+(y>0));
  if(audit){
   if(method==DIRECT)choices[t]=(U)a;
   else out.diff+=choices[t]!=a;
  }
 }
 out.used=method==SLOT?used:groups;
 if(audit){
  Gate empty;
  memset(&empty,0,sizeof empty);
  for(unsigned g=0;g<groups;g++){
   const Gate *s=method!=SLOT?&state[g]:map[g]?&state[map[g]-1u]:&empty;
   if(method==DIRECT)memcpy(reference+g,s,sizeof *s);
   else if(method!=BRIDGE&&memcmp(reference+g,s,sizeof *s)){
    fputs("Final state mismatch\n",stderr);exit(5);
   }
  }
 }
 return out;
}
static Result dispatch(unsigned m,unsigned g,unsigned cap,int audit){
 switch(m){
  case SCAN:return simulate(SCAN,g,cap,audit);
  case SLOT:return simulate(SLOT,g,cap,audit);
  case BRIDGE:return simulate(BRIDGE,g,cap,audit);
  default:return simulate(DIRECT,g,cap,audit);
 }
}
static double median(double *x){
 for(unsigned i=0;i<PASSES;i++)for(unsigned j=i+1;j<PASSES;j++)
  if(x[j]<x[i]){double s=x[i];x[i]=x[j];x[j]=s;}
 return x[PASSES/2];
}
static void run_scale(unsigned seed,unsigned g,unsigned task){
 unsigned n=g>1?4:3,cap=task==SPARSE?g/4:g;
 build(seed,g,task,cap);
 Result check[ARMS];
 check[DIRECT]=dispatch(DIRECT,g,cap,1);
 for(unsigned i=0;i<n;i++)if(i!=DIRECT){
  check[i]=dispatch(i,g,cap,1);
  if(i!=BRIDGE&&(check[i].diff||check[i].wins!=check[DIRECT].wins))exit(6);
 }
 double ns[ARMS][PASSES];
 for(unsigned p=0;p<=PASSES;p++)for(unsigned i=0;i<n;i++){
  unsigned m=(i+p)%n;
  clock_t begin=clock();
  Result z=dispatch(m,g,cap,0);
  sink=z.checksum;
  clock_t elapsed=clock()-begin;
  if(z.wins!=check[m].wins||z.checksum!=check[m].checksum)exit(7);
  if(p)ns[m][p-1]=(double)elapsed*1e9/((double)CLOCKS_PER_SEC*STEPS);
 }
 for(unsigned i=0;i<n;i++){
  unsigned limit=i==SLOT?cap:g;
  size_t bytes=limit*sizeof(Gate)+(i==SLOT?g+1u:0u);
  printf("%u,%s,%s,%u,%u,%u,%zu,%.6f,%.6f,%u,%u,%u,%u,%u,%u\n",4*g,tasks[task],methods[i],
   g,limit,check[SLOT].used,bytes,median(ns[i]),100.*check[i].wins/STEPS,
   (unsigned)STEPS,check[i].diff,check[i].checksum,check[i].transient,check[i].opened,check[i].changes);
 }
}
int main(int argc,char **argv){
 if(argc>2)return 2;
 unsigned seed=argc==2?(unsigned)strtoul(argv[1],NULL,10):8301201u;
 if(!seed)return 2;
 Gate pool[1];
 U map[2]={0},used=0;
 if(slot(pool,map,&used,1,1)!=pool||slot(pool,map,&used,1,0)!=NULL||
    slot(pool,map,&used,1,1)!=pool||used!=1||map[0]!=0)return 8;
 puts("signs,scene,arm,groups,capacity,used,state_bytes,ns_per_step,reward_pct,decisions,differences,checksum,transient_steps,open_steps,changed_steps");
 for(unsigned g=1;g<=MAX_G;g*=4)
  for(unsigned task=0;task<=FLIP;task++)if(g>1||task==LOCAL||task==FLIP)run_scale(seed,g,task);
 return 0;
}
