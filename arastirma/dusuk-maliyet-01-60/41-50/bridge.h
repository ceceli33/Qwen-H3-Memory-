#ifndef QHM_BRIDGE
#define QHM_BRIDGE
/* 16 x 4 signs. Only group 0 is local. Source bits are numbered 0..63.
   Two retired endpoints, one pending or live connection. No task labels. */
typedef unsigned long long BWord;
_Static_assert(sizeof(BWord)==8 && sizeof(unsigned)==4,"need 64/32 bits");
typedef struct {
    unsigned plane[9];
    short live,pending,recent,older;
    signed char score,acc;
    unsigned char n,cursor,turn,checked,warm;
} Bridge;
static inline int b_abs(int z){return z<0?-z:z;}
static inline unsigned b_pop(unsigned x){
    x-=(x>>1)&0x55555555u;
    x=(x&0x33333333u)+((x>>2)&0x33333333u);
    return (((x+(x>>4))&0x0f0f0f0fu)*0x01010101u)>>24;
}
static inline int b_sign(int id,BWord x){
    if(!id)return 0;
    unsigned a=(unsigned)(b_abs(id)-1);
    int neq=(int)(((x>>(a>>6))^(x>>(a&63u)))&1u);
    return (1-2*neq)*(id>0?1:-1);
}
static inline int b_link(const Bridge *s){return s->live;}
static inline int b_score(const Bridge *s,BWord x){return b_sign(s->live,x);}
static inline int b_pick(const Bridge *s,BWord x0,BWord x1,int tie,int explore,int draw){
    if(explore)return draw;
    int d=b_score(s,x1)-b_score(s,x0);
    return d?d>0:tie;
}
static inline int b_memory(const Bridge *s){
    return s->turn%4==0?s->older:s->turn%4==2?s->recent:0;
}
static inline void b_best(const unsigned *p,unsigned r,int start,int end,int *best,int *val){
    for(int i=0;i<4;i++)for(int j=4;j<8;j++){
        if(!start&&j-4<=i)continue;
        int h=2*(int)b_pop(p[i]^p[j]^r)-32;
        int id=i*64+start+j-4+1;
        if(b_abs(h)>*val && start+j-4<end){*best=h>0?id:-id;*val=b_abs(h);}
    }
}
static inline void b_retire(Bridge *s){
    if(s->recent!=s->live){s->older=s->recent;s->recent=s->live;}
    s->live=0;s->turn=0;s->score=0;
}
static inline void b_commit(Bridge *s){
    s->live=s->pending;
    if(s->live==s->older)s->older=0;
    if(s->live==s->recent){s->recent=s->older;s->older=0;}
    s->pending=0;s->score=36;s->checked=0;s->acc=0;s->warm=0;
}
/* Evidence taken AFTER nomination. Never decide using current reward. */
static inline void b_track(Bridge *s,BWord x,int y){
    int id=s->live?s->live:s->pending;
    s->acc+=(signed char)(b_sign(id,x)*y);
    if(++s->n<32)return;
    int h=s->acc;s->acc=0;s->n=0;
    if(s->live){
        int a=3*(int)s->score/4+h-6;
        s->score=(signed char)(a>56?56:a);
        if(a<=0)b_retire(s);
        return;
    }
    s->score+=(signed char)h;
    s->checked++;
    int need=s->warm?2:3;
    if(s->checked==need&&s->score>=(s->warm?26:38))b_commit(s);
    else if(s->checked==need || (s->checked==1&&h<4)){
        s->pending=0;s->checked=0;s->score=0;s->warm=0;
    }
}
static inline void b_nominate(Bridge *s,int id,int value,int warm){
    if(value>=14){s->pending=(short)id;s->warm=(unsigned char)warm;s->score=0;s->checked=0;}
}
static inline void b_train(Bridge *s,BWord x,int y){
    if(s->live||s->pending){b_track(s,x,y);return;}
    int recall=b_memory(s);
    if(recall){
        s->acc+=(signed char)(b_sign(recall,x)*y);
        if(++s->n==32){
            b_nominate(s,recall,s->acc,1);
            s->n=0;s->acc=0;s->turn++;
        }
        return;
    }
    unsigned start=4u*(1u+s->cursor);
    unsigned data=((unsigned)x&15u)|(((unsigned)(x>>start)&15u)<<4);
    for(int i=0;i<8;i++)s->plane[i]=(s->plane[i]<<1)|((data>>i)&1u);
    unsigned r=s->plane[8]=(s->plane[8]<<1)|(unsigned)(y>0);
    if(++s->n!=32)return;
    int best=0,v=0;
    unsigned localp[8];
    for(int k=0;k<4;k++)localp[k]=localp[k+4]=s->plane[k];
    b_best(localp,r,0,4,&best,&v);
    b_best(s->plane,r,(int)start,64,&best,&v);
    s->cursor=(unsigned char)((s->cursor+1)%15);
    s->turn++;s->n=0;
    b_nominate(s,best,v,0);
}
#endif
