#ifndef LOCAL70_H
#define LOCAL70_H
typedef unsigned long long U;
typedef unsigned char B;
typedef struct { B addr[15],count; } Book;
typedef struct {
    signed char slow[15],fast[15];
    signed char regret;
    B tried,miss;
} Row;
typedef struct {Book book;Row table[7];} Agent;
enum {SELF,LOCAL,FULL,UNIFORM,LOUD,ONE,STATIC,SLOW,FAST,TRACE,TRACEALL,ARMS};
typedef struct {int key,n;B peer[2];int change;} Action;
static inline int bits(U v){
    v-=(v>>1)&0x5555555555555555ull;
    v=(v&0x3333333333333333ull)+((v>>2)&0x3333333333333333ull);
    return (int)((((v+(v>>4))&0x0f0f0f0f0f0f0f0full)*0x0101010101010101ull)>>56);
}
static inline int cap(int x,int l,int h){return x<l?l:x>h?h:x;}
static inline void begin(Agent *s,B a,B b){
    *s=(Agent){.book={{a,b},2}};
}
static inline int signature(const U e[4],int m){
    if(m==LOUD){
        int worst=-1,idx=0;
        for(int i=0;i<4;i++)if(bits(e[i])>worst){worst=bits(e[i]);idx=i;}
        return idx;
    }
    if(m==ONE)return 0;
    int min=65,key=6,k=0;
    for(int i=0;i<4;i++)for(int j=i+1;j<4;j++,k++){
        int d=bits(e[i]^e[j]);if(d<min){min=d;key=k;}
    }
    return min<=19?key:6;
}
static inline int awake(const Row *r,unsigned coin){
    /* Every error pattern is given an initial trial period. */
    return r->tried<24||r->miss<6||(coin&7)==0;
}
static inline Action ask(const Agent *s,const U e[4],const unsigned rnd[4],int m){
    Action a={0};
    if(m==SELF)return a;
    a.key=signature(e,m);
    const Row *r=s->table+a.key;
    a.change=m==FAST||(m!=SLOW&&r->regret>0);
    if(m!=FULL&&m!=UNIFORM&&m!=LOUD&&m!=ONE&&m!=STATIC&&!awake(r,rnd[0]))return a;
    a.n=2;
    int best=0;unsigned top=0;
    for(int j=0;j<s->book.count;j++){
        B id=s->book.addr[j];int k=id-1;
        unsigned score=(unsigned)(a.change?r->fast[k]:r->slow[k]);
        if(score>top){top=score;best=j;}
    }
    int i=(int)(rnd[1]%s->book.count);
    if(m!=UNIFORM&&top>0&&(rnd[3]&31)!=0)i=best;
    int j=(i+1+rnd[2]%(s->book.count-1))%s->book.count;
    a.peer[0]=s->book.addr[i];a.peer[1]=s->book.addr[j];
    return a;
}
static inline void refer(Book *b,B addr){
    if(!addr||b->count==15)return;
    for(int j=0;j<b->count;j++)if(b->addr[j]==addr)return;
    b->addr[b->count++]=addr;
}
/* h denotes the number of mistakes saved on a NEW 64-sample window.
   Both predictions predate h. A failed prediction costs credit. */
static inline void adapt(Row *r,int k,int h){
    int hit=h>=6,slow=r->slow[k],fast=r->fast[k];
    int cost_s=(hit!=(slow>=4)),cost_f=(hit!=(fast>=4));
    r->regret=cap(7*r->regret/8+4*(cost_s-cost_f),-24,24);
    r->slow[k]=cap(slow+(hit?5:-1),0,12);
    r->fast[k]=cap(fast+(hit?8:-7),0,12);
}
typedef struct {B mask[2];int choice;} Match;
static inline Match match(const U err[4],const U history[2],int n){
    Match a={{0,0},-1};int max=0;
    for(int j=0;j<n;j++){
        int sum=0;
        for(int k=0;k<4;k++){
            int gain=bits(err[k])-bits(err[k]^history[j]);
            if(gain>=5){a.mask[j]|=1<<k;sum+=gain;}
        }
        if(sum>max){max=sum;a.choice=j;}
    }
    return a;
}
static inline void learn(Agent *s,Action a,Match b,const int save[2],const B hints[2],int m){
    if(!a.n)return;
    Row *r=s->table+a.key;
    if(r->tried<255)r->tried++;
    int success=0;
    for(int j=0;j<a.n;j++){
        if(m!=STATIC)refer(&s->book,hints[j]);
        if(m!=UNIFORM)adapt(r,a.peer[j]-1,b.mask[j]?save[j]:0);
        success|=save[j]>=6;
    }
    r->miss=success?0:cap(r->miss+1,0,255);
}
#endif
