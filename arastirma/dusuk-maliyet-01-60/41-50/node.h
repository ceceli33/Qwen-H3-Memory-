#ifndef NODE50
#define NODE50
typedef unsigned long long U;
typedef unsigned char Byte;
typedef struct {
    U x[4];
    unsigned rng;
    short sum,first;
    Byte self,book[6],peer,a,b,flip,stage,age;
} Node;
typedef struct {U x[4];Byte reply;} Mail;
enum {LOCAL,FIXED,DIRECT,BRIEF,SHAM,SPARSE,EVENT,DENSE,LEGACY,COUNT};
static inline unsigned roll(Node *n){
    unsigned x=n->rng;x^=x<<13;x^=x>>17;x^=x<<5;return n->rng=x;
}
static inline void start(Node *n,Byte id,Byte prev,Byte next,unsigned seed){
    *n=(Node){.rng=seed|1u,.self=id,.book={prev,next,prev,next,prev,next}};
}
static inline int agreements(U v){
    v-=(v>>1)&0x5555555555555555ull;
    v=(v&0x3333333333333333ull)+((v>>2)&0x3333333333333333ull);
    return 2*(int)((((v+(v>>4))&0x0f0f0f0f0f0f0f0full)*0x0101010101010101ull)>>56)-64;
}
static inline void observe(Node *n,unsigned nibble){
    for(int k=0;k<4;k++)n->x[k]=(n->x[k]<<1)|((nibble>>k)&1);
}
static inline Byte request(Node *n,int mode,int j,int size){
    if(mode==DENSE)return (Byte)((n->self+j+1)%size);
    if(mode==FIXED)return n->book[j];
    unsigned x=roll(n);
    if(mode==DIRECT)return (Byte)((n->self+1+x%(size-1))%size);
    if((x&14u)==0)return n->book[j];
    return n->book[2+2*j+(x&1)];
}
static inline Mail reply(const Node *other,const Byte *book,unsigned ticket){
    Mail m={{other->x[0],other->x[1],other->x[2],other->x[3]},book[ticket%6]};
    return m;
}
static inline void search(Node *n,const Mail *m,Byte peer,int j,U r,int *best,int mode){
    if(mode!=FIXED && mode!=DENSE && mode!=DIRECT && m->reply!=n->self){
        int seen=0;
        for(int z=0;z<6;z++)seen|=n->book[z]==m->reply;
        if(!seen)n->book[2+2*j+(roll(n)&1)]=m->reply;
    }
    for(int a=0;a<4;a++)for(int b=0;b<4;b++){
        int h=agreements(n->x[a]^m->x[b]^r);
        int v=h<0?-h:h;
        if(v>*best){*best=v;n->a=a;n->b=b;n->peer=peer;n->flip=h<0;}
    }
}
static inline void nominate(Node *n,int best){
    if(best>=20){n->stage=1;n->sum=n->age=0;}
}
static inline void track(Node *n,U remote,U r,int mode){
    int h=agreements(n->x[n->a]^remote^r);
    if(n->flip)h=-h;
    if(n->stage==2){
        int s=(3*n->sum)/4+h-7;
        if(s<=0)n->stage=0;
        else n->sum=s>56?56:s;
        return;
    }
    n->sum+=h;n->age++;
    if(n->age==2)n->first=n->sum;
    if((n->age==2 && n->sum>=54)||
       (n->age==4 && n->sum>=66 && n->sum-n->first>=20)){
        n->stage=2;n->sum=42;
    }else if((n->age==1&&h<=0)||(n->age==2&&(mode==BRIEF||n->sum<14))||n->age>=4)n->stage=0;
}
static inline int vote(const Node *n,unsigned mine,unsigned peer){
    return ((mine>>n->a)^(peer>>n->b)^n->flip)&1?-1:1;
}
#endif
