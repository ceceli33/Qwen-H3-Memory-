/* gcc -std=c11 -O3 -Wall -Wextra -Werror -fno-tree-vectorize scale.c -o scale */
#include <stdio.h>
#include <time.h>
#include "scale.h"
enum { POOL=64, REPS=8 };
static const unsigned sizes[]={4,8,16,32,64};
static sc_sign rows[POOL][SC_ROWS*(SC_N+1)];
static unsigned state=0x639add3bu;
static unsigned draw(void){
    state^=state<<13; state^=state>>17; state^=state<<5;
    return state;
}
static void fill(sc_sign *r,unsigned n,unsigned pattern){
    for(unsigned t=0;t<SC_ROWS;t++)for(unsigned i=0;i<=n;i++){
        unsigned b;
        switch(pattern){
        case 0:b=0;break;
        case 1:b=1;break;
        case 2:b=t&1;break;
        case 3:b=(i+t)&1;break;
        case 4:b=(i==n);break;
        case 5:b=(t==31);break;
        case 6:b=(t==0);break;
        default:b=draw()>>31;
        }
        r[t*(n+1)+i]=(sc_sign)(b?1:-1);
    }
}
/* Ayrı denetçi. Her özelliği tek tek dolaşır ve eşitliği sayar. */
static void reference(const sc_sign *a,unsigned n,unsigned len,sc_sign *out){
    unsigned index=0;
    for(unsigned type=0;type<2;type++)for(unsigned i=0;i<n;i++){
        for(unsigned j=type?i+1:n;j<(type?n:n+1);j++){
            int score=0;
            for(unsigned t=0;t<len;t++){
                const sc_sign *v=a+t*(n+1);
                int pred=type?(v[i]==v[j]?1:-1):v[i];
                score+=pred==v[n]?1:-1;
            }
            out[index++]=(sc_sign)score;
        }
    }
}
static int check(void){
    sc_work tmp;
    sc_sign a[SC_MAX+1],b[SC_MAX+1],r[SC_MAX];
    puts("n,features,patterns,full_blocks,short_blocks,scores,invalid_rejected,mismatch");
    for(unsigned h=0;h<5;h++){
        unsigned n=sizes[h],m=sc_count(n),bad=0,invalid=0;
        for(unsigned t=0;t<2;t++){
            unsigned len=t?33:0;
            invalid+=!sc_scalar(rows[0],n,len,a,&tmp);
            invalid+=!sc_packed(rows[0],n,len,b,&tmp);
        }
        for(unsigned p=0;p<32;p++){
            fill(rows[0],n,p);
            for(unsigned len=32;len>0;len--){
                for(unsigned k=0;k<=m;k++)a[k]=b[k]=99;
                if(!sc_scalar(rows[0],n,len,a,&tmp)||!sc_packed(rows[0],n,len,b,&tmp))return 2;
                reference(rows[0],n,len,r);
                for(unsigned k=0;k<m;k++)bad+=(a[k]!=r[k] || b[k]!=r[k]);
                bad+=(a[m]!=99 || b[m]!=99);
            }
        }
        printf("%u,%u,32,32,992,%u,%u,%u\n",n,m,m*1024,invalid,bad);
        if(bad || invalid!=4)return 3;
    }
    return 0;
}
typedef int (*kernel)(const sc_sign*,unsigned,unsigned,sc_sign*,sc_work*);
/* Uçucu işlev seçimi derleyicinin aynı blokları tek çağrıya indirmesini önler. */
static kernel volatile calls[]={sc_scalar,sc_packed};
static volatile unsigned sink;
static int bench(void){
    sc_work tmp;
    sc_sign out[SC_MAX],r[SC_MAX];
    puts("n,repeat,position,arm,blocks,features,work_bytes,output_bytes,ns_block,checksum");
    for(unsigned h=0;h<5;h++){
        unsigned n=sizes[h],m=sc_count(n);
        unsigned blocks=64*((24000000u/(32*m)+63)/64);
        for(unsigned p=0;p<POOL;p++){
            fill(rows[p],n,p+7);
            reference(rows[p],n,SC_ROWS,r);
            for(unsigned a=0;a<2;a++){
                if(!calls[a](rows[p],n,SC_ROWS,out,&tmp))return 4;
                for(unsigned k=0;k<m;k++)if(r[k]!=out[k])return 5;
            }
        }
        for(unsigned rep=0;rep<REPS;rep++){
            unsigned prev=0;
            for(unsigned pos=0;pos<2;pos++){
                unsigned a=(rep+pos)&1u;
                unsigned hash=0;
                clock_t t0=clock();
                for(unsigned p=0;p<blocks;p++){
                    if(!calls[a](rows[(p+rep)%POOL],n,SC_ROWS,out,&tmp))return 6;
                    hash=hash*65599u+(unsigned)(out[p%m]+32);
                }
                clock_t t1=clock();
                sink=hash;
                if(t0==(clock_t)-1 || t1<=t0 || (pos && prev!=hash))return 7;
                prev=hash;
                double ns=(double)(t1-t0)*1.e9/CLOCKS_PER_SEC/blocks;
                printf("%u,%u,%u,%s,%u,%u,%u,%u,%.4f,%u\n",n,rep+1,pos+1,
                       a?"packed":"scalar",blocks,m,a?4*(n+1):m,m,ns,hash);
            }
        }
    }
    return 0;
}
static int same(const char *a,const char *b){while(*a && *a==*b){a++;b++;}return *a==*b;}
int main(int argc,char **argv){
    if(argc==2 && same(argv[1],"check"))return check();
    if(argc==2 && same(argv[1],"bench"))return bench();
    fputs("scale check | scale bench\n",stderr);
    return 1;
}
