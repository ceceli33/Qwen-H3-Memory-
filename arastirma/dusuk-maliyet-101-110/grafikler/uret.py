"""Build portable, script-free GitHub figures from the published CSV tables."""
import csv
from pathlib import Path

from html import escape
HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "results"
INK, MUTED, GREEN, BLUE, ORANGE = "#112c42", "#415d70", "#007962", "#295fba", "#b74722"
GRID = "#d9e4ea"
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
    text(32,36,"QHM 110    /    "+i,16,GREEN,700)
    text(968,36,"AVUL T40     •     CPU",16,MUTED,700,"end")
    text(32,78,title,29,INK,700)
    text(32,111,desc,18,MUTED)
def save(file):
    parts.append("</g></svg>")
    (HERE/file).write_text("\n".join(parts)+"\n",encoding="utf-8")
parts=[]
with (LAB / 'summary.csv').open(encoding='utf-8', newline='') as f:
    table = {(r['group'], r['task']): r for r in csv.DictReader(f)}
assert len(table) == 14

def value(g, task, key):
    return float(table[g, task][key])

def delta(n):
    return f'{n:+.2f}'.replace('.', ',').replace('-', '−')

def legend(y):
    for i,(g,col) in enumerate([('A',GREEN),('B',BLUE)]):
        dot(42+160*i,y,6,col)
        text(58+160*i,y+6,g+' kümesi',18,MUTED)

start('01    /    KARMA','Hangi yöntem daha sık su buldu?',
      'Aynı sekiz öğrenci, iki ayrı dünya kümesi   ·   Her öğrenci ve yöntem için 2.048 adım',410)
for i,g in enumerate('AB'):
    x=277+360*i
    text(x,154,g+' kümesi',19,INK,700)
    for j,(name,key,color) in enumerate([('T28','base',MUTED),('T28 + QHM','vote',GREEN),('Oylamasız yardımcı','sum',BLUE)]):
        y=190+53*j
        if i==0:text(32,y+7,name,20,INK,700)
        val=value(g,'mix',key)
        rect(x,y-12,230,23,'#e0e9ef',4)
        rect(x,y-12,2.3*val,23,color,4)
        text(x+322,y+7,pct(val),21,color,700,'end')
    text(x,348,delta(value(g,'mix','pp'))+' puan',24,GREEN,700)
text(32,348,'QHM − T28',20,INK,700)
line(32,367,968,367)
text(32,395,'Çubuk ölçeği %0–100. Oylamasız yardımcı aynı kanıtı beşli oylama olmadan kullandı.',17,MUTED)
save('karma.svg')

start('02    /    GÖREVLER','Kazanç hangi görevlerde görüldü?',
      'T28 + QHM ile T28 arasındaki su bulma farkı   ·   Yüzde puan   ·   Sıfır çizgisi eşitliği gösterir',548)
def xx(v):return 332+112*v
for v in range(-1,5):
    line(xx(v),159,xx(v),488,INK if v==0 else GRID,2 if v==0 else 1)
    text(xx(v),145,str(v) if v<=0 else '+'+str(v),16,MUTED,400,'middle')
text(870,145,'A',18,GREEN,700,'end')
text(962,145,'B',18,BLUE,700,'end')
for i,(name,task) in enumerate([('Karma','mix'),('Zayıf ek ilişki','weakadditive'),('Güçlü ek ilişki','additive'),
                              ('Sabit','stable'),('Önceki ilişkiler','prior'),('Eşit gürültü','null'),('Yanlı gürültü','biased')]):
    y=180+48*i
    text(32,y+6,name,19,INK,700)
    for j,(g,col) in enumerate([('A',GREEN),('B',BLUE)]):
        v=value(g,task,'pp')
        yy=y+7*(2*j-1)
        line(xx(0),yy,xx(v),yy,col,4)
        dot(xx(v),yy,5,col)
        text(870+92*j,y+6,delta(v),18,col,700,'end')
line(32,495,968,495)
legend(520)
text(966,526,'Pozitif değer QHM ile daha fazla su bulunduğunu gösterir.',16,MUTED,400,'end')
save('gorevler.svg')

start('03    /    GÜRÜLTÜ','Yardımcı ne zaman fazla devreye girdi?',
      'En az bir kaynak puanının değiştiği adımların oranı   ·   İki kaynağın ödül olasılığı aynı',376)
def scale(v):return 252+30*v
for v in (0,5,10,15,20):
    line(scale(v),165,scale(v),312,ORANGE if v==10 else GRID,2 if v==10 else 1,'6 4' if v==10 else 'none')
    text(scale(v),151,'%10 sınırı' if v==10 else '%'+str(v),17,ORANGE if v==10 else MUTED,700 if v==10 else 400,'middle')
for i,(task,name,desc) in enumerate([('null','Eşit gürültü','%50 su olasılığı'),('biased','Yanlı gürültü','%80 su olasılığı')]):
    y=202+78*i
    text(32,y,name,21,INK,700)
    text(32,y+24,desc,17,MUTED)
    for j,(g,col) in enumerate([('A',GREEN),('B',BLUE)]):
        v=value(g,task,'active_pct')
        yy=y+15*(2*j-1)
        rect(scale(0),yy-9,v*30,18,col,3)
        text(scale(v)+12,yy+6,pct(v),18,col,700)
line(32,325,968,325)
legend(350)
text(966,356,'Yanlı gürültüde iki küme de sınırı aştı.',18,ORANGE,700,'end')
save('gurultu.svg')
