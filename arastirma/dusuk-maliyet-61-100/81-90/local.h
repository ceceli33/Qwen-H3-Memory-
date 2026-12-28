#ifndef LOCAL90
#define LOCAL90
typedef unsigned char Byte;
typedef unsigned long long Word;
_Static_assert(sizeof(Word)==8,"64-bit history");
enum {REST,SEARCH,RECALL,FOCUS};
enum {HOLD,F16,LEARN,ARCHIVE,DECOY,PEER,ALL,CONT,YOKED,SHUFFLE,ONECHECK,LOCAL,LOCAL16,ARMS};
enum {SCAN=192,PROBE=256,DUEL=32};
typedef struct { Byte edge,port; } Key;
typedef struct {Byte width,cut;} Gate;
typedef struct {signed char v[4];} Ports;
typedef struct {
    Word past;
    Key active,old;
    Gate gate;
    Byte have,mode,pos,fill,tried,prior;
    signed char score[4];Byte token[4];
} Node;
typedef struct {Byte edge,port;} Query;
static inline int ones(Word x){
    x-=(x>>1)&0x5555555555555555ull;
    x=(x&0x3333333333333333ull)+((x>>2)&0x3333333333333333ull);
    return (int)((((x+(x>>4))&0x0f0f0f0f0f0f0f0full)*0x0101010101010101ull)>>56);
}
static inline int count_last(Word h,int w){return ones(h>>(64-w));}
static inline int best(const signed char *v){
    int j=0;for(int i=1;i<4;i++)if(v[i]>v[j])j=i;
    return j;
}
static inline int alarm(const Node *n,int m){
    if(n->mode!=REST||m==HOLD)return 0;
    if(m==CONT)return 1;
    if(n->fill<64||(n->fill&15))return 0;
    if(m==F16||m==LOCAL16)return count_last(n->past,16)<8;
    return n->gate.width&&count_last(n->past,n->gate.width)<n->gate.cut;
}
static inline void settled(Node *n,int fire){
    if(n->mode==REST&&n->fill==64&&n->tried){
        if(fire)n->active.port=n->prior;
        else{
            if(n->active.port!=n->prior){n->old=(Key){n->active.edge,n->prior};n->have=1;}
            n->tried=0;
        }
    }
}
static inline void start(Node *n,int m){
    if((m==LOCAL||m==LOCAL16)&&!n->tried)n->mode=FOCUS;
    else n->mode=(n->have&&m!=LEARN&&m!=CONT)?RECALL:SEARCH;
    n->pos=0;n->fill=0;n->past=0;n->tried=0;
    for(int k=0;k<4;k++)n->score[k]=0;
}
static inline Query ask(const Node *n){
    if(n->mode==FOCUS)return (Query){n->active.edge,6};
    if(n->mode==SEARCH)return (Query){n->pos&3,n->pos<SCAN?4:5};
    Key a=(n->mode==RECALL&&(n->pos&1))?n->old:n->active;
    return (Query){a.edge,a.port};
}
static inline int send_port(const Ports *s,Query q,unsigned turn){
    if(q.port==6)return turn&3;
    if(q.port==4)return (turn>>2)&3;
    return q.port==5?best(s->v):q.port;
}
static inline int same(Key a,Key b){return a.edge==b.edge&&a.port==b.port;}
static inline void commit(Node *n,int edge,int port,int m);
/* Local updates use only the chosen reply's correctness and address. */
static inline void feedback(Node *n,Ports *s,int port,int hit,int m){
    (void)m;
    int gain=2*hit-1;
    if(n->mode==REST){
        n->past=(n->past>>1)|((Word)hit<<63);
        if(++n->fill==80)n->fill=64;
    }else if(n->mode==FOCUS){
        if(!n->pos)for(int k=0;k<4;k++)s->v[k]=0;
        s->v[port]+=gain;
        if(++n->pos==48){
            n->prior=n->active.port;
            n->active.port=(Byte)best(s->v);
            n->mode=REST;n->pos=0;
            n->tried=1;
        }
    }else if(n->mode==RECALL){
        n->score[n->pos&1]+=gain;
        if(++n->pos==DUEL){
            if(n->score[1]>n->score[0]){
                Key a=n->old;n->old=n->active;n->active=a;
                n->mode=REST;n->pos=0;
            }else start(n,LEARN);
        }
    }else{
        if(n->pos<SCAN){
            if(n->pos<4)for(int k=0;k<4;k++)s->v[k]=0;
            s->v[port]+=gain;
        }else {n->score[n->pos&3]+=gain;n->token[n->pos&3]=port;}
        if(n->pos==255)n->pos=0;
        else n->pos++;
    }

}
static inline void commit(Node *n,int edge,int port,int m){
    n->tried=0;
    Key next={(Byte)edge,(Byte)port};
    if(!same(n->active,next)){
        n->old=n->active;
        if(m==DECOY)n->old.port=(n->old.port+1)&3;
        n->have=1;n->active=next;
    }
    n->mode=REST;n->pos=0;n->fill=0;n->past=0;
}
#endif
