BEGIN{FS=OFS=",";print "mix,arm,median_ns,state_bytes"}
FNR==1{f++;next}
{k=(f==1?"mixed":"moving") OFS $2
 if(!n[k])o[++m]=k
 i=++n[k];if(i>1&&c[k]!=$5)exit 2
 while(i>1&&a[k,i-1]>$3){a[k,i]=a[k,i-1];i--}
 a[k,i]=$3;b[k]=$4;c[k]=$5}
END{if(m!=16)exit 3;for(i=1;i<=m;i++){k=o[i];if(n[k]!=11)exit 4;print k,a[k,6],b[k]}}
