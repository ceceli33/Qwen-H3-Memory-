from statistics import mean
def denetle(veri):
    if set(veri)!={'ILK','UYUM','SES'}: raise ValueError('Eksik panel')
    for panel,rows in veri.items():
        if len(rows)!=6: raise ValueError('Eksik eş')
        for r in rows:
            if len(r)!=11 or any(abs(v['N1']-v['O2']-v['kayip'])>1e-8 for v in r.values()):
                raise ValueError('Kol veya kayıp tutarsız')
            for k in ('bag','maliyet'):
                if r['BUYU'][k]!=r['RAST'][k]: raise ValueError('Bütçe farkı')
        print(panel)
        if panel=='SES':
            for k in ['SABIT','UYAR']: print(k,'açık kalma %',round(mean(r[k]['acik'] for r in rows),2))
            continue
        for a,b,k in [('UYAR','SABIT','erken'),('SABIT','GEC32','erken'),('IZ','ACIK','erken'),('KORU','KARISIK','O2'),('KORU','ACIK','eski'),('BUYU','RAST','N1'),('BIRLIKTE','ACIK','O2')]:
            print(a,b,k,round(mean(r[a][k]-r[b][k] for r in rows),2))
if __name__=='__main__':
    import json,pathlib
    denetle(json.loads(pathlib.Path(__file__).with_name('sonuc.json').read_text()))
