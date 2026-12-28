/* A route is a sequence of private, relative port choices. The learner never
   receives the node id, the target, the clock, the phase or the graph. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef unsigned char B;
typedef unsigned short Path;
typedef unsigned int Word;
_Static_assert(sizeof(Word)==4 && sizeof(Path)==2,"32/16");
enum {HOPS=6,PH=256,ROOTS=256,MAXN=64,EMPTY=0xffff};
enum {FIXED,RETURN,WEAK,FAST,NOISE,NOVEL,SCENES};
static const char *const names[]={"stable","return","weak","fast","noise","novel"};
enum {RANDOM,LOCK,REPLACE,CACHE,ARMS};
static const char *const arm[]={"random","lock","replace","cache"};
typedef struct {Path now,last,other; B credit;} State;
typedef struct {Path a,b;int take;} Move;
typedef struct {B edge[MAXN][4];} Graph;
typedef struct {int first,taken,used,correct,base,early,tail,lag;} Stats;
static Word next(Word *x){
    Word y=*x;y^=y<<13;y^=y>>17;y^=y<<5;*x=y;return y;
}
static int bits(Word v){
    v-=(v>>1)&0x55555555u;
    v=(v&0x33333333u)+((v>>2)&0x33333333u);
    return (int)((((v+(v>>4))&0x0f0f0f0fu)*0x01010101u)>>24);
}
static void graph(Graph *g, int n,Word *r){
    int a[MAXN];
    for(int i=0;i<n;i++)a[i]=i;
    for(int j=0;j<4;j+=2){
        for(int i=n-1;i>0;i--){
            int k=next(r)%(i+1),t=a[k];a[k]=a[i];a[i]=t;
        }
        for(int i=0;i<n;i++){
            int x=a[i],y=a[(i+1)%n];
            g->edge[x][j]=y;g->edge[y][j+1]=x;
        }
    }
}
static int remote(const Graph *g,int n,Word *r,int skip){
    for(;;){
        int j=next(r)%n,near=!j||j==skip;
        for(int k=0;k<4;k++)near|=(g->edge[0][k]==j);
        if(!near)return j;
    }
}
/* Return using the reverse paired ports of the outward packet. */
static int follow(const Graph *g,Path p){
    int x=0;assert(p<4096);
    for(int k=0;k<HOPS;k++)x=g->edge[x][(p>>(2*k))&3];
    int y=x;
    for(int k=HOPS-1;k>=0;k--)y=g->edge[y][((p>>(2*k))&3)^1];
    assert(y==0);return x;
}
static Move choose(const State *s,int m,Word dice){
    Move a={dice&4095,(dice>>12)&4095,m==RANDOM};
    if(m==RANDOM)return a;
    if(s->credit){a.a=s->now;a.take=1;}
    if(m==CACHE&&s->other!=EMPTY&&!(dice>>29))a.b=s->other;
    return a;
}
static void feedback(State *s,int m,Move a,int wins,int probe){
    if(m==RANDOM||(m==LOCK&&s->credit))return;
    int c=s->credit+wins-24;
    if(c<=0){
        if(probe<=24){s->credit=0;return;}
        s->now=a.b;c=probe-24;
    }else s->now=a.a;
    s->credit=(B)(c>16?16:c);
    if(m==CACHE&&c>=16&&s->last!=s->now){
        s->other=s->last;s->last=s->now;
    }
}
static void trial(Word seed,int n,int sc){
    Word r=seed;Graph g;graph(&g,n,&r);
    int first=remote(&g,n,&r,-1),second=remote(&g,n,&r,first);
    int third;do {third=remote(&g,n,&r,first);}while(third==second);
    B seen[ARMS][MAXN]={{0}};int distinct[ARMS]={0};
    State h[ARMS];for(int m=0;m<ARMS;m++)h[m]=(State){EMPTY,EMPTY,EMPTY,0};
    for(int phase=0;phase<3;phase++){
        Stats v[ARMS]={0};
        for(int m=0;m<ARMS;m++)v[m].lag=PH;
        for(int t=0;t<PH;t++){
            int fresh=remote(&g,n,&r,-1);
            int target=sc==NOISE?-1:sc==FAST?fresh:phase==1&&sc!=FIXED?second:first;
            if(sc==NOVEL&&phase==2)target=third;
            Word dice=next(&r),truth=next(&r),z=next(&r);
            Word local=truth^(z&next(&r));
            Word packet[MAXN];
            for(int j=0;j<n;j++)packet[j]=next(&r);
            Word a=next(&r),b=next(&r),c=next(&r),d=next(&r);
            if(target>=0)packet[target]=truth^(a&b&(sc==WEAK?(c|d):(c&d)));
            int base=32-bits(local^truth);
            for(int m=0;m<ARMS;m++){
                Move k=choose(h+m,m,dice);
                int x=follow(&g,k.a),y=follow(&g,k.b);
                if(!seen[m][x]){seen[m][x]=1;distinct[m]++;}
                if(!seen[m][y]){seen[m][y]=1;distinct[m]++;}
                Word answer=packet[x],probe=packet[y];
                Word pred=k.take?answer:local;
                /* Only now reveal the outcomes. */
                int hit=k.take&&x==target,correct=32-bits(pred^truth);
                Stats *p=v+m;
                p->first+=x==target;p->taken+=hit;p->used+=k.take;
                p->base+=base;p->correct+=correct;p->early+=(t<32)*(correct-base);
                p->tail+=(t>=PH-64)*(correct-base);
                if(hit&&p->lag==PH)p->lag=t;
                feedback(h+m,m,k,32-bits(answer^truth),32-bits(probe^truth));
            }
        }
        for(int m=0;m<ARMS;m++){
            Stats p=v[m];
            assert(p.taken<=p.used&&p.used<=PH&&p.taken<=p.first);
            printf("%u,%d,%s,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%zu,%d\n",
                seed,n,names[sc],phase,arm[m],PH,p.first,p.taken,p.used,p.base,
                p.correct,p.early,p.tail,p.lag,4*HOPS*PH,sizeof(State),distinct[m]);
        }
    }
}
int main(void){
    puts("seed,n,scene,phase,arm,ticks,first_hit,used_hit,used,base_correct,correct,early32_net,tail64_net,lag_capped,hop_count,state_bytes,cumulative_distinct");
    for(int n=16;n<=64;n*=4)for(int sc=0;sc<SCENES;sc++)
        for(int j=0;j<ROOTS;j++)trial(81900101u+1000000u*(j/128)+(j%128),n,sc);
    return 0;
}
