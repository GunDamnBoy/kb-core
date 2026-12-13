import json,datetime as dt
from lib import *
U="advisory-rewrite/data/2026-12-13.json"
def weekly(i):
    wk={}
    for d,v in load(i):
        if d<'2025-01-01': continue
        y,w,_=dt.date.fromisoformat(d).isocalendar(); wk[(y,w)]=(d,v)
    return [wk[k] for k in sorted(wk)]
ser=[]
for i,n,ax in [('BAMLH0A3HYC','CCC 以下（右軸）','right'),('BAMLH0A0HYM2','高收益',None),('BAMLH0A1HYBB','BB',None),('BAMLC0A0CM','投等',None)]:
    L=weekly(i); s={"name":n,"dates":[d for d,v in L],"values":[v for d,v in L]}
    if ax: s["axis"]=ax
    ser.append(s)
hy=dict(zip(ser[1]['dates'],ser[1]['values'])); print('hy 2025-04-04',hy.get('2025-04-04'), ser[0]['dates'][-3:])
c={"slug":"hy-oas-widens-21bp-1bp-from-year-high","slot":"軌道圖｜信用與風險偏好（週線複查）","theme":"信用債",
"title":"高收益利差一週擴 21 基點，離今年高點只差 1 基點","kind":"timeseries",
"subtitle":"週線：每週最後一個觀測日的 ICE BofA 選擇權調整利差（%），高收益、BB、投等（左軸）、CCC 以下（右軸）；2025-01-03 至 12/10",
"y_label":"利差（%）","y_fmt":"{:.1f}","y2_label":"CCC 以下（%）","y2_fmt":"{:.0f}","zero_line":False,
"markers":[{"date":"2025-04-04","label":"2025/4/4 當週 高收益 %.2f"%hy['2025-04-04']},{"date":"2026-12-10","label":"12/10 當週 高收益 3.76"}],
"series":ser,
"source":"資料來源：FRED（ICE BofA，BAMLH0A3HYC、BAMLH0A0HYM2、BAMLH0A1HYBB、BAMLC0A0CM），2026-12-13 11:02 預抓",
"note":"FRED 的 ICE BofA 利差只提供近三年，排名一律指近三年。本週末日 12/10（週四），12/11 尚未發布。",
"provenance":{"series_ids":["BAMLH0A3HYC","BAMLH0A0HYM2","BAMLH0A1HYBB","BAMLC0A0CM"],
 "computed":"週線＝ISO 週內最後一個觀測日；圖上 2025-01-03 起。週變動排名用 2023-12-01 起 159 週、158 個週變動；水準分位用 2023-12-11 起日資料（約 787 日）。週末值 11-20｜11-27｜12-04｜12-10：BAMLH0A3HYC 14.02｜14.09｜13.58｜13.81（最後一週 +23 基點，第 31 大擴幅；水準第 99.2 百分位）；BAMLH0A0HYM2 3.76｜3.68｜3.55｜3.76（+21，第 14 大；第 97.5 百分位）；BAMLH0A1HYBB 2.29｜2.19｜2.10｜2.27（+17，第 17 大；第 95.9 百分位）；BAMLC0A0CM 0.98｜0.97｜0.94｜0.97（+3，第 32 大；第 86.0 百分位）。比例：BB +8.1%、CCC +1.7%。對 12-03 日值：高收益 3.48→3.76 +28、投等 0.93→0.97 +4（與卡 67、68 一致）。高收益 2026 年高點 11-25 3.77；2025-12-31 2.81。上期 2026-12-06 同軌以 12-03 為該週末值（CCC 13.50），其後 12-04 入快取為 13.58，週末值改以 12-04 計。上期 watch：12/4 CCC 是否重新擴大 20 基點以上——12-03 13.50→12-04 13.58，+8，未成立；下一期高收益週末值能否守在 3.50% 以下——12-04 週 3.55、12-10 週 3.76，未成立。",
 "inspired_by":{"source":U,"cards":["67 [高收益利差] 美國高收益債OAS 3.76%維持本期，一週擴大28基點、距11月底3.77%前高僅1基點","68 [投等利差] 美國投資等級債OAS 0.97%維持本期，一週擴大4基點，走闊幅度遠小於高收益"],
  "url":"https://fred.stlouisfed.org/series/BAMLH0A0HYM2","published":"2026-12-13"}},
"takeaway":"12/10 這週高收益擴 21 基點至 3.76%、BB 擴 17、CCC 擴 23、投等擴 3；離 11/25 今年高點差 1 基點。",
"reading":"卡 67 記高收益債 OAS 12 月 10 日 3.76%，對 12 月 3 日擴大 28 基點，距 11 月 25、26 日的 3.77% 只差 1 基點；卡 68 記投資等級 OAS 同期只擴大 4 基點。上週日這條軌道看到 CCC 一週收窄 59 基點，週線複查要問：那次收窄撐住了嗎？這一週的擴大從哪一層開始？\n\n以週末值計，12 月 4 日到 10 日高收益擴 21 基點、BB 擴 17、CCC 以下擴 23、投等擴 3。在 2023 年 12 月以來 158 個週變動裡，高收益是第 14 大擴幅、BB 第 17，CCC 只排第 31。水準上，CCC 13.81% 在近三年第 99.2 百分位，高收益第 97.5、BB 第 95.9、投等第 86.0。\n\n這週的擴大不是最低評等帶頭：BB 擴 17 基點，接近高收益整體，CCC 以基點計只多 6 個，以比例計 BB 升 8.1%、CCC 升 1.7%。上週收窄的 CCC 吐回 23 基點，仍比 11 月 27 日那週的 14.09% 低 28 基點；高收益則已回到 11 月 20 日那週的 3.76%。上期 watch「高收益週末值守在 3.50% 以下」沒有成立，12 月 4 日那週就是 3.55%。",
"so_what":"這週利差擴大從 BB 這類較高評等的垃圾債開始，賣壓不只在最弱的發行人。收益型客戶把高收益部位降回目標比重，新資金放投資等級，不在利差逼近今年高點時加碼高收益。",
"watch":["12/11 資料點高收益是否升破 3.77% 的今年高點","BB 週末值是否升破 11/20 那週的 2.29%"],
"tags":["高收益債","信用利差","BB","CCC"]}
json.dump(c,open('parts/5.json','w'),ensure_ascii=False,indent=1)
