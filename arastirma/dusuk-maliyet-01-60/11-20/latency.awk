BEGIN{FS=OFS=",";print "scene,n,actual_erased,delta_clear_pp,keep_steps,delete_steps,clear_steps,keep_no128,delete_no128,clear_no128"}
FNR>1{
 k=$2;if(!n[k])o[++m]=k
 n[k]++;r[k]+=$3;d[k]+=$9
 for(i=10;i<=12;i++){s[k,i]+=$i;h[k,i]+=$i==128}
}
END{for(j=1;j<=m;j++){k=o[j];z=n[k];if(z!=96)exit 1
 print k,z,r[k],d[k]/z,s[k,10]/z,s[k,11]/z,s[k,12]/z,h[k,10],h[k,11],h[k,12]}}
