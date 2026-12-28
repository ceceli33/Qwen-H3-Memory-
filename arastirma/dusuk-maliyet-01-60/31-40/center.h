#include "gate.h"
static unsigned signs_of(const Fast *f,int j){
    static const U a[6]={0,0,0,1,1,2},b[6]={1,2,3,2,3,3};
    return j<4?f->plane[j]:~(f->plane[a[j-4]]^f->plane[b[j-4]]);
}
/* Center the candidate within each sign of the leading link.
   Signed product sum minus E[X] * sum(Y), rounded symmetrically. */
static int residual(unsigned x,unsigned y,unsigned mask){
    int n=(int)pop(mask);
    if(n<2)return 0;
    int sx=2*(int)pop(mask&x)-n,sy=2*(int)pop(mask&y)-n;
    int raw=n-2*(int)pop(mask&(x^y));
    int num=n*raw-sx*sy;
    return (num+(num<0?-n/2:n/2))/n;
}
static int local(const Fast *f,int j,unsigned mask){
    unsigned x=signs_of(f,j),y=f->plane[4];
    if(!f->primary||j+1==f->primary)return residual(x,y,mask);
    unsigned p=signs_of(f,f->primary-1);
    return residual(x,y,p&mask)+residual(x,y,~p&mask);
}
static void corrected(Gate *g,unsigned x,int y,int both){
    Fast *f=&g->f;
    unsigned id=f->transient,mask=f->lo;
    for(int i=0;i<4;i++)f->plane[i]=(f->plane[i]<<1)|((x>>i)&1u);
    f->plane[4]=(f->plane[4]<<1)|(unsigned)(y>0);
    f->n++;
    if(id&&!(f->n&7)){
        int j=(int)id-1;
        int gain=local(f,j,255u)*(mask==route(j,1)?1:-1);
        g->credit=(I)(3*(int)g->credit/4+gain);
    }
    if(f->n!=32)return;
    f->n=0;
    for(int j=0;j<10;j++){
        int normalize=both==1||(both==2&&f->link[j]&&f->primary!=j+1);
        int m=normalize?local(f,j,~0u):32-2*(int)pop(signs_of(f,j)^f->plane[4]);
        int v=clip((int)f->trace[j]*7/8+m,124);
        f->trace[j]=(I)v;
        unsigned bit=1u<<j;
        int w=f->link[j];
        if(!w&&absq(v)>=56)f->link[j]=(I)(w=v>0?1:-1);
        if(!w)continue;
        if(f->asleep&bit){
            if(v*w>=42)f->asleep&=~bit;
            else if(v*w<=-64){f->link[j]=(I)-w;f->asleep&=~bit;}
        }else if(v*w<26)f->asleep|=(unsigned short)bit;
    }
    compile_rank(f,1);
    if(id!=f->transient||mask!=f->lo)g->credit=0;
}
