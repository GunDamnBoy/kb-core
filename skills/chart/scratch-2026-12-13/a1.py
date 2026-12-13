from lib import *
x=load('XLF'); sp=load('SP500')
y=[p for p in x if p[0]>='2026-01-01']
hi=max(y,key=lambda p:p[1]); print('XLF 2026 high',hi, 'last',x[-1], 'dd',x[-1][1]/hi[1]-1)
ah=max(x,key=lambda p:p[1]); print('XLF alltime',ah)
for d in ['2025-12-31','2026-06-30','2026-07-31','2026-10-06','2026-12-04','2026-12-10']:
    print(d, at(x,d), at(sp,d))
print('xlf ytd',x[-1][1]/at(x,'2025-12-31')[1]-1,'sp ytd',sp[-1][1]/at(sp,'2025-12-31')[1]-1)
sh=max([p for p in sp if p[0]>='2026-01-01'],key=lambda p:p[1]); print('SP high',sh, sp[-1][1]/sh[1]-1, 'sp at xlf hi',at(sp,hi[0]), sp[-1][1]/at(sp,hi[0])[1]-1)
print(x[-8:])
# xlf drawdowns history >=15%
peak=x[0];mx=[]
v=load('VIXCLS'); print('VIX',v[-8:])
vv=[p for p in v if p[0]>='2023-12-01']
print('VIX max since 2023-12', sorted(vv,key=lambda p:-p[1])[:8])
print('VIX >=26 days 2026', [p for p in v if p[0]>='2026-01-01' and p[1]>=26])
