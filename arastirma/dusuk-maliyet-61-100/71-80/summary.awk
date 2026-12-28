BEGIN{FS=OFS=",";print "scene,arm,seeds,request_pct,accepted_pct,any_need_pct,need_per_request,port_per_request,both_per_step,base_pct,accuracy_pct,gain_pp,early_pp,late_pp,live_pct,pair_pct,exact_pct,w64,w256,w1024,A_pp,B_pp,rescue,harm"}
function pct(v,d){return d>0?100*v/d:-1}
NR>1{
 k=$2 OFS $3
 if(!n[k])order[++m]=k
 if(NF!=23||$4!=n[k]%2||$5!=1536||$6>$5||$7>$5||$8>$6||$8>$7||$9>$6||$10>$9||$10>$8||$11+$12>$23||$23>$6||$13>4*$5||$18>$17||$17>$16||$16>$5||$19+$20+$21>$5)bad++
 if($3=="self"){base[$4]=$13;if($11+$12+$6)bad++}
 if($13!=base[$4])bad++
 if($3=="joint"){for(j=6;j<=10;j++)joint[$4,j]=$j}
 if($3=="listen"||$3=="guard")for(j=6;j<=10;j++)if(joint[$4,j]!=$j)bad++
 n[k]++;for(j=5;j<=23;j++)s[k,j]+=$j
 gain[k,$4]+=$11-$12
}
END{if(bad||m!=133)exit 2
 for(i=1;i<=m;i++){k=order[i];if(n[k]!=256)exit 3
 t=s[k,5];r=s[k,6];u=s[k,11]-s[k,12];b=s[k,13]
 print k,n[k]/2,pct(r,t),pct(s[k,23],t),pct(s[k,7],t),pct(s[k,8],r),pct(s[k,9],r),pct(s[k,10],t),pct(b,4*t),pct(b+u,4*t),pct(u,4*t),pct(s[k,14],1024*n[k]),pct(s[k,15],1024*n[k]),pct(s[k,16],t),pct(s[k,17],t),pct(s[k,18],t),pct(s[k,19],t),pct(s[k,20],t),pct(s[k,21],t),pct(gain[k,0],2*t),pct(gain[k,1],2*t),s[k,11],s[k,12]}}
