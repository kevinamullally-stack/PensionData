exec(open('table3_lib.py').read())
from scipy.stats import ttest_ind
S['Elite_inst']=S.Elite_inst.fillna(0)                                   # do-file line 61
S['pf']=S.ppd_id.astype(str)+'#'+S.fye_id                                 # plan x fiscal-year-end intersection
def run2(y,col,c2='fye_id',c12='pf',data=None):
    """Two-way clustered (plan, c2) as reghdfe vce(cluster ppd_id c2)."""
    data=S if data is None else data
    f=f'{y} ~ {" + ".join([col["x"]]+col["ctrl"])} | {col["fe"]}'
    fits={cl:pf.feols(f,data=data,vcov={'CRV1':cl},ssc=RAW) for cl in ['ppd_id',c2,c12]}
    m=fits['ppd_id']; V=np.asarray(fits['ppd_id']._vcov)+np.asarray(fits[c2]._vcov)-np.asarray(fits[c12]._vcov)
    N=m._N; names=list(m._coefnames); G=min(int(fits['ppd_id']._G[0]),int(fits[c2]._G[0])); K=len(names)+1
    V*=(N-1)/(N-K)*G/(G-1); w,Q=np.linalg.eigh((V+V.T)/2)
    if w.min()<0: V=(Q*np.clip(w,0,None))@Q.T
    b=np.asarray(m._beta_hat)
    est={('conf' if n==col['x'] else n):(float(b[i]),float(np.sqrt(max(V[i,i],0)))) for i,n in enumerate(names)}
    return dict(est=est,N=int(N),G=G,Gp=int(fits['ppd_id']._G[0]),G2=int(fits[c2]._G[0]),adjr2=float(pf.feols(f,data=data,vcov='iid')._adj_r2),col=col)
YS=[('peer_adj_ret100','Peer-Adjusted Return'),('b_AB','Benchmark-Adjusted Return')]
RES={}
for y,yl in YS:
    RES[('fye_cl_fye',y)]=[run2(y,c) for c in cols('fye_id')]                      # do-file: absorb(fye1) vce(cluster ppd_id fye1)
    RES[('fye_cl_fy',y)]=[run(y,c) for c in cols('fye_id')]                        # robustness: cluster ppd_id fy
    for k in ['fye_cl_fye','fye_cl_fy']:
        print(f"{k:11s} {yl:26s} "+' | '.join(f"{cell(*r['est']['conf'],r['G'])} N {r['N']}" for r in RES[(k,y)]), '| clusters', RES[(k,y)][1].get('G2',RES[(k,y)][1].get('Gy')))
# Tables I-II sample as in the do-file (nmiss==0)
NM=['conf_cio','prior_private_exp','cio_age','cio_tenure','size','ActFundedRatio_GASB','sib1','fincenter1','EQTotal_Actl','FITotal_Actl','RETotal_Actl','PETotal_Actl','HFTotal_Actl','AltMiscTotal_Actl','COMDTotal_Actl','CashTotal_Actl']
T=S[~S[NM].isna().any(axis=1)].copy()
UNI={}; SUM={}
for y in ['peer_adj_ret100','b_AB','bench_adj_ret_pct']:
    x=T.dropna(subset=[y]); a=x[x.conf_pen_vendor==0][y]; b=x[x.conf_pen_vendor==1][y]; t=ttest_ind(b,a)
    UNI[y]=dict(m0=a.mean(),m1=b.mean(),diff=b.mean()-a.mean(),t=t.statistic,p=t.pvalue,n0=len(a),n1=len(b))
    v=np.sort(x[y].values); n=len(v)
    def sp(p):   # Stata's percentile definition (tabstat / _pctile)
        h=n*p/100
        return (v[int(h)-1]+v[int(h)])/2 if abs(h-round(h))<1e-9 else v[int(np.ceil(h))-1]
    q={.1:sp(10),.25:sp(25),.5:sp(50),.75:sp(75),.9:sp(90)}
    SUM[y]=dict(N=len(x),mean=x[y].mean(),sd=x[y].std(),p10=q[.1],p25=q[.25],p50=q[.5],p75=q[.75],p90=q[.9])
    print(f"Table II {y:18s} 0 {a.mean():.3f} 1 {b.mean():.3f} 1-0 {b.mean()-a.mean():+.3f} t {t.statistic:.2f} | Table I N {len(x)} mean {x[y].mean():.2f} sd {x[y].std():.2f} p10 {q[.1]:.2f} p25 {q[.25]:.2f} p50 {q[.5]:.2f} p75 {q[.75]:.2f} p90 {q[.9]:.2f}")
pd.to_pickle(dict(RES=RES,UNI=UNI,SUM=SUM,YS=YS,NT=len(T)),'table3_fye1_table2_sumstats.pkl')
