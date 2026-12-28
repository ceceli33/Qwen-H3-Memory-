#ifndef ENGINE100
#define ENGINE100
typedef unsigned char B;
typedef unsigned short Bits;
_Static_assert(sizeof(Bits)==2 && sizeof(B)==1,"16 lanes");
enum {MAX=256,LANES=16,ROUTES=4,INPUTS=5,NONE=255};
enum {FULL, POLL, READY, SCAN, FEED, AUTO, FORGET, ONE, BROAD, EAGER, BLIND, ARMS};
typedef struct { Bits x[INPUTS]; } Packet;
typedef struct { B path, sign; } Skill;
typedef struct {
    Skill live,old[2],trial;
    Bits last;
    signed char corr[ROUTES][INPUTS];
    B age;
} Cell;
typedef struct { B near[2],far[4]; } Links;
typedef struct {B id[MAX],in[MAX];int size;} Queue;
typedef struct {
    Cell c[MAX]; Bits out[MAX];
    B sub[MAX]; Queue now,later,post;
} Net;
typedef struct {
    unsigned steps,win,fresh,hit,compute,probes,alarms,restore,change,closed;
    unsigned near_fix,far_fix,bad,first,firsthit;
    unsigned pre,reply,quiet,first_diag,first_key;
    B seen[MAX];
    B *busy;
} Count;
static inline int bits(Bits value){
    unsigned x=value;
    x-=(x>>1)&0x5555u;
    x=(x&0x3333u)+((x>>2)&0x3333u);
    x=(x+(x>>4))&0x0f0fu;
    return (int)((x+(x>>8))&31);
}
/* Binary threshold neuron, 16 independent lanes. sign=1 negates the input. */
static inline Bits neuron(const Packet *p,unsigned sign){
    Bits a=p->x[0]^-(sign&1),b=p->x[1]^-((sign>>1)&1);
    Bits c=p->x[2]^-((sign>>2)&1),d=p->x[3]^-((sign>>3)&1);
    Bits e=p->x[4]^-((sign>>4)&1);
    Bits ab=a&b,cd=c&d,any1=a|b,any2=c|d;
    return (ab&any2)|(cd&any1)|(e&(ab|cd|(any1&any2)));
}
static inline int endpoint(const Links *l,int d,int r){
    int mid=l[d].near[r&1];return l[mid].far[r];
}
static inline void touch(Count *a,const Links *l,int d,int r){
    a->busy[d]=a->busy[l[d].near[r&1]]=a->busy[endpoint(l,d,r)]=1;
}
static inline void enqueue(Queue *q,int d){
    if(!q->in[d]){q->in[d]=1;q->id[q->size++]=(B)d;}
}
static inline void notify(Net *v,const Links *l,int src){
    unsigned mask=v->sub[src];
    for(int r=0;mask;r++,mask>>=1)if(mask&1){
        int mid=l[src].far[r^1],d=l[mid].near[1-(r&1)];
        enqueue(&v->now,d);
    }
}
static inline int eq(Skill a,Skill b){return a.path==b.path&&a.sign==b.sign;}
static inline void clear_fit(Cell *c){c->trial.path=NONE;c->age=0;}
static inline Skill fit(Cell *c,const Packet *p,int r,Bits y){
    unsigned mask=0;
    for(int i=0;i<INPUTS;i++){
        int z=(c->age?c->corr[r][i]:0)+2*bits(p->x[i]^y)-LANES;
        c->corr[r][i]=(signed char)z;
        mask|=(z>0)<<i;
    }
    return (Skill){r,mask};
}
static inline void install(Net *v,const Links *l,int d,Skill key,int m,int from){
    Cell *c=v->c+d;Skill old=c->live;
    if(from==1)c->old[1].path=NONE;
    if(from!=0)c->old[1]=c->old[0];
    c->old[0]=old;
    if(m==ONE||m==FORGET)c->old[1].path=NONE;
    if(m==FORGET)c->old[0].path=NONE;
    if(old.path!=NONE)v->sub[endpoint(l,d,old.path)]&=(B)~(1u<<old.path);
    v->sub[endpoint(l,d,key.path)]|=(1u<<key.path);
    c->live=key;clear_fit(c);
    enqueue(&v->later,d);
}
static inline int mismatch(const Packet *x,const Links *l,int d,Skill key,Bits y){
    return bits(neuron(&x[endpoint(l,d,key.path)],key.sign)^y);
}
/* After all decisions are locked. Only one update per distinct consecutive
   failed target packet. Archive tests precede cold training. */
static inline int repair(Net *v,const Links *l,const Packet *x,int d,Bits y,int m,Count *a){
    Cell *c=v->c+d;
    if(c->live.path!=NONE&&bits(v->out[d]^y)<3){clear_fit(c);return 0;}
    if(c->age&&c->last==y)return 0;
    if(a)a->alarms++;
    c->last=y;
    for(int i=0;i<2;i++)if(c->old[i].path!=NONE){
        if(a){a->probes++;touch(a,l,d,c->old[i].path);}
        if(!mismatch(x,l,d,c->old[i],y)){
            install(v,l,d,c->old[i],m,i);
            if(a)a->restore++;
            return 1;
        }
    }
    if(c->trial.path!=NONE){
        if(a){a->probes++;touch(a,l,d,c->trial.path);}
        if(!mismatch(x,l,d,c->trial,y)){
            install(v,l,d,c->trial,m,-1);return 2;
        }
    }
    if(c->age>=6)c->age=0;
    int best=LANES+1,first=c->live.path==NONE?0:c->live.path;
    Skill choice={NONE,0};
    for(int i=0;i<ROUTES;i++){
        int r=(first+i)&3;
        const Packet *p=&x[endpoint(l,d,r)];
        Skill candidate=fit(c,p,r,y);int loss=bits(neuron(p,candidate.sign)^y);
        if(a){a->probes++;touch(a,l,d,r);}
        if(loss<best){choice=candidate;best=loss;}
        if(!i&&!c->age&&c->live.path!=NONE&&loss==0&&m!=BROAD){
            for(int j=0;j<ROUTES;j++)if(j!=r)
                for(int k=0;k<INPUTS;k++)c->corr[j][k]=0;
            break;
        }
    }
    c->age++;
    c->trial=choice;
    if(m==EAGER&&best<=1){
        install(v,l,d,choice,m,-1);return 3;
    }
    return 0;
}
#endif
