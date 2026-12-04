# Rebuild the Table III analysis panel from data_v3_3 (uploaded .sas7bdat) and the updated benchmark-adjusted return
import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np
import sys; U=(sys.argv[1].rstrip('/')+'/') if len(sys.argv)>1 else './'   # folder with data_v3_3.sas7bdat and bench_adj_ret_AB.csv
d=pd.read_sas(U+'data_v3_3.sas7bdat',encoding='latin-1')
for c in ['ppd_id','fy']: d[c]=d[c].astype(int)
b=pd.read_csv(U+'bench_adj_ret_AB.csv').rename(columns={'bench_adj_ret':'b_AB'})
assert not b.duplicated(['ppd_id','fy']).any()
d=d.merge(b,on=['ppd_id','fy'],how='left')
# scaling as in the main do-file (percent)
d['peer_adj_ret100']=100*d.peer_adj_ret
d['bench_adj_ret_pct']=100*d.bench_adj_ret                      # original benchmark-adjusted return (paper's current Panel B)
d['invret100']=100*d.investmentreturn_1yr; d['fund100']=100*d.ActFundedRatio_GASB
AL={'eq':'EQTotal_Actl','fi':'FITotal_Actl','re':'RETotal_Actl','pe':'PETotal_Actl','hf':'HFTotal_Actl','alt':'AltMiscTotal_Actl','comd':'COMDTotal_Actl','cash':'CashTotal_Actl'}
for k,v in AL.items(): d[k+'100']=100*d[v]
d['log_cio_age']=np.log(1+d.cio_age); d['log_cio_tenure']=np.log(1+d.cio_tenure)
# one-year lags within plan (Stata L. with tsset ppd_id fy: the previous fiscal year's value, missing if that year is absent)
src={'l_invret':'invret100','l_fund':'fund100','l_sib1':'sib1','l_log_cio_age':'log_cio_age','l_log_cio_tenure':'log_cio_tenure'}
src.update({'l_'+k:k+'100' for k in AL})
lag=d[['ppd_id','fy']+list(src.values())].copy(); lag['fy']=lag.fy+1
lag=lag.rename(columns={v:k for k,v in src.items()})
d=d.merge(lag,on=['ppd_id','fy'],how='left')
d['py']=d.ppd_id*10000+d.fy; d['fye_id']=d.fye1.astype(str)
d.to_pickle('panel.pkl'); print('panel', d.shape, '| b_AB non-missing', int(d.b_AB.notna().sum()))
