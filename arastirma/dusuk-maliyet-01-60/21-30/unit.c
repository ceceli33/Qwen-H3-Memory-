#define UNIT_CHECK
#include "study.c"
#undef main
int main(void){
    unsigned count=0,total=0,matches=0;
    puts("check,observations,passed");
    for(int j=0;j<10;j++)for(int direction=-1;direction<=1;direction+=2){
        int hit=0;
        for(int pattern=0;pattern<256;pattern++){
            Gate a={0};a.f.transient=(U)(j+1);a.f.lo=(unsigned short)route(j,direction);
            for(int t=0;t<8;t++){
                unsigned x=(unsigned)((t*5+pattern)%16);
                int y=direction*feature(x,j)*((pattern>>t)&1?1:-1);
                if(g_open(&a))return 1;
                g_train(&a,x,y);
            }
            if(g_open(&a)!=(pop((unsigned)pattern)>=7))return 2;
            if(a.credit!=2*(int)pop((unsigned)pattern)-8)return 3;
            hit+=g_open(&a);total++;
        }
        if(hit!=9)return 4;
        count+=(unsigned)hit;
    }
    printf("first_open,%u,%u\n",total,count);
    for(int k=0;k<48;k++)for(int m=0;m<2;m++){
        static Tape a,b;make30(&a,193351u+k,m);make30(&b,193351u+k,m+2);
        if(a.hi!=b.hi)return 5;
        Gate x={0},y={0};
        int limit=a.hi+8-(a.hi%8);
        for(int t=0;t<limit;t++){
            const Trial *u=a.t+t,*v=b.t+t;
            int i=g_pick(&x,u->x[0],u->x[1],u->tie,u->explore,u->draw);
            int l=g_pick(&y,v->x[0],v->x[1],v->tie,v->explore,v->draw);
            if(i!=l)return 6;
            if(t<a.hi&&u->y[i]!=v->y[l])return 7;
            matches++;
            g_train(&x,u->x[i],u->y[i]);g_train(&y,v->x[l],v->y[l]);
        }
    }
    printf("paired_prefix,%u,%u\n",matches,matches);
}
