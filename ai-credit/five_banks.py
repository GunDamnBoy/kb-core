"""央行五大銀行新承做放款附表 → 2c（企業借錢變貴）。

讀 raw/cbc/five_banks.xlsx（每月新聞稿附表，含 1994 年起月資料）
   series/cbc_monthly.csv（取月內日加權重貼現率 DR，先跑 cbc.py）
寫 series/five_banks.csv、series/signals_2c.csv。
2c：週轉金貸款利率減重貼現率，近 3 個月平均較去年同月擴大 10bp 以上，連續 2 個月。
"""
import re
from pathlib import Path

import openpyxl
import pandas as pd

RAW = Path.home() / "ai-credit-data/raw/cbc/five_banks.xlsx"
D = Path.home() / "ai-credit-data/series"
WC_RATE_COL = 6  # 「週轉金貸款」的「利率」欄（第 7 欄，0 起算為 6）

ws = openpyxl.load_workbook(RAW, read_only=True, data_only=True).worksheets[0]
MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "June": 6, "Jul": 7, "July": 7,
          "Aug": 8, "Sep": 9, "Sept": 9, "Oct": 10, "Nov": 11, "Dec": 12}
# 月份以英文欄（最後一欄，如「 Jan. 2007」「 Feb.」）為準；中文欄只做交叉核對。
# 2026-12-20 實測：中文欄在 2023 年出現缺 8 月、重複 9 月，改以英文欄定月份。
rows, year, mismatch = [], None, []
for r in ws.iter_rows(values_only=True):
    en = str(r[13]).strip() if r[13] is not None else ""
    m = re.match(r"([A-Za-z]+)\.?\s*(\d{4})?", en)
    if not m or m.group(1) not in MONTHS:
        continue
    if m.group(2):
        year = int(m.group(2))
    if year is None:
        continue
    mon = MONTHS[m.group(1)]
    zh = re.findall(r"\d+", str(r[0] or ""))
    if zh and int(zh[-1]) != mon:
        mismatch.append(f"{year}-{mon:02d}（中文欄寫 {str(r[0]).strip()}）")
    v = r[WC_RATE_COL]
    if isinstance(v, (int, float)):
        rows.append((pd.Period(year=year, month=mon, freq="M"), float(v), r[5], r[10]))

fb = pd.DataFrame(rows, columns=["ym", "WC_rate", "WC_amt_百萬", "Total_rate"]).set_index("ym").sort_index()
dup = fb.index[fb.index.duplicated()].astype(str).tolist()
fb = fb[~fb.index.duplicated(keep="last")]
full = pd.period_range(fb.index.min(), fb.index.max(), freq="M")
gaps = [str(p) for p in full.difference(fb.index)]

cbc = pd.read_csv(D / "cbc_monthly.csv", index_col="ym")
cbc.index = pd.PeriodIndex(cbc.index, freq="M")
fb["DR"] = cbc["DR"].reindex(fb.index)
fb["spread_bp"] = (fb["WC_rate"] - fb["DR"]) * 100
fb["spread_3m"] = fb["spread_bp"].rolling(3).mean()

out = pd.DataFrame(index=fb.index)
# 版本 C（2026-12-20 回測後定案）：利差年增 ≥ 10bp，連續 2 個月。
# 原版「水準 > 過去 36 月 P80」在利差長期上升時幾乎每月亮燈，量到的是趨勢，不是突然變貴。
out["2c_值bp"] = fb["spread_3m"]
out["2c_年變動bp"] = fb["spread_3m"] - fb["spread_3m"].shift(12)
hit = out["2c_年變動bp"] >= 10
out["2c"] = (hit & hit.shift(1, fill_value=False)).where(out["2c_年變動bp"].notna())

fb.round(4).to_csv(D / "five_banks.csv", index_label="ym")
out.round(2).to_csv(D / "signals_2c.csv", index_label="ym")

print(f"月資料 {fb.index.min()} ~ {fb.index.max()}，共 {len(fb)} 個月")
print("缺月：", gaps or "無", "；重複月：", dup or "無", "；中英欄不一致：", mismatch or "無")
last = fb.iloc[-1]
print(f"最新 {fb.index[-1]}：週轉金 {last.WC_rate:.3f}%，合計 {last.Total_rate}%，重貼現率 {last.DR:.3f}%")
bt = out.loc["2019-01":]
print("回測期 2c 亮燈月份：", [str(p) for p, v in bt["2c"].items() if v == True] or "無")
print("--- 最近 6 個月\n", pd.concat([fb[["WC_rate", "DR", "spread_bp"]], out], axis=1).tail(6).round(2).to_string())
