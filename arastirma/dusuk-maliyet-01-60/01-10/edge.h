/* QHM low-cost pilot. Freestanding, 32-bit unsigned type required.
   bit 1 means +1. Four unary and six unordered pair features. */
_Static_assert(sizeof(unsigned)==4,"32 bit unsigned required");
enum {DENSE, KEEP, SCALAR, PACK, TINY};
typedef signed char I;
typedef unsigned char U;
typedef struct {
  I trace[10], link[10]; /* link = -1/0/+1. Identity is its fixed index. */
  unsigned asleep;
  U index[10], count, n;
} Core;
typedef struct {Core c; unsigned plane[5];} Packed;
typedef struct {Core c; I sum[10];} Scalar;
typedef struct {I w[10];} Dense;
typedef union {Packed p; Scalar s; Dense d;} Model;
static inline unsigned pop(unsigned a){
  a-=(a>>1)&0x55555555u;
  a=(a&0x33333333u)+((a>>2)&0x33333333u);
  return (((a+(a>>4))&0x0f0f0f0fu)*0x01010101u)>>24;
}
static inline int feature(unsigned x,int j){
  static const U a[10]={0,1,2,3,0,0,0,1,1,2};
  static const U b[10]={0,1,2,3,1,2,3,2,3,3};
  int s=2*(int)((x>>a[j])&1)-1;
  return j<4?s:s*(2*(int)((x>>b[j])&1)-1);
}
static inline int absq(int x){return x<0?-x:x;}
static inline int clip(int x,int cap){return x>cap?cap:(x< -cap?-cap:x);}
static inline int score(const Core *s,unsigned x){
  int v=0;
  for(int k=0;k<s->count;k++){
    int j=s->index[k];
    v+=s->link[j]*(absq(s->trace[j])+24)*feature(x,j);
  }
  return v;
}
static inline int dense_score(const Dense *d,unsigned x){
  int v=0;
  for(int j=0;j<10;j++)v+=feature(x,j)*d->w[j];
  return v;
}
static inline void dense_update(Dense *d,unsigned x,int y){
  /* Online signed adaptation with error feedback, no batch delay. */
  int delta=clip(48*y-dense_score(d,x),72);
  int step=(absq(delta)+24)/48;
  if(delta<0)step=-step;
  for(int j=0;j<10;j++)d->w[j]=(I)clip(d->w[j]+feature(x,j)*step,63);
}
static inline void fold(Core *s,int j,int inc,int keep){
  int v=clip((int)s->trace[j]*7/8+inc,124);
  s->trace[j]=(I)v;
  int w=s->link[j],mask=1<<j;
  if(!w && absq(v)>=56){w=v>0?1:-1;s->link[j]=(I)w;}
  if(!w)return;
  if(keep){s->index[s->count++]=(U)j;return;}
  if(s->asleep&mask){
    if(v*w>=42)s->asleep&=~(unsigned)mask;
    else if(v*w<=-64){s->link[j]=(I)-w;s->asleep&=~(unsigned)mask;}
  }else if(v*w<26)s->asleep|=(unsigned)mask;
  if(!(s->asleep&mask))s->index[s->count++]=(U)j;
}
static inline void packed_update(Packed *p,unsigned x,int y,int keep){
  Core *s=&p->c;
  for(int j=0;j<4;j++)p->plane[j]=(p->plane[j]<<1)|((x>>j)&1);
  p->plane[4]=(p->plane[4]<<1)|(unsigned)(y>0);
  if(++s->n!=32)return;
  s->count=0;s->n=0;
  unsigned r=p->plane[4];
  for(int i=0;i<4;i++)fold(s,i,32-2*(int)pop(r^p->plane[i]),keep);
  int j=4;
  for(int i=0;i<3;i++)for(int k=i+1;k<4;k++)
    fold(s,j++,2*(int)pop(p->plane[i]^p->plane[k]^r)-32,keep);
}
static inline void scalar_update(Scalar *p,unsigned x,int y){
  Core *s=&p->c;
  for(int j=0;j<10;j++)p->sum[j]+=(I)(feature(x,j)*y);
  if(++s->n!=32)return;
  s->count=0;s->n=0;
  for(int j=0;j<10;j++){fold(s,j,p->sum[j],0);p->sum[j]=0;}
}
static inline int predict(const Model *m,int arm,unsigned x){
  if(arm==DENSE)return dense_score(&m->d,x);
  if(arm==TINY){
    int v=0;
    for(int j=0;j<10;j++)v+=feature(x,j)*m->d.w[j];
    return v;
  }
  return score(arm==SCALAR?&m->s.c:&m->p.c,x);
}
static inline void train(Model *m,int arm,unsigned x,int y){
  if(arm==DENSE)dense_update(&m->d,x,y);
  else if(arm==TINY){
    for(int j=0;j<10;j++)m->d.w[j]=(I)clip(m->d.w[j]+feature(x,j)*y,63);
  }else if(arm==SCALAR)scalar_update(&m->s,x,y);
  else packed_update(&m->p,x,y,arm==KEEP);
}
