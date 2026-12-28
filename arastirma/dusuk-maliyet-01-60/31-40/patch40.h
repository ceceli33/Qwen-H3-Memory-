/* Include bridge.h first. During live tracking b_track does not touch plane[].
   When a scan restarts, 32 shifts fully overwrite every plane before use.
   Use the idle 9 words only while live. No aliasing casts or extra fields. */
typedef Bridge Check40;
static inline int bit40(unsigned long long x,int j){return (int)((x>>j)&1u);}
static inline int predict40(int id,unsigned long long x){
    int j=(id<0?-id:id)-1;
    return (bit40(x,j/64)==bit40(x,j%64)?1:-1)*(id<0?-1:1);
}
static inline int permitted40(const Check40 *s){
    return b_link(s)&&s->plane[6]>=24&&s->plane[7]>=24;
}
static inline int rival40(const Check40 *s){return (int)s->plane[4]-256;}
static inline int claim40(const Check40 *s){
    if(!permitted40(s))return 0;
    return rival40(s)&&s->plane[5]>12?0:b_link(s);
}
static inline int score40(const Check40 *s,unsigned long long x){
    if(!permitted40(s))return 0;
    int a=predict40(b_link(s),x);
    if(!rival40(s)||s->plane[5]<=12)return a;
    return a==predict40(rival40(s),x)?a:0;
}
static inline int pick40(const Check40 *s,unsigned long long x,unsigned long long y,int tie,int explore,int draw){
    if(explore)return draw;
    int d=score40(s,y)-score40(s,x);
    return d?d>0:tie;
}
static inline unsigned sat40(int z){return z>40?40u:z<0?0u:(unsigned)z;}
static inline BWord read40(const unsigned *p){return p[0]|((BWord)p[1]<<32);}
static inline void write40(unsigned *p,BWord z){p[0]=(unsigned)z;p[1]=(unsigned)(z>>32);}
static inline void train40(Check40 *s,unsigned long long x,int y){
    int id=b_link(s);
    b_train(s,x,y);
    unsigned *p=s->plane;
    if(!b_link(s))return;
    if(id!=b_link(s)){
        p[4]=256;p[5]=p[6]=p[7]=20;p[8]=0;
        return;
    }
    int z=predict40(id,x);
    unsigned k=z>0?6:7;
    p[k]=sat40((int)p[k]+z*y);
    int rival=rival40(s);
    if(rival){
        int alt=predict40(rival,x);
        if(z!=alt)p[5]=sat40((int)p[5]+alt*y);
        if(p[5]>=28){
            s->live=(short)rival;p[4]=(unsigned)(id+256);p[5]=12;
            p[6]=p[7]=20;
        }
        return;
    }
    int key=(id<0?-id:id)-1,left=key/64,right=key%64;
    if(right<4)return;
    BWord same=x^(0ull-(BWord)bit40(x,right));
    if(!p[8]){write40(p,same);write40(p+2,~15ull&~(1ull<<right));}
    else write40(p+2,read40(p+2)&~(same^read40(p)));
    if(++p[8]==32){
        p[8]=0;
        if(read40(p+2)){
            int j=4;
            while(!bit40(read40(p+2),j))j++;
            int polarity=bit40(read40(p),j)?-1:1;
            p[4]=(unsigned)(256+(id<0?-1:1)*polarity*(1+64*left+j));
        }
    }
}
