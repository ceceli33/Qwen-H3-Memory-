/* QHM, freestanding C99. Duyusal adresler 0..31, eylem ve sonuçlar -1,+1. */
#ifndef TRI_H
#define TRI_H
typedef signed char I8;
typedef unsigned char U8;
typedef unsigned int Bits;
typedef struct { U8 x[48]; I8 a[48], y[16]; } Episode;
typedef struct { I8 w[32]; } Counter;
typedef struct {
    Counter hot;
    Bits base, test, kept;
    int drop, rev, recover, margin, ahead, against;
    U8 warm, open, flipped, saved, delay;
} Tri;
static int vote(I8 w){return w>0?1:-1;}
static int at(Bits b,U8 x){return (int)((b>>x)&1u)*2-1;}
static Bits bits(const Counter *c){
    Bits b=0;
    for(int j=0;j<32;j++) if(c->w[j]>0)b|=1u<<j;
    return b;
}
static int clip(int x,int lo,int hi){return x<lo?lo:(x>hi?hi:x);}
static void add(Counter *c,U8 x,int v,int limit){
    c->w[x]=(I8)clip(c->w[x]+v,-limit,limit);
}
static void simple_train(Counter *c,const Episode *e){
    for(int i=0;i<48;i++) add(c,e->x[i],e->a[i]*e->y[i/3],7);
}
/* Üç seçimin ortak sonucundan komşuların beklenen payını çıkar.
   Yinelenen adreslerin katkıları birleştirilir, tek seferde kırpılır. */
static void learn(Counter *c,const Episode *e,int local,int scale){
    for(int j=0;j<16;j++){
        const U8 *x=e->x+3*j;
        const I8 *a=e->a+3*j;
        int m[3],dw[3],s=0;
        for(int k=0;k<3;k++){
            int w=c->w[x[k]];
            m[k]=local*a[k]*(w>0?1:w<0?-1:0);
            s+=m[k];
        }
        for(int k=0;k<3;k++){
            dw[k]=a[k]*(scale*e->y[j]-s+m[k]);
            for(int h=0;h<k;h++) if(x[k]==x[h]){
                dw[h]+=dw[k]; dw[k]=0; break;
            }
        }
        for(int k=0;k<3;k++) if(dw[k])add(c,x[k],dw[k],12*scale);
    }
}
static Bits working(const Tri *t){
    if(t->warm<16)return bits(&t->hot);
    if(!t->open)return t->base;
    return t->flipped? ~t->base:bits(&t->hot);
}
static int tri_read(const Tri *t,U8 x){
    if(t->warm<16)return vote(t->hot.w[x]);
    if(!t->open)return at(t->base,x);
    return t->flipped?-at(t->base,x):vote(t->hot.w[x]);
}
static int dot3(Bits b,const Episode *e,int i){
    int z=0;
    for(int k=i;k<i+3;k++)z+=at(b,e->x[k])*e->a[k];
    return z;
}
static void restart_test(Tri *t){
    t->test=working(t);
    t->ahead=t->against=t->delay=0;
}
static void reset_fast(Tri *t){
    for(int i=0;i<32;i++) t->hot.w[i]=0;
    t->drop=t->rev=t->recover=t->margin=t->open=t->flipped=0;
}
/* Y*(r z) - (r z)^2/2 yakınsaması, ortak çarpanlar kaldırıldı.
   Eski yol r=1/10, dönüş r=1/4, yeni yol r=1/20. */
static int tri_update(Tri *t,const Episode *e,int local){
    if(t->warm<16){
        learn(&t->hot,e,local,4);
        if(++t->warm==16){ t->base=bits(&t->hot);reset_fast(t); }
        return 0;
    }
    int old=0,opp=0,back=0,gap=0,newscore=0,oldscore=0;
    Bits w=t->open?working(t):0;
    for(int i=0;i<48;i+=3){
        int z=dot3(t->base,e,i)*e->y[i/3];
        old+=20*z-z*z;
        opp+=-20*z-z*z;
        if(t->open){
            int v=dot3(w,e,i)*e->y[i/3],h=dot3(t->test,e,i)*e->y[i/3];
            back+=8*z-z*z;
            gap+=8*z-z*z-(8*v-v*v);
            newscore+=40*h-h*h;
            oldscore+=40*z-z*z;
        }
    }
    if(!t->open){
        if(!t->drop)reset_fast(t);
        t->drop=clip(t->drop-old,0,4096);
        t->rev=clip(t->rev+opp,-2048,2048);
        learn(&t->hot,e,local,10);
        if(t->drop<800&&t->drop+t->rev<1200)return 0;
        t->open=1;
        t->flipped=t->rev>=400;
        restart_test(t);
        return 1;
    }
    t->recover=clip(t->recover+back,0,256);
    t->margin=t->recover?clip(t->margin+gap,-128,256):0;
    if(t->recover>=128&&t->margin>=64){reset_fast(t);return 0;}
    if(!t->saved){
        t->ahead+=newscore;
        t->against+=newscore-oldscore;
        if(++t->delay>=8&&t->ahead>=3200&&t->against>=3200){
            t->kept=t->test;
            t->saved=1;
        }
    }
    learn(&t->hot,e,local,10);
    t->rev=clip(t->rev+opp,-2048,2048);
    int flip=t->rev>=(t->flipped?-200:400);
    int changed=flip!=t->flipped;
    t->flipped=(U8)flip;
    if(!t->saved&&(changed||t->delay>=16))restart_test(t);
    return 0;
}
#endif
