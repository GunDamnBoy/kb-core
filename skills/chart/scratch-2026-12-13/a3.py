from lib import *
import datetime as dt
ids={'BAMLH0A0HYM2':'高收益','BAMLH0A1HYBB':'BB','BAMLC0A0CM':'投等','BAMLH0A3HYC':'CCC'}
W={}
for i in ids:
    s=load(i); wk={}
    for d,v in s:
        if d<'2025-01-01': continue
        y,w,_=dt.date.fromisoformat(d).isocalendar(); wk[(y,w)]=(d,v)
    W[i]=[wk[k] for k in sorted(wk)]
    L=W[i]; print(i,len(L),L[-4:],'wchg',round((L[-1][1]-L[-2][1])*100))
    # 3y percentile of level
    s3=[v for d,v in s if d>='2023-12-11']; lv=s[-1][1]; print('  level pct',sum(1 for x in s3 if x<=lv)/len(s3)*100, 'n',len(s3))
    # weekly change rank since 2023-12
    wk2={}
    for d,v in s:
        if d<'2023-12-01': continue
        y,w,_=dt.date.fromisoformat(d).isocalendar(); wk2[(y,w)]=(d,v)
    L2=[wk2[k] for k in sorted(wk2)]
    chg=[(L2[j][0],round((L2[j][1]-L2[j-1][1])*100)) for j in range(1,len(L2))]
    r=sorted(chg,key=lambda t:-t[1]); print('  wchg rank',[n for n,t in enumerate(r) if t[0]==L2[-1][0]],len(r),r[:6])
    y26=[(d,v) for d,v in s if d>='2026-01-01']; print('  2026 max',max(y26,key=lambda p:p[1]),'2025-12-31',at(s,'2025-12-31'))
# check dates align
print([len(W[i]) for i in W], all(W['BAMLH0A0HYM2'][k][0]==W['BAMLH0A3HYC'][k][0] for k in range(len(W['BAMLH0A3HYC']))))
