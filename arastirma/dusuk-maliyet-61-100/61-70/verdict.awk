BEGIN{FS=OFS=",";print "test,value,decision"}
FNR==1{f++;next}
f==1{for(i=4;i<=22;i++)v[$1,$2,i]=$i;hit[$1,$2]=$6}
f==2{t[$1]=$2}
function row(k,x,ok){print k,x,(ok?"PASS":"FAIL")}
function economy(a,b,y){
 y=100*(1-v["repeat",a,12]/v["repeat",b,12]);row(a "_saved_pct",y,y>=30)
 y=v["repeat",b,9]-v["repeat",a,9];row(a "_loss_pp",y,y<=0.6)
 y=t[a]/t[b];row(a "_cpu_ratio",y,y<1)
}
END{
 r="repeat";a="trace";b="traceall"
 if(f!=2||!t[a]||!t[b])exit 1
 x=v[r,a,4];row("recall",x,x>=80)
 x=v[r,a,5];row("waste",x,x<=35)
 x=hit[r,a];row("first",x,x>=75)
 x-=v[r,a,13];row("over_shadow",x,x>=50)
 x=v[r,a,11];row("over_self",x,x>=3)
 x=hit[r,"static"];row("static",x,x==0)
 x=hit[r,b]-hit[r,"loud"];row("over_loud",x,x>=40)
 x=hit[r,b]-hit[r,"one"];row("over_one",x,x>=40)
 x=v["noise",a,5];row("noise_wake",x,x<=20)
 x=v["flash",a,5];row("flash_wake",x,x<=20)
 x=hit["blind",a];row("blind",x,x<=20)
 x=hit["fresh",a];row("fresh",x,x<=12)
 x=hit["weak",a];row("weak",x,x>=50)
 x=hit["shift","local"]-hit["shift","slow"];row("local_over_slow",x,x>=8)
 economy(a,b);economy("local","full")
}
