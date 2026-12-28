#ifndef QHM_SCALE_H
#define QHM_SCALE_H
/* Girdiler, son sütun y olmak üzere satır satır -1 veya +1.
   Çıktı sırası önce tekliler sonra i < j çiftleri. Satır sayısı 1..32.
   Alanlar ayrık olmalı. Ara bellek çağırandan gelir, ayırma yoktur. */
_Static_assert(~0u == 4294967295u && sizeof(unsigned)==4,"32 bit unsigned gerekli");
typedef signed char sc_sign;
enum { SC_N = 64, SC_ROWS = 32, SC_MAX = SC_N*(SC_N+1)/2 };
static unsigned sc_count(unsigned n){return n*(n+1)/2;}
static unsigned sc_bits(unsigned u){
    u -= (u >> 1) & 0x55555555u;
    u = (u & 0x33333333u) + ((u >> 2) & 0x33333333u);
    u = (u + (u >> 4)) & 0x0f0f0f0fu;
    return (u*0x01010101u) >> 24;
}
typedef union { sc_sign sum[SC_MAX]; unsigned word[SC_N+1]; } sc_work;
/* sc_work sınayıcıda yeniden kullanılan üst sınırdır.
   Çekirdek sadece etkin öneki kullanır. */
static int sc_scalar(const sc_sign *restrict rows,unsigned n,unsigned len,
                     sc_sign *restrict out,sc_work *restrict tmp){
    if(!n || n>SC_N || !len || len>SC_ROWS)return 0;
    const unsigned m=sc_count(n);
    sc_sign *s=tmp->sum;
    for(unsigned i=0;i<m;i++)s[i]=0;
    for(unsigned t=0;t<len;t++){
        const sc_sign *x=rows+t*(n+1);
        int y=x[n];
        unsigned k=n;
        for(unsigned i=0;i<n;i++){
            int a=x[i]*y;
            s[i]+=a;
            for(unsigned j=i+1;j<n;j++)s[k++]+=a*x[j];
        }
    }
    for(unsigned k=0;k<m;k++)out[k]=s[k];
    return 1;
}
static int sc_packed(const sc_sign *restrict rows,unsigned n,unsigned len,
                     sc_sign *restrict out,sc_work *restrict tmp){
    if(!n || n>SC_N || !len || len>SC_ROWS)return 0;
    unsigned *v=tmp->word;
    for(unsigned i=0;i<=n;i++)v[i]=0;
    for(unsigned t=0;t<len;t++){
        const sc_sign *x=rows+t*(n+1);
        for(unsigned i=0;i<=n;i++)v[i]=(v[i]<<1)|(unsigned)(x[i]>0);
    }
    /* Üst bitler her sütunda sıfır. XOR onları değiştirmez. */
    unsigned k=n;
    for(unsigned i=0;i<n;i++){
        unsigned d=v[i]^v[n];
        out[i]=(sc_sign)((int)len-2*(int)sc_bits(d));
        for(unsigned j=i+1;j<n;j++)
            out[k++]=(sc_sign)(2*(int)sc_bits(d^v[j])-(int)len);
    }
    return 1;
}
#endif
