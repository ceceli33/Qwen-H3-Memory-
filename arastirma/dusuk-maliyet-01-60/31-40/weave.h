#ifndef QHM_WEAVE
#define QHM_WEAVE
#include "cover.h"
/* Delay credit for each proposed link by exactly three fresh blocks.
   Discovery stays open during verification. Older slots never use a
   candidate's nomination observations to approve it. */
typedef struct {short id[3];signed char sum[3];} Queue40;
typedef struct {Cover base;Queue40 checks;} Weave;
static inline void pipeline(Bridge *s,unsigned *ext,Queue40 *q,BWord x,int y){
    if(s->live){b_track(s,x,y);return;}
    for(int i=0;i<3;i++)if(q->id[i])
        q->sum[i]+=(signed char)(b_sign(q->id[i],x)*y);
    int memo=b_memory(s);
    if(memo)s->acc+=(signed char)(b_sign(memo,x)*y);
    search40(s,ext,16,0,x,y);
    if(s->n)return;
    if(q->id[2]&&q->sum[2]>=38){
        s->pending=q->id[2];b_commit(s);
        for(int j=0;j<3;j++){q->id[j]=0;q->sum[j]=0;}
        return;
    }
    for(int j=2;j>0;j--){
        q->id[j]=q->id[j-1];q->sum[j]=q->sum[j-1];
    }
    q->id[0]=memo&&s->acc>=14?(short)memo:s->pending;
    q->sum[0]=0;s->acc=0;s->pending=0;
}
static inline void weave_train(Weave *w,BWord x,int y){
    pipeline(&w->base.s,w->base.ext,&w->checks,x,y);
}
#endif
