"""Build portable, script-free GitHub figures from the published CSV tables."""
import csv
from pathlib import Path
from statistics import mean, median
from html import escape
HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "91-100"
INK, MUTED, GREEN, BLUE, ORANGE = "#112c42", "#415d70", "#007962", "#295fba", "#b74722"
GRID = "#d9e4ea"
def rows(run, name):
    with (LAB / run / name).open(encoding="utf-8") as src:
        return list(csv.DictReader(src))
def fmt(n):
    return f"{n:.2f}".replace(".", ",")
def integer(n):
    return f"{n:,}".replace(",", ".")
def pct(n):
    return "%" + fmt(n)
def text(x, y, label, size=20, color=INK, weight=400, anchor="start"):
    parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(label))}</text>')
def rect(x,y,w,h,c,rad=0):
    parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rad}" fill="{c}"/>')
def line(x,y,X,Y,c=GRID,width=1,dash="none"):
    parts.append(f'<path d="M{x:.2f} {y:.2f}L{X:.2f} {Y:.2f}" fill="none" stroke="{c}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
def dot(x,y,r,c):
    parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}"/>')
def start(i,title,desc,h):
    parts.clear()
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" role="img"><title>{escape(title)}</title><desc>{escape(desc)}</desc><g font-family="DejaVu Sans,Arial,sans-serif">')
    rect(0,0,1000,h,"#f6fafc",16)
    text(32,36,"QHM 100    /    "+i,16,GREEN,700)
    text(968,36,"256 GRUP     •     CPU",16,MUTED,700,"end")
    text(32,78,title,29,INK,700)
    text(32,111,desc,18,MUTED)
def save(file):
    parts.append("</g></svg>")
    (HERE/file).write_text("\n".join(parts)+"\n",encoding="utf-8")
parts=[]
raw=[r for i in (1,2) for r in rows('final01',f'raw{i}.csv') if r['n']=='256' and r['scene']=='cycle' and int(r['phase'])>0]
def total(k,arm='ready'):
    return sum(int(r[k]) for r in raw if r['arm']==arm)
slots=total('slots')
dense=total('compute','full')
sparse=total('compute')
quiet=total('quiet')*100/slots
assert slots==dense and sum(int(r['wins']) for r in raw if r['arm']=='full')==total('wins')
start('01    /    UYKU','Tahmin hesabı ne kadar azaldı?', '48 dünya   ·   A → B → C → A → B → C   ·   Her turda girişlerin ortalama %6,25’i yenileniyor.',355)
for y,k,val,col in [(150,'Tam hesap',dense,BLUE),(210,'Olaylı hesap',sparse,GREEN)]:
    text(32,y+17,k,21,INK,700)
    rect(220,y-5,537,30,"#e0e9ef",4)
    rect(220,y-5,537*val/dense,30,col,4)
    text(968,y+18,integer(val),23,col,700,'end')
line(32,262,968,262)
text(32,305,pct(100*(1-sparse/dense)),30,GREEN,700)
text(32,333,"daha az tahmin çağrısı",17,MUTED)
text(372,305,pct(quiet),30,INK,700)
text(372,333,"etkinliksiz grup-tur",17,MUTED)
text(704,305,integer(total('probes')),30,INK,700)
text(704,333,"iki yöntemde de ek yoklama",17,MUTED)
save("uyku.svg")

start('02    /    HIZ','Seyrek girişlerde olaylı hesap daha hızlı','Tam hesap süresi / olaylı hesap süresi   ·   6 dünyanın ortancası   ·   Tüm çıkışlar okunuyor.',404)
x=lambda v: 265+(v-0.75)*680
for v in (0.75,1,1.25,1.50):
    line(x(v),149,x(v),326,INK if v==1 else GRID,2 if v==1 else 1)
    text(x(v),139,fmt(v)+'×',16,MUTED,700 if v==1 else 400,'middle')
for i,rate in enumerate((16,64,256)):
    y=177+i*61
    text(32,y+5,['%6,25 yenilenme','%25 yenilenme','%100 yenilenme'][i],20,INK,700)
    for j,run in enumerate(('final01','final02')):
        data=[float(r['full_over_event']) for r in rows(run,'speed.csv') if int(r['rate256'])==rate]
        assert len(data)==6
        v=median(data);c=[GREEN,BLUE][j];yy=y-10+22*j
        line(x(1),yy,x(v),yy,c,6)
        dot(x(v),yy,6,c)
        text(x(v)+(13 if v>1 else -13),yy+6,fmt(v)+'×',17,c,700,'start' if v>1 else 'end')
line(32,343,968,343)
for i,k in enumerate(['İlk koşu','Defter tekrarı']):
    dot(41+160*i,374,6,[GREEN,BLUE][i])
    text(56+160*i,380,k,17,MUTED)
text(966,380,"1,00× altında tam hesap daha hızlı",17,ORANGE,700,'end')
save("hiz.svg")

start('03    /    BELLEK','İki yedek, üç beceriye dönüşü hızlandırdı','Değişen gruplarda her evrenin ilk 64 turundaki doğruluk   ·   48 dünya   ·   Dikey eksen %75–100.',458)
yval=lambda v: 354-7*(v-75)
xval=lambda phase:142+138*phase
rect(487,157,387,197,"#e1f3eb",6)
for tick in range(75,101,5):
    y=yval(tick);line(97,y,889,y)
    text(83,y+6,"%"+str(tick),16,MUTED,400,"end")
for i,k in enumerate('ABCABC'):
    text(xval(i),382,k,21,INK,700,'middle')
for kind,color in [('ready',GREEN),('forget',BLUE)]:
    vals=[]
    for ph in range(6):
        rr=[r for i in (1,2) for r in rows('final01',f'summary{i}.csv') if r['scene']=='cycle' and r['n']=='256' and r['arm']==kind and int(r['phase'])==ph]
        assert len(rr)==2
        vals.append(mean(float(r['early_acc']) for r in rr))
    for i in range(5):line(xval(i),yval(vals[i]),xval(i+1),yval(vals[i+1]),color,4,'8 6' if kind=='forget' else 'none')
    for i,v in enumerate(vals):dot(xval(i),yval(v),6 if kind=='forget' else 9,color)
    text(977,yval(mean(vals[3:]))+7,pct(mean(vals[3:])),19,color,700,"end")
text(677,146,"Önceki becerilere dönüş",17,GREEN,700,'middle')
for x1,c,t in [(40,GREEN,'İki yedek'),(220,BLUE,'Yedeksiz')]:
    dot(x1,423,7,c);text(x1+17,430,t,18,INK,700)
text(968,430,"Sağdaki oranlar son üç evrenin ortalaması",17,MUTED,400,'end')
save("bellek.svg")
