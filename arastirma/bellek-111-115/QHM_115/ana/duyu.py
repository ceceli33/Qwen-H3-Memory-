"""Ek çalışma. Her kabulden önce duyu kayıtlarından fiziksel yuva çözümü."""
from ogren import *
from depo import RelativeRing,pack,read,DT
from denetle import ipuclari,tam_yukle
def route(root):
    rng=np.random.default_rng(115471)
    order=rng.permutation(64)
    # Her sınıfta 64 çift. Tekrarlı istemleri bağımsız duyu saymıyoruz.
    rows=[dict(ipuclari(i+115480)) for i in range(64)]
    unknown=[next(ipuclari(i+115544))[1] for i in range(64)]
    bank=RelativeRing(4,126,(.65,.65))
    for k,i in enumerate(order):bank.put(rows[i]['temiz'],k)
    path=root/'duyu.avb'
    path.write_bytes(bank.dump())
    del bank
    def reopen():
        raw=path.read_bytes()
        bank=tam_yukle(raw)
        ts,flags,_=bank.rows()
        assert len(raw)==4096 and bank.cap==126 and bank.total==64 and (flags==3).all()
        assert np.array_equal(ts,np.arange(64))
        return bank,hashlib.blake2s(raw,digest_size=16).digest()
    bank,bind=reopen()
    def decode(q,mode):
        out=bank.recall(q,mode)
        return -1 if out is None else out[0]
    def lookup(v):
        return np.array([[decode(i[:24],'image'),decode(i[24:],'audio')] for i in v]).T
    clean=lookup([v['temiz'] for v in rows])
    assert (order[clean]==np.arange(64)).all() and (clean>=0).all()
    shift=lookup([v['kayma_gurultu'] for v in rows])
    alt=lookup(unknown)
    # Yalnızca duyusal harita önceden çözülür. Seçimin sonucuna ve dünyaya erişimi yok.
    result={}
    for cond in ('temiz','kayma','yanlis_ses','birlikte_yanlis','eksik_ses','yabanci'):
        seq=[]
        for j in range(192):
            index=np.arange(64)
            sel=rng.permutation(64)[:16]
            index[sel]=np.roll(sel,1)
            x,y=clean.copy()
            if cond=='kayma':x,y=shift.copy()
            elif cond=='yanlis_ses':y=y[index]
            elif cond=='birlikte_yanlis':x,y=clean[:,index]
            elif cond=='eksik_ses':y[sel]=-1
            elif cond=='yabanci':x[sel],y[sel]=alt[:,sel]
            seq.append([x,y])
        q=np.stack(seq)
        result[cond]={}
        for tag in ('ses','cift'):
            tick=q[:,1].copy()
            if tag=='cift':tick[q[:,0]!=tick]=-1
            for coords in tick:
                counts=np.bincount(coords[coords>=0],minlength=64)
                coords[(coords>=0)&(counts[coords]>1)]=-1
            result[cond][tag]=tick
    return order,bind,result,reopen
def test(root,z,f,selected,order,bind,routes,reopen,start):
    n=len(z);audit={}
    for cond,arms in routes.items():
        audit[cond]={}
        for tag,route in arms.items():
            state=np.zeros((n,64),dtype=DT);state['tick']=np.arange(64)
            plain=np.zeros((n,64),dtype='b')
            stored=np.zeros_like(f)
            bad=harm=correct=reset=0
            for j,coords in enumerate(route):
                src=np.flatnonzero(coords>=0);dest=coords[src]
                # Bu iki değişken gerçek ikili ağdan. Kabulden önce fiziksel adres seçiliyor.
                new=f[:,j,src];ok=selected[:,j,src]
                a=state['value'][:,dest].copy()
                change=ok&(new!=a)
                state['old'][:,dest]=np.where(change,a,state['old'][:,dest])
                state['version'][:,dest]+=change
                state['last'][:,dest]=np.where(change,j+1,state['last'][:,dest])
                state['value'][:,dest]=np.where(change,new,a)
                plain[:,dest]=np.where(ok,new,plain[:,dest])
                if (j+1)%12==0:
                    files=[root/('s%d.qkm'%i) for i in range(n)]
                    for i,file in enumerate(files):
                        file.write_bytes(pack(bind,start*5+i,j+1,state[i]))
                    del state
                    bank,expected=reopen()
                    if expected!=bind:raise ValueError('sözlük')
                    state=np.stack([read(file.read_bytes(),start*5+i,j+1,expected) for i,file in enumerate(files)])
                    reset+=n
                assert np.array_equal(plain,state['value'])
                # Yalnız puanlayıcı hedefi görür. Önceden doğru olan adrese yanlış işaret geldi mi?
                mistaken=change&(order[dest]!=src)
                good=z[:,j,order[dest],13]
                bad+=int(mistaken.sum())
                harm+=int((mistaken&(good==a)).sum())
                correct+=int((mistaken&(good==new)&(a!=0)).sum())
                stored[:,j,order]=state['value']
            if cond=='temiz':assert np.array_equal(stored,archive(f,selected))
            d=counts(z,stored)
            audit[cond][tag]=dict(rejected=int((route<0).sum()),
                misroute=int(((route>=0)&(order[route]!=np.arange(64))).sum()),requests=int(route.size),
                wrong_destination_writes=bad,previously_correct_damaged=harm,already_wrong_repaired=correct,
                snapshots=reset,hits=int(d['hits'].sum()),full=int(d['full'].sum()),N=n*64)
    return audit
if __name__=='__main__':
    save('DUYU_KILIT.json',{k:digest(p/k) for k in ['DUYU_PLAN.md','duyu.py','KILIT.json','SONUC.json','../baglarca/paket/denetle.py']})
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        exe=compile_stream(tmp)
        w,net,th=fit(exe)
        r=route(root)
        d={}
        for start in (115400,115440):
            z=tape(exe,start,6)
            data=inputs(w,z)
            sel=trust(net,data)[0]>=th
            d[str(start)]=test(root,z,data[1],sel,*r,start)
            print(start,[(k,v['cift']['full']) for k,v in d[str(start)].items()],flush=True)
        save('DUYU.json',d)
