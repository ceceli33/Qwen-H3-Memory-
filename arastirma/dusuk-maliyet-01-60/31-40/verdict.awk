BEGIN{FS=OFS=","}
FNR==1{f++;next}
{n[f]++}
f==1{if($4!=192)bad++;for(j=4;j<=20;j++)v[$1,$2,$3,j]=$j+0}
f==2{t[$1,$2]=$3;b[$2]=$4}
f==3{if($20!="PASS"||$4!=64)bad++;if($3=="compare"){mid[$2]=$7;ok[$2]=$10}}
f==4{reward[$1,$2]=$3;if($1=="mean")net[$2]=$5;if($1=="noise"&&$2=="both")noise=$4}
f>4{if($6!=0||$15>56||$4!=$5)bad++
 if($2=="total"){if($4!=3145728)bad++;ratio[f]=$14}
 else{ever[f,$2]=$7;active[f,$2]=$8}}
function report(a,k,x,y){print a,k,x,(y?"PASS":"FAIL")}
function link(a,s,  p,x){
 for(p=0;p<3;p++){x=v[s,a,p,5];report(a,"correct_" p,x,x>=180)}
 x=v[s,a,1,6];report(a,"tail_pct",x,x>=60)
 x=v[s,a,1,8];report(a,"cut_pp",x,x>=8)
 x=v["noise",a,0,18];report(a,"noise_ever",x,x<=8)
}
function cost(a,d,  x){
 x=b[a]/b[d];report(a"_cost","state_ratio",x,x<1)
 x=t["mixed",a]/t["mixed",d];report(a"_cost","mixed_ratio",x,x<1)
 x=t["moving",a]/t["moving",d];report(a"_cost","moving_ratio",x,x<1)
}
END{
 if(bad||f!=6||n[1]!=210||n[2]!=16||n[3]!=27||n[4]!=40||n[5]!=9||n[6]!=9)exit 2
 print "section,test,observed,pass"
 link("WIRE","rewire")
 x=v["rewire","RESET",2,11]-v["rewire","WIRE",2,11];report("WIRE","saved_steps",x,x>0)
 x=v["home","WIRE",2,5];report("WIRE","home",x,x>=180)
 link("WEAVE","move")
 x=v["move","WEAVE",1,6]-v["move","WIRE",1,6];report("WEAVE","over_wire_pp",x,x>=8)
 x=v["move","WEAVE",1,6]-v["move","ALLPAIRS",1,6];report("WEAVE","over_dense_pp",x,x>=-2)
 x=v["move","WEAVE",1,11]-v["move","WEAVE",2,11];report("WEAVE","saved_steps",x,x>0)
 cost("WIRE","FULL");cost("WEAVE","ALLPAIRS")
 split("rare_switch rare_stay triple twins biased_null",lst," ")
 for(i=1;i<=5;i++){k=lst[i];report("COMPARE","final_" k,ok[k],ok[k]>=60)}
 split("rare_switch rare_stay triple twins split",lst," ")
 for(i=1;i<=5;i++){k=lst[i];report("COMPARE","mid_claim_" k,mid[k],mid[k]==0)}
 split("fixed speed level fast_high slow_low fast_low middle",lst," ");best=-100
 for(i=1;i<=7;i++){k=lst[i];x=net["both"]-net[k]
 if(i<=3)report("ADAPT","over_" k,x,x>0)
 else if(net[k]>best)best=net[k]}
 x=net["both"]-best;report("ADAPT","over_best_extra",x,x>0)
 report("ADAPT","noise_open",noise,noise<=15)
 split("stable switch weak",lst," ");split("-0.5 5 2",limit," ")
 for(i=1;i<=3;i++){k=lst[i];x=reward[k,"both"]-reward[k,"fixed"];report("ADAPT",k "_pp",x,x>=limit[i]+0)}
 for(i=5;i<=6;i++){s=(i==5?"QUICK":"native_sensitivity")
 report(s,"ratio",ratio[i],ratio[i]<=0.50)
 for(j=0;j<=1;j++){k=(j?"proxy15":"proxy");report(s,k,ever[i,k],ever[i,k]<=4)
 k="real_" k;report(s,k,active[i,k],active[i,k]>=90)}}
}
