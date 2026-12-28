#ifndef QHM_FUSE_H
#define QHM_FUSE_H
/* Her çağrıda sadece mevcut satıra erişilir. Son sütun gözlenen y.
   Girdi +1 ya da -1, blok uzunluğu 32. İndisler sıfırdan başlar.
   Önce n tekli, sonra sözlük sıralı (i,j), i<j çiftleri. */
_Static_assert(~0u==4294967295u && sizeof(unsigned)==4,"32 bit unsigned gerekli");
typedef signed char fsign;
typedef struct {unsigned index; int score;} winner;
static unsigned fcount(unsigned n){return n*(n+1)/2;}
static int fpop(unsigned u){
    u-=(u>>1)&0x55555555u;
    u=(u&0x33333333u)+((u>>2)&0x33333333u);
    u=(u+(u>>4))&0x0f0f0f0fu;
    return (int)((u*0x01010101u)>>24);
}
static void fvote(winner *w,unsigned idx,int s){
    int a=s<0?-s:s;
    int b=w->score<0?-w->score:w->score;
    if(a>b){w->index=idx;w->score=s;}
}
static void fscalar_row(fsign *restrict v,const fsign *restrict x,unsigned n){
    unsigned k=n;
    for(unsigned i=0;i<n;i++){
        int z=x[n]*x[i];
        v[i]+=z;
        for(unsigned j=i+1;j<n;j++)v[k++]+=z*x[j];
    }
}
static void fpacked_row(unsigned *restrict v,const fsign *restrict x,unsigned n){
    for(unsigned i=0;i<=n;i++)v[i]=(v[i]<<1)|(unsigned)(x[i]>0);
}
static winner fscalar_end(const fsign *v,unsigned n){
    winner w={0,0};
    for(unsigned k=0;k<fcount(n);k++)fvote(&w,k,v[k]);
    return w;
}
static winner fpacked_end(const unsigned *v,unsigned n){
    winner w={0,0};
    unsigned k=n;
    for(unsigned i=0;i<n;i++)fvote(&w,i,32-2*fpop(v[i]^v[n]));
    for(unsigned i=0;i<n;i++){
        unsigned d=v[i]^v[n];
        for(unsigned j=i+1;j<n;j++)fvote(&w,k++,2*fpop(d^v[j])-32);
    }
    return w;
}
#endif
