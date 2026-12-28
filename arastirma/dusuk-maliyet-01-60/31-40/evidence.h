/* Requires center.h. Effective observations control retention of a learned
   secondary link. This is an exploratory alternative to LOCAL. */
static int information(unsigned bits,unsigned mask){
    int n=(int)pop(mask);
    if(!n)return 0;
    int s=2*(int)pop(bits&mask)-n;
    return (n*n-s*s+n/2)/n;
}
static int effective(const Fast *f,int j){
    unsigned x=signs_of(f,j);
    if(!f->primary)return information(x,~0u);
    unsigned p=signs_of(f,f->primary-1);
    return information(x,p)+information(x,~p);
}
static void evidence_step(Gate *g,unsigned x,int y){
    Fast *f=&g->f;
    unsigned id=f->transient,mask=f->lo;
    for(int i=0;i<4;i++)f->plane[i]=(f->plane[i]<<1)|((x>>i)&1u);
    f->plane[4]=(f->plane[4]<<1)|(unsigned)(y>0);
    f->n++;
    if(id&&!(f->n&7)){
        int j=(int)id-1;
        int gain=local(f,j,255u)*(mask==route(j,1)?1:-1);
        g->credit=(I)(3*(int)g->credit/4+gain);
    }
    if(f->n!=32)return;
    f->n=0;
    for(int j=0;j<10;j++){
        int normalize=f->link[j]&&f->primary!=j+1;
        int m=normalize?local(f,j,~0u):32-2*(int)pop(signs_of(f,j)^f->plane[4]);
        int mass=normalize?effective(f,j):32;
        int v=clip((int)f->trace[j]*(256-mass)/256+m,124);
        f->trace[j]=(I)v;
        unsigned bit=1u<<j;
        int w=f->link[j];
        if(!w&&absq(v)>=56)f->link[j]=(I)(w=v>0?1:-1);
        if(!w)continue;
        if(f->asleep&bit){
            if(v*w>=42)f->asleep&=~bit;
            else if(v*w<=-64){f->link[j]=(I)-w;f->asleep&=~bit;}
        }else if(v*w<26)f->asleep|=(unsigned short)bit;
    }
    compile_rank(f,1);
    if(id!=f->transient||mask!=f->lo)g->credit=0;
}
