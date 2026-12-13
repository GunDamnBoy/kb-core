from lib import *
x=load('XLF'); sp=load('SP500'); f=load('FXI'); v=load('VIXCLS')
b=at(x,'2025-12-31')[1]; bs=at(sp,'2025-12-31')[1]; bf=at(f,'2025-12-31')[1]
for d in ['2026-01-29','2026-03-31','2026-06-30','2026-07-31','2026-10-06','2026-11-04','2026-11-20','2026-12-04','2026-12-09','2026-12-10','2026-12-11']:
    print(d, 'XLF',round(at(x,d)[1]/b*100,1), 'SP',round(at(sp,d)[1]/bs*100,1),'FXI',round(at(f,d)[1]/bf*100,1), at(f,d), at(sp,d)[1])
print('xlf 12-10 1d',54.67/56.2-1,'12-11',54.31/54.67-1,'wk',54.31/56.45-1,'sp wk',7066.17/7297.07-1)
print('sp 12-10 1d',7046.57/at(sp,'2026-12-09')[1]-1, at(sp,'2026-12-09'))
print('fxi 12-11 1d',31.46/30.9-1,'from hi',31.46/40.4762963533-1,'ytd',31.46/bf-1,'from 10-06',31.46/33.77-1,'wk',31.46/31.06-1)
# fxi rank of 12-10 low: lowest since?
lows=[p for p in f if p[1]<=30.9]; print('FXI last time <=30.9 before', [p for p in lows if p[0]<'2026-12-10'][-3:])
# xlf max drawdown episodes
pk=0;mdd=(0,None)
for d,val in x:
    if d<'2023-12-01': continue
    pk=max(pk,val); dd=val/pk-1
    if dd<mdd[0]: mdd=(dd,d)
print('XLF max dd since 2023-12',mdd)
print('VIX 12-09',at(v,'2026-12-09'),'12-03',at(v,'2026-12-03'))
