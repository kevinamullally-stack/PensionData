import pandas as pd, numpy as np
from scipy import stats
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
D=pd.read_pickle('table3_fye1_table2_sumstats.pkl'); RES=D['RES']; UNI=D['UNI']; SUM=D['SUM']; YS=D['YS']; NS=D['NS']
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
ws=wb.active; ws.title='Table III (FYE FE)'; ws.sheet_view.showGridLines=False
ws.column_dimensions['A'].width=38
for j in range(2,8): ws.column_dimensions[L(j)].width=15
ws['A1']='Table III: Conflicted CIO and Plan Performance Regressions, Fiscal-Year-End Date Fixed Effects'; ws['A1'].font=FB
note=("This table repeats Table III with fiscal-year-end date fixed effects in place of fiscal-year fixed effects. The dependent variable in Panel A is Peer-Adjusted Return; in Panel B it is Benchmark-Adjusted Return, the plan's return minus its policy benchmark (the benchmark reported in the plan's financial report or, where none is reported, the inferred benchmark graded A or B). "
      "Conflicted CIO equals 1 for all years before the CIO departs for a position in a private asset management firm; columns 5 and 6 set it to 1 only in the last 5 or 10 years before departure. Column 3 has plan fixed effects only and is identical to Table III. The other variables are as defined in Table I. "
      "t-statistics in parentheses; standard errors double clustered by plan and year. ***, **, and * denote significance at the 1%, 5%, and 10% level.")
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
for j,w_ in enumerate([30,18,22,22]): ws.column_dimensions[L(1+j)].width=w_
ws['A1']='Table II: Conflicted CIOs and Investment Performance, Univariate Results (Updated Benchmark-Adjusted Return)'; ws['A1'].font=FB
note=(f"Mean returns (%) for plan-years with and without a Conflicted CIO in the Table III sample ({NS['rows']:,} plan-years), the difference, and the t-statistic of a two-sample t-test. "
      "Benchmark-Adjusted Return (updated) is the plan's return minus its policy benchmark (reported, else inferred grade A or B); the original Benchmark-Adjusted Return is shown on the same sample for comparison, and Peer-Adjusted Return for reference. "
      "Panel A uses the variables as in the Table III regressions; Panel B winsorizes each variable at the 1% and 99% levels. ***, **, and * denote significance at the 1%, 5%, and 10% level.")
ws.merge_cells('A2:D2'); ws['A2']=note; ws['A2'].font=F; ws['A2'].alignment=JUST; ws.row_dimensions[2].height=14*(len(note)//80+1)
r=4
for wins,title in [(False,'Panel A. Not winsorized (as in the Table III regressions)'),(True,'Panel B. Winsorized at 1% and 99%')]:
    ws.cell(row=r,column=1,value=title).font=FB; r+=1
    H=['Conflicted CIO','Bench-Adj. Return (updated)','Bench-Adj. Return (original)','Peer-Adj. Return']
    for j,h in enumerate(H): put(ws,r,1+j,h,F,CENTER)
    rule(ws,r,4,top=True); rule(ws,r,4); ws.row_dimensions[r].height=30; r+=1
    ys=['b_AB','bench_adj_ret_pct','peer_adj_ret100']
    for lab,fn in [('0',lambda q:f"{q['m0']:.2f}%"),('1',lambda q:f"{q['m1']:.2f}%"),('1 - 0',lambda q:f"{q['diff']:.2f}%{st(q['p'])}"),('t-stat',lambda q:f"{q['t']:.2f}"),('N (0 / 1)',lambda q:f"{q['n0']:,} / {q['n1']:,}")]:
        put(ws,r,1,lab,FB if lab=='1 - 0' else F,CENTER)
        for j,y in enumerate(ys): put(ws,r,2+j,fn(UNI[(y,wins)]),FB if lab=='1 - 0' else F)
        r+=1
    rule(ws,r-1,4); r+=2
# ---------------- summary statistics ----------------
ws=wb.create_sheet('Summary statistics'); ws.sheet_view.showGridLines=False
ws.column_dimensions['A'].width=44
for j in range(2,10): ws.column_dimensions[L(j)].width=10
ws['A1']='Table I, Panel C (excerpt): Updated Benchmark-Adjusted Return'; ws['A1'].font=FB
note=(f"Summary statistics for the Table III sample ({NS['rows']:,} plan-years). Benchmark-Adjusted Return (updated) is the plan's return minus its policy benchmark (reported, else inferred grade A or B). Rows marked 'winsorized' winsorize at the 1% and 99% levels, as in the Table I note.")
ws.merge_cells('A2:I2'); ws['A2']=note; ws['A2'].font=F; ws['A2'].alignment=JUST; ws.row_dimensions[2].height=44
r=4; H=['','N','Mean','SD','p10','p25','p50','p75','p90']
for j,h in enumerate(H): put(ws,r,1+j,h,FB,CENTER)
rule(ws,r,9,top=True); rule(ws,r,9); r+=1
for y,lab in [('b_AB','Benchmark-Adjusted Return, updated (%)'),('bench_adj_ret_pct','Benchmark-Adjusted Return, original (%)'),('peer_adj_ret100','Peer-Adjusted Return (%)')]:
    for wins in [False,True]:
        q=SUM[(y,wins)]; put(ws,r,1,lab+(' winsorized' if wins else ''),FB if (y=='b_AB' and not wins) else F,LEFT)
        for j,k in enumerate(['N','mean','sd','p10','p25','p50','p75','p90']): put(ws,r,2+j,f"{q[k]:,}" if k=='N' else f"{q[k]:.2f}",FB if (y=='b_AB' and not wins) else F)
        r+=1
rule(ws,r-1,9)
for ws_ in wb.worksheets:
    ws_.page_setup.orientation='landscape' if ws_.title=='Summary statistics' else 'portrait'; ws_.sheet_properties.pageSetUpPr.fitToPage=True; ws_.page_setup.fitToWidth=1; ws_.page_setup.fitToHeight=0
out='/home/user/PensionData/referee_response/time_to_departure/table3_fye1_table2_sumstats.xlsx'; wb.save(out); print('saved',out)
