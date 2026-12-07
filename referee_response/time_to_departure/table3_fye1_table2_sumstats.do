**** Table III with fiscal-year-end date FE; Tables I-II rows for the updated benchmark-adjusted return ****
* Regenerates table3_fye1_table2_sumstats.xlsx. Follows ConflictedCIOs_8Oct2025.do:
*   Table III: absorb(fye1) / absorb(ppd_id) / absorb(ppd_id fye1), vce(cluster ppd_id fye1).
*   Tables I-II: sample curr1==0 & cio_dum==1 & fy<=2020 & nmiss==0; ttest by(conf_pen_vendor); tabstat.
* Updated benchmark-adjusted return (bench_adj_upd, %) = plan return minus the policy benchmark reported
* in the plan's financial report or, where none is reported, the inferred benchmark graded A or B. It is
* merged from bench_adj_ret_AB.csv (ppd_id, fy, bench_adj_ret in percent) if not already in memory.
*
* Run AFTER the scaling, lag, Elite_inst and nmiss blocks of ConflictedCIOs_8Oct2025.do (lines 1-68).
*
* NOTE on line 33 of ConflictedCIOs_8Oct2025.do:
*   replace bench_adj_ret=(investmentreturn_1yr-TotFund_BnchmrkRtrn)/100 if missing(bench_adj_ret)
* runs before scaling, when investmentreturn_1yr is a decimal (about 0.09) but TotFund_BnchmrkRtrn is in
* percent (about 7.5), so each filled value is about -0.07 (-7 pp). It fills 326 plan-years of the
* Table I-II sample. The published Tables I-II (N = 1,158) were produced without it. With consistent
* units it would read: replace bench_adj_ret=investmentreturn_1yr-TotFund_BnchmrkRtrn/100 if missing(bench_adj_ret)
* The original-benchmark rows below assume line 33 is commented out.

capture confirm variable bench_adj_upd
if _rc {
	preserve
	import delimited "bench_adj_ret_AB.csv", clear varnames(1)
	rename bench_adj_ret bench_adj_upd
	tempfile bab
	save `bab'
	restore
	merge 1:1 ppd_id fy using `bab', keep(master match) nogenerate
}
label variable bench_adj_upd "Benchmark-adjusted return, updated benchmark (%)"
global controls1 l_investmentreturn_1yr size l_ActFundedRatio_GASB
global controls2 l_EQTotal_Actl l_FITotal_Actl l_RETotal_Actl l_PETotal_Actl l_HFTotal_Actl l_AltMiscTotal_Actl l_COMDTotal_Actl l_CashTotal_Actl
global controls3 fincenter1
global controls4 l_log_cio_age l_log_cio_tenure prior_private_exp Elite_inst
global controls5 l_sib1 wstate_political
global t3 "cio_dum==1 & fy<=2020 & curr1==0"

* =====================================================================================
* Table III with fiscal-year-end date FE (as in the do-file's Table 3 block)
* =====================================================================================
foreach y in peer_adj_ret bench_adj_upd {
	global name1 table3_fye1_`y'
	capture drop newjob
	gen newjob = conf_pen_vendor
	reghdfe `y' newjob $controls1 $controls2 $controls3 if $t3, absorb(fye1) vce(cluster ppd_id fye1)
		outreg2 using $name1, excel label replace $cosmetics keep(newjob $controls2 $controls1 $controls3) addtext(Clustered, Plan & FYE, FE, FYE) stats(coef tstat)
	reghdfe `y' newjob $controls1 $controls2 $controls3 $controls4 $controls5 if $t3, absorb(fye1) vce(cluster ppd_id fye1)
		outreg2 using $name1, excel label append $cosmetics keep(newjob $controls2 $controls1 $controls3 $controls4 $controls5) addtext(Clustered, Plan & FYE, FE, FYE) stats(coef tstat)
	reghdfe `y' newjob $controls1 $controls2 $controls3 $controls4 $controls5 if $t3, absorb(ppd_id) vce(cluster ppd_id fye1)
		outreg2 using $name1, excel label append $cosmetics keep(newjob $controls2 $controls1 $controls3 $controls4 $controls5) addtext(Clustered, Plan & FYE, FE, Plan) stats(coef tstat)
	reghdfe `y' newjob $controls1 $controls2 $controls3 $controls4 $controls5 if $t3, absorb(ppd_id fye1) vce(cluster ppd_id fye1)
		outreg2 using $name1, excel label append $cosmetics keep(newjob $controls2 $controls1 $controls3 $controls4 $controls5) addtext(Clustered, Plan & FYE, FE, Plan & FYE) stats(coef tstat)
	drop newjob
	foreach q in 5 10 {
		gen newjob = conf_cio
		replace newjob = 0 if !missing(year_departs) & (conf_cio==1) & (fy<=year_departs-`q')
		reghdfe `y' newjob $controls2 $controls1 $controls3 $controls4 $controls5 if $t3, absorb(fye1) vce(cluster ppd_id fye1)
		outreg2 using $name1, excel label append $cosmetics keep(newjob $controls1 $controls2 $controls3 $controls4 $controls5) addtext(Clustered, Plan & FYE, FE, FYE, last n years, `q') stats(coef tstat)
		drop newjob
	}
}

* =====================================================================================
* Table II (performance univariates) and Table I Panel C rows, do-file sample
* =====================================================================================
* Comment out line 33 of ConflictedCIOs_8Oct2025.do before running, so that bench_adj_ret_pct holds only
* the reported values; it then reproduces the published Tables I-II (N = 1,158).
foreach var in peer_adj_ret bench_adj_upd bench_adj_ret_pct {
	ttest `var' if curr1==0 & cio_dum==1 & fy<=2020 & nmiss==0, by(conf_pen_vendor)
}
tabstat peer_adj_ret bench_adj_upd bench_adj_ret_pct if curr1==0 & cio_dum==1 & fy<=2020 & nmiss==0, ///
	stat(n mean sd p10 p25 med p75 p90) col(stat) format(%9.2f)
* =====================================================================================
* Summary statistics on the Table III column 1 sample (each return variable as dependent variable)
* =====================================================================================
foreach y in bench_adj_upd peer_adj_ret bench_adj_ret_pct {
	foreach fe in fy fye1 {
		quietly reghdfe `y' conf_pen_vendor $controls1 $controls2 $controls3 if $t3, absorb(`fe')
		display _n as text "==== `y' | Table III column 1 sample, absorb(`fe') ===="
		tabstat `y' if e(sample), stat(n mean sd p10 p25 med p75 p90) col(stat) format(%9.2f)
		* investment return on the same plan-years (report it with the peer-adjusted column 1 sample)
		if "`y'"!="bench_adj_ret_pct" tabstat investmentreturn_1yr if e(sample), stat(n mean sd p10 p25 med p75 p90) col(stat) format(%9.2f)
	}
}
* =====================================================================================
* Table II on the Table III column 1 sample (each return variable as dependent variable, year FE)
* =====================================================================================
foreach y in peer_adj_ret bench_adj_upd bench_adj_ret_pct {
	quietly reghdfe `y' conf_pen_vendor $controls1 $controls2 $controls3 if $t3, absorb(fy)
	capture drop c1samp
	generate c1samp = e(sample)
	ttest `y' if c1samp, by(conf_pen_vendor)
}
drop c1samp
* =====================================================================================
* Table II with year fixed effects: return on Conflicted CIO and fiscal-year FE only
* =====================================================================================
foreach y in peer_adj_ret bench_adj_upd bench_adj_ret_pct {
	* (A) Table III column 1 sample
	quietly reghdfe `y' conf_pen_vendor $controls1 $controls2 $controls3 if $t3, absorb(fy)
	capture drop c1samp
	generate c1samp = e(sample)
	reghdfe `y' conf_pen_vendor if c1samp, absorb(fy) vce(cluster ppd_id fy)
	reghdfe `y' conf_pen_vendor if c1samp, absorb(fy) vce(cluster ppd_id)
	* year-adjusted group means (predictive margins; they differ by exactly the coefficient above)
	quietly regress `y' i.conf_pen_vendor i.fy if c1samp, vce(cluster ppd_id)
	margins conf_pen_vendor
	* (B) Table I-II sample
	reghdfe `y' conf_pen_vendor if curr1==0 & cio_dum==1 & fy<=2020 & nmiss==0, absorb(fy) vce(cluster ppd_id fy)
	reghdfe `y' conf_pen_vendor if curr1==0 & cio_dum==1 & fy<=2020 & nmiss==0, absorb(fy) vce(cluster ppd_id)
	quietly regress `y' i.conf_pen_vendor i.fy if curr1==0 & cio_dum==1 & fy<=2020 & nmiss==0, vce(cluster ppd_id)
	margins conf_pen_vendor
}
drop c1samp
**** End ****
