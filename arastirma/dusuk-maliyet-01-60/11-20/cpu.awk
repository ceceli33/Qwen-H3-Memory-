BEGIN{FS=OFS=",";print "arm,median_ns,bytes"}
FNR>1{
 k=$2
 if(!n[k])o[++m]=k
 i=++n[k]
 while(i>1 && a[k,i-1]>$3){a[k,i]=a[k,i-1];i--}
 a[k,i]=$3;b[k]=$4
}
END{if(m!=12)exit 3;for(j=1;j<=m;j++){k=o[j];print k,a[k,(n[k]+1)/2],b[k]}}
