#ifndef QHM30_GATE
#define QHM30_GATE
#ifndef QHM30_EMBED
#include "edge.h"
#endif
#include "fast.h"
/* Signed local weight for the current transient prediction.
   The learner receives chosen x and y only. One update every 8 outcomes.
   Explicitly drop credit when the transient prediction changes identity. */
typedef struct {Fast f; I credit;} Gate;
static inline int g_open(const Gate *s){
    return s->f.transient && s->credit>=6;
}
static inline int g_choose(const Fast *f,unsigned x0,unsigned x1,int tie,int explore,int draw,int allow){
    if(explore)return draw;
    unsigned a=f->hi,b=(!f->transient||allow)?f->lo:0;
    int left=2*(int)((a>>x0)&1u)+(int)((b>>x0)&1u);
    int right=2*(int)((a>>x1)&1u)+(int)((b>>x1)&1u);
    return left==right?tie:right>left;
}
static inline int g_pick(const Gate *s,unsigned x0,unsigned x1,int tie,int explore,int draw){
    return g_choose(&s->f,x0,x1,tie,explore,draw,g_open(s));
}
/* For the old candidate, agreement with selected outcome is +1.
   Dissent is -1. Credit can recover while muted. */
static inline void g_train(Gate *s,unsigned chosen,int y){
    Fast *f=&s->f;
    unsigned id=f->transient,mask=f->lo;
    if(id && (f->n&7)==7){
        static const U p[10]={0,1,2,3,0,0,0,1,1,2};
        static const U q[10]={0,1,2,3,1,2,3,2,3,3};
        unsigned j=id-1;
        unsigned signs=f->plane[p[j]];
        if(j>=4)signs=~(signs^f->plane[q[j]]);
        if(mask!=route((int)j,1))signs=~signs;
        unsigned errors=((signs^f->plane[4])&127u);
        int last=(((mask>>chosen)&1u)!=(unsigned)(y>0));
        int gain=8-2*((int)pop(errors)+last);
        s->credit=(I)((3*(int)s->credit)/4+gain);
    }
    fast_update(f,chosen,y,1);
    if(id!=f->transient||mask!=f->lo)s->credit=0;
}
#endif
