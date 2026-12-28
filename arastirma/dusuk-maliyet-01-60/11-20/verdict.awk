BEGIN{FS=OFS=","; print "test,passed"}
FNR==1{f++;next}
f==1{if($3!=192)exit 2;for(i=4;i<=20;i++)c[$1,$2,i]=$i}
f==2{if($3!=96)exit 3;for(i=4;i<=17;i++)r[$1,$2,i]=$i}
f==3{ns[$1]=$2;bytes[$1]=$3}
function gate(name,x){print name,0+x;ok=ok&&x}
END{
 if(f!=3||!ns["PACK"]||!ns["ACTIVE"]||!ns["fast"]||!ns["keep"])exit 5
 ok=1
 gate("biased_pair",c["bias2","ACTIVE",11]>=180)
 gate("false_pair",c["bias1","ACTIVE",12]<=4)
 gate("balanced",c["fair2","ACTIVE",11]>=180)
 gate("locked",!c["locked1","ACTIVE",14]&&!c["locked2","ACTIVE",14])
 gate("noise",c["noise","ACTIVE",14]<=4)
 gate("rare_info",c["rare2","ACTIVE",5]>c["rare2","RANDOM",5])
 gate("rare_gain",c["rare2","ACTIVE",11]-c["rare2","RANDOM",11]>=10)
 gate("rare_reward",c["rare2","ACTIVE",15]>=c["rare2","RANDOM",15]-1&&c["rare2","ACTIVE",16]>=c["rare2","RANDOM",16]-1)
 gate("active_bytes",bytes["ACTIVE"]<56)
 gate("active_cpu",ns["ACTIVE"]<ns["PACK"])
 print "ACTIVE_ALL",ok
 ok=1
 split("long dual",q," ")
 for(j=1;j<=2;j++){
    s=q[j];x=r[s,"fast",5]
    gate(s"_pack",x>r[s,"pack",5])
    gate(s"_keep",x>=r[s,"keep",5]-1)
    gate(s"_dense",x>=r[s,"dense",5]-1)
    gate(s"_cycle",r[s,"fast",8]>=72)
 }
 gate("dual_both",r["dual","fast",10]>=72)
 split("never dualnever flip",q," ")
 for(j=1;j<=3;j++){
    s=q[j];if(j<3)gate(s"_wake",r[s,"fast",11]<=9)
    gate(s"_early",r[s,"fast",5]>=r[s,"pack",5]-1)
 }
 gate("fast_bytes",bytes["fast"]<=56)
 gate("fast_cpu",ns["fast"]<ns["keep"])
 print "FAST_ALL",ok
}
