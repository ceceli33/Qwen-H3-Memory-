// QHM 111. Synthetic online routing and event scheduling, C++17.
// No external data, training state, accelerator, or network connection.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <iostream>
#include <random>
#include <type_traits>
#include <vector>
#if defined(NDEBUG)
#error Keep checks enabled
#endif
using namespace std;
using u32=uint32_t; using U=uint64_t; using B=uint8_t;
constexpr int N=64, P=128, R=12, S=24, REPS=7;
constexpr B nil=255;
inline U bit(int i){return U(1)<<i;}
inline int pop(U& mask){int i=__builtin_ctzll(mask);mask&=mask-1;return i;}
struct Graph {
    B id[N][8]{};
    Graph(){
        for(int i=0;i<N;i++){
            int x=i%4,y=(i/4)%4,z=i/16;
            auto addr=[](int a,int b,int c){return B((a+4)%4+4*((b+4)%4)+16*((c+4)%4));};
            B q[]={addr(x+1,y,z),addr(x-1,y,z),addr(x,y+1,z),addr(x,y-1,z),
                   addr(x,y,z+1),addr(x,y,z-1),addr(x+2,y+2,z+2),addr(x+2,y+2,z)};
            U seen=bit(i);
            for(int j=0;j<8;j++){assert(!(seen&bit(q[j])));id[i][j]=q[j];seen|=bit(q[j]);}
        }
    }
};
struct Input{u32 x[5];};
inline u32 infer(const Input& x){
    // 32 independent 3-of-5 threshold decisions.
    auto [a,b,c,d,e]=x.x;
    u32 ab=a&b,cd=c&d;
    return (ab&(c|d))|(cd&(a|b))|(e&(ab|cd|((a|b)&(c|d))));
}
struct Node{B live=0, old[2]={nil,nil}, next=0;};
struct Frame{array<Input,N> raw;array<u32,N> y;};
struct Score{
    U n=0,hits=0,early=0,earlyhit=0,fullbits=0,calls=0,probe=0,restored=0,
      changed=0,feedback_only=0,feedback_only_errors=0,duplicate=0,far=0;
};
struct Brain {
    U reverse[N]{}, retry=~U(0), seq=0;
    array<Input,N> current{};
    array<u32,N> output{},last_y{};
    Node c[N];
};
static_assert(has_unique_object_representations<Brain>::value);
void setup(Brain& a,const Graph& g){
    for(int i=0;i<N;i++)a.reverse[g.id[i][0]]|=bit(i);
}
void invariant(const Brain& a,const Graph& g){
    U r[N]={};
    for(int i=0;i<N;i++){
        auto& c=a.c[i]; assert(c.live<8);
        assert(c.old[0]!=c.live&&c.old[1]!=c.live);
        if(c.old[1]!=nil)assert(c.old[1]!=c.old[0]);
        r[g.id[i][c.live]]|=bit(i);
    }
    assert(!memcmp(r,a.reverse,sizeof r));
}
// One target evaluation per frame. A response may open just one trial
// read after the decision. Candidate order is independent of the label.
B route(const Node& c,int k){
    int j=c.next;
    if(c.old[0]!=nil){if(!j)return c.old[0];j--;}
    if(c.old[1]!=nil){if(!j)return c.old[1];j--;}
    for(int r=0;r<k;r++)if(r!=c.live&&r!=c.old[0]&&r!=c.old[1]&&!j--)return B(r);
    assert(false);return nil;
}
void install(Brain& a,const Graph& g,int i,B r,int keep,Score& z){
    auto& c=a.c[i];
    if(c.old[0]==r||c.old[1]==r)z.restored++;
    a.reverse[g.id[i][c.live]]&=~bit(i);
    if(keep){
        if(c.old[0]!=r)c.old[1]=c.old[0];
        c.old[0]=c.live;
    }
    c.live=r;c.next=0;
    a.reverse[g.id[i][r]]|=bit(i);
    z.changed++;
}
struct Queue {
    U active=0,visited=0;
    void push(U requests){active|=requests&~visited;}
    int take(){int i=pop(active);visited|=bit(i);return i;}
};
void step(Brain& a,const Graph& g,const Frame& f,Score& z,bool sleep,int k,int keep,int skills){
    const U t=a.seq++;
    U inputs=0,labels=0;
    for(int i=0;i<N;i++){
        if(memcmp(&f.raw[i],&a.current[i],sizeof(Input))){
            a.current[i]=f.raw[i];if(sleep)inputs|=a.reverse[i];
        }
    }
    // No target or feedback flags enter the prediction or route selection.
    Queue q;q.push(sleep?(inputs|a.retry):~U(0));
    while(q.active){
        int i=q.take();B r=a.c[i].live;
        a.output[i]=infer(a.current[g.id[i][r]]);
        z.calls++;z.far+=r>=6;
    }
    // All predictions have been frozen. The scores count every group,
    // including reused predictions at groups that have slept.
    const bool early=t>=U(P*skills)&&(t%P)<64;
    for(int i=0;i<N;i++){
        u32 diff=a.output[i]^f.y[i];
        z.n++;z.hits+=!diff;z.fullbits+=32-__builtin_popcount(diff);
        if(early){z.early++;z.earlyhit+=!diff;}
        if(f.y[i]!=a.last_y[i]){labels|=bit(i);a.last_y[i]=f.y[i];}
    }
    Queue learn;
    learn.push(q.visited);
    learn.push(labels);
    if(sleep)z.duplicate+=__builtin_popcountll(labels&q.visited);
    a.retry=0;
    while(learn.active){
        int i=learn.take();
        auto& c=a.c[i];
        bool only=!(q.visited&bit(i));
        z.feedback_only+=only;
        if(a.output[i]==f.y[i]){c.next=0;continue;}
        z.feedback_only_errors+=only;
        B probe=route(c,k);z.probe++;
        assert(probe<k&&probe!=c.live);
        if(infer(a.current[g.id[i][probe]])==f.y[i])install(a,g,i,probe,keep,z);
        else c.next=B((c.next+1)%(k-1));
        a.retry|=bit(i);
    }
}
struct Stream{vector<Frame> frames;};
Stream make_data(int seed,int count,int skills,const Graph& g){
    mt19937 rng(111000+seed);
    array<array<int,4>,N> paths;
    array<Input,N> x;
    auto fresh=[&](Input& v){for(auto& w:v.x)w=rng();};
    for(int i=0;i<N;i++){
        fresh(x[i]);int a=rng()%6,b=(a+1+rng()%5)%6;
        paths[i]={a,6,7,b};shuffle(paths[i].begin(),paths[i].begin()+skills,rng);
    }
    Stream w;w.frames.reserve(P*R);
    array<int,N> ix;for(int i=0;i<N;i++)ix[i]=i;
    for(int t=0;t<P*R;t++){
        // Fixed-size sample without replacement.
        for(int j=0;j<count;j++){
            swap(ix[j],ix[j+rng()%(N-j)]);
            fresh(x[ix[j]]);
        }
        Frame f;f.raw=x;
        for(int i=0;i<N;i++){
            B d=g.id[i][paths[i][(t/P)%skills]];
            f.y[i]=infer(x[d]);
        }
        w.frames.push_back(f);
    }
    return w;
}
void guard_test(const Graph& g){
    Brain a;setup(a,g);
    Score z;
    install(a,g,0,6,2,z);
    int b=g.id[0][6];
    install(a,g,b,6,2,z);invariant(a,g);
    // The same event returns through a reciprocal pair. Exercise the same
    // queue as step() with forwarding enabled solely for this stress test.
    Queue q;q.push(bit(0));int n=0;
    while(q.active){int v=q.take();q.push(a.reverse[v]);assert(++n<=64);}
    assert(q.visited&bit(b));assert(q.visited&bit(0));
    assert(n==__builtin_popcountll(q.visited));
    assert(n==8); // Two four-node rings joined through the reciprocal path.
}
struct Test{
    int density,skills,k,keep;
    bool rerouted=false;
    array<Score,2> z{};
    vector<double> ms[2], wall_ms[2];
    U pairs=0,states=0,checkpoints=0;
    Test(int a,int b,int c,int d):density(a),skills(b),k(c),keep(d){}
};
double now(int which){timespec t{};int ok=clock_gettime(which,&t);assert(ok==0);return 1e3*t.tv_sec+1e-6*t.tv_nsec;}
volatile U sink=0;
void measure(Test& test,const Graph& world){
    Graph g=world;
    if(test.rerouted)for(int i=0;i<N;i++){
        // Keep two remote alternatives but swap both endpoints to
        // distant independent sources, outside the target set.
        g.id[i][6]=world.id[i][6]^1;
        g.id[i][7]=i^34;
        U nodes=bit(i);
        for(B j:g.id[i]){assert(!(nodes&bit(j)));nodes|=bit(j);}
    }
    vector<Stream> streams;streams.reserve(S);
    for(int seed=0;seed<S;seed++)streams.push_back(make_data(seed,test.density,test.skills,world));
    for(auto& w:streams){
        Brain a,b;setup(a,g);setup(b,g);
        int t=0;
        for(auto& f:w.frames){
            step(a,g,f,test.z[0],false,test.k,test.keep,test.skills);
            step(b,g,f,test.z[1],true,test.k,test.keep,test.skills);
            assert(a.output==b.output);
            assert(!memcmp(&a,&b,sizeof a));
            test.pairs+=64; test.states++;
            if(++t==P*4+1){
                // Restart from the complete event-boundary state in RAM.
                array<B,sizeof(Brain)> checkpoint;
                memcpy(checkpoint.data(),&b,sizeof b);
                b=Brain{};memcpy(&b,checkpoint.data(),sizeof b);test.checkpoints++;
            }
        }
        invariant(a,g);invariant(b,g);
    }
    assert(test.z[0].hits==test.z[1].hits&&test.z[0].probe==test.z[1].probe);
    assert((test.z[1].feedback_only_errors>0)==(test.density<N));
    assert(test.z[1].duplicate>0);
    for(int rep=0;rep<REPS;rep++)for(int j=0;j<2;j++){
        int mode=(j+rep)%2;
        Score z;
        double wt=now(CLOCK_MONOTONIC),cpu=now(CLOCK_THREAD_CPUTIME_ID);
        for(auto& w:streams){
            Brain a;setup(a,g);
            for(auto& f:w.frames)step(a,g,f,z,mode,test.k,test.keep,test.skills);
            sink+=a.seq+a.output[0]+a.c[0].live;
        }
        test.ms[mode].push_back(now(CLOCK_THREAD_CPUTIME_ID)-cpu);
        test.wall_ms[mode].push_back(now(CLOCK_MONOTONIC)-wt);
        assert(z.n==test.z[mode].n&&z.hits==test.z[mode].hits&&z.calls==test.z[mode].calls);
    }
}
double median(vector<double> a){sort(a.begin(),a.end());return a[a.size()/2];}
void report(const Test& t){
    vector<double> paired;
    for(int i=0;i<REPS;i++)paired.push_back(t.ms[0][i]/t.ms[1][i]);
    const Score& a=t.z[0];const Score& b=t.z[1];
    cout<<"{\"changed_nodes\":"<<t.density<<",\"skills\":"<<t.skills<<",\"long_edges\":"<<(t.k-6)
        <<",\"backups\":"<<t.keep<<",\"rerouted\":"<<int(t.rerouted)<<",\"decisions\":"<<a.n<<",\"correct\":"<<a.hits<<",\"correct_bits\":"<<a.fullbits
        <<",\"first64_after_return_n\":"<<a.early<<",\"first64_after_return_hits\":"<<a.earlyhit
        <<",\"restores\":"<<a.restored<<",\"updates\":"<<a.changed
        <<",\"trials\":"<<a.probe<<",\"full_calls\":"<<a.calls<<",\"awake_calls\":"<<b.calls
        <<",\"awake_far_calls\":"<<b.far<<",\"feedback_only\":"<<b.feedback_only
        <<",\"feedback_only_errors\":"<<b.feedback_only_errors<<",\"merged_notices\":"<<b.duplicate
        <<",\"identical_decisions\":"<<t.pairs<<",\"identical_states\":"<<t.states<<",\"resumes\":"<<t.checkpoints
        <<",\"cpu_full_ms\":"<<median(t.ms[0])<<",\"cpu_awake_ms\":"<<median(t.ms[1])
        <<",\"wall_full_ms\":"<<median(t.wall_ms[0])<<",\"wall_awake_ms\":"<<median(t.wall_ms[1])
        <<",\"cpu_ratio\":"<<median(t.ms[0])/median(t.ms[1])
        <<",\"paired_min\":"<<*min_element(paired.begin(),paired.end())
        <<",\"paired_max\":"<<*max_element(paired.begin(),paired.end())<<"}";
}
int main(){
    Graph g;guard_test(g);
    cout<<"{\"seeds\":"<<S<<",\"steps\":"<<P*R<<",\"phase_length\":"<<P<<",\"timing_repeats\":"<<REPS
         <<",\"graph_bytes\":"<<sizeof(Graph)<<",\"state_bytes\":"<<sizeof(Brain)<<",\"reverse_bytes\":"<<sizeof(Brain::reverse)
         <<",\"queue_bytes\":"<<sizeof(Queue)<<",\"score_bytes\":"<<sizeof(Score)<<",\"frame_bytes\":"<<sizeof(Frame)
         <<",\"reciprocal_cycle_checked\":true,\"rows\":[\n";
    bool comma=false;
    for(int count:{4,64})for(auto cfg:{array<int,3>{3,8,2},array<int,3>{3,6,2},array<int,3>{3,8,0},array<int,3>{4,8,2},array<int,3>{4,8,0}}){
        Test t(count,cfg[0],cfg[1],cfg[2]);measure(t,g);
        if(comma)cout<<",\n";
        report(t);comma=true;
        if(cfg[0]==3&&cfg[1]==6){
            Test u(count,3,8,2);u.rerouted=true;measure(u,g);
            cout<<",\n";report(u);
        }
    }
    cout<<"\n]}\n";
}
