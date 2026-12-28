/* Dominant signed feature, fixed episode of up to 1024 trials.
   No labels of unchosen options, no clock, no environment parameters. */
#ifndef QHM_ACT
#define QHM_ACT
#include "edge.h"
_Static_assert(sizeof(short)==2,"16-bit short required");
typedef struct {
    unsigned plane[5];
    short votes[10];
    I best, rival, accepted;
    U n;
} Active;
static inline int opinion(int id,unsigned x){
    if(!id)return 0;
    int v=feature(x,absq(id)-1);
    return id<0?-v:v;
}
static inline int act_link(const Active *s){return s->accepted;}
static inline int act_score(const Active *s,unsigned x){
    /* An ambiguous pair can still predict when BOTH hypotheses agree. */
    int q=opinion(s->best,x);
    return s->accepted || q==opinion(s->rival,x) ? q : 0;
}
static inline int act_pick(const Active *s,unsigned x0,unsigned x1,
                           int explore,int draw,int tie,int directed){
    if(explore){
        if(!directed||!s->best||s->accepted)return draw;
        int d0=opinion(s->best,x0)!=opinion(s->rival,x0);
        int d1=opinion(s->best,x1)!=opinion(s->rival,x1);
        return d0!=d1?d1:draw;
    }
    int d=act_score(s,x1)-act_score(s,x0);
    return d?d>0:tie;
}
static inline void act_train(Active *s,unsigned x,int y){
    for(int j=0;j<4;j++)s->plane[j]=(s->plane[j]<<1)|((x>>j)&1);
    unsigned r=s->plane[4]=(s->plane[4]<<1)|(unsigned)(y>0);
    if(++s->n!=32)return;
    s->n=0;
    for(int j=0;j<4;j++)s->votes[j]+=(short)(32-2*(int)pop(s->plane[j]^r));
    int p=4;
    for(int j=0;j<3;j++)for(int k=j+1;k<4;k++)
        s->votes[p++]+=(short)(2*(int)pop(s->plane[j]^s->plane[k]^r)-32);
    int a=-1,b=-1,u=0,v=0;
    for(int j=0;j<10;j++){
        int t=absq(s->votes[j]),id=s->votes[j]<0?-j-1:j+1;
        if(t>a){b=a;v=u;a=t;u=id;}
        else if(t>b){b=t;v=id;}
    }
    s->best=(I)u;
    s->rival=(I)v;
    s->accepted=(I)(a>=112&&a-b>=16?u:0);
}
#endif
