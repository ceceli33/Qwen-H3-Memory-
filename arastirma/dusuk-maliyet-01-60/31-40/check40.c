#define main worlds_main
#include "worlds.c"
#undef main
int main(void){
    int shortfall=0;
    int counts[16][16]={{0}},used[64][64]={{0}},pairs=0,steps=0;
    puts("test,count");
    for(int t=0;t<20;t++){
        for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
            int a=groups40[t][i],b=groups40[t][j];
            if(a>=b||b>=16||++counts[a][b]!=1)return 1;
        }
        for(int i=0;i<16;i++)for(int j=i+1;j<16;j++){
            int a=groups40[t][i/4]*4+i%4,b=groups40[t][j/4]*4+j%4;
            used[a][b]++;
        }
    }
    for(int a=0;a<64;a++)for(int b=a+1;b<64;b++){
        if(used[a][b]!=(a/4==b/4?5:1))return 2;
        pairs++;
        for(int sign=-1;sign<=1;sign+=2){
            int id=(1+64*a+b)*sign;
            BWord state=77140233,source[32];
            for(int i=0;i<32;i++){
                source[i]=take(&state);if(truth(source[i],id)!=b_sign(id,source[i]))return 3;
            }
            Weave w={0};
            for(int i=0;i<1600;i++){
                BWord x=take(&state);
                weave_train(&w,x,truth(x,id));
                if(i==799&&w.base.s.live!=id)shortfall++;
            }
            if(w.base.s.live!=id)return 4;
        }
    }
    printf("not_correct_at_800,%d\n",shortfall);
    printf("all_endpoint_pairs,%d\n",pairs);
    static Tape d;
    for(int m=0;m<TESTS;m++)for(unsigned seed=901001;seed<901017;seed++){
        generate(&d,seed,m);
        Wide a={0};Weave w={0},mir={0},copy={0},alt={0};
        int draws=0;
        for(int t=0;t<N;t++){
            const Row *r=&d.row[t];
            if(t==47||t==4099||t==d.cut[2])copy=w;
            int k=b_pick(&w.base.s,r->x[0],r->x[1],r->coin,r->ex,r->draw);
            int l=b_pick(&mir.base.s,r->x[1],r->x[0],1-r->coin,r->ex,1-r->draw);
            Row change=*r;change.y[1-k]*=-1;
            int j=b_pick(&alt.base.s,change.x[0],change.x[1],change.coin,change.ex,change.draw);
            if(j!=k||l!=1-k||(r->ex&&k!=r->draw))return 5;
            draws+=r->ex;
            weave_train(&w,r->x[k],r->y[k]);
            weave_train(&mir,r->x[1-l],r->y[1-l]);
            weave_train(&alt,change.x[j],change.y[j]);
            weave_train(&copy,r->x[k],r->y[k]);
            train40(&a,WEAVE,r->x[k],r->y[k]);
            if(memcmp(&a.s,&w.base.s,sizeof(Bridge))||memcmp(a.ext,w.base.ext,sizeof(w.base.ext))||
               memcmp(&a.checks,&w.checks,sizeof(Queue40))||memcmp(&w,&mir,sizeof w)||
               memcmp(&w,&alt,sizeof w)||memcmp(&w,&copy,sizeof w))return 6;
            steps++;
        }
        if(draws!=1229)return 7;
    }
    printf("step_checks,%d\n",steps);
}
