#ifndef QHM_COVER
#define QHM_COVER
#include "bridge.h"
/* Every pair of different groups occurs together once per 20 scans.
   Schedule is independent of all inputs, rewards, task identities and time. */
static const unsigned char groups40[20][4]={
    {0,1,2,3},
    {4,5,6,7},
    {8,9,10,11},
    {12,13,14,15},
    {0,4,8,12},
    {1,5,9,13},
    {2,6,10,14},
    {3,7,11,15},
    {0,5,10,15},
    {1,4,11,14},
    {2,7,8,13},
    {3,6,9,12},
    {0,6,11,13},
    {1,7,10,12},
    {2,4,9,15},
    {3,5,8,14},
    {0,7,9,14},
    {1,6,8,15},
    {2,5,11,12},
    {3,4,10,13}
};
typedef struct {Bridge s;unsigned ext[8];} Cover;
typedef struct {Bridge s;unsigned ext[56];} Dense40;
static inline void search40(Bridge *s,unsigned *extra,int width,int root,BWord x,int y){
    const unsigned char *row=groups40[s->cursor%20];
    if(width==16){
        unsigned v=0;
        for(int k=0;k<4;k++)v|=((unsigned)(x>>(4*row[k]))&15u)<<(4*k);
        x=v;
    }
    for(int j=0;j<8;j++)s->plane[j]=(s->plane[j]<<1)|((unsigned)(x>>j)&1u);
    for(int j=8;j<width;j++)extra[j-8]=(extra[j-8]<<1)|((unsigned)(x>>j)&1u);
    unsigned r=s->plane[8]=(s->plane[8]<<1)|(unsigned)(y>0);
    if(++s->n<32)return;
    int best=0,val=0;
    for(int j=0;j<(root?4:width-1);j++){
        unsigned a=j<8?s->plane[j]:extra[j-8];
        for(int k=j+1;k<width;k++){
            unsigned b=k<8?s->plane[k]:extra[k-8];
            int h=2*(int)b_pop(a^b^r)-32;
            if(b_abs(h)>val){
                int left=width==16?4*row[j/4]+j%4:j;
                int right=width==16?4*row[k/4]+k%4:k;
                val=b_abs(h);best=(h>0?1:-1)*(1+64*left+right);
            }
        }
    }
    b_nominate(s,best,val,0);s->turn++;s->n=0;
    if(width==16)s->cursor=(unsigned char)((s->cursor+1)%20);
}
static inline void cover_train(Cover *c,BWord x,int y){
    Bridge *s=&c->s;
    if(s->pending||s->live||b_memory(s))b_train(s,x,y);
    else search40(s,c->ext,16,0,x,y);
}
#endif
