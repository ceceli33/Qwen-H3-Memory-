"""Salt kalıcı arşiv. DKA1 duyu dizini + QK15 adres durumu. Ağırlık veya canlı süreç yok."""
from ogren import np,p,sys,hashlib,Path
import struct,zlib
sys.path.insert(0,str(p.parent/'baglarca'/'paket'))
from bellek import RelativeRing,extract
DT=np.dtype([('tick','<u2'),('value','i1'),('old','i1'),('version','<u2'),('last','<u2')])
assert DT.itemsize==8
def build(root):
    rng=np.random.default_rng(115310)
    # Her adresi ayrı bir sentetik desen ve frekans zarfıyla ilişkilendir.
    # Hedef, tohum veya eylemden türetilmez. Aynı duyusal alfabe tüm dünyalarda ortaktır.
    q=[]
    for i in range(64):
        image=rng.integers(0,256,(4,4,3),dtype='u1').repeat(80,0).repeat(100,1)
        x=rng.normal(size=(4,2000))
        spectrum=np.fft.rfft(x)
        spectrum[:,1:]*=np.exp(rng.uniform(-2.8,2.8,(4,8)).repeat(125,1))
        audio=np.fft.irfft(spectrum).ravel()
        audio=np.rint(30000*audio/np.max(np.abs(audio))).astype('<i2')
        q.append(extract(image,audio))
    ring=RelativeRing(4,126,(.65,.65))
    order=rng.permutation(64)
    for tick,i in enumerate(order):ring.put(q[i],tick)
    path=root/'dizin.avb'
    path.write_bytes(ring.dump())
    del ring
    raw=path.read_bytes()
    rr=RelativeRing.load(raw)
    assert len(raw)==4096 and rr.total==64 and rr.b==4 and rr.cap==126
    # Her dosyada aynı sözlüğün özeti sınanır. Yalnız tek duyudan bulunan adres önbelleklenir.
    keys=[]
    for sense,sl in [('image',slice(0,24)),('audio',slice(24,56))]:
        hit=np.array([rr.recall(i[sl],sense)[0] for i in q])
        assert np.array_equal(order[hit],np.arange(64))
        keys.append(hit)
    return path,keys,hashlib.blake2s(raw,digest_size=16).digest()
def pack(bind,world,t,array):
    head=struct.pack('<4sIHH16s',b'QK15',world,t,64,bind)
    rows=array.tobytes()
    return head+struct.pack('<I',zlib.crc32(head+rows))+rows
def read(raw,world,t,dictionary):
    if len(raw)!=544:raise ValueError('boyut')
    if struct.unpack_from('<4sIHH16s',raw)!=(b'QK15',world,t,64,dictionary):raise ValueError('bağ')
    if struct.unpack_from('<I',raw,28)[0]!=zlib.crc32(raw[:28]+raw[32:]):raise ValueError('CRC')
    arr=np.frombuffer(raw,dtype=DT,offset=32)
    if not np.array_equal(arr['tick'],np.arange(64)):raise ValueError('sıra')
    a,b,v,j=(arr[k] for k in ('value','old','version','last'))
    if not np.isin(a,[-1,0,1]).all() or not np.array_equal(b,np.where(v>1,-a,0)):raise ValueError('işaret')
    if not ((v<=j)&(j<=t)&((a==0)==(v==0))&((v==0)==(j==0))).all():raise ValueError('sürüm')
    return arr
def probe(bank,mem,truth,start):
    path,keys,bind=bank
    n=len(mem);from_disk=np.zeros_like(mem);active=np.zeros((n,64),dtype=DT)
    active['tick']=np.arange(64)
    snap=path.parent/'durum.qkm'
    resets=correct=wrong=miss=0
    rejected=0
    for j in range(192):
        order=keys[0]
        a=active['value'][:,order]
        old=active['old'][:,order]
        # Yazım akışındaki olayları tekrar uygula. Yeniden okuma sonrası değişmeyen
        # adreslerin durumu yalnız dosyadan gelir. Adayları yeniden hesaplamak gerekmez.
        change=mem[:,j]!=(0 if j==0 else mem[:,j-1])
        v=mem[:,j]
        active['old'][:,order]=np.where(change,a,old)
        active['version'][:,order]+=change
        active['last'][:,order]=np.where(change,j+1,active['last'][:,order])
        active['value'][:,order]=np.where(change,v,a)
        if j+1 in (64,96,128,160,192):
            dictionary=hashlib.blake2s(path.read_bytes(),digest_size=16).digest()
            if dictionary!=bind:raise ValueError('sözlük değişti')
            for r in range(n):
                world=start*5+r
                snap.write_bytes(pack(bind,world,j+1,active[r]))
                active[r]=np.zeros(64,dtype=DT)
                raw=snap.read_bytes()
                active[r]=read(raw,world,j+1,dictionary)
                resets+=1
                if r==0:
                    for args in ((raw,world+1,j+1,bind),(raw,world,j+2,bind),
                                 (raw,world,j+1,bytes(16)),(raw[:33]+bytes([raw[33]^1])+raw[34:],world,j+1,bind)):
                        try:read(*args)
                        except ValueError:rejected+=1
                        else:raise AssertionError('yanlış eşleşme')
            retrieved=active['value'][:,keys[1]]
            correct+=int((retrieved==truth[:,j]).sum())
            wrong+=int((np.roll(retrieved,1,axis=1)==truth[:,j]).sum())
            miss+=int((retrieved==0).sum())
        from_disk[:,j]=active['value'][:,keys[1]]
    assert np.array_equal(from_disk,mem)
    return dict(index=path.stat().st_size,record=snap.stat().st_size,world_bytes=4640,crc_or_binding_rejected=rejected,
                index_hash=hashlib.sha256(path.read_bytes()).hexdigest(),clean_sensory_keys=128,
                reloads=resets,probes=resets*64,accurate=correct,wrong_key_accurate=wrong,blank=miss,
                replay_equal=int((mem==from_disk).sum()))
