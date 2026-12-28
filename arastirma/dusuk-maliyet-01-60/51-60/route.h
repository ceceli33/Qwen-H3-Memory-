#ifndef ROUTE60_H
#define ROUTE60_H
typedef unsigned long long Word;
typedef unsigned char Byte;
enum {RANDOM,RELAY,PEER,BOTH,GLOBAL,RESET,SHAM,REOPEN,ARMS};
typedef struct {signed char credit[4][4];} Table;
typedef struct {Table owner,broker[4];} Route;
/* One four-way choice. No peer contents or identity of the goal available. */
static inline int choose(const Table *t,int context,int mask,unsigned rnd,int learn){
    int top=-128,choices[4]={0},n=0;
    if((rnd&15)==0)learn=0;
    for(int i=0;i<4;i++)if(mask&(1<<i)){
        int s=learn?t->credit[context][i]:0;
        if(s>top){top=s;n=0;}
        if(s==top)choices[n++]=i;
    }
    if(!n)return -1;
    return choices[(rnd>>4)%n];
}
static inline int correlation(Word v){
    v-=(v>>1)&0x5555555555555555ull;
    v=(v&0x3333333333333333ull)+((v>>2)&0x3333333333333333ull);
    return 2*(int)((((v+(v>>4))&0x0f0f0f0f0f0f0f0full)*0x0101010101010101ull)>>56)-64;
}
static inline void bump(Table *t,int c,int i,int step){
    int a=t->credit[c][i]+step;
    t->credit[c][i]=(signed char)(a>12?12:a<0?0:a);
}
typedef struct {int b,j;} Address;
static inline Address route(const Route *r,int c,int mode,int used[4],unsigned rb,unsigned rj){
    int mask=0;
    for(int b=0;b<4;b++)if(used[b]!=15)mask|=1<<b;
    if(mode==GLOBAL)c=0;
    int b=choose(&r->owner,c,mask,rb,mode!=RANDOM&&mode!=PEER);
    int j=choose(r->broker+b,c,15^used[b],rj,mode!=RANDOM&&mode!=RELAY);
    used[b]|=1<<j;
    return (Address){b,j};
}
/* Local reward alignment on the requested trace only. No oracle bit. */
static inline void update(Route *r,int c,int mode,Address a,int h){
    if(mode==GLOBAL)c=0;
    int gain=h>=18?6:h>=10?1:(mode==REOPEN&&h<=0?-5:-1);
    if(mode!=RANDOM&&mode!=PEER)bump(&r->owner,c,a.b,gain);
    if(mode!=RANDOM&&mode!=RELAY)bump(&r->broker[a.b],c,a.j,gain);
}
#endif
