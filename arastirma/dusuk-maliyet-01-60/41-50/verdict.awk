BEGIN{FS=OFS=",";print "section,test,value,decision"}
FNR==1{f++;next}
f==1&&$3==1{
 e[$1,$2]=100*$5/$4
 if($2=="LOCAL"){cut[$1]=$12;any[$1]=100*$7/$4;old[$1]=100*$14/$4;keep[$1]=100*$15/$4}
}
f==1&&$3==2&&$1=="drop"&&$2=="LOCAL"{back=100*$5/$4}
f==2{t[$1,$2]=$3;b[$2]=$4;h[$1,$2]=$5}
function row(s,k,v,pass){print s,k,v,(pass?"PASS":"FAIL")}
END{
 if(f!=2||!back&&back=="")exit 3
 v=e["strong","LOCAL"];row("contact","end",v,v>=90)
 v=e["strong","FIXED"];row("contact","fixed",v,v<=5)
 v=e["strong","SHAM"];row("contact","sham",v,v<=5)
 v=cut["strong"];row("contact","cut",v,v>=9)
 v=e["weak","LOCAL"];row("weak","end",v,v>=75)
 v-=e["weak","BRIEF"];row("weak","over_brief",v,v>=40)
 v=any["noise"];row("weak","noise_any",v,v<=8)
 v=e["dual","LOCAL"];row("multi","end",v,v>=70)
 v=cut["dual"];row("multi","cut",v,v>=6)
 v=old["drop"];row("multi","stale",v,v<=5)
 v=keep["drop"];row("multi","kept",v,v>=85)
 row("multi","back",back,back>=70)
 split("mix dual",m," ");split("LOCAL DENSE WEAVE",a," ")
 for(i=1;i<=2;i++){
  s=m[i];if(h[s,"EVENT"]!=h[s,"LOCAL"])exit 4
  for(j=1;j<=3;j++){k=a[j];v=t[s,"EVENT"]/t[s,k];row("cost",s "_ratio_" k,v,v<1)}
 }
 v=b["EVENT"]/b["WEAVE"];row("cost","bytes_ratio_WEAVE",v,v<1)
}
