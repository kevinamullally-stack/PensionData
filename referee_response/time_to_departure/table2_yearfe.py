exec(open('table3_lib.py').read())
S['Elite_inst']=S.Elite_inst.fillna(0)
NM=['conf_cio','prior_private_exp','cio_age','cio_tenure','size','ActFundedRatio_GASB','sib1','fincenter1','EQTotal_Actl','FITotal_Actl','RETotal_Actl','PETotal_Actl','HFTotal_Actl','AltMiscTotal_Actl','COMDTotal_Actl','CashTotal_Actl']
T2FE={}
for samp in ['col1','nmiss']:
    for y in ['peer_adj_ret100','b_AB','bench_adj_ret_pct']:
        d_=S.dropna(subset=[y,'conf_pen_vendor']+C1+C2+C3) if samp=='col1' else S[~S[NM].isna().any(axis=1)].dropna(subset=[y])
        col=dict(x='conf_pen_vendor',ctrl=[],fe='fy',plan='No',year='Yes',lastn='')
        r=run(y,col,data=d_)                                      # y on Conflicted CIO with year FE, SE clustered by plan and year
        m=pf.feols(f'{y} ~ conf_pen_vendor | fy',data=d_,vcov={'CRV1':'ppd_id'})       # plan-clustered, for reference
        b,se=r['est']['conf']; t=b/se; p=2*stats.t.sf(abs(t),r['G']-1)
        T2FE[(samp,y)]=dict(b=b,t=t,p=p,N=r['N'],n1=int(d_.conf_pen_vendor.sum()),tp=float(m.tstat()['conf_pen_vendor']),pp=float(m.pvalue()['conf_pen_vendor']))
        q=T2FE[(samp,y)]; print(f"{samp:6s} {y:18s} conflicted - other, within year: {q['b']:+.3f}{st(q['p'])} t {q['t']:.2f} (plan-clustered t {q['tp']:.2f}) N {q['N']} (conflicted {q['n1']})")
pd.to_pickle(T2FE,'table2_yearfe.pkl')
# year-adjusted group means (predictive margins after y ~ i.conf + i.fy); they differ by exactly the year-FE coefficient
import statsmodels.formula.api as smf
for samp in ['col1','nmiss']:
    for y in ['peer_adj_ret100','b_AB','bench_adj_ret_pct']:
        d_=S.dropna(subset=[y,'conf_pen_vendor']+C1+C2+C3) if samp=='col1' else S[~S[NM].isna().any(axis=1)].dropna(subset=[y])
        m=smf.ols(f'{y} ~ C(conf_pen_vendor) + C(fy)',data=d_).fit()
        T2FE[(samp,y)].update(adj0=m.predict(d_.assign(conf_pen_vendor=0)).mean(),adj1=m.predict(d_.assign(conf_pen_vendor=1)).mean(),
                              raw0=d_[d_.conf_pen_vendor==0][y].mean(),raw1=d_[d_.conf_pen_vendor==1][y].mean())
pd.to_pickle(T2FE,'table2_yearfe.pkl')
