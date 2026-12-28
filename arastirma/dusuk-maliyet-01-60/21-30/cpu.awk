BEGIN{FS=OFS=",";print "arm,ns,bytes"}
NR>1{k=$2;if(!n[k])o[++m]=k
 i=++n[k];while(i>1&&a[k,i-1]>$3){a[k,i]=a[k,i-1];i--}a[k,i]=$3;b[k]=$4
 if(n[k]>1&&c[k]!=$5)exit 4
 c[k]=$5
}
END{if(m!=6)exit 2;for(i=1;i<=m;i++){k=o[i];if(n[k]!=15)exit 3;print k,a[k,8],b[k]}}
