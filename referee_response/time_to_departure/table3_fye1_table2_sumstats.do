**** Table III with fiscal-year-end date FE; Table II univariate and summary statistics for the updated ****
**** benchmark-adjusted return                                                                          ****
* Regenerates table3_fye1_table2_sumstats.xlsx.
* Updated benchmark-adjusted return (bench_adj_upd) = plan return minus the policy benchmark reported in
* the plan's financial report or, where none is reported, the inferred benchmark graded A or B.
* If bench_adj_upd is not already in memory (from updated_benchmark_tables.do), it is merged from
* bench_adj_ret_AB.csv (ppd_id, fy, bench_adj_ret, in percent).
*
* Run in the main do-file's data AFTER the Table 3 block (returns and funding in percent, lags, globals).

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
* Table III with fiscal-year-end date FE (column 3, plan FE only, is unchanged)
* =====================================================================================
foreach y in peer_adj_ret bench_adj_upd {
	global name1 table3_fye1_`y'
	capture drop newjob
	gen newjob = conf_pen_vendor
	reghdfe `y' newjob $controls1 $controls2 $controls3 if $t3, absorb(fye1) vce(cluster ppd_id fy)
		outreg2 using $name1, excel label replace $cosmetics keep(newjob $controls1 $controls2 $controls3) addtext(Clustered, Plan & Year, FE, FYE) stats(coef tstat)
	reghdfe `y' newjob $controls1 $controls2 $controls3 $controls4 $controls5 if $t3, absorb(fye1) vce(cluster ppd_id fy)
		outreg2 using $name1, excel label append $cosmetics keep(newjob $controls1 $controls2 $controls3 $controls4 $controls5) addtext(Clustered, Plan & Year, FE, FYE) stats(coef tstat)
	reghdfe `y' newjob $controls1 $controls2 $controls3 $controls4 $controls5 if $t3, absorb(ppd_id) vce(cluster ppd_id fy)
		outreg2 using $name1, excel label append $cosmetics keep(newjob $controls1 $controls2 $controls3 $controls4 $controls5) addtext(Clustered, Plan & Year, FE, Plan) stats(coef tstat)
	reghdfe `y' newjob $controls1 $controls2 $controls3 $controls4 $controls5 if $t3, absorb(ppd_id fye1) vce(cluster ppd_id fy)
		outreg2 using $name1, excel label append $cosmetics keep(newjob $controls1 $controls2 $controls3 $controls4 $controls5) addtext(Clustered, Plan & Year, FE, Plan & FYE) stats(coef tstat)
	drop newjob
	foreach q in 5 10 {
		gen newjob = conf_cio
		replace newjob = 0 if !missing(year_departs) & (conf_cio==1) & (fy<=year_departs-`q')
		reghdfe `y' newjob $controls1 $controls2 $controls3 $controls4 $controls5 if $t3, absorb(fye1) vce(cluster ppd_id fy)
		outreg2 using $name1, excel label append $cosmetics keep(newjob $controls1 $controls2 $controls3 $controls4 $controls5) addtext(Clustered, Plan & Year, FE, FYE, last n years, `q') stats(coef tstat)
		drop newjob
	}
}

* =====================================================================================
* Table II: univariate comparison, Table III sample, Conflicted CIO = conf_pen_vendor
* =====================================================================================
foreach v in bench_adj_upd bench_adj_ret_pct peer_adj_ret {
	ttest `v' if $t3, by(conf_pen_vendor)
}
* winsorized at 1% and 99% (within the Table III sample)
foreach v in bench_adj_upd bench_adj_ret_pct peer_adj_ret {
	capture drop `v'_w
	quietly _pctile `v' if $t3, p(1 99)
	generate `v'_w = min(max(`v', r(r1)), r(r2)) if $t3 & !missing(`v')
	ttest `v'_w if $t3, by(conf_pen_vendor)
}

* =====================================================================================
* Summary statistics (Table I, Panel C format)
* =====================================================================================
tabstat bench_adj_upd bench_adj_upd_w bench_adj_ret_pct bench_adj_ret_pct_w peer_adj_ret peer_adj_ret_w if $t3, ///
	stat(n mean sd p10 p25 p50 p75 p90) columns(statistics) format(%9.2f)
**** End ****
