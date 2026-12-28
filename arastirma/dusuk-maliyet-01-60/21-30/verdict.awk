BEGIN{FS=OFS=",";print "test,observed,pass"}
FNR==1{f++;next}
f==1{if($3!=192)exit 2
 for(i=4;i<=26;i++)v[$1,$2,i]=$i}
f==2{ns[$1]=$2;b[$1]=$3}
function test(id,value,yes){print id,value,0+yes;ok+=yes;n++}
function d(s,j){return v[s,"LEARN",5]-v[s,j,5]}
END{
 if(f!=2||!ns["FAST"]||!ns["LEARN"])exit 3
 for(i=0;i<=1;i++){
   s=i?"dual":"long";a=i?"dualnever":"never"
   x=100*v[a,"LEARN",8]/v[a,"FAST",8];test(s"_quiet_pct_remaining",x,x<=20)
   x=d(a,"OFF");test(s"_absence_early",x,x>=-1)
   y=v[s,"FAST",5]-v[s,"OFF",5];x=y>0?100*d(s,"OFF")/y:-1;test(s"_retained_pct",x,x>=60)
   x=d(s,"SHAM");if(d(s,"COIN8")<x)x=d(s,"COIN8");if(d(s,"BLOCK8")<x)x=d(s,"BLOCK8")
   test(s"_min_control_gap",x,x>=1)
   x=v[s,"LEARN",26]-v[a,"LEARN",26];test(s"_selectivity_pp",x,x>=35)
   x=v[s,"LEARN",i?14:12];test(s"_cycle",x,x>=180)
   x=v[a,"LEARN",15];test(s"_falsewake",x,x<=8)
 }
 x=d("flip","OFF");test("flip_early",x,x>=-1)
 test("bytes",b["LEARN"],b["LEARN"]<=56)
 x=ns["LEARN"]/ns["FAST"];test("relative_cpu",x,x<=1.35)
 if(n!=17)exit 4
 print "total",ok,0+(ok==n)
}
