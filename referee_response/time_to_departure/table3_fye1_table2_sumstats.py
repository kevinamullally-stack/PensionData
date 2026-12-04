exec(open('table3_lib.py').read())
from scipy.stats import ttest_ind
S['Elite_inst']=S.Elite_inst.fillna(0)          # missing Elite College set to 0, as in the main do-file (reproduces Table III exactly)
YS=[('peer_adj_ret100','Peer-Adjusted Return'),('b_AB','Benchmark-Adjusted Return')]
# Table III, year FE (published spec, check) and fiscal-year-end date FE
RES={(fe,y):[run(y,c) for c in cols(fe)] for fe in ['fy','fye_id'] for y,_ in YS}
for fe in ['fy','fye_id']:
    for y,yl in YS:
        print(f"{fe:6s} {yl:26s} "+' | '.join(f"{cell(*r['est']['conf'],r['G'])} N {r['N']}" for r in RES[(fe,y)]))
# Table II: univariate comparison, Table III sample, Conflicted CIO = conf_pen_vendor (as in Table III)
def w(x): a,b=x.quantile([.01,.99]); return x.clip(a,b)
UNI={}
for y in ['peer_adj_ret100','b_AB','bench_adj_ret_pct']:
    for wins in [False,True]:
        T=S.dropna(subset=[y]); v=w(T[y]) if wins else T[y]
        a=v[T.conf_pen_vendor==0]; b=v[T.conf_pen_vendor==1]; t=ttest_ind(b,a); tw_=ttest_ind(b,a,equal_var=False)
        UNI[(y,wins)]=dict(m0=a.mean(),m1=b.mean(),diff=b.mean()-a.mean(),t=t.statistic,p=t.pvalue,tw=tw_.statistic,pw=tw_.pvalue,n0=len(a),n1=len(b))
        print(f"Table II {y:18s} wins={wins!s:5s} non-conf {a.mean():.3f} conf {b.mean():.3f} diff {b.mean()-a.mean():+.3f} t {t.statistic:.2f} (p {t.pvalue:.3f}) N {len(a)}+{len(b)}")
# summary statistics, Table I Panel C format
SUM={}
for y in ['b_AB','bench_adj_ret_pct','peer_adj_ret100']:
    for wins in [False,True]:
        x=S[y].dropna(); x=w(x) if wins else x
        q=x.quantile([.1,.25,.5,.75,.9])
        SUM[(y,wins)]=dict(N=len(x),mean=x.mean(),sd=x.std(),p10=q[.1],p25=q[.25],p50=q[.5],p75=q[.75],p90=q[.9])
        print(f"Sum {y:18s} wins={wins!s:5s} "+' '.join(f"{k} {v:.2f}" if k!='N' else f"N {v}" for k,v in SUM[(y,wins)].items()))
NS=dict(rows=len(S),plans=S.ppd_id.nunique(),conf_cios=S[S.conf_pen_vendor==1].cio.nunique())
pd.to_pickle(dict(RES=RES,UNI=UNI,SUM=SUM,YS=YS,NS=NS),'table3_fye1_table2_sumstats.pkl')
