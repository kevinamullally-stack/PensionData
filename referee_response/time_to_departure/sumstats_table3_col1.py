exec(open('table3_lib.py').read())
S['Elite_inst']=S.Elite_inst.fillna(0)
def stata_pct(v,p):
    v=np.sort(v); n=len(v); h=n*p/100
    return (v[int(h)-1]+v[int(h)])/2 if abs(h-round(h))<1e-9 else v[int(np.ceil(h))-1]
FULL=C1+C2+C3                     # Table III column 1 controls
SUMC2={}
for y,lab in [('b_AB','Benchmark-Adjusted Return, updated (%)'),('peer_adj_ret100','Peer-Adjusted Return (%)'),('bench_adj_ret_pct','Benchmark-Adjusted Return, original (%)')]:
    for fe in ['fy','fye_id']:
        m=pf.feols(f"{y} ~ conf_pen_vendor + {' + '.join(FULL)} | {fe}",data=S)       # column 1; e(sample) after singleton removal
        idx=m._data.index if hasattr(m,'_data') and m._data is not None else None
        d_=S.dropna(subset=[y,'conf_pen_vendor']+FULL)
        d_=d_[d_[fe].map(d_[fe].value_counts())>1]
        assert len(d_)==m._N, (len(d_),m._N)
        x=d_[y].values
        SUMC2[(y,fe)]=dict(label=lab,N=len(x),mean=x.mean(),sd=x.std(ddof=1),p10=stata_pct(x,10),p25=stata_pct(x,25),p50=stata_pct(x,50),p75=stata_pct(x,75),p90=stata_pct(x,90),conf=int(d_.conf_pen_vendor.sum()))
        q=SUMC2[(y,fe)]; print(f"{lab:42s} {fe:6s} N {q['N']:5d} mean {q['mean']:.2f} sd {q['sd']:.2f} p10 {q['p10']:.2f} p25 {q['p25']:.2f} p50 {q['p50']:.2f} p75 {q['p75']:.2f} p90 {q['p90']:.2f} | conflicted {q['conf']}")
pd.to_pickle(SUMC2,'sumstats_table3_col1.pkl')
# investment return (%) on the peer-adjusted and benchmark-adjusted column 1 samples
for dep,lab in [('peer_adj_ret100','Peer-adjusted column 1 sample'),('b_AB','Benchmark-adjusted column 1 sample')]:
    for fe in ['fy','fye_id']:
        d_=S.dropna(subset=[dep,'conf_pen_vendor']+FULL); d_=d_[d_[fe].map(d_[fe].value_counts())>1]
        x=d_.invret100.values
        SUMC2[('invret100_'+dep,fe)]=dict(label='Investment Return (%)',sample=lab,N=len(x),mean=x.mean(),sd=x.std(ddof=1),p10=stata_pct(x,10),p25=stata_pct(x,25),p50=stata_pct(x,50),p75=stata_pct(x,75),p90=stata_pct(x,90))
pd.to_pickle(SUMC2,'sumstats_table3_col1.pkl')
