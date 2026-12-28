/* Diagnostic fork only. */
#define QHM_ABLATE
#include "return.c"
#undef main
static int decide(Fast *s,const Trial *t){
    int k=choose_fast(s,t->x[0],t->x[1],t->tie,t->explore,t->draw);
    fast_update(s,t->x[k],t->y[k],1);
    return k;
}
int main(int argc,char **argv){
    (void)assess;(void)bench_return;
    if(argc!=2)return 1;
    static Tape d;
    unsigned start=(unsigned)strtoul(argv[1],0,10);
    puts("seed,scene,erased,first128,deleted128,delta128,delta_all,actiondiff,clear_delta128,delay,delay_deleted,delay_cleared");
    for(unsigned z=start;z<start+96;z++)for(int mode=2;mode<=9;mode++){
        if(mode==8)continue;
        prepare(&d,z,mode);
        Fast a={0};
        for(int t=0;t<d.hi;t++)decide(&a,&d.t[t]);
        Fast b=a,c=a;
        int erase=(b.asleep&(1u<<d.r))!=0;
        if(erase){
            b.link[d.r]=0;b.asleep&=~(1u<<d.r);compile_rank(&b,1); c=b; c.trace[d.r]=0; compile_rank(&c,1);
        }
        int va=0,vb=0,v=0,change=0,vc=0,da=128,db=128,dc=128;
        for(int t=d.hi;t<N;t++){
            const Trial *u=&d.t[t];
            int dt=t-d.hi;
            if(dt<128){
                if(da==128&&ison(&a,d.r,d.rs))da=dt;
                if(db==128&&ison(&b,d.r,d.rs))db=dt;
                if(dc==128&&ison(&c,d.r,d.rs))dc=dt;
            }
            int i=decide(&a,u),j=decide(&b,u),k=decide(&c,u);
            int x=u->y[i]>0,y=u->y[j]>0;
            if(t<d.hi+128){va+=x;vb+=y;vc+=u->y[k]>0;}
            v+=x-y;change+=i!=j;
        }
        printf("%u,%s,%d,%.8f,%.8f,%.8f,%.8f,%d,%.8f,%d,%d,%d\n",z,cases[mode],erase,100.*va/128,100.*vb/128,100.*(va-vb)/128,100.*v/(N-d.hi),change,100.*(va-vc)/128,da,db,dc);
    }
}
