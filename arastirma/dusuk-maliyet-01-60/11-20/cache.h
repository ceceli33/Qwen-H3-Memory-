#ifndef QHM_CACHE
#define QHM_CACHE
#include "active.h"
#include "fast.h"
/* Cached opinions implement act_score, including the same guarded abstention.
   Global reward bias can veto a link, not the temporary consensus prediction. */
typedef struct {
    Active base;
    short offset;
    unsigned short lead,other;
} Cache;
static inline unsigned short stamp(int id){
    return id?(unsigned short)route(absq(id)-1,id):0;
}
static inline void cache_train(Cache *c,unsigned x,int y,int guard){
    Active *s=&c->base;
    act_train(s,x,y);
    if(s->n)return;
    if(guard){
        c->offset+=(short)(2*(int)pop(s->plane[4])-32);
        int j=absq(act_link(s))-1;
        if(j>=0&&absq(s->votes[j])-absq(c->offset)<16)s->accepted=0;
    }
    c->lead=stamp(s->best);
    c->other=s->accepted?c->lead:stamp(s->rival);
}
/* Before the first block both masks are 0. All scores tie. */
static inline int cache_pick(const Cache *c,unsigned x0,unsigned x1,int e,int draw,int tie,int directed){
    unsigned a=c->lead,b=c->other;
    if(e){
        if(!directed)return draw;
        unsigned d=a^b;
        int f=(int)((d>>x0)&1u),g=(int)((d>>x1)&1u);
        return f==g?draw:g;
    }
    int v0=(int)(((a>>x0)&1u)+((b>>x0)&1u));
    int v1=(int)(((a>>x1)&1u)+((b>>x1)&1u));
    return v0==v1?tie:v1>v0;
}
#endif
