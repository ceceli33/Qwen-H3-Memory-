// QHM 112 partial control. No private inputs. C++17, single CPU thread.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <ctime>
#include <iostream>
#include <numeric>
#include <random>
#include <type_traits>
#include <vector>
#ifdef NDEBUG
#error Checks are required
#endif
using namespace std;
using B=uint8_t;using U=uint64_t;using W=uint32_t;
constexpr int N=64,S=24,L=320,P=5,REPS=5;
constexpr B nil=255;
using Vec=array<B,N>;
inline U bit(int i){return U(1)<<i;}
inline int pop(U& m){int i=__builtin_ctzll(m);m&=m-1;return i;}
enum Topology{CUBE,PLANE,MIX};
enum Mode{ADAPT,FIXED,ONE,FROZEN,FIVE};
struct Graph{
    B near[N][6]; // six fixed local candidates
    Vec code,physical;
    bool local(int i,B j)const{
        for(B x:near[i])if(x==j)return true;
        return false;
    }
};
Graph geometry(int topology,int seed){
    Graph g{};
    iota(g.code.begin(),g.code.end(),0);g.physical=g.code;
    for(int i=0;i<N;i++){
        auto put=[&](int p,int v){g.near[i][p]=v;};
        if(topology==PLANE){
            // 8 x 8 axial coordinates with six triangular-lattice neighbors.
            auto a=[](int x,int y){return (x+8)%8+8*((y+8)%8);};
            int x=i%8,y=i/8;
            put(0,a(x+1,y));put(1,a(x-1,y));put(2,a(x,y+1));put(3,a(x,y-1));
            put(4,a(x+1,y-1));put(5,a(x-1,y+1));
        }else{
            auto a=[](int x,int y,int z){return (x+4)%4+4*((y+4)%4)+16*((z+4)%4);};
            int x=i%4,y=(i/4)%4,z=i/16;
            put(0,a(x+1,y,z));put(1,a(x-1,y,z));put(2,a(x,y+1,z));
            put(3,a(x,y-1,z));put(4,a(x,y,z+1));put(5,a(x,y,z-1));
        }
    }
    if(topology==MIX){
        mt19937 rng(822100+seed);
        for(int e=0;e<4096;e++){
            int i=rng()%N,p=rng()%6,j=g.near[i][p],k=rng()%N,q=rng()%6,l=g.near[k][q];
            if(i==k||j==l||i==l||j==k||g.local(i,l)||g.local(k,j))continue;
            for(auto& x:g.near[j])if(x==i)x=k;
            for(auto& x:g.near[l])if(x==k)x=i;
            g.near[i][p]=l;g.near[k][q]=j;
        }
    }
    for(int i=0;i<N;i++){
        U seen=bit(i);
        for(B x:g.near[i]){assert(!(seen&bit(x))&&g.local(x,i));seen|=bit(x);}
    }
    return g;
}
Graph permuted(const Graph& g,const Vec& order){
    Graph h{};
    for(int i=0;i<N;i++){
        h.code[order[i]]=i;h.physical[i]=order[i];
        for(int j=0;j<6;j++)h.near[order[i]][j]=order[g.near[i][j]];
    }
    return h;
}
struct Input{B x[5];};
using Inputs=array<Input,N>;
inline B neuron(const Input& u){
    // 3 parallel 3-of-5 threshold outputs -> one of eight possible labels.
    auto [a,b,c,d,e]=u.x;B ab=a&b,cd=c&d;
    return (ab&(c|d))|(cd&(a|b))|(e&(ab|cd|((a|b)&(c|d))));
}
struct Frame{Inputs x;Vec y;};
struct Stream{vector<Frame> data;array<Vec,P> target;Graph g;Vec perm;};
Stream sample(int seed,int topo,int changes,bool fixed){
    mt19937 task(112700+seed), labels(511200+seed),signal(221100+seed);
    array<Graph,3> all={geometry(CUBE,seed),geometry(PLANE,seed),geometry(MIX,seed)};
    Stream s;s.g=all[topo];iota(s.perm.begin(),s.perm.end(),0);
    shuffle(s.perm.begin(),s.perm.end(),labels);
    for(int i=0;i<N;i++){
        // Hidden sources distant in every topology. No table is passed to the learner.
        vector<B> pool;
        for(int j=0;j<N;j++)
            if(i!=j&&!all[0].local(i,j)&&!all[1].local(i,j)&&!all[2].local(i,j))pool.push_back(j);
        shuffle(pool.begin(),pool.end(),task);
        for(int p=0;p<P;p++)s.target[p][i]=pool[fixed?0:p==1?1:p==3?2:0];
    }
    Inputs x;
    auto vary=[&](Input& u){for(auto& v:u.x)v=signal()&7;};
    for(auto& v:x)vary(v);
    Vec ix;iota(ix.begin(),ix.end(),0);
    s.data.reserve(P*L);
    for(int t=0;t<P*L;t++){
        for(int j=0;j<changes;j++){
            swap(ix[j],ix[j+signal()%(N-j)]);
            auto& v=x[ix[j]];Input prev=v;
            do vary(v);while(!memcmp(&v,&prev,sizeof v));
        }
        Frame f;f.x=x;
        for(int i=0;i<N;i++)f.y[i]=neuron(x[s.target[t/L][i]]);
        s.data.push_back(f);
    }
    return s;
}
struct Node{
    B active=nil,backup=nil,trial=nil,confidence=4,agree=0,match=0,previous=nil,
      prevpred=nil,ref=nil,cursor=0,stride=1,archive_first=0;
};
struct Brain{
    U reverse[N]{},dirty=~U(0),seq=0;
    Inputs cache{};Vec guess{},last{};
    Node n[N];
};
static_assert(has_unique_object_representations<Brain>::value);
struct Queue{
    U ready=0,used=0;
    void push(U x){ready|=x&~used;}
    int pull(){int k=pop(ready);used|=bit(k);return k;}
};
struct Stats{
    U calls=0,probes=0,created=0,removed=0,restored=0,weak=0,alert=0,wake=0,
      correct=0,checks=0,far_used=0,tested=0;
};
struct Audit{
    U phase[P]{},bound[P]{},early[P]{},last[P]{},final_id[P]{},true_installs=0,
      changed=0,frames=0,relabeled=0,resume=0;
};
B remote(Node& c,const Graph& g,int i,Stats& z){
    for(int j=0;j<N;j++){
        B x=g.physical[c.cursor];
        c.cursor=(c.cursor+c.stride)&63;
        z.tested++;
        if(x!=i&&!g.local(i,x)&&x!=c.active)return x;
    }
    assert(false);return nil;
}
void init(Brain& a,const Graph& g,int seed,int mode,Stats& z){
    a.last.fill(nil);
    for(int i=0;i<N;i++){
        auto& c=a.n[i];
        W r=1367311u*(seed+1)+2654435761u*(g.code[i]+1);
        r^=r>>13;r*=0x85ebca6bu;r^=r>>16;
        c.cursor=r&63;c.stride=((r>>8)&63)|1;
        if(mode==FIXED){
            c.active=remote(c,g,i,z);c.backup=remote(c,g,i,z);
        }else c.active=g.near[i][0];
        a.reverse[c.active]|=bit(i);
    }
}
void invariant(const Brain& a,const Graph& g){
    array<U,N> v{};
    for(int i=0;i<N;i++){
        auto& c=a.n[i];
        assert(c.active<N&&c.active!=i&&c.active!=c.backup);
        if(c.backup!=nil)assert(!g.local(i,c.backup)&&c.backup!=i);
        if(c.trial!=nil)assert(!g.local(i,c.trial)&&c.trial!=c.active&&c.trial!=i);
        v[c.active]|=bit(i);
    }
    assert(!memcmp(v.data(),a.reverse,sizeof a.reverse));
}
void commit(Brain& a,const Graph& g,int i,Stats& z,int mode){
    auto& c=a.n[i];B from=c.active,to=c.trial;
    if(to==c.backup)z.restored++;
    else{
        z.created++;
        if(c.backup!=nil)z.removed++;
        if(mode==ONE&&!g.local(i,from))z.removed++;
    }
    a.reverse[from]&=~bit(i);
    if(mode!=ONE&&!g.local(i,from))c.backup=from;
    else c.backup=nil;
    c.active=to;a.reverse[to]|=bit(i);
    c.trial=nil;c.confidence=4;c.agree=0;c.match=0;c.previous=nil;
    c.archive_first=0;c.ref=nil;c.prevpred=nil;
}
// Predictions cannot access any label or schedule.
U decide(Brain& a,const Graph& g,const Inputs& x,Stats& z,bool sleep){
    Queue q;q.push(sleep?a.dirty:~U(0));
    for(int i=0;i<N;i++)if(memcmp(&x[i],&a.cache[i],sizeof(Input))){
        a.cache[i]=x[i];if(sleep)q.push(a.reverse[i]);
    }
    while(q.ready){
        int i=q.pull();B from=a.n[i].active;
        a.guess[i]=neuron(a.cache[from]);z.calls++;z.far_used+=!g.local(i,from);
    }
    return q.used;
}
// Only y (class) is visible here, never the responsible input address.
void feedback(Brain& a,const Graph& g,const Vec& y,U awake,Stats& z,int mode){
    Queue q;q.push(awake);
    for(int i=0;i<N;i++){
        z.correct+=a.guess[i]==y[i];z.checks++;
        if(y[i]!=a.last[i]){a.last[i]=y[i];q.push(bit(i));}
    }
    a.dirty=0;
    while(q.ready){
        int i=q.pull();auto& c=a.n[i];B v=a.guess[i],out=y[i];
        if(!(bit(i)&awake))z.wake++;
        if(mode==FROZEN&&a.seq>=L)continue;
        // Ignore repeated copies of an unchanged outcome-prediction pair.
        if(c.confidence){
            if(c.prevpred==v&&c.ref==out)continue;
            c.prevpred=v;c.ref=out;
            if(v==out){if(c.confidence<4)c.confidence++;continue;}
            z.weak++;c.confidence=c.confidence<=2?0:B(c.confidence-2);
            if(c.confidence)continue;
            z.alert++;c.archive_first=(c.backup!=nil);
        }
        // One probe maximum per frame. Restore the live connection if
        // three consecutive output changes agree while a challenge is being tested.
        if(c.prevpred!=v||c.ref!=out){
            c.match=v==out?B(c.match+1):0;c.prevpred=v;c.ref=out;
        }
        if(c.match>=3){
            c.confidence=4;c.match=0;c.trial=nil;c.agree=0;c.previous=nil;c.archive_first=0;
            continue;
        }
        if(c.trial==nil){
            if(c.archive_first||mode==FIXED)c.trial=c.backup;
            else c.trial=remote(c,g,i,z);
            c.archive_first=0;
        }
        assert(c.trial<N&&c.trial!=c.active);
        B candidate=neuron(a.cache[c.trial]);z.probes++;
        if(candidate!=out){c.trial=nil;c.agree=0;c.previous=nil;}
        else if(c.previous!=out){
            c.previous=out;
            if(++c.agree==(mode==FIVE?5:3))commit(a,g,i,z,mode);
        }
        a.dirty|=bit(i);
    }
    a.seq++;
}
void step(Brain& a,const Graph& g,const Frame& f,Stats& z,bool sleep,int mode){
    U awake=decide(a,g,f.x,z,sleep);
    feedback(a,g,f.y,awake,z,mode);
}
struct Test{
 int topo,mode,changes;bool stationary;Stats z[2]{};Audit audit{};
 vector<double> cpu[2],elapsed[2];
 Test(int t,int m,int c,bool fixed):topo(t),mode(m),changes(c),stationary(fixed){}
};
void verify(Test& t,const Stream& s,int seed){
    Brain a,b,c;auto& v=t.audit;
    const Graph& g=s.g;
    auto h=permuted(g,s.perm);Stats shadow;
    init(a,g,seed,t.mode,t.z[0]);init(b,g,seed,t.mode,t.z[1]);init(c,h,seed,t.mode,shadow);
    for(int j=0;j<P*L;j++){
        int p=j/L;
        auto& f=s.data[j];Frame alt;Vec path;
        for(int i=0;i<N;i++){
            path[i]=a.n[i].active;
            alt.x[s.perm[i]]=f.x[i];alt.y[s.perm[i]]=f.y[i];
        }
        step(a,g,f,t.z[0],false,t.mode);
        step(b,g,f,t.z[1],true,t.mode);
        step(c,h,alt,shadow,true,t.mode);
        assert(!memcmp(&a,&b,sizeof a));
        v.frames++;
        for(int i=0;i<N;i++){
            B k=s.perm[i];
            auto& u=a.n[i];auto& w=c.n[k];
            assert(a.guess[i]==c.guess[k]&&s.perm[u.active]==w.active);
            assert((u.backup==nil?nil:s.perm[u.backup])==w.backup);
            assert((u.trial==nil?nil:s.perm[u.trial])==w.trial);
            assert(u.confidence==w.confidence);
            v.relabeled++;
            bool good=a.guess[i]==f.y[i];
            v.phase[p]+=good;v.bound[p]+=path[i]==s.target[p][i];
            if(j%L<64)v.early[p]+=good;
            if(j%L>=L-64)v.last[p]+=good;
            if(j%L==L-1)v.final_id[p]+=u.active==s.target[p][i];
            if(path[i]!=u.active){v.changed++;v.true_installs+=u.active==s.target[p][i];}
        }
        if(j==L+10){
            array<B,sizeof(Brain)> raw;
            memcpy(raw.data(),&b,sizeof b);b=Brain{};memcpy(&b,raw.data(),sizeof b);v.resume++;
        }
        if(j%L==L-1){invariant(a,g);invariant(b,g);invariant(c,h);}
    }
}
double ms(int clock){timespec t{};int out=clock_gettime(clock,&t);assert(!out);return t.tv_sec*1000.+t.tv_nsec/1e6;}
volatile U sink=0;
double med(vector<double> x){sort(x.begin(),x.end());return x[x.size()/2];}
void run(Test& t){
    vector<Stream> data;
    for(int j=0;j<S;j++){
        data.push_back(sample(j,t.topo,t.changes,t.stationary));
        verify(t,data.back(),j);
    }
    assert(t.z[0].correct==t.z[1].correct&&t.z[0].probes==t.z[1].probes);
    assert(t.audit.changed==t.z[0].created+t.z[0].restored);
    if(t.mode==FIXED)assert(!t.z[0].created&&!t.z[0].removed);
    for(int r=0;r<REPS;r++)for(int k=0;k<2;k++){
        int sleep=(r+k)%2;Stats z;
        double wall=ms(CLOCK_MONOTONIC),cpu=ms(CLOCK_THREAD_CPUTIME_ID);
        for(int j=0;j<S;j++){
            Brain b;auto& g=data[j].g;init(b,g,j,t.mode,z);
            for(const auto& f:data[j].data)step(b,g,f,z,sleep,t.mode);
            sink+=b.seq+b.n[0].active+b.guess[1];
        }
        t.cpu[sleep].push_back(ms(CLOCK_THREAD_CPUTIME_ID)-cpu);
        t.elapsed[sleep].push_back(ms(CLOCK_MONOTONIC)-wall);
        assert(z.calls==t.z[sleep].calls&&z.correct==t.z[sleep].correct&&z.probes==t.z[sleep].probes);
    }
}
void field(const char* k,const U* a){
    cout<<",\""<<k<<"\":[";
    for(int i=0;i<P;i++){if(i)cout<<",";cout<<a[i];}
    cout<<"]";
}
void write(const Test& t){
    const char* topo[]={"cube","plane","mixed"};
    const char* mode[]={"adaptive","fixed_two","one_slot","freeze_after_A","five"};
    const auto& z=t.z[1];const auto& a=t.audit;
    vector<double> pairs;
    for(int r=0;r<REPS;r++)pairs.push_back(t.cpu[0][r]/t.cpu[1][r]);
    cout<<"{\"graph\":\""<<topo[t.topo]<<"\",\"mode\":\""<<mode[t.mode]<<"\",\"density\":"<<t.changes
        <<",\"task\":\""<<(t.stationary?"AAAAA":"ABACA")<<"\",\"n\":"<<z.checks<<",\"hits\":"<<z.correct
        <<",\"full\":"<<t.z[0].calls<<",\"awake\":"<<z.calls<<",\"remote_calls\":"<<z.far_used
        <<",\"probes\":"<<z.probes<<",\"creates\":"<<z.created<<",\"weakens\":"<<z.weak<<",\"drops\":"<<z.removed
        <<",\"restore\":"<<z.restored<<",\"woke_by_feedback\":"<<z.wake<<",\"eligibility_checks\":"<<z.tested
        <<",\"switches\":"<<a.changed<<",\"correct_switches\":"<<a.true_installs
        <<",\"identical_frames\":"<<a.frames<<",\"renamed_decisions\":"<<a.relabeled<<",\"resumes\":"<<a.resume;
    field("phase",a.phase);field("source_before",a.bound);field("first64",a.early);field("last64",a.last);field("final_source",a.final_id);
    cout<<",\"full_ms\":"<<med(t.cpu[0])<<",\"sleep_ms\":"<<med(t.cpu[1])<<",\"ratio\":"<<med(t.cpu[0])/med(t.cpu[1])
        <<",\"paired_min\":"<<*min_element(pairs.begin(),pairs.end())<<",\"paired_max\":"<<*max_element(pairs.begin(),pairs.end())
        <<",\"full_wall_ms\":"<<med(t.elapsed[0])<<",\"sleep_wall_ms\":"<<med(t.elapsed[1])<<"}"<<flush;
}
int main(){
    cout<<"{\"seeds\":"<<S<<",\"length\":"<<L<<",\"repeats\":"<<REPS<<",\"brain_bytes\":"<<sizeof(Brain)
        <<",\"graph_bytes\":"<<sizeof(Graph)<<",\"queue_bytes\":"<<sizeof(Queue)<<",\"reverse_bytes\":"<<sizeof(Brain::reverse)
        <<",\"frame_bytes\":"<<sizeof(Frame)<<",\"stats_bytes\":"<<sizeof(Stats)<<",\"rows\":[\n";
    bool comma=false;
    for(int count:{4,64}){
        for(int topology:{CUBE,PLANE,MIX})for(int mode:{ADAPT,FIXED,ONE,FROZEN,FIVE})for(bool stable:{false,true}){
            if(topology!=CUBE&&(mode!=ADAPT||stable))continue;
            if(stable&&mode!=ADAPT&&mode!=FIXED&&mode!=FIVE)continue;
            Test t(topology,mode,count,stable);run(t);
            if(comma)cout<<",\n";
            comma=true;write(t);
        }
    }
    cout<<"\n]}\n";
}
