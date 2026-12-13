from lib import *
v=load('VIXCLS')
ch=[(v[i][0],v[i][1]-v[i-1][1],v[i-1][1],v[i][1]) for i in range(1,len(v)) if v[i][0]>='2023-12-11']
r=sorted(ch,key=lambda t:-t[1]); print('VIX 1d rank of 12-10', [i for i,t in enumerate(r) if t[0]=='2026-12-10'], len(r)); print(r[:12])
print('2026 big jumps',[t for t in ch if t[0]>='2026-01-01' and t[1]>=4])
v26=[p for p in v if p[0]>='2025-12-31']; print('VIX 2025-12-31',at(v,'2025-12-31'),'mean2026',sum(p[1] for p in v26)/len(v26))
for i in ['DTB3','DGS2','DGS10','DGS30','T10YIE']:
    s=load(i)
    print(i,[ (d,at(s,d)) for d in ['2025-12-31','2026-06-30','2026-09-30','2026-11-10','2026-12-03','2026-12-08','2026-12-10','2026-12-11']])
    y=[p for p in s if p[0]>='2026-01-01']; print('  2026 hi',max(y,key=lambda p:p[1]),'lo',min(y,key=lambda p:p[1]))
f=load('FXI'); sp=load('SP500')
for d in ['2025-12-31','2026-10-06','2026-12-04','2026-12-08','2026-12-09','2026-12-10','2026-12-11']: print(d,at(f,d))
y=[p for p in f if p[0]>='2026-01-01']; print('FXI hi',max(y,key=lambda p:p[1]),'lo',min(y,key=lambda p:p[1]))
