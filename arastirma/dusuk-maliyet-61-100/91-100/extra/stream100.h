#ifndef QHM_STREAM100
#define QHM_STREAM100
#include "../engine.h"
/* Streaming binary predictor. Fixed ring order, known full input packets.
   Caller must present a result after each prediction before advancing time. */
enum {QHM_FULL,QHM_POLL,QHM_EVENT};
typedef struct {
    Net net;Links link[MAX];
    Packet last_x[MAX];Bits last_y[MAX];
    int n,method,started,pending;
} Qhm100;
static inline int qhm_open(Qhm100 *s,int n,int method,const B *order){
    if(!s||!order||n<12||n>MAX||method<0||method>2)return 0;
    B used[MAX]={0};
    for(int j=0;j<n;j++){
        if(order[j]>=n||used[order[j]])return 0;
        used[order[j]]=1;
    }
    *s=(Qhm100){0};s->n=n;s->method=method;
    for(int i=0;i<n;i++){
        int d=order[i];Links *l=s->link+d;
        for(int r=0;r<2;r++)l->near[r]=order[(i+n+(r?-1:1))%n];
        for(int r=0;r<4;r++)l->far[r]=order[(i+n+(r&1?-1:1)*(r<2?2:4))%n];
        Cell *c=s->net.c+d;
        c->old[0].path=c->old[1].path=c->live.path=NONE;
        clear_fit(c);
    }
    return 1;
}
static inline int different(const Packet *p,const Packet *q){
    return p->x[0]!=q->x[0]||p->x[1]!=q->x[1]||p->x[2]!=q->x[2]||
           p->x[3]!=q->x[3]||p->x[4]!=q->x[4];
}
static inline void qhm_emit(Qhm100 *s,const Packet *x,int d){
    Net *v=&s->net;Skill k=v->c[d].live;
    if(k.path==NONE)return;
    Bits pred=neuron(x+endpoint(s->link,d,k.path),k.sign);
    if(pred!=v->out[d]){v->out[d]=pred;enqueue(&v->post,d);}
}
static inline const Bits *qhm_predict(Qhm100 *s,const Packet *x){
    if(!s||!s->n||!x||s->pending)return (const Bits*)0;
    Net *v=&s->net;
    for(int j=0;j<v->later.size;j++){
        int d=v->later.id[j];v->later.in[d]=0;
        if(s->method!=QHM_FULL)enqueue(&v->now,d);
    }
    v->later.size=0;
    for(int i=0;i<s->n;i++){
        if(s->method==QHM_FULL)qhm_emit(s,x,i);
        else if(s->method==QHM_EVENT){
            if(different(x+i,s->last_x+i))notify(v,s->link,i);
        }else if(v->c[i].live.path!=NONE){
            int src=endpoint(s->link,i,v->c[i].live.path);
            if(different(x+src,s->last_x+src))enqueue(&v->now,i);
        }
    }
    for(int j=0;j<v->now.size;j++){
        int d=v->now.id[j];v->now.in[d]=0;qhm_emit(s,x,d);
    }
    v->now.size=0;
    for(int i=0;i<s->n;i++)s->last_x[i]=x[i];
    s->pending=1;return v->out;
}
static inline int qhm_feedback(Qhm100 *s,const Bits *y){
    if(!s||!s->pending||!y)return 0;
    Net *v=&s->net;
    for(int d=0;d<s->n;d++){
        if(!s->started||s->last_y[d]!=y[d])enqueue(&v->post,d);
        s->last_y[d]=y[d];
    }
    for(int i=0;i<v->post.size;i++){
        int d=v->post.id[i];v->post.in[d]=0;
        repair(v,s->link,s->last_x,d,y[d],READY,(Count*)0);
    }
    v->post.size=0;s->pending=0;s->started=1;return 1;
}
#endif
