BEGIN{FS=OFS=",";print "n,test,value,threshold,decision"}
function test(k,x,t){print i,k,x,t,(x>t?"PASS":"FAIL")}
FILENAME==ARGV[1]&&FNR>1{lo[$1,$2,$3]=$6;v[$1,$2,$3]=$5}
FILENAME==ARGV[2]&&FNR>1&&$2==16&&$3=="cycle"{r[$1]=$10;f[$1]=$11;p[$1]=$12}
END{
 for(i=16;i<=256;i*=4){
 if(!r[i]||!v[i,"cycle","ready_quiet"])exit 5
 test("quiet_share",v[i,"cycle","ready_quiet"],70)
 test("eval_saved_pp",v[i,"cycle","eval_saved"],80)
 test("fresh_acc",v[i,"cycle","ready_fresh"],90)
 test("return_vs_one_lower",lo[i,"cycle","two_minus_one_early"],0)
 test("return_vs_none_lower",lo[i,"cycle","two_minus_none_early"],0)
 test("fourth_vs_none_lower",lo[i,"fourth","two_minus_none_back"],0)
 test("feedback_lower",lo[i,"silent","feedback_benefit"],0)
 test("glitch_lower",lo[i,"glitch","protected_minus_eager"],0)
 test("focus_saves_lower",lo[i,"recode","probe_saved"],0)
 test("focus_gain_lower",lo[i,"recode","focus_benefit"],0)
 test("feed_over_ready",r[i],1)
 test("full_over_scan",f[i],1)
 test("poll_over_scan",p[i],1)
 }}
