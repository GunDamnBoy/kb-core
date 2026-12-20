"""央行月資料 → C3（銀行資金趨緊）燈號。

讀 raw/cbc/EG41M01.csv（貨幣市場利率月資料）
   raw/cbc/EG28D01.csv（央行利率，只列調整日）
   raw/cbc/EF72M01.csv（金融機構準備金月資料，百萬元）
寫 series/cbc_monthly.csv、series/signals_cbc.csv。
門檻依 SPEC.md 第二節 C3；歷史門檻只用本月以前的資料。
"""
from datetime import date
from pathlib import Path

import pandas as pd

RAW = Path.home() / "ai-credit-data/raw/cbc"
D = Path.home() / "ai-credit-data/series"

# EG28D01 尚未收錄的調整。央行更新檔案後，程式會改用官方列，這裡自動失效。
SUPPLEMENT = [("2026-12-18", 2.125, "央行 115-12-17 新聞稿：重貼現率 2%→2.125%，12-18 起實施")]


def month_csv(name):
    df = pd.read_csv(RAW / name, dtype=str, encoding="utf-8-sig").replace("-", pd.NA)
    df.index = pd.PeriodIndex(df["月"].str.replace("M", "-"), freq="M")
    return df.drop(columns="月").astype(float)


rates = month_csv("EG41M01.csv")
res = month_csv("EF72M01.csv")

dr = pd.read_csv(RAW / "EG28D01.csv", dtype=str, encoding="utf-8-sig")
dr = pd.Series(dr["重貼現(%)"].astype(float).values, index=pd.to_datetime(dr["日"], format="%Y%m%d"))
used = []
for d, v, note in SUPPLEMENT:
    d = pd.Timestamp(d)
    if dr.index.max() < d:
        dr.loc[d] = v
        used.append(note)
dr = dr.sort_index()
days = pd.date_range(dr.index.min(), pd.Timestamp(date.today()), freq="D")
dr_m = dr.reindex(days).ffill().groupby(days.to_period("M")).mean()  # 月內日加權

s = pd.DataFrame(index=rates.index)
s["ON"] = rates["金融業拆款(%)"]
s["CP30"] = rates["商業本票-初級市場-1-30天(%)"]
s["DR"] = dr_m.reindex(s.index)
s["XR_億"] = res["超額準備-原始值"].reindex(s.index) / 100  # 百萬元 → 億元
s = s.dropna(subset=["ON", "CP30"])

out = pd.DataFrame(index=s.index)
# 3a 隔夜拆款減重貼現率，較 6 個月前擴大 10bp 以上
out["3a_值bp"] = (s["ON"] - s["DR"]) * 100
out["3a_變動bp"] = out["3a_值bp"] - out["3a_值bp"].shift(6)
out["3a"] = (out["3a_變動bp"] >= 10).where(out["3a_變動bp"].notna())
# 3b CP30 減隔夜拆款，較去年同月擴大 25bp 以上
out["3b_值bp"] = (s["CP30"] - s["ON"]) * 100
out["3b_變動bp"] = out["3b_值bp"] - out["3b_值bp"].shift(12)
out["3b"] = (out["3b_變動bp"] >= 25).where(out["3b_變動bp"].notna())
# 3c 超額準備低於過去 24 個月第 20 百分位
out["3c_值億"] = s["XR_億"]
out["3c_門檻億"] = s["XR_億"].shift(1).rolling(24, min_periods=24).quantile(0.2)
out["3c"] = (out["3c_值億"] < out["3c_門檻億"]).where(out["3c_門檻億"].notna() & out["3c_值億"].notna())
ready = out[["3a", "3b", "3c"]].notna().all(axis=1)
out["C3_亮燈數"] = out[["3a", "3b", "3c"]].fillna(False).astype(int).sum(axis=1).where(ready)
out["C3"] = (out["C3_亮燈數"] >= 2).where(ready)

D.mkdir(parents=True, exist_ok=True)
s.round(4).to_csv(D / "cbc_monthly.csv", index_label="ym")
out.round(2).to_csv(D / "signals_cbc.csv", index_label="ym")

print("重貼現率補充列：", used or "無（官方檔已收錄）")
print(f"期間 {s.index.min()} ~ {s.index.max()}；超額準備最新 {res.index.max()}")
bt = out.loc["2019-01":]
print("回測期亮燈月數：", {k: int(bt[k].fillna(False).astype(bool).sum()) for k in ["3a", "3b", "3c", "C3"]})
on = [str(p) for p, v in bt["C3"].items() if v == True]
print("C3 成立月份：", on or "無")
pd.set_option("display.width", 200)
show = ["3a_值bp", "3a_變動bp", "3a", "3b_值bp", "3b_變動bp", "3b", "3c_值億", "3c_門檻億", "3c", "C3"]
print("--- 最近 12 個月\n", out[show].tail(12).round(1).to_string())
