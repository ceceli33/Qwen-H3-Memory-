/* QHM 110. No I/O, dynamic allocation, libc calls or private parameters. */
#include "engine.h"
typedef struct {
    signed char row[5][10];
    double loss[5], amp;
    int pos, fill, blocks, path, sign, vote;
} Side;
int nbytes(void){return (int)sizeof(Side);}
void init(Side *s,int vote){*s=(Side){.path=-1,.vote=vote};}
int test_neuron(void){
    int n=0;
    for(int k=0;k<32;k++)for(int sign=0;sign<32;sign++){
        Packet p; int c=0;
        for(int j=0;j<5;j++){p.x[j]=(k>>j&1)?65535:0;c+=(k^sign)>>j&1;}
        if(neuron(&p,sign)!=(c>=3?65535:0))return -1;
        n++;
    }
    return n;
}
/* Four observed signs and all six distinct pair products. */
static int value(int x,int j){
    if(j<4)return 2*((x>>j)&1)-1;
    int k=4;
    for(int a=0;a<4;a++)for(int b=a+1;b<4;b++,k++)
        if(k==j)return ((x>>a)^(x>>b))&1?-1:1;
    return 0;
}
double score(const Side *s,int x,double base){
    if(s->path<0)return base;
    double q=.5+s->amp*s->sign*value(x,s->path);
    return .25*base+.75*q;
}
int route(const Side *s){return s->path<0?0:s->sign*(1+s->path);}
void learn(Side *s,int x,int y,double base){
    int r=s->pos;
    if(!s->fill){
        s->loss[r]=0;
        for(int k=0;k<10;k++)s->row[r][k]=0;
    }
    s->loss[r]+=(base-y)*(base-y);
    for(int k=0;k<10;k++)s->row[r][k]+=value(x,k)*(2*y-1);
    if(++s->fill!=16)return;
    s->fill=0;s->pos=(r+1)%5;
    if(s->blocks<5)s->blocks++;
    if(s->blocks<5)return;
    Packet pos={{0}},neg={{0}};int sum[10]={0};double loss=0;
    for(int j=0;j<5;j++){
        loss+=s->loss[j];
        for(int k=0;k<10;k++){
            int a=s->row[j][k];sum[k]+=a;
            if(a>=6)pos.x[j]|=1u<<k;
            if(a<=-6)neg.x[j]|=1u<<k;
        }
    }
    Bits plus=s->vote?neuron(&pos,0):1023,minus=s->vote?neuron(&neg,0):1023;
    s->path=-1;int best=0;
    for(int k=0;k<10;k++){
        int sign=sum[k]>0?1:-1,mag=sum[k]*sign;
        if(mag<24||mag<=best||!(((sign>0?plus:minus)>>k)&1))continue;
        double a=mag/160.;if(a>.35)a=.35;
        double risk=20+80*a*a-a*mag;
        if(loss-risk<.8)continue;
        best=mag;s->amp=a;s->sign=sign;s->path=k;
    }
}
