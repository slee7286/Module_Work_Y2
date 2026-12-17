"""Create an independent, fully linked study model. Course data never becomes executable code."""
from test_model import root,d,m,stem,tabs,L,xl,sys
from openpyxl.styles import Alignment,Font,PatternFill,Border,Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.worksheet.page import PageMargins
from openpyxl.formatting.rule import CellIsRule,ColorScaleRule
from openpyxl.comments import Comment
from openpyxl.workbook.properties import CalcProperties
navy='153249';teal='006965';muted='435E70';blue='174C94';mint='D9F1E9';sky='E8F2FE';pale='F0F6F6';gold='FFF0CE';rust='853F1D';white='FFFFFF'
num='#,##0.00;[Red](#,##0.00);"–"';integer='#,##0;[Red](#,##0);"–"';money='"$"#,##0.00;[Red]("$"#,##0.00);"$0.00"';rate='0.00%';prec='0.00000%';ratio='0.00000"x"';mill='#,##0.000';val='#,##0.00000'
wb=xl.Workbook();wb.remove(wb.active);wb.calculation=CalcProperties(calcMode='auto',fullCalcOnLoad=True,forceFullCalc=True);wb.properties.title='DV Press | Section 13';wb.properties.creator='BUSI50004 study materials'
S={t:wb.create_sheet(t) for t in tabs}
def fill(c):return PatternFill('solid',fgColor=c)
def put(w,row,j,x,fmt=None,bg=None,fg=navy,bold=False,size=11,align=None,end=None,wrap=False):
    if end and end>j:w.merge_cells(start_row=row,start_column=j,end_row=row,end_column=end)
    a=w.cell(row,j);a.value=x;a.font=Font(name='Liberation Sans',size=size,bold=bold,color=fg)
    if bg:a.fill=fill(bg)
    a.alignment=Alignment(vertical='center',horizontal=align or ('right' if fmt else 'left'),wrap_text=wrap,indent=0 if align=='center' else 1)
    if fmt:a.number_format=fmt
    return a

def line(w,r,txt,bg=pale,fg=muted,height=32,bold=False,size=11,start=1):
    put(w,r,start,txt,None,bg,fg,bold,size,end=w.width,wrap=True);w.row_dimensions[r].height=height

def bar(w,r,txt):line(w,r,txt,teal,white,23,True,10)
def headers(w,r,items,h=32):
    for j,v in enumerate(items,1):put(w,r,j,v,bg=navy,fg=white,bold=True,size=10,align='center',wrap=True)
    w.row_dimensions[r].height=h

def link(w,r,j,text,dest,end=None,bg=pale):
    v=put(w,r,j,text,bg=bg,fg=teal,bold=True,end=end,size=11);v.hyperlink=Hyperlink(ref=v.coordinate,location="'"+dest+"'!A1",display=text,tooltip='Go to '+dest)
    v.font=Font(name='Liberation Sans',size=11,bold=True,color=teal,underline='single')

def page(tab,title,desc,widths,last,freeze='B6',wide=False):
    w=S[tab];w.width=len(widths);w.sheet_view.showGridLines=False;w.sheet_view.zoomScale=85 if wide else 95;w.freeze_panes=freeze
    w.sheet_properties.pageSetUpPr.fitToPage=True;w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=1;w.page_setup.orientation='landscape' if wide else 'portrait';w.page_setup.paperSize=w.PAPERSIZE_A4
    w.sheet_properties.tabColor=teal if tab in ['Start','Practice'] else ('3F71AD' if tab in ['Accounts','Inputs'] else navy)
    w.print_area=f'A1:{L(w.width)}{last}';w.print_options.horizontalCentered=True;w.page_margins=PageMargins(left=.29,right=.29,top=.32,bottom=.49,header=.12,footer=.2)
    w.oddFooter.left.text='BUSI50004    /    DV PRESS    /    SECTION 13';w.oddFooter.right.text=tab+'    •    &P / &N'
    for j,v in enumerate(widths,1):w.column_dimensions[L(j)].width=v
    for r in range(1,last+1):w.row_dimensions[r].height=24
    line(w,1,f'{tabs.index(tab)+1:02}   /   {title}',navy,white,38,True,17);line(w,2,desc,pale,muted,38)
    if tab!='Start':link(w,3,1,'‹ Start','Start');link(w,3,2,'Practice' if tab!='Practice' else 'Inputs','Practice' if tab!='Practice' else 'Inputs',3);link(w,3,4,'Next: '+tabs[(tabs.index(tab)+1)%len(tabs)],tabs[(tabs.index(tab)+1)%len(tabs)],w.width)
    w.row_dimensions[4].height=8
    return w

def source(a,detail):a.comment=Comment(detail,'Section 13 • source map');a.comment.width=300;a.comment.height=84

def inputcell(w,r,j,x,fmt,note):
    a=put(w,r,j,x,fmt,sky,blue,False,10);source(a,note);return a

def guard(w,addr,low,high):
    rule=DataValidation(type='decimal',operator='between',formula1=str(low),formula2=str(high),allow_blank=False,showErrorMessage=True);rule.errorTitle='Check the units';rule.error='Enter a number inside the stated range. Type rates with a % sign.';w.add_data_validation(rule);rule.add(addr)

def result(w,r,label,formula,fmt,desc,highlight=False,h=33):
    bg=mint if highlight else (pale if r%2==0 else white);w.row_dimensions[r].height=h
    put(w,r,1,label,bg=bg,bold=highlight,wrap=True);put(w,r,2,formula,fmt,bg,teal if highlight else navy,True);put(w,r,3,desc,bg=bg,fg=muted,size=10,end=w.width,wrap=True)

w=page('Start','What is one DV Press share worth?','Section 13   /   1 December 2026     •     An independent teaching model based on the two course spreadsheets. No external files are needed.',[22,22,22,22],25,'A5')
bar(w,4,'Your task   /   Should a buyer offer $50 a share?')
line(w,5,'First estimate the value with the business intact. Compare it with prices paid for control, a quoted share and sale of the five divisions. Decide what would make your bid too high.',height=46)
for r,key,desc in [(7,'Practice','Enter twelve answers. The check column gives feedback without revealing the solution.'),(8,'Inputs','Change one assumption at a time. Column C keeps a copy of the course settings.'),(9,'Accounts','Trace sales and costs to EBIT. Compare closing balance-sheet amounts with the previous year.'),(10,'Flows','Turn ten years of earnings into cash available to all capital providers.'),(11,'DCF','Use the discount rate to get firm value, deduct debt once and divide by shares.'),(12,'Scenarios','Test growth and discount rates. Each cell revalues all ten years and the terminal claim.'),(13,'Comps','Reproduce the selected acquisitions, then audit the Pandick sales ratio.'),(14,'Bid','Compare four methods and test the price a buyer is willing to pay.')]:
    link(w,r,1,key,key,bg=mint);line(w,r,desc,white,muted,41,start=2)
bar(w,16,'How to work')
for r,bg,fg,text in [(17,sky,blue,'Blue   /   Inputs and transcribed data. Save a practice copy first. Restore B6:B11 and B13:B20 on Inputs from column C using Paste Values; reopen a fresh copy to reset all sheets.'),(18,gold,rust,'Gold   /   Your answers. Use formulas or numbers. Start with the case settings, then change Inputs!B13 from 4% to 3%. Predict the direction before checking DCF!B19.'),(19,mint,teal,'Green   /   Calculated results. Inspect the formula bar for the workings. “Invalid” means the growth rate or another necessary input does not support a valuation.')]:line(w,r,text,bg,fg,46)
bar(w,21,'Read alongside the guide')
line(w,22,'Guide pages 1–5 follow the workbook. In the complete notes, open Section 13 on PDF page 72 (study) or 91 (cited). Practice checks follow your live model, not fixed answers.',height=43)
line(w,23,'Source key: DCF = DV-Press-DCF.xls, Tables 1–6. Comps = DV-Press-Comps.xls, Table 7. Division estimates: Section 13 handout, PDF page 19, Table 8. Cell notes give original addresses.',height=48)
line(w,24,'Amounts are in $ thousands for operations and $ millions for acquisitions and divisions. The final prices are always dollars per share.',height=34)
link(w,25,1,'Begin the exercise  ›','Practice',4)

w=page('Inputs','Read the assumptions before the answer','Column B drives the workbook. Column C is fixed. Enter 3% as 3%, not 3. The bid is a practice assumption, not a historical offer.',[25,17,17,37],24)
headers(w,5,['Assumption','Live value','Case value','Where it enters the model'])
inputs=[('Equity beta','E137','0.00','Exposure to market risk; a unitless slope.'),('Risk-free rate','E139',rate,'T-bill rate used in CAPM.'),('Market risk premium','E143',rate,'Market return less risk-free rate, not the market return itself.'),('Corporate tax','E151',rate,'Taxes on EBIT and interest tax relief.'),('Cost of debt','E162',rate,'Use the given pre-tax borrowing cost.'),('Target debt weight','E157',rate,'Target D/V sets the financing mix.'),('Target equity weight',None,rate,'Residual weight. Do not type over this formula.'),('Terminal growth','E149',rate,'Applies from year 11. Must be lower than WACC.'),('Debt today ($000)','E147',integer,'Deduct once. Use case debt, not the book balance of 15,032.'),('Shares today','E145',integer,'Actual shares, not millions or thousands.'),('Bid ($ per share)','bid',money,'Illustrative buyer offer, before deal costs.'),('EPS ($ per share)','K78',money,'DV earnings used with the quoted P/E.'),('DV sales ($m)','O78',mill,'The comparable-deals table uses last historical sales.'),('Earlier share price','H78',money,'Two months before announcement.'),('Earlier shares (000)','I78',integer,'Only for the unaffected equity benchmark.')]
for r,(label,k,fmt,desc) in enumerate(inputs,6):
    w.row_dimensions[r].height=36;put(w,r,1,label,bold=r in (13,14,15),size=10,wrap=True)
    if k is None:put(w,r,2,'=1-B11',fmt,mint,teal,True);put(w,r,3,'=1-C11',fmt,pale)
    else:
        x=50 if k=='bid' else (m if r>=17 else d)[k];origin='Independent bid exercise' if k=='bid' else ('Comps' if r>=17 else 'DCF')+'!'+k
        inputcell(w,r,2,x,fmt,origin);put(w,r,3,x,fmt,pale,muted,size=10)
    put(w,r,4,desc,fg=muted,size=10,wrap=True)
for addr,lo,hi in [('B6',0,5),('B7:B11',0,1),('B13',-.99,1),('B14',0,1e9),('B15',1,1e10),('B16:B20',0,1e9)]:guard(w,addr,lo,hi)
bar(w,22,'One change at a time')
line(w,23,'=IF(COUNT(B6:B11,B13:B20)<>14,"Missing input: fill every blue value.",IF(DCF!B7-B13<=1E-12,"Invalid: terminal growth must be below WACC.",IF(SUMPRODUCT(ABS(B6:B20-C6:C20))<1E-10,"Case settings in use on this sheet.","Scenario active: compare the blue inputs with column C.")))',mint,teal,37,True)
line(w,24,'Inputs are editable. A change in the debt weight changes the rate, not the dollar amount of debt due today. The given 8.5% debt rate takes precedence over a CAPM estimate.',height=42)

w=page('Accounts','From the forecast to operating profit','Tables 1–2   /   $ thousands. Year 0 supplies the opening balances for year 1. Costs are already negative. The green totals are formulas, not imported results.',[24]+[11.8]*11,28,'B6',True)
headers(w,5,['Year end']+['Year '+str(i) for i in range(11)],24)
fields={6:('TV Guide sales',13),7:('Other sales',14),8:('Materials',19),9:('Labour',20),10:('Production',21),11:('Selling',28),12:('Administration',29),13:('D&A expense',35),14:('Other income',39),17:('Cash',61),18:('Receivables',62),19:('Other receivables',63),20:('Inventories',64),21:('Other current assets',65),22:('Current liabilities',68),24:('Gross plant',72),25:('Deferred tax liability',90)}
for row,(label,src) in fields.items():
    put(w,row,1,label,size=10);w.row_dimensions[row].height=20
    for j in range(2,13):
        ref=L(j+3)+str(src);inputcell(w,row,j,d[ref],integer,'DCF!'+ref+' • $ thousands')
for row,title,span in [(15,'EBIT',(6,14)),(23,'Working capital',(17,22))]:
    put(w,row,1,title,bg=mint,bold=True)
    for j in range(2,13):put(w,row,j,f'=SUM({L(j)}{span[0]}:{L(j)}{span[1]})',integer,mint,teal,True,10)
bar(w,16,'Balance sheet   /   use differences between closing balances, not the balances themselves')
line(w,27,'Source: DCF!E13:O41 and E61:O90. Working capital follows this case, including constant cash. D&A means depreciation and amortisation. A dash in a numeric column means zero.',height=29)
line(w,28,'Check: increasing other sales in year 1 by 1,000 raises year 1 cash flow by 630 at a 37% tax rate, if costs and investment stay fixed.',height=26)

w=page('Flows','How much cash is available to investors?','Table 3   /   $ thousands. The change in deferred tax carries its own sign. Working capital and capital spending are positive uses to subtract.',[11,14,14,12,14,14,13,15,14,15],23,'B6',True)
headers(w,5,['Year','EBIT','After-tax EBIT','D&A added','Change in deferral','Change in WC','Capital spend','Free cash flow','Discount factor','PV today'],38)
for r in range(6,16):
    x,y=L(r-3),L(r-4);v=[r-5,f'=Accounts!{x}15',f'=B{r}*(1-Inputs!$B$9)',f'=-Accounts!{x}13']+[f'=Accounts!{x}{s}-Accounts!{y}{s}' for s in [25,23,24]]+[f'=C{r}+D{r}+E{r}-F{r}-G{r}',f'=1/(1+DCF!$B$7)^A{r}',f'=H{r}*I{r}']
    for j,z in enumerate(v,1):put(w,r,j,z,'0.00000' if j==9 else (num if j in (3,8,10) else integer),mint if j in (8,10) else (white if r%2 else pale),teal if j in (8,10) else navy,j in (8,10),10)
    w.row_dimensions[r].height=26
put(w,16,1,'Present value of years 1–10   /   cash flows paid at each year end',bg=navy,fg=white,bold=True,end=9);put(w,16,10,'=SUM(J6:J15)',num,navy,white,True,10)
bar(w,18,'Explain the signs before copying a formula')
for i,msg in enumerate(['EBIT is earnings before interest and tax. Apply tax once. Interest is not a cash-flow deduction here: financing enters through WACC.','D&A lowers taxable profit but is not a current cash payment. Add it back, then subtract the rise in gross plant as investment.','In year 4 the deferred tax liability falls. The negative amount in E9 reduces cash; subtracting a negative here would reverse the effect.','The first cash flow is one period away. J16 should match Excel NPV on DCF, before any terminal value is added.','Source: DCF!C103:L120. Columns F and G here use the opposite sign to the negative cash entries in original rows 116–117.'],19):line(w,i,msg,height=30)

w=page('DCF','From enterprise value to one share','Tables 4–6   /   Unlevered cash flows go to all providers of capital. Values are in $ thousands until the final conversion to dollars per share.',[29,18,24,24],24)
bar(w,5,'Required returns   /   use the unrounded rate')
for r,label,formula,fmt,note in [(6,'Cost of equity','=Inputs!B7+Inputs!B6*Inputs!B8',rate,'CAPM: risk-free rate plus beta times the risk premium.'),(7,'WACC','=Inputs!B12*B6+Inputs!B11*Inputs!B10*(1-Inputs!B9)',prec,'Weight equity and after-tax debt at their target market shares.'),(8,'WACC less growth','=B7-Inputs!B13',prec,'A growing perpetuity requires a positive spread.'),(10,'PV of years 1–10','=NPV(B7,Flows!H6:H15)',num,'All ten cash flows occur at year ends. Compare Flows!J16.'),(11,'Cash in year 11','=Flows!H15*(1+Inputs!B13)',num,'Grow year 10 cash once. This is not an extra date-0 payment.'),(12,'Terminal value at 10','=IF(B8>1E-12,B11/B8,"Invalid")',num,'Value at year 10 of every cash flow from year 11 onwards.'),(14,'PV of years 11 onwards','=IF(ISNUMBER(B12),B12/(1+B7)^10,"Invalid")',num,'Discount the terminal value for ten periods, not eleven.'),(15,'Firm value today','=IF(ISNUMBER(B14),B10+B14,"Invalid")',num,'Add only the two present values.'),(16,'Debt today','=Inputs!B14',num,'Use current debt, not target D/V times firm value.'),(17,'Equity value today','=IF(ISNUMBER(B15),B15-B16,"Invalid")',num,'Deduct debt once to isolate the equity claim.'),(18,'Shares outstanding','=Inputs!B15',integer,'The share count is in units, not thousands.'),(19,'Value per share','=IF(AND(ISNUMBER(B17),B18>0),1000*B17/B18,"Invalid")',money,'Convert $ thousands to dollars, then divide by shares.'),(20,'Terminal share of value','=IFERROR(B14/B15,"Invalid")','0.0%','A large terminal share makes the spread particularly important.')]:result(w,r,label,formula,fmt,note,r in (7,15,19),35)
bar(w,9,'Ten forecast years and one terminal claim');bar(w,13,'Discount to date 0   /   move from all claims to equity')
bar(w,22,'Independent checks')
result(w,23,'NPV minus manual sum','=B10-Flows!J16',num,'Zero (a dash) means the two discount calculations agree.')
line(w,24,'Original DCF: E160, E165 and E175:E183. The printed handout has an inconsistent year 11 intermediate; the calculation here uses the unrounded workbook inputs.',height=44)

w=page('Scenarios','How fragile is the valuation?','Each cell is a price in dollars per share. Read across for growth, down for WACC. The middle cell D9 follows the live DCF. These are independent scenarios.',[18,15,15,15,15,15],23,'B7')
bar(w,5,'Terminal growth across columns    /    WACC down rows')
put(w,6,1,'WACC  /  growth',bg=navy,fg=white,bold=True,size=10)
for j in range(2,7):put(w,6,j,f'=Inputs!$B$13+({j-4})*1%',rate,navy,white,True)
for r in range(7,12):
    put(w,r,1,f'=DCF!$B$7+({r-9})*0.5%',prec,navy,white,True,10);w.row_dimensions[r].height=36
    for j in range(2,7):
        g=L(j)+'$6';wacc='$A'+str(r)
        a=put(w,r,j,f'=IF(OR({wacc}-{g}<=1E-12,{wacc}<=-1,{g}<=-1,Inputs!$B$15<=0),"Invalid",(NPV({wacc},Flows!$H$6:$H$15)+Flows!$H$15*(1+{g})/({wacc}-{g})/(1+{wacc})^10-Inputs!$B$14)*1000/Inputs!$B$15)',money,pale,navy,r==9 and j==4)
        if r==9 and j==4:a.border=Border(**{k:Side(style='medium',color=teal) for k in ('top','bottom','left','right')})
w.conditional_formatting.add('B7:F11',ColorScaleRule(start_type='min',start_color='FFE6C2',mid_type='percentile',mid_value=50,mid_color='F0F5F5',end_type='max',end_color='9CDCCD'))
bar(w,13,'Read the grid before editing any assumptions')
for r,msg in enumerate(['1    At the course settings, compare C9 with D9. Only long-run growth falls, from 4% to 3%. Both prices use the same first ten cash flows.','2    Compare D7 and D11. The discount rate moves by two percentage points across those rows. Both the present value of the forecast and the terminal value change.','3    Change Inputs!B13 to 3%. D9 now shows the new live valuation. The grid moves with your assumption: the original 4% case is now one column to the right.','4    Try growth equal to WACC. “Invalid” is deliberate. The discounted infinite stream no longer converges. Restore growth to 4% afterwards.'],14):line(w,r,msg,height=54)
bar(w,19,'What moved?')
result(w,20,'Growth −1 pp','=IFERROR(C9-D9,"Invalid")',money,'Price change versus the centre. A negative value means the lower growth assumption reduces the price.',h=44)
result(w,21,'WACC +1 pp','=IFERROR(D11-D9,"Invalid")',money,'Price change if only the discount rate rises by one percentage point.',h=40)
line(w,23,'The grid varies one assumption at a time along each axis. It is a sensitivity analysis, not a probability distribution or confidence interval.',height=44)

w=page('Comps','What did other buyers pay?','Table 7   /   All monetary inputs in the three deal rows are $ millions. A pre-bid value is equity market value two months before the announcement.',[23,14,14,14,16,16,16,14],24,'B6',True)
headers(w,5,['Target','Offer','Pre-bid value','Sales','Offer / pre-bid','Sales multiple used','Offer / sales audit','Quoted P/E'],39)
for r,(idx,label) in enumerate([(83,'Foote & Davies'),(86,'Pandick'),(89,'Webb')],6):
    put(w,r,1,label,bold=True)
    for j,x in [(2,'G'),(3,'J'),(4,'O'),(8,'N')]:inputcell(w,r,j,m[x+str(idx)],mill if j!=8 else '0.000"x"',f'Comps!{x}{idx}')
    for j,formula in [(5,f'=B{r}/C{r}'),(6,'=$B$11' if r==7 else f'=G{r}'),(7,f'=B{r}/D{r}')]:put(w,r,j,formula,ratio,gold if r==7 and j>=6 else pale,navy,False,10)
    w.row_dimensions[r].height=32
put(w,9,1,'Equal-weight mean',bg=mint,bold=True,end=4)
for j in range(5,9):put(w,9,j,f'=AVERAGE({L(j)}6:{L(j)}8)',ratio,mint,teal,True,10)
guard(w,'C6:D8',.0001,1e10)
put(w,11,1,'Pandick as supplied',size=10);inputcell(w,11,2,m['Q86'],'0.000"x"','Comps!Q86 • supplied constant, not a formula');put(w,11,3,'Original Q86 is fixed. Column G recomputes every ratio, including Pandick.',end=8,wrap=True,size=10)
result(w,12,'Pre-bid DV ($m)','=Inputs!B19*Inputs!B20/1000',val,'R94 uses H78 × I78 ÷ 1,000. The separate J78 entry is 57.061 million; do not silently substitute it.',h=30)
bar(w,14,'Equity prices   /   no second deduction for debt')
for r,label,formula,note in [(15,'Sales method','=IFERROR(F9*Inputs!B18*1000000/Inputs!B15,"Invalid")','Supplied convention. Mean sales multiple × DV historical sales, divided by current shares.'),(16,'Premium method','=IFERROR(E9*B12*1000000/Inputs!B15,"Invalid")','Use the full offer multiple, not only the premium above one.'),(17,'Listed peers','=H9*Inputs!B17','Quoted P/E × DV earnings per share gives a price directly. No control premium is added.'),(18,'Sales audit','=IFERROR(G9*Inputs!B18*1000000/Inputs!B15,"Invalid")','Independent sensitivity. Only Pandick changes relative to the supplied sales method.'),(19,'Audit less original','=IFERROR(B18-B15,"Invalid")','This is the effect of the input convention, not a new official answer.')]:result(w,r,label,formula,money,note,r in (15,18),30)
bar(w,21,'Before drawing a conclusion')
line(w,22,'Foote & Davies, Pandick and Webb are the three deals selected from twelve candidates. Similar activity, size and margins matter; so do control, offer terms and the date of the pre-bid price.',height=34)
line(w,23,'The supplied P/E column is a separate input. For example, Foote’s displayed price and EPS do not reproduce its P/E. Verify earnings dates and definitions before using it in a live valuation.',height=35)
line(w,24,'Source: DV Press Table 7, rows 78 and 83–96. The 1.641 million earlier shares estimate pre-bid value only; the case uses 1.6 million shares today.',height=31)

w=page('Bid','Would you buy at the proposed price?','Table 8   /   Estimate the proceeds from selling the five divisions in $ millions, then compare that alternative with keeping the firm intact.',[28,18,22,25],25)
bar(w,5,'Sale of the divisions   /   $ millions')
for r,(label,x) in enumerate([('Lithographers',15.8),('Colortronics',14.1),('Wolf',25.6),('Houston',5.3),('Powellton',14.2)],6):
    put(w,r,1,label);inputcell(w,r,2,x,'0.0','Section 13 handout, PDF p. 19, Table 8')
put(w,6,3,'These are asset proceeds, not equity prices. Subtract current debt after adding all five amounts. No sale costs or additional taxes are specified.',end=4,wrap=True,fg=muted);w.merge_cells('C7:D10');w['C7']='The estimate is a different use of the assets. It is not an extra cash flow to add to the DCF.';w['C7'].alignment=Alignment(wrap_text=True,vertical='center',indent=1);w['C7'].font=Font(name='Liberation Sans',size=11,color=muted);w.row_dimensions[6].height=78
result(w,11,'Gross proceeds','=SUM(B6:B10)',num,'This is the value of the assets before repaying debt.')
result(w,12,'Liquidation per share','=IFERROR((B11-Inputs!B14/1000)*1000000/Inputs!B15,"Invalid")',money,'Convert debt to millions; convert net proceeds to dollars before dividing by actual shares.',True,39)
bar(w,14,'Would the bid leave enough room for error?')
result(w,15,'Bid per share','=Inputs!B16',money,'Change the offer on Inputs. No deal costs or buyer-specific gains are included.')
result(w,16,'DCF per share','=DCF!B19',money,'Conditional ceiling under the operating forecast, before costs.')
result(w,17,'Surplus ($m)','=IFERROR((B16-B15)*Inputs!B15/1000000,"Invalid")',num,'Positive: headroom before costs. Negative: the offer exceeds the DCF value.',True,40)
result(w,18,'Offer vs. estimates','=IF(NOT(ISNUMBER(B17)),"Invalid",IF(ABS(B17)<0.000001,"At value",IF(B17>0,"Below DCF","Above DCF")))',None,'A ceiling is not a recommendation to pay it. Reconsider the forecast before bidding higher.')
bar(w,20,'Control, minority or break-up?')
for r,k,formula,note in [(21,'Offer / sales','=Comps!B15','A control benchmark using the supplied inputs.'),(22,'Offer / pre-bid value','=Comps!B16','An alternative control benchmark.'),(23,'Quoted peers','=Comps!B17','A minority share price. No takeover premium.')]:result(w,r,k,formula,money,note,h=29)
line(w,25,'Do not average these estimates mechanically. Bidding to beat a rival can mean winning because your forecast was the most optimistic. This is the winner’s curse.',height=45)

w=page('Practice','Build your own valuation','Use a fresh copy. Fill the gold cells, then read the checks. Enter percentages with the % sign. Numbers and Excel formulas both work. The worked tabs are available when you need them.',[29,17,14,39],24,'B6')
headers(w,5,['Find this quantity','Your answer','Check','Hint   /   no answers here'])
exercises=[('Year 1 cash ($000)','Flows!H6',num,'Start with after-tax EBIT. Add non-cash items, then subtract investment.'),('Cost of equity','DCF!B6',rate,'Use the risk-free rate plus beta times the premium.'),('WACC','DCF!B7',prec,'Use the target mix and tax-adjust only the cost of debt.'),('PV of years 1–10 ($000)','DCF!B10',num,'Each cash flow must be discounted at the full precision rate.'),('Cash in year 11 ($000)','DCF!B11',num,'Grow the final operating cash flow once.'),('PV of terminal claim ($000)','DCF!B14',num,'Value at date 10 first, then discount to date 0.'),('DCF price','DCF!B19',money,'Subtract debt once and check the units of the share count.'),('Sales price as supplied','Comps!B15',money,'Use the selected deals and retain the supplied Pandick ratio.'),('Premium price','Comps!B16',money,'Reconstruct pre-bid equity using price and earlier shares.'),('Quoted peer price','Comps!B17',money,'Take the mean of the supplied peer P/Es and apply DV EPS.'),('Liquidation price','Bid!B12',money,'Add the five divisional proceeds, then remove the debt claim.'),('Surplus before costs ($m)','Bid!B17',num,'How much equity value is left after paying the offer price?')]
for r,(title,ans,fmt,hint) in enumerate(exercises,6):
    put(w,r,1,title,wrap=True,size=10,bold=True);put(w,r,2,None,fmt,gold,rust,True);tol='0.00005' if r in (7,8) else '0.00501'
    put(w,r,3,f'=IF(NOT(ISNUMBER({ans})),"Invalid",IF(ISBLANK(B{r}),"Try it",IFERROR(IF(AND(ISNUMBER(B{r}),ABS(B{r}-{ans})<={tol}),"Correct","Retry"),"Retry")))',bg=pale,fg=teal,bold=True,size=10,align='center');put(w,r,4,hint,wrap=True,size=10,fg=muted);w.row_dimensions[r].height=43
for text,bg in [('Correct',mint),('Retry','FBE1D3'),('Invalid','FBE1D3')]:w.conditional_formatting.add('C6:C17',CellIsRule(operator='equal',formula=['"'+text+'"'],fill=fill(bg)))
bar(w,19,'Check your reasoning')
result(w,20,'Correct out of 12','=COUNTIF(C6:C17,"Correct")','0','Rates: within 0.005 percentage points. Other answers: nearest 0.01 in the stated unit.',True,40)
line(w,21,'Avoid using a rounded WACC in later calculations. Enter a formula referencing the inputs or carry 10.75875% for the course case. Checks update if the assumptions change.',height=43)
line(w,22,'Extension: if the discount rate stays fixed and long-run growth falls to 3%, which part of enterprise value changes? Compare the grid with your prediction.',height=42)
line(w,23,'If a check says Invalid, inspect Inputs and the WACC minus growth spread. To restart, clear B6:B17 only. Do not delete the checks.',height=39)
link(w,24,1,'See the forecast  ›','Accounts',2);link(w,24,3,'Check the grid  ›','Scenarios',4)
out=root/sys.argv[1]/'input';out.mkdir(parents=True,exist_ok=False);wb.active=0;wb.save(out/(stem+'.xlsx'));print(out,tabs)
