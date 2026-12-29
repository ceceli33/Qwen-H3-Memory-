"""Tek bir oturum. Sıralama ve teknik denetim için yonet.py kullanılmalı."""
from pathlib import Path
import json,sys,hashlib
import birlesim as b
from birlesim import np,bellek,duyu,kafes,sor,oku_dka,ac
import duyu118 as d, buyume118 as g, uyku118 as u
P=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def read(out,i):return json.loads((out/f'{i:02}.json').read_text())['sonuc']
def mat(x):return sha(np.array(x,'i1').tobytes())

def first():
    p=P/'temel/ornek'
    net=(p/'ag.b3d').read_bytes();bank=(p/'olay.avb').read_bytes()
    r=oku_dka(net,bank)
    assert mat(r)=='03713165b2c56b1b8c25db1562693c9bf6928296c555cde8aabf45fb76f3b8c5'
    z=bellek.RelativeRing.load(bank)
    assert len(net)==7759 and len(bank)==4096 and len(r)==126
    assert z.dump()==bank and z.b==4 and z.cap==126 and z.step==32
    assert all(len(bellek.encode(row,z.b))==28 for row in z.rows()[2])
    # Karşılaştırma, her iki aday için de başlangıç ağırlıklarının korunması.
    return dict(cevap=len(r),yanit_sha=mat(r),dkav=bank[4],olay=z.step,
                icerik=z.step-4,ag=len(net),bellek=len(bank),referans=g.reference())
def replay(out):
    folder=out/'ornek'
    cal=read(out,2)
    net=(folder/'gece.b3d').read_bytes();day=(folder/'gunduz.b3d').read_bytes()
    bank=(folder/'olay.avb').read_bytes()
    z=bellek.RelativeRing.load(bank)
    with np.load(folder/'iz.npz',allow_pickle=False) as ar:
        x=np.stack([bellek.decode(r.tobytes(),4) for r in ar['kod']]).astype('f')
        order=ar['anahtar'];labels=ar['hedef']
        for model,key in [(net,'gece'),(day,'gunduz')]:
            p=sor(model,x)[order]
            assert np.array_equal(p[:,4:],ar[key])
            assert np.array_equal(oku_dka(model,bank),sor(model,x[117:]))
        truth=np.zeros(243,int);truth[order[:,4:]]=labels
        assert np.all(truth[117:])
        assert np.array_equal(sor(day,x)[order[:,:4]],sor(net,x)[order[:,:4]])
        # Uykudaki seçimleri kayıtlı deneyimden yeniden üret, puanlama hedefini kullanma.
        q=b.World.__new__(b.World)
        raw,q.c=ac(net);q.v=kafes._ac(raw)[0]
        q.x=x;q.keys=order;q.w0=ar['baslangic']
        inp,reg=b.girdi(x,q.c)
        assert (reg[order]==np.arange(27)[:,None]).all()
        q.a=np.tanh(np.einsum('rid,rjd->rij',inp[order].astype(float),q.v[b.y.SRC].astype(float)))
        q.initial=b.y.sign(np.einsum('rij,rj->ri',q.a,q.w0))
        co=cal['yerel']['katsayi']
        a=b.Pool(q,ar['ilk'],[]);k=a.choose(co)
        h=b.Pool(q,ar['ilk'],list(ar['ek']));j=h.choose(co,prev=k)
        assert np.array_equal(j,ar['kalici']) and np.array_equal(k,ar['deneme'])
        assert a.emit(q,k)[0]==day and h.emit(q,j)[0]==net
        assert np.array_equal(h.choose(co,prev=j),j)
        def entries(indices):
            return [[int(i),int(b.y.SRC[i,j])] for i,j in zip(*np.where(indices))]
        opening=b.MASK[k].copy();opening[:,:5]=False
        closing=b.MASK[j].copy();closing[:,:5]=False
        diff={'kalan':entries(opening&closing),'cekilen':entries(opening&~closing),'eklenen':entries(closing&~opening)}
    rng=np.random.default_rng(618111)
    perm=rng.permutation(243);assert np.array_equal(sor(net,x)[perm],sor(net,x[perm]))
    # Ağın sabit kararlarıyla, koddan gürültülü tek duyu sorgularını ayrı ölç.
    # Burada çıkış koduna gürültü eklenir. Tur 03'te ham özelliğe eklenir.
    ticks,_,mem=z.rows();data={}
    for name,sl in [('image',slice(0,24)),('audio',slice(24,56))]:
        noisy=np.clip(mem[:,sl]+rng.normal(0,.03,mem[:,sl].shape),-1,1)
        inputs=np.zeros_like(mem);inputs[:,sl]=bellek.dequant(bellek.quant(noisy,4),4)
        control=int((sor(net,inputs)==truth[ticks]).sum())
        rows={};nd=0;wrong=0;direct=inputs.copy()
        for i,query in enumerate(noisy):
            hit=d.match(z,query,name,cal['duyu'])
            if hit is None:continue
            tick,other=hit
            nd+=1;wrong+=int(tick!=ticks[i])
            assert np.array_equal(other,mem[np.where(ticks==tick)[0][0],d._OTHER[name]])
            direct[i]=mem[np.where(ticks==tick)[0][0]]
        rows.update(sorgu=len(mem),dogru_es=nd-wrong,yanlis_es=wrong,ret=len(mem)-nd,
                    tek=control,tamam=int((sor(net,direct)==truth[ticks]).sum()))
        data[name]=rows
    # Tek bir bayt bozularak yükleme hatası beklendiğini doğrula.
    reject=0
    for obj,check in [(net,ac),(bank,bellek.RelativeRing.load)]:
        for ix in [0,len(obj)//2,len(obj)-1]:
            copy=bytearray(obj);copy[ix]^=1
            try:check(bytes(copy))
            except ValueError:reject+=1
    assert reject==6
    return dict(karar=mat(oku_dka(net,bank)),tekrar=126,tekrar_secim=True,bozuk_ret=reject,
            karar_dogru=int((oku_dka(net,bank)==truth[ticks]).sum()),duyu=data,baglar=diff,
            boyut=dict(gece=len(net),gunduz=len(day),halka=len(bank),iz=(folder/'iz.npz').stat().st_size),
            yapisal=kafes.dogrula(ac(net)[0]))

def main(i,out):
    if i==1:return first()
    if i==2:return dict(duyu=d.calibrate(),buyume=g.train(),yerel=b.train())
    cal=read(out,2)
    if i==3:return d.evaluate(cal['duyu'],518300,16)
    if i==4:return {c:g.evaluate(cal['buyume'],seed,64) for c,seed in [('A',318000),('B',318100)]}
    if i==5:return u.evaluate(518500,32)
    if i==6:return b.run(cal['yerel'],518600,12,['durgun','temiz','duzelt'],out/'ornek')
    if i in (7,8):return b.run(cal['yerel'],518000+i*100,20,['karma'])
    if i==9:return b.run(cal['yerel'],518900,12,['bilinen','gizli','sahte','sahte_kopya'])
    if i==10:
        r=replay(out)
        sens=read(out,3)['sonuclar']
        tests={}
        for sense,grp in sens.items():
            a=grp['0.03']
            tests[sense+'_kazanimi']=a['yeni']['esnek']['dogru']>a['yeni']['kati']['dogru']
            tests[sense+'_guvenlik']=all(z[g]['esnek']['yanlis']<=z[g]['kati']['yanlis'] for z in grp.values() for g in ['dis','benzer'])
        control=read(out,6)['toplam']
        tests['durgun']=control['durgun']['ek']==control['durgun']['gece_yaz']==0
        tests['temiz']=control['temiz']['gece']>=.95*control['temiz']['yeni']
        tests['eski']=all(not v['eski_kayip'] for i in range(6,10) for v in read(out,i)['toplam'].values())
        tests['gece']=all(read(out,i)['aralik']['karma']['gunduz'][1]>0 for i in (7,8))
        tests['kural']=all(read(out,i)['aralik']['karma']['kural'][1]>0 and
              read(out,i)['toplam']['karma']['ek']<=read(out,i)['toplam']['karma']['kural_ek'] for i in (7,8))
        r['kararlar']=tests
        return r
    raise ValueError(i)
if __name__=='__main__':
    i=int(sys.argv[1]);out=Path(sys.argv[2])
    print(json.dumps(dict(tur=i,sonuc=main(i,out)),ensure_ascii=False,sort_keys=True,allow_nan=False,indent=1))
