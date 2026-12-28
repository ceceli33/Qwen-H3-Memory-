# Reproducibility notes and research handoff

This branch contains six synthetic CPU studies. Each ten-stage sequence combines experiments and engineering checks. No Qwen checkpoint, language evaluation, biological claim or measured energy saving is part of this evidence. Use the repository license. For citation, record the repository URL, Git commit, stage range, source file, seed set, metric and compiler flags.

## How to reproduce

1. Obtain a clean checkout with LF line endings. Work from this directory. On Linux install GCC with UBSan support, binutils, POSIX sh, awk and GNU coreutils. The reference runs used GCC on a 64-bit CPU. No Python package is required for the shell workflows.
2. Run `sh verify_all.sh` before editing. SHA256SUMS covers the archive except itself. It is a local integrity record, not a timestamp. Read experiments.json for paths. Each range includes its own scripts and notebook. Notebook saving to personal storage is optional. The first notebook uses a Bash cell.
3. Run `sh run_all.sh 51-60` for the most recent study or `sh run_all.sh` for all six. Compare the new raw files with the first recorded run in the corresponding directory. Each run creates its own output. Some tables mix timing and outcomes. Do not require byte identity for timestamps, compiler metadata, CPU measurements or timing-dependent verdicts.
4. The post hoc controls in 31-40 and 41-50 use separate commands. From each study directory run `sh ek.sh` or `sh audit/run.sh`, respectively. These controls are excluded from the primary acceptance rules.

## Reading the evidence

For each stage use the experiment plan, SONUC.md, flow.log and CSV headers. Plans were written locally, often after pilot work. Do not infer independent preregistration. The second recorded execution is a replay. It does not increase the number of independent worlds. Compare methods within a seed. Do not treat all rows or steps as independent data. A successful run can contain failed scientific criteria. Costs refer to particular CPU kernels and state objects. Auxiliary memory, the shared reward signal and message transport must be considered for hardware projections.

The 51–60 primary test uses 256 warm-up and 128 online evaluation episodes per world. Two batches of 256 worlds use the same scenarios, methods and budgets. A requester knows four brokers. Each broker knows four potential partners. A synthetic cue is correct 85% of the time in the standard repeated task. Each round commits to all requests before replies arrive. Only queried histories contribute to the online updates. This is a tabular routing experiment with local credit assignment. Prior contact discovery, sleep scheduling and the red-team tests are separate. The main method is not an end-to-end implementation of the three.

For the key comparison in 51-60/final01/summary1.csv and summary2.csv filter scene=repeat, budget=2, method=both or random. first_pct measures the first request, any_hit_pct measures budgeted coverage, accepted_correct_pct requires confidence, next_reward_pct uses a fresh observation. The primary first-hit rates are 76.68% and 76.75% for both. See diff1.csv and diff2.csv for paired uncertainty. The late_shift rule failed in batch two. Inspect fresh, blind, wrong and noise before claiming transfer. Replaying the evidence requires no personal credentials.

## Privacy and change control

Do not add notebook outputs, personal storage URLs, credentials, private weights, machine-specific paths or private training data to a public run. Use a new directory and new independent seeds for follow-ups. Preserve the original records, the negative controls and the pilot disclosures. Report parameters, matched budgets and failures alongside improvements.
