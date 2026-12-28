#ifndef NET50
#define NET50
#include "node.h"
#define G 16
typedef struct {Node nodes[G];U reward;unsigned active;Byte tick;} Net;
typedef struct {unsigned probes,checks,online;} Fees;
static inline unsigned port(U x,int i){return (unsigned)(x>>(4*i))&15;}
static inline void boot(Net *p,const Byte *ring,unsigned seed){
    *p=(Net){0};
    for(int j=0;j<G;j++){
        int i=ring[j];
        start(p->nodes+i,i,ring[(j+G-1)%G],ring[(j+1)%G],seed^(0x9e3779b9u*(i+1)));
    }
}
static inline int cast50(const Net *p,U x,U y,int tie,int ex,int coin,int mode,Fees *f){
    if(ex)return coin;
    int d=0;
    if(mode==EVENT){
        unsigned live=p->active;
        while(live){
            int i=__builtin_ctz(live);live&=live-1;
            const Node *n=p->nodes+i;
            d+=vote(n,port(y,i),port(y,n->peer))-vote(n,port(x,i),port(x,n->peer));
            if(f)f->online++;
        }
        return d?d>0:tie;
    }
    for(int i=0;i<G;i++){
        const Node *n=p->nodes+i;
        if(n->stage==2){
            d+=vote(n,port(y,i),port(y,n->peer))-vote(n,port(x,i),port(x,n->peer));
            if(f)f->online++;
        }
    }
    return d?d>0:tie;
}
/* Simulator routes requests by address. Only the addressed node replies.
   The reward stream is public. No candidate list or central match ranking. */
static inline void ordered(Net *p,U x,int y,int mode,Fees *f,int reverse){
    for(int i=0;i<G;i++)observe(p->nodes+i,port(x,i));
    p->reward=(p->reward<<1)|(y>0);
    if(++p->tick!=64)return;
    p->tick=0;p->active=0;
    Byte prev[G][6];
    for(int i=0;i<G;i++)for(int k=0;k<6;k++)prev[i][k]=p->nodes[i].book[k];
    for(int ix=0;ix<G;ix++){
        int i=reverse?G-1-ix:ix;
        Node *n=p->nodes+i;
        if(n->stage){
            U remote=p->nodes[n->peer].x[n->b];
            track(n,remote,p->reward,mode);
            if(f)f->checks++;
        }else{
            int best=0;
            for(int j=0;j<(mode==SPARSE?1:mode==DENSE?G-1:2);j++){
                Byte peer=request(n,mode,j,G);
                Mail m=reply(p->nodes+peer,prev[peer],roll(n));
                search(n,&m,peer,j,p->reward,&best,mode);
                if(f)f->probes++;
            }
            nominate(n,best);
        }
        if(n->stage==2)p->active|=1u<<i;
    }
}
static inline void step50(Net *p,U x,int y,int mode,Fees *f){
    ordered(p,x,y,mode,f,0);
}
#endif
