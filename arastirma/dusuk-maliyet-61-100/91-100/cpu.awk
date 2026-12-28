BEGIN{FS=OFS=",";print "n,rate256,scene,full_ns,poll_ns,ready_ns,scan_ns,feed_ns,auto_ns,feed_over_ready,full_over_scan,poll_over_scan,feed_over_auto"}
NR>1{
 k=$1 OFS $2 OFS $9
 if(!seen[k]++)ord[++m]=k
 if(seen[k]>1&&ref[k]!=$6)bad++
 ref[k]=$6;t=k SUBSEP $4;i=++n[t]
 while(i>1&&a[t,i-1]>$5){a[t,i]=a[t,i-1];i--}
 a[t,i]=$5
}
END{
 if(bad||m!=24)exit 2
 for(i=1;i<=m;i++){k=ord[i];if(seen[k]!=54)exit 3
 f=a[k,"full",5];p=a[k,"poll",5];r=a[k,"ready",5];s=a[k,"scan",5];d=a[k,"feed",5];b=a[k,"auto",5]
 if(f*p*r*s*d*b<=0)exit 4
 print k,f,p,r,s,d,b,d/r,f/s,p/s,d/b}}
