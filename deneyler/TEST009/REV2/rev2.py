import QHM_TEST009_CPU as q
import json, time, threading, tempfile, os, sys
from pathlib import Path
def hazirla(proje,y,adlar):
    K={a:q.Kaynak(a,q.kaynak_yolu9(proje,a),v[2]) for a,v in q.KAYNAKLAR.items() if a!='TEST008'}
    (y/'ayar.json').write_bytes(q.guzel(q.OLCEK9))
    (y/'kume.json').write_bytes(q.guzel(q.KUME9))
    for a in adlar:
        t,d,z,_=a.split('_')
        u=t+'_'+d
        if z=='Y': continue
        S,Y=(q.KUME9 if z in q.KUME9 else q.q7.KUME7)[z][:2]
        v=u+'_'+S
        w=v+'_'+Y
        for hedef,n,kaynak in [('t1_'+u,2,'ozel/eski_yasam_'+u),('t2_'+u,2,'ozel/yasam_'+u),('t4_'+v,4,'ozel/yasam_kaydi_'+v),('t5_'+w,5,'ozel/yasam_kaydi_'+w),('ag_'+w,5,'temiz_ag/'+w+'_C')]:
            (y/(hedef+'.npz')).write_bytes(K['TEST00'+str(n)].oku(kaynak+'.npz'))
        if a.endswith('_faz0'):
            k=q.Kaynak('TEST008',q.kaynak_yolu9(proje,'TEST008'),q.KAYNAKLAR['TEST008'][2])
            for e in ('N1','O2'):
                (y/f'durum008_{e}_{u}.npz').write_bytes(k.oku(f'ozel/durum_{e}_{u}_A_teshis.npz'))
ILK,EK=q.asama_adlari9()
def kontrol(ok,msg):
    if not ok: raise q.Durdur(msg)
def al(p,h):
    b=p.read_bytes()
    kontrol(q.sha(b)==h,'Dosya doğrulanamadı: '+p.name)
    return b
def kaydet(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    q.ortak.guvenli_yaz(p,b,True)
def eski(d):
    j=json.loads((d/'durum.json').read_bytes())
    kontrol(q.sha(q.ortak.kanonik(j['durum']))==j['ozet'],'REV1 durum özeti geçersiz.')
    P=j['durum']['parcalar']
    for f,v in P['baslangic'].items():
        if f.startswith('kod/') and f.endswith('.py'):
            al(Path(q.__file__).parent/Path(f).name,v['sha256'])
    al(d/'ortam.json',P['baslangic']['ortam.json']['sha256'])
    return {a:{k:v['sha256'] for k,v in P['birim_'+a].items()} for a in ILK+EK if 'birim_'+a in P}
def rapor(B):
    o={z:{k:q.kiyas9(B,z,k) for k in q.DOGRULAMA if k!='HEPSI'} for z in ('D1','D2')}
    L=['# TEST009 REV2 | İlk 12 aşama','', 'D1 sabit geçişler, D2 değişken geçişler. Her grupta üç köken ve her kökende iki dünya var. HEPSI sürekli öğrenen karşılaştırma koludur. N1 yeni becerinin ilk ölçümü, O2 eski göreve dönüldükten sonraki yeni beceri puanıdır. Farklar yüzde puan, yaşam farkı tur cinsindendir.','', '|Grup|Kol|N1|O2|O2 − N1|O2 farkı (HEPSI’ye göre)|En düşük ortalama yaşam farkı|','|---|---|---:|---:|---:|---:|---:|']
    for z,r in o.items():
        x=r['KAPI']
        L.append(f"|{z}|HEPSI|{x['h_N1']:.2f}|{x['h_O2']:.2f}|{x['h_unutma']:+.2f}|0|0|")
        for k,v in r.items():
            L.append(f"|{z}|{k}|{v['N1']:.2f}|{v['O2']:.2f}|{v['unutma']:+.2f}|{v['O2_fark']:+.2f}|{v['yasam']:+.2f}|")
    L+=['','## KAPI için önceden belirlenen ölçütler','']
    for z,r in o.items():
        for k,v in r['KAPI']['kapi'].items():
            L.append('- '+z+' · '+{True:'Geçti',False:'Kaldı',None:'Belirsiz'}[v]+' · '+q.KAPI_ADI[k])
    L+=['','## Zamanlama denetimi','', 'D2 bütün öğrenciler için aynı tohumdan tek takvim üretir. D1 ile D2 arasında ağ kopyası ve olay akışı da değişir. Dolayısıyla puan farkı tek başına zamanlamanın etkisini ölçmez.','']
    for z in o:
        a,b,c,e=q.uzunluklar(z)
        L.append(f'- {z} bölüm süreleri {a}, {b}, {c}, {e} tur.')
        for g in q.AGLAR:
            i=B[f'{g}_{z}_dogrulama']['kol']['KAPI']['kapi_izi']
            ilk=next((t-a for t,_,acik in i if acik and a<=t<a+b),None)
            L.append(f'  - {g} için N1 başlangıcından itibaren ilk açık kapı kaydı {ilk} tur.')
    L+=['','Bu ara inceleme 42 aşamanın nihai kararı değildir. Ana öğrenciye aktarım yapılmaz.']
    return o,'\n'.join(L)
def calis(proje, out, d, tam=False):
    if any(k == out.resolve() or k in out.resolve().parents or out.resolve() in k.parents for k in (proje.resolve(), d.resolve())):
        raise ValueError('Çıktı için arşiv ağaçlarının dışında yeni bir klasör seçin.')
    q.ortak.paylasim_denetle(out)
    start=time.monotonic()
    lock=q.ortak.Kilit(out).al()
    stop=threading.Event()
    B={}; kaynak={}; iz={}; hedef=ILK+EK if tam else ILK
    def nabiz():
        while not stop.wait(20):
            print(f'Çalışıyor · {len(B)}/{len(hedef)} · {int(time.monotonic()-start)} sn',flush=True)
    th=threading.Thread(target=nabiz,daemon=True)
    th.start()
    def ekle(a,b):
        x=json.loads(b)
        kontrol(all(x.get('temiz_karar_ayni',{'x':True}).values()) and all(x.get(k,True) for k in ['ilk_devre_ayni','teshisle_ayni','donuk_cekirdek_kimildamadi']),a+' bütünlük denetimi başarısız')
        B[a]=x
    def bitti(a,F):
        lock.yenile()
        for f,b in F.items():
            kaydet(out/f,b)
        h={f:q.sha(b) for f,b in F.items()}
        ekle(a,F['birimler/'+a+'.json'])
        kaydet(out/'kayit'/a,q.guzel(h))
        kaynak[a]=out; iz[a]=h
        print(f'{len(B)}/{len(hedef)} kaydedildi · {a} · toplam {int(time.monotonic()-start)} sn',flush=True)
    try:
        P=eski(d)
        env=q.ortak.ortam_ozeti()
        once=json.loads((d/'ortam.json').read_bytes())
        kontrol(env==once,f'Ortam değişti. Önceki {once}, mevcut {env}. Sonuçlar birleştirilmedi.')
        for a in hedef:
            f='birimler/'+a+'.json'
            p=out/'kayit'/a
            if a in P:
                kaynak[a]=d; iz[a]=P[a]
            elif p.exists():
                try:
                    h1=json.loads(p.read_bytes())
                    kontrol(isinstance(h1,dict) and f in h1,'Eksik kayıt')
                    for k,h in h1.items():
                        kontrol(k.startswith(('birimler/','ozel/')) and '..' not in Path(k).parts,'Geçersiz yol')
                        al(out/k,h)
                    kaynak[a]=out; iz[a]=h1
                except (ValueError,FileNotFoundError,q.Durdur):
                    print(a,'REV2 kayıt bütünlüğü bozuk, yalnız bu birim yeniden hesaplanacak.',flush=True)
                    continue
            else: continue
            ekle(a,al(kaynak[a]/f,iz[a][f]))
        print(f'{len(B)}/{len(hedef)} doğrulandı. Eksik {len(hedef)-len(B)}.',flush=True)
        kontrol(sum(a not in B for a in ILK)<=3,'İlk dokuz kayıt bulunamadı. Uzun koşu otomatik başlatılmadı.')
        for grup in ([ILK,EK] if tam else [ILK]):
            eksik=[a for a in grup if a not in B]
            if eksik:
                with tempfile.TemporaryDirectory() as tmp:
                    y=Path(tmp)
                    hazirla(proje,y,eksik)
                    if grup is EK:
                        for u in q.AGLAR:
                            a=u+'_D1_dogrulama'; f='ozel/durum_N1_'+a+'.npz'
                            (y/Path(f).name).write_bytes(al(kaynak[a]/f,iz[a][f]))
                            (y/f'kapi_izi_{u}.json').write_bytes(q.guzel(B[a]['kol'][q.ADAY]['kapi_izi']))
                    q.birimleri_calistir9(eksik,y,bitti,min(2,os.cpu_count() or 1))
            lock.yenile()
            if grup is ILK:
                o,m=rapor(B)
                kaydet(out/'ara.json',q.guzel(o)); kaydet(out/'ara.md',m.encode())
                print(m,flush=True)
            else:
                H=q.hukum9(B,hedef)
                kaydet(out/'tam.json',q.guzel({'hukum':H,'birimler':B}))
                print('42 aşama ·',H['hukum'])
            kaydet(out/'kaynaklar.json',q.guzel({'ortam':env,'REV1':[a for a in kaynak if kaynak[a]==d],'ozetler':iz}))
    finally:
        stop.set(); th.join(); lock.birak()

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description='Özel arşivlerin yerel kopyalarıyla TEST009 REV2 devam işlemi')
    p.add_argument('proje', type=Path, help='Önceki deney arşivlerini içeren klasör')
    p.add_argument('rev1', type=Path, help='En az dokuz aşaması tamamlanmış REV1 koşu klasörü')
    p.add_argument('cikti', type=Path, help='Özel, yayımlanmayan çıktı klasörü')
    p.add_argument('--tam', action='store_true', help='30 ek aşamayı da çalıştır')
    a = p.parse_args()
    calis(a.proje, a.cikti, a.rev1, a.tam)
