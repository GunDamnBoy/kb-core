"""聯徵中心 1-49／1-50／1-51 → 月度序列。

主來源：下載頁 CSV（raw/jcic/csv_1-49.csv 等，較新）。
交叉檢查：開放 API JSON（raw/jcic/New_Corporate_Loan*.json，較舊）。
寫 ~/ai-credit-data/series/jcic_monthly.csv。
金額單位：兆元（仟元 ÷ 1e9）。
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

RAW = Path.home() / "ai-credit-data/raw/jcic"
OUT = Path.home() / "ai-credit-data/series/jcic_monthly.csv"
ELEC = "電子製造業"
LARGE = {"上市", "大型"}
SMALL = {"中型", "小型"}


FILES = {"New_Corporate_Loan": "1-51", "New_Corporate_Loan_Industry": "1-49", "New_Corporate_Loan_Scale": "1-50"}


def frame(df):
    y = df["年"].astype(int)
    y = y.where(y > 1911, y + 1911)  # 民國年才加 1911
    df["ym"] = pd.PeriodIndex.from_fields(year=y, month=df["月"].astype(int), freq="M")
    return df


def load(name):
    csv = RAW / f"csv_{FILES[name]}.csv"
    if csv.exists():
        return frame(pd.read_csv(csv, dtype=str, encoding="utf-8-sig")), "CSV"
    rows = json.load(open(RAW / f"{name}.json", encoding="utf-8-sig"))
    return frame(pd.DataFrame(rows)), "API"


def api_total():
    f = RAW / "New_Corporate_Loan.json"
    if not f.exists():
        return None
    a = frame(pd.DataFrame(json.load(open(f, encoding="utf-8-sig"))))
    return a.set_index("ym")["總新增授信金額[仟元]"].astype(float) / 1e9


(tot, src), (ind, _), (sca, _) = load("New_Corporate_Loan"), load("New_Corporate_Loan_Industry"), load("New_Corporate_Loan_Scale")

tot["T"] = tot["總新增授信金額[仟元]"].astype(float) / 1e9
ind["name"] = ind["產業別"].str.replace(r"^\d+", "", regex=True)
ind["amt"] = ind["產業新增授信金額[仟元]"].astype(float) / 1e9
sca["name"] = sca["規模別"].str.replace(r"^\d+\.", "", regex=True)
sca["amt"] = sca["規模新增授信金額[仟元]"].astype(float) / 1e9

s = tot.set_index("ym")[["T"]].sort_index()
s["E"] = ind[ind["name"] == ELEC].groupby("ym")["amt"].sum()
s["ind_sum"] = ind.groupby("ym")["amt"].sum()
s["L"] = sca[sca["name"].isin(LARGE)].groupby("ym")["amt"].sum()
s["M"] = sca[sca["name"].isin(SMALL)].groupby("ym")["amt"].sum()
s["nonE"] = s["T"] - s["E"]

# 檢查
full = pd.period_range(s.index.min(), s.index.max(), freq="M")
gaps = [str(p) for p in full.difference(s.index)]
gap_ind = (s["ind_sum"] - s["T"]).abs().max()
gap_sca = (s["L"] + s["M"] - s["T"]).abs().max()
cats = ind.groupby("ym")["產業別"].apply(lambda x: tuple(sorted(x)))
breaks = [str(p) for p, prev in zip(cats.index[1:], cats.index[:-1]) if cats[p] != cats[prev]]

# 衍生
s["E_share"] = s["E"] / s["T"] * 100
s["L_share"] = s["L"] / s["T"] * 100
for c in ["T", "E", "nonE", "L", "M"]:
    s[f"{c}_yoy"] = (s[c] / s[c].shift(12) - 1) * 100  # 缺月時 shift 會錯位，故先檢查 gaps
s["gap_yoy_E_nonE"] = s["E_yoy"] - s["nonE_yoy"]

OUT.parent.mkdir(parents=True, exist_ok=True)
s.drop(columns="ind_sum").round(4).to_csv(OUT, index_label="ym")

api = api_total()
if api is not None:
    both = s.index.intersection(api.index)
    diff = (s.loc[both, "T"] - api.loc[both]).abs()
    rev = [str(p) for p in diff[diff > 1e-6].index]
    print(f"來源 {src}；與 API 重疊 {len(both)} 個月，總額不同的月份：", rev or "無")
print(f"期間 {s.index.min()} ~ {s.index.max()}，共 {len(s)} 個月")
print("缺月：", gaps or "無")
print(f"產業加總 vs 總額 最大差 {gap_ind:.4f} 兆；規模加總 vs 總額 最大差 {gap_sca:.4f} 兆")
print("產業分類改版月：", breaks or "無")
for b in breaks:
    p = pd.Period(b, "M")
    w = s.loc[p - 3 : p + 2, ["T", "E", "E_share"]].round(2)
    print(f"--- 改版 {b} 前後 3 個月（電子占比 %）\n{w.to_string()}")
print("--- 最近 3 個月\n", s[["T", "E", "E_share", "L_share", "E_yoy", "nonE_yoy"]].tail(3).round(2).to_string())
print("寫入：", OUT)
sys.exit(1 if gaps else 0)
