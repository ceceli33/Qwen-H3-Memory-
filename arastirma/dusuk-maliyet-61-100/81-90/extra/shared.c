#define main original_main
#include "../study.c"
#undef main
int main(void){
    static Stream w;static Trace trace;Layout l={0};
    puts("seed,scene,arm,steps,hits,work,marked_steps,marked_hits,checksum");
    for(unsigned seed=83910001;seed<83910065;seed++){
        for(int d=0;d<MAX;d++)train(seed,d,l.gate+d,l.sham+d,l.raw+d);
        layout(&l,64,seed);
        for(int sc=0;sc<SCENES;sc++){
            Net v;generate(&w,&l,seed,sc);warm(&v,&l,&w);
            const char *name[]={"individual","common33","common32","rotated","short16"};
            for(int m=0;m<5;m++){
                Stat o[3][2]={0};
                for(int d=0;d<MAX;d++)
                    v.u[d].gate=m==1?(Gate){64,33}:m==2?(Gate){64,32}:l.gate[(d+(m==3?1:0))%MAX];
                unsigned h=play(&v,&l,&w,sc,m==4?F16:ARCHIVE,&trace,o,0);
                int total=0,hits=0,work=0,mark=0,win=0;
                for(int j=1;j<=2;j++)for(int d=0;d<2;d++){
                    Stat a=o[j][d];total+=a.total;hits+=a.win;work+=a.search+a.recall;
                    if(d){mark+=a.total;win+=a.win;}
                }
                printf("%u,%s,%s,%d,%d,%d,%d,%d,%u\n",seed,env[sc],name[m],total,hits,work,mark,win,h);
            }
        }
    }
    return 0;
}
