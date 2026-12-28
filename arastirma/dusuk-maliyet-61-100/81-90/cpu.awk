BEGIN{FS=OFS=",";print "size,arm,median_ns_per_group,bytes,checksum"}
NR>1{k=$1 OFS $3;if(!n[k])o[++m]=k
 i=++n[k];if(i>1&&c[k]!=$5)bad++
 while(i>1&&a[k,i-1]>$4){a[k,i]=a[k,i-1];i--}
 a[k,i]=$4;b[k]=$6;c[k]=$5}
END{if(m!=26||bad)exit 3;for(i=1;i<=m;i++){k=o[i];if(n[k]!=9)exit 4;print k,a[k,5],b[k],c[k]}}
