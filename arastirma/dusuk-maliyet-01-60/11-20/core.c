#include "cache.h"
int step(Cache *s,unsigned x0,unsigned x1,int e,int d,int t){
    return cache_pick(s,x0,x1,e,d,t,1);
}
void update(Cache *s,unsigned x,int y){cache_train(s,x,y,1);}
int rank(const Fast *s,unsigned x){return rank_score(s,x);}
void adapt(Fast *s,unsigned x,int y){fast_update(s,x,y,1);}
