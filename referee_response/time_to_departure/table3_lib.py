import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np, pyfixest as pf
from scipy import stats
d=pd.read_pickle('panel.pkl')
S=d[(d.cio_dum==1)&(d.fy<=2020)&(d.curr1==0)].copy()
for q in [5,10]:
    S[f'last{q}']=S.conf_cio.astype(float)
    S.loc[S.year_departs.notna()&(S.conf_cio==1)&(S.fy<=S.year_departs-q),f'last{q}']=0.0
C1=['l_invret','size','l_fund']; C2=['l_eq','l_fi','l_re','l_pe','l_hf','l_alt','l_comd','l_cash']; C3=['fincenter1']; C4=['l_log_cio_age','l_log_cio_tenure','prior_private_exp','Elite_inst']; C5=['l_sib1','wstate_political']
def cols(fe):
    full=C1+C2+C3+C4+C5
    return [dict(x='conf_pen_vendor',ctrl=C1+C2+C3,fe=fe,plan='No',year='Yes',lastn=''),
            dict(x='conf_pen_vendor',ctrl=full,fe=fe,plan='No',year='Yes',lastn=''),
            dict(x='conf_pen_vendor',ctrl=full,fe='ppd_id',plan='Yes',year='No',lastn=''),
            dict(x='conf_pen_vendor',ctrl=full,fe='ppd_id + '+fe,plan='Yes',year='Yes',lastn=''),
            dict(x='last5',ctrl=full,fe=fe,plan='No',year='Yes',lastn='5'),
            dict(x='last10',ctrl=full,fe=fe,plan='No',year='Yes',lastn='10')]
try: RAW=pf.ssc(adj=False,fixef_k='none',cluster_adj=False)
except TypeError: RAW=pf.ssc(k_adj=False,k_fixef='none',G_adj=False)
def run(y,col,data=None):
    data=S if data is None else data
    rhs=' + '.join([col['x']]+col['ctrl'])
    f=f'{y} ~ {rhs} | {col["fe"]}'
    fits={cl:pf.feols(f,data=data,vcov={'CRV1':cl},ssc=RAW) for cl in ['ppd_id','fy','py']}
    m=fits['ppd_id']; V=np.asarray(fits['ppd_id']._vcov)+np.asarray(fits['fy']._vcov)-np.asarray(fits['py']._vcov)
    N=m._N; names=list(m._coefnames); G=min(int(fits['ppd_id']._G[0]),int(fits['fy']._G[0])); K=len(names)+1
    V*=(N-1)/(N-K)*G/(G-1); w,Q=np.linalg.eigh((V+V.T)/2)
    if w.min()<0: V=(Q*np.clip(w,0,None))@Q.T
    b=np.asarray(m._beta_hat)
    est={('conf' if n==col['x'] else n):(float(b[i]),float(np.sqrt(max(V[i,i],0)))) for i,n in enumerate(names)}
    adj=float(pf.feols(f,data=data,vcov='iid')._adj_r2)
    return dict(est=est,N=int(N),G=G,Gp=int(fits['ppd_id']._G[0]),Gy=int(fits['fy']._G[0]),adjr2=adj,col=col)
def st(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def cell(b,se,G): t=b/se; p=2*stats.t.sf(abs(t),G-1); return f"{b:.3f}{st(p)} ({t:.2f})"
