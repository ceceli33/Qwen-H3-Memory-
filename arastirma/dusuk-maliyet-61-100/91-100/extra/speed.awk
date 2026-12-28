BEGIN{FS=OFS=",";print "seed,n,rate256,full_ns,poll_ns,event_ns,full_over_event,poll_over_event"}
NR>1{k=$1 OFS $2 OFS $3;t=k SUBSEP $5
 if(!seen[k]++)ord[++m]=k
 i=++n[t];while(i>1&&a[t,i-1]>$8){a[t,i]=a[t,i-1];i--}a[t,i]=$8}
END{if(m!=18)exit 2;for(j=1;j<=m;j++){k=ord[j];if(seen[k]!=21)exit 3
 f=a[k,"full",4];p=a[k,"poll",4];e=a[k,"event",4];print k,f,p,e,f/e,p/e}}
