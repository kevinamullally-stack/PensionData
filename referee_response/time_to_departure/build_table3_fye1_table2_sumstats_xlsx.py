import pandas as pd, numpy as np
from scipy import stats
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
D=pd.read_pickle('table3_fye1_table2_sumstats.pkl'); RES0=D['RES']; UNI=D['UNI']; SUM=D['SUM']; YS=D['YS']; NT=D['NT']
TNR='Times New Roman'; SZ=10.5
F=Font(name=TNR,size=SZ); FB=Font(name=TNR,size=SZ,bold=True); FI=Font(name=TNR,size=SZ,italic=True)
thin=Side(style='thin'); CENTER=Alignment(horizontal='center',vertical='center',wrap_text=True); RIGHT=Alignment(horizontal='right',vertical='center'); LEFT=Alignment(horizontal='left',vertical='center',wrap_text=True); JUST=Alignment(horizontal='justify',wrap_text=True,vertical='top')
def st(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def put(ws,r,c,v,font=F,al=RIGHT): x=ws.cell(row=r,column=c,value=v); x.font=font; x.alignment=al; return x
def rule(ws,r,n,top=False):
    for c in range(1,n+1): ws.cell(row=r,column=c).border=Border(top=thin) if top else Border(bottom=thin)
LAB={'conf':'Conflicted CIO (0/1)','l_invret':'Investment Return (t-1)','size':'Log (Plan Size) (t-1)','l_fund':'Funding Ratio (t-1)','l_eq':'Equity Allocation (t-1)','l_fi':'Fixed Income Allocation (t-1)','l_re':'Real Estate Allocation (t-1)','l_pe':'Private Equity Allocation (t-1)','l_hf':'Hedge Fund Allocation (t-1)','l_alt':'Misc. Alternatives Allocation (t-1)','l_comd':'Commodities Allocation (t-1)','l_cash':'Cash Allocation (t-1)','fincenter1':'Financial Center (0/1)','l_log_cio_age':'Log (CIO Age) (t-1)','l_log_cio_tenure':'Log (CIO Tenure) (t-1)','prior_private_exp':'CIO Prior Private Experience (0/1)','Elite_inst':'CIO Attended Elite College (0/1)','l_sib1':'Separate Investment Board (0/1)','wstate_political':'% Political Appointees on Board'}
wb=Workbook()
# ---------------- Table III with fiscal-year-end FE ----------------
for ver,sname,cl_txt in [('fye_cl_fye','Table III (FYE FE)','standard errors double clustered by plan and fiscal-year-end date, as in the do-file'),('fye_cl_fy','Table III (FYE FE, plan-FY cl.)','standard errors double clustered by plan and fiscal year (robustness)')]:
  RES={('fye_id',y):RES0[(ver,y)] for y,_ in YS}
  ws=wb.active if ver=='fye_cl_fye' else wb.create_sheet(); ws.title=sname; ws.sheet_view.showGridLines=False
  ws.column_dimensions['A'].width=38
  for j in range(2,8): ws.column_dimensions[L(j)].width=15
  ws['A1']='Table III: Conflicted CIO and Plan Performance Regressions, Fiscal-Year-End Date Fixed Effects'; ws['A1'].font=FB
  note=("This table repeats Table III with fiscal-year-end date fixed effects in place of fiscal-year fixed effects. The dependent variable in Panel A is Peer-Adjusted Return; in Panel B it is Benchmark-Adjusted Return, the plan's return minus its policy benchmark (the benchmark reported in the plan's financial report or, where none is reported, the inferred benchmark graded A or B). "
        "Conflicted CIO equals 1 for all years before the CIO departs for a position in a private asset management firm; columns 5 and 6 set it to 1 only in the last 5 or 10 years before departure. Column 3 has plan fixed effects only and is identical to Table III. The other variables are as defined in Table I. "
        "t-statistics in parentheses; "+cl_txt+". ***, **, and * denote significance at the 1%, 5%, and 10% level.")
  ws.merge_cells('A2:G2'); ws['A2']=note; ws['A2'].font=F; ws['A2'].alignment=JUST; ws.row_dimensions[2].height=14*(len(note)//115+1)
  r=4
  for pi,(y,yl) in enumerate(YS):
      regs=RES[('fye_id',y)]
      ws.cell(row=r,column=1,value=f"Panel {'AB'[pi]}. {yl}").font=FB; r+=1
      for j in range(6): put(ws,r,2+j,f'({j+1})',F,CENTER)
      rule(ws,r,7,top=True); r+=1
      for j in range(6): put(ws,r,2+j,'Peer-adj. Ret. (t)' if pi==0 else 'Bench-adj. Ret. (t)',F,CENTER)
      rule(ws,r,7); r+=1
      for v,l in LAB.items():
          if not any(v in x['est'] for x in regs): continue
          put(ws,r,1,l,FB if v=='conf' else F,LEFT)
          for j,x in enumerate(regs):
              if v not in x['est']: continue
              b,se=x['est'][v]; t=b/se; p=2*stats.t.sf(abs(t),x['G']-1)
              put(ws,r,2+j,f"{b:.3f}{st(p)}",FB if v=='conf' else F); put(ws,r+1,2+j,f"({t:.2f})")
          r+=2
      r+=1
      for lab,vals in [('Observations',[f"{x['N']:,}" for x in regs]),('Adjusted R-squared',[f"{x['adjr2']:.3f}" for x in regs]),('Plan FE',[x['col']['plan'] for x in regs]),
                       ('Fiscal-year-end FE',[x['col']['year'] for x in regs]),('Last n years',[x['col']['lastn'] for x in regs])]:
          put(ws,r,1,lab,F,LEFT)
          for j,v in enumerate(vals): put(ws,r,2+j,v,F,RIGHT if lab in ('Observations','Adjusted R-squared') else CENTER)
          r+=1
      rule(ws,r-1,7); r+=2
  ws.page_setup.orientation='portrait'; ws.sheet_properties.pageSetUpPr.fitToPage=True; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0
# ---------------- Table II ----------------
ws=wb.create_sheet('Table II (univariate)'); ws.sheet_view.showGridLines=False
for j,w_ in enumerate([22,20,24,24]): ws.column_dimensions[L(1+j)].width=w_
ws['A1']='Table II: Conflicted CIOs and Investment Performance, Univariate Results'; ws['A1'].font=FB
note=(f"Mean returns (%) for plan-years with and without a Conflicted CIO, the difference, and the t-statistic of a two-sample t-test (Stata ttest, by(conf_pen_vendor)), in the Table I-II sample of the do-file (curr1 = 0, cio_dum = 1, fy <= 2020, no missing CIO, plan or allocation variables; {NT:,} plan-years). "
      "Benchmark-Adjusted Return (updated) is the plan's return minus its policy benchmark (reported in the plan's financial report, else inferred grade A or B). The original Benchmark-Adjusted Return and Peer-Adjusted Return columns reproduce the published Table II. ***, **, and * denote significance at the 1%, 5%, and 10% level.")
ws.merge_cells('A2:D2'); ws['A2']=note; ws['A2'].font=F; ws['A2'].alignment=JUST; ws.row_dimensions[2].height=14*(len(note)//80+1)
r=4
H=['Conflicted CIO','Peer-Adj. Return','Bench-Adj. Return (updated)','Bench-Adj. Return (original)']
for j,h in enumerate(H): put(ws,r,1+j,h,F,CENTER)
rule(ws,r,4,top=True); rule(ws,r,4); ws.row_dimensions[r].height=30; r+=1
ys=['peer_adj_ret100','b_AB','bench_adj_ret_pct']
for lab,fn in [('0',lambda q:f"{q['m0']:.2f}%"),('1',lambda q:f"{q['m1']:.2f}%"),('1 - 0',lambda q:f"{q['diff']:.3f}%{st(q['p'])}"),('t-stat',lambda q:f"{q['t']:.2f}"),('N (0 / 1)',lambda q:f"{q['n0']:,} / {q['n1']:,}")]:
    put(ws,r,1,lab,FB if lab=='1 - 0' else F,CENTER)
    for j,y in enumerate(ys): put(ws,r,2+j,fn(UNI[y]),FB if (lab=='1 - 0' and y=='b_AB') else F)
    r+=1
rule(ws,r-1,4)
# ---------------- summary statistics ----------------
ws=wb.create_sheet('Summary statistics'); ws.sheet_view.showGridLines=False
ws.column_dimensions['A'].width=40
for j in range(2,10): ws.column_dimensions[L(j)].width=10
ws['A1']='Table I, Panel C (excerpt): Pension Plan Performance Variables'; ws['A1'].font=FB
note=(f"Summary statistics in the Table I-II sample of the do-file ({NT:,} plan-years), computed as tabstat (Stata percentile definition). Benchmark-Adjusted Return (updated) is the plan's return minus its policy benchmark (reported, else inferred grade A or B); the other two rows reproduce the published Table I.")
ws.merge_cells('A2:I2'); ws['A2']=note; ws['A2'].font=F; ws['A2'].alignment=JUST; ws.row_dimensions[2].height=44
r=4; H=['','N','Mean','SD','p10','p25','p50','p75','p90']
for j,h in enumerate(H): put(ws,r,1+j,h,FB,CENTER)
rule(ws,r,9,top=True); rule(ws,r,9); r+=1
for y,lab in [('peer_adj_ret100','Peer-Adjusted Return (%)'),('b_AB','Benchmark-Adjusted Return, updated (%)'),('bench_adj_ret_pct','Benchmark-Adjusted Return, original (%)')]:
    q=SUM[y]; bold=FB if y=='b_AB' else F; put(ws,r,1,lab,bold,LEFT)
    for j,k in enumerate(['N','mean','sd','p10','p25','p50','p75','p90']): put(ws,r,2+j,f"{q[k]:,}" if k=='N' else f"{q[k]:.2f}",bold)
    r+=1
rule(ws,r-1,9)
# ---------------- summary statistics on the Table III column 1 sample ----------------
C1S=pd.read_pickle('sumstats_table3_col1.pkl')
ws=wb.create_sheet('Sum stats (Table III col 1)'); ws.sheet_view.showGridLines=False
ws.column_dimensions['A'].width=48; ws.column_dimensions['B'].width=12
for j in range(3,11): ws.column_dimensions[L(j)].width=10
ws['A1']='Summary Statistics on the Table III Column 1 Sample'; ws['A1'].font=FB
note=("Each return variable is summarized on the plan-years used in Table III, column 1, with that variable as the dependent variable (Table III sample with the column 1 controls observed: lagged investment return, log plan size, lagged funding ratio, lagged allocations and financial center). Investment Return is summarized on the peer-adjusted column 1 sample (Panel A) and, for reference, on the benchmark-adjusted column 1 sample (Panel B). "
      "'Year FE' is the sample of the published specification (absorb(fy)); 'FYE FE' drops the few singleton fiscal-year-end groups (absorb(fye1)). Percentiles use Stata's definition. Benchmark-Adjusted Return (updated) is the plan's return minus its policy benchmark (reported, else inferred grade A or B).")
ws.merge_cells('A2:J2'); ws['A2']=note; ws['A2'].font=F; ws['A2'].alignment=JUST; ws.row_dimensions[2].height=58
r=4; H=['','Sample','N','Mean','SD','p10','p25','p50','p75','p90']
for j,h in enumerate(H): put(ws,r,1+j,h,FB,CENTER)
rule(ws,r,10,top=True); rule(ws,r,10); r+=1
LBL={'invret100_peer_adj_ret100':'Investment Return (%), peer-adj. column 1 sample','invret100_b_AB':'Investment Return (%), bench-adj. column 1 sample'}
for y in ['b_AB','peer_adj_ret100','invret100_peer_adj_ret100','invret100_b_AB','bench_adj_ret_pct']:
    for fe,fl in [('fy','Year FE'),('fye_id','FYE FE')]:
        q=C1S[(y,fe)]; bold=FB if (fe=='fy' and y in ('b_AB','peer_adj_ret100','invret100_peer_adj_ret100')) else F
        put(ws,r,1,LBL.get(y,q['label']) if fe=='fy' else '',bold,LEFT); put(ws,r,2,fl,bold,CENTER)
        for j,k in enumerate(['N','mean','sd','p10','p25','p50','p75','p90']): put(ws,r,3+j,f"{q[k]:,}" if k=='N' else f"{q[k]:.2f}",bold)
        r+=1
rule(ws,r-1,10)
# ---------------- Table II on the Table III column 1 sample ----------------
T2=pd.read_pickle('table2_table3_col1.pkl')
ws=wb.create_sheet('Table II (Table III col 1)'); ws.sheet_view.showGridLines=False
for j,w_ in enumerate([22,20,24,24]): ws.column_dimensions[L(1+j)].width=w_
ws['A1']='Table II: Conflicted CIOs and Investment Performance, Univariate Results, Table III Column 1 Sample'; ws['A1'].font=FB
note=("Mean returns (%) for plan-years with and without a Conflicted CIO, the difference, and the t-statistic of a two-sample t-test (Stata ttest, by(conf_pen_vendor)). Each variable is tested on the plan-years used in Table III, column 1 (year fixed effects), with that variable as the dependent variable. "
      "Benchmark-Adjusted Return (updated) is the plan's return minus its policy benchmark (reported, else inferred grade A or B). ***, **, and * denote significance at the 1%, 5%, and 10% level.")
ws.merge_cells('A2:D2'); ws['A2']=note; ws['A2'].font=F; ws['A2'].alignment=JUST; ws.row_dimensions[2].height=14*(len(note)//80+1)
r=4
for j,h in enumerate(['Conflicted CIO','Peer-Adj. Return','Bench-Adj. Return (updated)','Bench-Adj. Return (original)']): put(ws,r,1+j,h,F,CENTER)
rule(ws,r,4,top=True); rule(ws,r,4); ws.row_dimensions[r].height=30; r+=1
for lab,fn in [('0',lambda q:f"{q['m0']:.2f}%"),('1',lambda q:f"{q['m1']:.2f}%"),('1 - 0',lambda q:f"{q['diff']:.3f}%{st(q['p'])}"),('t-stat',lambda q:f"{q['t']:.2f}"),('N (0 / 1)',lambda q:f"{q['n0']:,} / {q['n1']:,}")]:
    put(ws,r,1,lab,FB if lab=='1 - 0' else F,CENTER)
    for j,y in enumerate(['peer_adj_ret100','b_AB','bench_adj_ret_pct']): put(ws,r,2+j,fn(T2[(y,'fy')]),FB if (lab=='1 - 0' and y=='b_AB') else F)
    r+=1
rule(ws,r-1,4)
# ---------------- Table II with year fixed effects ----------------
T2FE=pd.read_pickle('table2_yearfe.pkl')
ws=wb.create_sheet('Table II (year FE)'); ws.sheet_view.showGridLines=False
for j,w_ in enumerate([40,20,24,24]): ws.column_dimensions[L(1+j)].width=w_
ws['A1']='Table II: Conflicted CIOs and Investment Performance, Univariate Results with Year Fixed Effects'; ws['A1'].font=FB
note=("The 1 - 0 row is the coefficient on Conflicted CIO from a regression of the return on Conflicted CIO and fiscal-year fixed effects only (no other controls), i.e., the conflicted minus non-conflicted difference in returns within the same fiscal year. "
      "The group means are year-adjusted (predictive margins, as from Stata's margins after regress y i.conf_pen_vendor i.fy): each group's average return evaluated over the sample's mix of fiscal years, so they differ by exactly the 1 - 0 estimate; raw group means are shown as memo items. "
      "Panel A uses the plan-years of Table III, column 1, for each return variable; Panel B uses the Table I-II sample of the do-file (nmiss = 0). t-statistics use standard errors double clustered by plan and year; the last row reports t-statistics with standard errors clustered by plan only. "
      "Benchmark-Adjusted Return (updated) is the plan's return minus its policy benchmark (reported, else inferred grade A or B). ***, **, and * denote significance at the 1%, 5%, and 10% level.")
ws.merge_cells('A2:D2'); ws['A2']=note; ws['A2'].font=F; ws['A2'].alignment=JUST; ws.row_dimensions[2].height=14*(len(note)//85+1)
r=4
for samp,title in [('col1','Panel A. Table III column 1 sample'),('nmiss','Panel B. Table I-II sample (nmiss = 0)')]:
    ws.cell(row=r,column=1,value=title).font=FB; r+=1
    for j,h in enumerate(['','Peer-Adj. Return','Bench-Adj. Return (updated)','Bench-Adj. Return (original)']): put(ws,r,1+j,h,F,CENTER)
    rule(ws,r,4,top=True); rule(ws,r,4); ws.row_dimensions[r].height=30; r+=1
    for lab,fn in [('Conflicted CIO = 0 (year-adjusted mean)',lambda q:f"{q['adj0']:.2f}%"),('Conflicted CIO = 1 (year-adjusted mean)',lambda q:f"{q['adj1']:.2f}%"),
                   ('1 - 0 (within year)',lambda q:f"{q['b']:.3f}%{st(q['p'])}"),('t-stat (plan and year clusters)',lambda q:f"{q['t']:.2f}"),
                   ('t-stat (plan clusters)',lambda q:f"{q['tp']:.2f}"),('Observations (conflicted)',lambda q:f"{q['N']:,} ({q['n1']})"),
                   ('Memo: raw mean, Conflicted CIO = 0',lambda q:f"{q['raw0']:.2f}%"),('Memo: raw mean, Conflicted CIO = 1',lambda q:f"{q['raw1']:.2f}%")]:
        bold=lab.startswith('1 - 0')
        put(ws,r,1,lab,FB if bold else (FI if lab.startswith('Memo') else F),LEFT)
        for j,y in enumerate(['peer_adj_ret100','b_AB','bench_adj_ret_pct']): put(ws,r,2+j,fn(T2FE[(samp,y)]),FB if (bold and y=='b_AB') else (FI if lab.startswith('Memo') else F))
        r+=1
    rule(ws,r-1,4); r+=2
for ws_ in wb.worksheets:
    ws_.page_setup.orientation='landscape' if ws_.title=='Summary statistics' else 'portrait'; ws_.sheet_properties.pageSetUpPr.fitToPage=True; ws_.page_setup.fitToWidth=1; ws_.page_setup.fitToHeight=0
out='/home/user/PensionData/referee_response/time_to_departure/table3_fye1_table2_sumstats.xlsx'; wb.save(out); print('saved',out)
