BEGIN{FS=OFS=",";print "scene,blocks,score,gate,limit,n,first_pct,waste_pct,mean_calls,history_bytes_per_round,gain_pp,accuracy"}
NR>1{k=$2 OFS $3 OFS $4 OFS $5 OFS $12;if(!n[k])o[++m]=k;n[k]++
 h[k]+=$6?$7*100/$6:-1;w[k]+=$8*100/(256-$6);c[k]+=$9
 b[k]+=$9*8*$12/256;a[k]+=$10;g[k]+=$11}
END{for(i=1;i<=m;i++){k=o[i];v=n[k];if(v!=expected)exit 1
 print k,v,h[k]/v,w[k]/v,c[k]/v,b[k]/v,100*g[k]/65536/v,100*(a[k]+g[k])/65536/v}}
