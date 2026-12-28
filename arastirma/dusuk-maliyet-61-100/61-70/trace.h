#ifndef TRACE70_H
#define TRACE70_H
#include "local.h"
/* Local, signed weights from all six co-error counts to a peer.
   No argmin, class label or pair lookup. */
typedef struct {Book book;signed char w[15][6];B confidence[15];B warm;} Trace;
typedef struct {int x[6];Action a;} Query;
static inline Query request70(const Trace *s,const U e[4],const unsigned rnd[4],int mode){
    Query q={0};int z=0;
    for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)
        q.x[z++]=cap(27-bits(e[i]^e[j]),-8,16);
    int best=0,idx=0;
    for(int j=0;j<s->book.count;j++){
        int peer=s->book.addr[j]-1;
        if(!s->confidence[peer])continue;
        int v=0;
        for(int k=0;k<6;k++)v+=s->w[peer][k]*q.x[k];
        v=v*cap(s->confidence[peer],0,4)/4;
        if(v>best){best=v;idx=j;}
    }
    if(mode!=TRACEALL && s->warm>=192 && best<75 && (rnd[0]&7))return q;
    if(best<35||(rnd[3]&31)==0)idx=rnd[1]%s->book.count;
    int other=(idx+1+rnd[2]%(s->book.count-1))%s->book.count;
    q.a.n=2;q.a.peer[0]=s->book.addr[idx];q.a.peer[1]=s->book.addr[other];
    return q;
}
static inline void reinforce70(Trace *s,const Query *q,const int gain[2],const B hints[2]){
    if(s->warm<255)s->warm++;
    for(int j=0;j<q->a.n;j++){
        int a=q->a.peer[j]-1;
        refer(&s->book,hints[j]);
        if(gain[j]>=10){
            int live=s->confidence[a]>0;
            for(int k=0;k<6;k++){
                int old=s->w[a][k];s->w[a][k]=live?(3*old+q->x[k])/4:q->x[k];
            }
            s->confidence[a]=cap(s->confidence[a]+4,0,10);
        }else if(j==0&&s->confidence[a])s->confidence[a]--;
    }
}
#endif
