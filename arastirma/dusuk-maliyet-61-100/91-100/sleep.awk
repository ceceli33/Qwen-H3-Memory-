BEGIN{FS=OFS=",";print "n,rate,dense_ns,ready_ns,detect_ns,fused_ns,dense_over_fused"}
NR>1{
 k=$1 OFS $2
 if(!seen[k]++)ord[++m]=k
 if(seen[k]>1&&ref[k]!=$9)bad++
 ref[k]=$9;t=k SUBSEP $4;i=++n[t]
 while(i>1&&a[t,i-1]>$10){a[t,i]=a[t,i-1];i--}
 a[t,i]=$10
}
END{if(bad||m!=39)exit 2
 for(i=1;i<=m;i++){k=ord[i];if(seen[k]!=36)exit 3
 d=a[k,"dense",5];r=a[k,"ready",5];v=a[k,"detect",5];f=a[k,"fused",5]
 if(f*d*r*v<=0)exit 4
 print k,d,r,v,f,d/f}}
