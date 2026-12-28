BEGIN{FS=OFS=",";print "test,value,threshold,decision"}
function test(k,y,t){print k,y,t,(y>t?"PASS":"FAIL")}
FILENAME==ARGV[1]&&FNR>1{lo[$1,$2]=$5}
FILENAME==ARGV[2]&&FNR>1{m[$1,$2]=$12;e[$1,$2]=$17;need[$1,$2]=$7}
FILENAME==ARGV[3]&&FNR>1{ns[$1]=$2}
END{
 if(!ns["give"]||!ns["guard"]||!m["pair","joint"])exit 5
 test("pair_exact_pct",e["pair","joint"],80)
 test("pair_joint_min_lower",min(lo["pair","joint-give"],lo["pair","joint-ask"]),0)
 test("pair_two_sides_min_lower",min(lo["pair","joint-A"],lo["pair","joint-B"]),0)
 test("pair_vs_single_lower",lo["pair","joint-single"],0)
 test("pair_vs_split_lower",lo["pair","frozen-split"],0)
 test("pair_window_min_lower",min(lo["pair","joint-short"],min(lo["pair","joint-mid"],lo["pair","joint-long"])),0)
 test("hidden_target_within_1pp",1-abs(need["hidden","joint"]-50),0)
 test("guard_none_pp",m["none","guard"],-0.1)
 test("guard_shrink_pp",m["shrink","guard"],-0.1)
 test("guard_shift_lower",lo["shift","guard-self"],0)
 test("give_ns_over_guard_ns",ns["give"]/ns["guard"],1)
}
function min(a,b){return a<b?a:b}
function abs(a){return a<0?-a:a}
