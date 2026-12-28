BEGIN{FS=OFS=",";print "arm,ns,bytes,checksum"}
NR>1{k=$2;if(!n[k])o[++m]=k
 i=++n[k];if(i>1&&c[k]!=$4)bad++
 while(i>1&&a[k,i-1]>$3){a[k,i]=a[k,i-1];i--}
 a[k,i]=$3;b[k]=$5;c[k]=$4}
END{if(m!=7||bad)exit 3;for(i=1;i<=m;i++){k=o[i];if(n[k]!=11)exit 4;print k,a[k,6],b[k],c[k]}}
