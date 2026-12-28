#ifndef QHM40_ADAPT
#define QHM40_ADAPT
/* Pure C11. Two opposing choices x in {-1,1}, chosen reward y in {-1,1}.
   Forecasts use units of 1/64. All model state starts at zero.
   A null optional pointer switches off that adaptation completely. */
typedef struct { signed char prior, sum, n, opinion; } ABase;
typedef struct { short advantage; signed char recent; } ASpeed;
typedef struct { signed char margin; } ALevel;

static inline int aabs(int x){return x<0?-x:x;}
static inline int around_q(int x,int d){
    return x<0 ? -((-x+d/2)/d) : (x+d/2)/d;
}
static inline int a_pick(const ABase *s,int tie){
    return s->opinion ? s->opinion : tie;
}
static inline int a_fast(const ASpeed *h){
    return h->advantage>32;
}
static inline int a_threshold(const ALevel *l){
    return l->margin>1 ? 5 : 18;
}
static inline void a_update(ABase *s,ASpeed *h,ALevel *l,int divisor,
                            int cutoff,int x,int y){
    s->sum+=(signed char)(x*y);
    if(++s->n!=8)return;
    int target=s->sum*8, old=s->prior;
    s->n=0;s->sum=0;
    /* First grade the forecasts made BEFORE seeing this block. */
    int last=(h&&a_fast(h))?h->recent:old;
    if(l){
        int gain=0;
        if(aabs(last)>=5 && aabs(last)<18)
            gain=(last>0?target:-target)/8-1;
        l->margin=(signed char)((7*l->margin)/8+gain);
        cutoff=a_threshold(l);
    }
    if(h){
        int fast=h->recent;
        int diff=(fast-old)*(2*target-old-fast);
        /* Each squared error <=16384, so the cost gap fits a short
           after division by 16 and a half-decay. */
        h->advantage=(short)(h->advantage/2+diff/16);
        h->recent=(signed char)around_q(fast+target,2);
        divisor=8;
    }
    s->prior=(signed char)around_q((divisor-1)*old+target,divisor);
    int current=(h&&a_fast(h))?h->recent:s->prior;
    s->opinion=(signed char)(aabs(current)<cutoff?0:(current>0?1:-1));
}
#endif
