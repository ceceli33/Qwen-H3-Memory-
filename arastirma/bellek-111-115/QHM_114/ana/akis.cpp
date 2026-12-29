// Yalnız sabit QHM 112 ve 113 okumaları ve benzetim bandı.
#include "eski.h"
using namespace std;
const Settings locked113{.55f,1.15f,.08f,-1.f,.96f};
int main(int argc,char**argv){
    assert(argc==4);int from=stoi(argv[1]),count=stoi(argv[2]),type=stoi(argv[3]);
    assert(type>=0&&type<=6&&type!=2);
    for(int j=0;j<count;j++)for(World w:{NORMAL,SPARSE,ROTATE,ECHO,DECOY}){
        const auto cond=(type==6&&w==ECHO)?NONE:Feedback(type);
        int n=j+from;
        auto tape=prepare(n,(type==6&&w==ECHO)?TWIN:w);
        auto old=simulate(n,tape,cond,SHARED,locked113);
        auto simple=simulate(n,tape,cond,SIMPLE,locked113);
        LocalMemory sm[N]{};
        float prevRel=0.f;
        int shift[N]{},seen[N]{};
        for(int i=0;i<N;i++)if(cond==OFFSET)shift[i]=int(64*rnd(U(n)*9047+i,53));
        for(int frame=1;frame<=T+(cond==OFFSET?63:0);frame++){
            float nextSum=0;int cnt=0;
            float out[N][17]{};
            for(int i=0;i<N;i++){
                int t=frame-shift[i];if(t<1||t>T)continue;
                const auto& e=tape[t-1][i];
                if(!sm[i].v)sm[i].v=e.x.cue;
                int s=sm[i].v,o=e.x.v;
                assert(s==simple.actions[t-1][i]);
                auto& x=out[i];
                // Öğrencinin sonuçtan önce görebildiği girdiler.
                x[0]=s*o; x[1]=e.x.cue*s;x[2]=e.x.support;x[3]=e.x.quality;
                x[4]=clip(sm[i].e*s*.5f,-1,1);x[5]=s*sm[i].last;x[6]=prevRel;
                x[7]=s;
                x[8]=rnd(U(n)*631+i,62)<.25f?4:1;
                x[9]=seen[i]>0;
                x[10]=e.x.cue;
                x[11]=1;
                // Yalnız gecikmiş geri bildirim ve ölçüm alanları.
                int a=old.actions[t-1][i];
                int paid=t<T?consequence(e.env,t,a,cond):0;
                int target=paid*a;
                // Bu görevde her iki eylem de aynı gözlenmiş işareti geri verir.
                if(t<T)assert(target==-a*consequence(e.env,t,-a,cond));
                x[12]=target;x[13]=e.env.current;x[14]=a;x[15]=o;x[16]=t;
                if(paid){observe(sm[i],paid,a,locked113);nextSum+=o*target;cnt++;seen[i]++;}
            }
            if(cnt)prevRel+=.22f*(nextSum/cnt-prevRel);
            cout.write(reinterpret_cast<const char*>(out),sizeof(out));
        }
    }
    return 0;
}
