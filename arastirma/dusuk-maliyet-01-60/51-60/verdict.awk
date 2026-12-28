BEGIN{FS=OFS=",";print "test,value,decision"}
FNR==1{f++;next}
f==1{for(i=5;i<=13;i++)v[$1,$2,$3,i]=$i;if($3==2)u[$1,$2]=$5}
f==2{t[$1,$2]=$3}
function row(k,x,ok){print k,x,(ok?"PASS":"FAIL")}
END{
 if(f!=2)exit 3
 b="both";r="repeat";x=u[r,b];row("first",x,x>=65)
 split("random global relay peer",w," ")
 for(i=1;i<=4;i++){y=x-u[r,w[i]];row("over_" w[i],y,y>=(i<3?30:20))}
 x=u[r,"sham"];row("sham",x,x<=9)
 x=v[r,b,2,10]-v[r,"random",2,10];row("reward_gain",x,x>=12)
 x=u["weak",b];row("weak",x,x>=55)
 x=u["fresh",b];row("fresh",x,x>=4.25&&x<=8.25)
 x=u["blind",b]-u["blind","global"];row("blind_difference",x,x>=-5&&x<=5)
 x=v[r,b,1,6]-v[r,"random",4,6];row("one_vs_four",x,x>=20)
 x=v["noise",b,2,9];row("noise_open",x,x<=8)
 x=v["new",b,2,7];row("new_relay",x,x>=60)
 x=v["shift",b,2,12];row("late_shift",x,x>=60)
 x=t[b,1]/t[b,4];row("cost_ratio",x,x<1)
}
