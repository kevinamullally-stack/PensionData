exec(open('table3_lib.py').read())
from scipy.stats import ttest_ind
S['Elite_inst']=S.Elite_inst.fillna(0)
T2C1={}
for y in ['peer_adj_ret100','b_AB','bench_adj_ret_pct']:
    for fe in ['fy','fye_id']:
        d_=S.dropna(subset=[y,'conf_pen_vendor']+C1+C2+C3); d_=d_[d_[fe].map(d_[fe].value_counts())>1]      # Table III column 1 e(sample)
        a=d_[d_.conf_pen_vendor==0][y]; b=d_[d_.conf_pen_vendor==1][y]; t=ttest_ind(b,a)                    # Stata ttest, by(conf_pen_vendor)
        T2C1[(y,fe)]=dict(m0=a.mean(),m1=b.mean(),diff=b.mean()-a.mean(),t=t.statistic,p=t.pvalue,n0=len(a),n1=len(b))
        q=T2C1[(y,fe)]; print(f"{y:18s} {fe:6s} 0 {q['m0']:.3f} 1 {q['m1']:.3f} 1-0 {q['diff']:+.3f} t {q['t']:.2f} p {q['p']:.3f} N {q['n0']}+{q['n1']}")
pd.to_pickle(T2C1,'table2_table3_col1.pkl')
