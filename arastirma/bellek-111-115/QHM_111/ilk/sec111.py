from ag111 import *
import json,sys
KOLLAR={'uzay':('3b','cift'),'duzlem':('2b','cift'),'karisik':('karisik','cift'),
        'yerel':('yerel','cift'),'rastgele':('rastgele','cift'),
        'net_sayi':('3b','net'),'yalin':('3b','tek'),'yalniz_eksi':('3b','arti_yok'),
        'yalniz_arti':('3b','eksi_yok')}
def gelistir(name):
    d=oku('sec'); ag=Sinir(*KOLLAR[name]); eg=ag.egit(oku('egitim'))
    x=gor(d); paket=ag.oku(x)
    siralar=[]
    for a in itertools.product([.18,.33,.5],[.4,.9,1.4,1.9,2.4,2.9,3.4,4.], [0.,.45,1.1]):
        score=tablo(puan(d,hatirla(x,paket,a)))
        siralar.append((sirala(score),a,score))
    v=max(siralar,key=lambda z:z[0])
    print(name,v[:2],[(row['hasar'],row['cift']) for row in v[2]],flush=True)
    (OUT/(name+'.json')).write_text(json.dumps(dict(egitim=eg,ayar=v[1],secim=v[0],gelistirme=v[2],adaylar=[(l,a) for l,a,t in siralar]),indent=1))
if __name__=='__main__':
    import concurrent.futures as cf
    with cf.ProcessPoolExecutor(3) as ex: list(ex.map(gelistir,sys.argv[1:] or list(KOLLAR)))

