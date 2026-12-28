/* Include edge.h first. Four signs, 32-event clock. Two rank masks. */
typedef struct {
  I trace[10],link[10];
  unsigned plane[5];
  unsigned short asleep, hi, lo;
  U n, transient, primary, secondary;
} Fast;
_Static_assert(sizeof(unsigned short)==2,"16-bit short required");
/* For each j, bit x is 1 iff feature(x,j) is positive. */
static inline unsigned route(int j,int s){
  static const unsigned short table[10]={
    0xaaaa,0xcccc,0xf0f0,0xff00,0x9999,0xa5a5,0xaa55,0xc3c3,0xcc33,0xf00f
  };
  return (unsigned)table[j]^(s<0?65535u:0u);
}
static inline int rank_score(const Fast *s,unsigned x){
 return (int)((((unsigned)s->hi>>x)&1u)*2u+(((unsigned)s->lo>>x)&1u));
}
static inline void compile_rank(Fast *s, int use){
 int j1=-1,j2=-1,b1=0,b2=0,t=-1,bt=0;
 for(int j=0;j<10;j++){
  int w=s->link[j];
  if(!w)continue;
  int h=use==2?1+absq(s->trace[j]):s->trace[j]*w;
  if(s->asleep&(1u<<j)){
   if(use&&(t<0||h>bt)){t=j;bt=h;}
  }else if(h>b1){
   j2=j1;b2=b1;j1=j;b1=h;
  }else if(h>b2){
   j2=j;b2=h;
  }
 }
 s->primary=(U)(j1+1);s->secondary=(U)(j2+1);
 s->hi=j1<0?0:(unsigned short)route(j1,s->link[j1]);
 s->lo=j2<0?0:(unsigned short)route(j2,s->link[j2]);
 s->transient=0;
 if(j2<0 && t>=0 && (bt>=-6||bt<=-18)){
  s->lo=(unsigned short)route(t,bt>=-6?s->link[t]:-s->link[t]);
  s->transient=(U)(t+1);
 }
}
static inline void fast_update(Fast *s,unsigned x,int y,int use){
 for(int j=0;j<4;j++)s->plane[j]=(s->plane[j]<<1)|((x>>j)&1);
 s->plane[4]=(s->plane[4]<<1)|(unsigned)(y>0);
 if(++s->n!=32)return;
 s->n=0;
 unsigned r=s->plane[4];
 int m[10];
 for(int i=0;i<4;i++)m[i]=32-2*(int)pop(r^s->plane[i]);
 int z=4;
 for(int i=0;i<3;i++)for(int k=i+1;k<4;k++)
  m[z++]=2*(int)pop(s->plane[i]^s->plane[k]^r)-32;
 for(int j=0;j<10;j++){
  int v=clip((int)s->trace[j]*7/8+m[j],124);
  s->trace[j]=(I)v;
  int w=s->link[j],mask=1<<j;
  if(!w && absq(v)>=56){w=v>0?1:-1;s->link[j]=(I)w;}
  if(!w||use==2)continue;
  if(s->asleep&mask){
   if(v*w>=42)s->asleep&=~(unsigned)mask;
   else if(v*w<=-64){s->link[j]=(I)-w;s->asleep&=~(unsigned)mask;}
  }else if(v*w<26)s->asleep|=(unsigned)mask;
 }
 compile_rank(s,use);
}
