#ifndef QHM_LEARN80
#define QHM_LEARN80
typedef unsigned long long U;
typedef unsigned char B;
_Static_assert(sizeof(U)==8,"64 bits");
enum {SELF,DICE,ASK,GIVE,JOINT,GATE,SINGLE,FIXED,SHORT,MID,LONG,ONLYA,ONLYB,SHAM,LISTEN,BLIND,GUARD,FROZEN,SPLIT,ARMS};
typedef struct {U x[8],win;} Block;
typedef struct {B a,b,degree; signed char value[4];} Rule;
typedef struct {Block ring[16];Rule rule[3];short score[3];B pos,filled,cursor;} Need;
typedef struct {signed char strength[4][4];} Send;
typedef struct {Need learner;Send sender;B history[4];unsigned short recent;B count;} Unit;
static inline int pop(U x){
    x-=(x>>1)&0x5555555555555555ull;
    x=(x&0x3333333333333333ull)+((x>>2)&0x3333333333333333ull);
    return (int)((((x+(x>>4))&0x0f0f0f0f0f0f0f0full)*0x0101010101010101ull)>>56);
}
static inline int limit(int x,int a,int b){return x<a?a:x>b?b:x;}
static inline int value(Rule r,int x){
    int k=r.degree?((x>>r.a)&1):0;
    if(r.degree==2)k|=((x>>r.b)&1)*2;
    return r.value[k];
}
static inline int window(const Need *s,int arm){
    if(arm==SHORT||arm==MID||arm==LONG)return arm-SHORT;
    int k=0;
    for(int i=1;i<3;i++)if(s->score[i]>=s->score[k])k=i;
    return k;
}
/* Fit signed future gain, not the hidden task label. Search only local lags.
   Each candidate has a free table, including non-monotone functions. */
static inline Rule fit(const Need *s,int blocks,int arm){
    int best=-99999;Rule out={0};
    if(blocks>s->filled)blocks=s->filled;
    int cost=blocks<=1?5:blocks<=4?10:20;
    for(int a=-1;a<8;a++)for(int b=a;b<(a<0?0:8);b++){
        int deg=a<0?0:b==a?1:2;
        if(arm==BLIND&&deg)continue;
        if(arm==SINGLE&&deg>1)continue;
        if(arm==FIXED&&(a!=0||b!=1))continue;
        int n[4]={0},balance[4]={0};
        for(int j=0;j<blocks;j++){
            const Block *p=&s->ring[(s->cursor+15-j)&15];
            U l=deg?p->x[a]:0,h=deg==2?p->x[b]:0;
            U v[4]={~l&~h,l&~h,~l&h,l&h};
            for(int k=0;k<(1<<deg);k++){
                int count=pop(v[k]);
                n[k]+=count;balance[k]+=2*pop(v[k]&p->win)-count;
            }
        }
        int v=-cost*deg;
        for(int k=0;k<(1<<deg);k++)v+=balance[k]<0?-balance[k]:balance[k];
        if(v>best){
            best=v;out.a=a<0?0:a;out.b=b<0?0:b;out.degree=deg;
            for(int k=0;k<4;k++)out.value[k]=(signed char)(64*balance[k]/(n[k]+4));
        }
    }
    return out;
}
static inline void add(Need *s,B x,int gain,int arm){
    if(!gain)return;
    for(int k=0;k<3;k++){
        int v=value(s->rule[k],x);
        s->score[k]=(short)(63*s->score[k]/64+(v>0?gain:-gain)*8);
    }
    Block *p=&s->ring[s->cursor];
    for(int i=0;i<8;i++)p->x[i]=(p->x[i]<<1)|((x>>i)&1);
    p->win=(p->win<<1)|(gain>0);
    if(++s->pos!=64)return;
    s->pos=0;s->cursor=(s->cursor+1)&15;
    if(s->filled<16)s->filled++;
    for(int k=0;k<3;k++){
        if(k>0&&s->filled<=(k==1?1:4))s->rule[k]=s->rule[k-1];
        else s->rule[k]=fit(s,1<<(2*k),arm);
    }
}
static inline int active(int m,int side){
    return m!=SELF&&m!=DICE&&!(m==ONLYA&&side==1)&&!(m==ONLYB&&side==0);
}
static inline int request(const Unit *s,unsigned r,int arm,int side){
    if(arm==SELF)return -1;
    int at=(r>>8)&3;
    if(!active(arm,side)||arm==GIVE||(r&15)==0)return at;
    Rule rule=s->learner.rule[window(&s->learner,arm)];
    int best=-99,result=at;
    for(int i=0;i<4;i++){
        int j=(at+i)&3,v=value(rule,s->history[j]);
        if(v>best){best=v;result=j;}
    }
    if(arm==GATE&&s->learner.filled&&best<=0)return -1;
    return result;
}
static inline int channel(const Unit *s,int target,unsigned r,int arm,int side){
    int at=(r>>8)&3;
    if(!active(arm,side)||arm==ASK||(r&15)==0)return at;
    int best=-99,result=at;
    for(int i=0;i<4;i++){
        int j=(at+i)&3,v=s->sender.strength[target][j];
        if(v>best){best=v;result=j;}
    }
    return result;
}
static inline void reward(Send *s,int target,int port,int gain){
    int z=s->strength[target][port];
    s->strength[target][port]=(signed char)limit(z+gain,-12,12);
}
#endif
