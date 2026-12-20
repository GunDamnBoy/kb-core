"""JCIC 部分的燈號：C1（1a、1b、1c）與 C2 的 2b。

讀 series/jcic_monthly.csv，寫 series/signals_jcic.csv。
門檻依 SPEC.md 第二節；所有歷史門檻只用「本月以前」的資料（shift 1），避免偷看。
"""
from pathlib import Path

import pandas as pd

D = Path.home() / "ai-credit-data/series"
WIN = 36

s = pd.read_csv(D / "jcic_monthly.csv", index_col="ym")
s.index = pd.PeriodIndex(s.index, freq="M")
past = lambda col: s[col].shift(1).rolling(WIN, min_periods=WIN)

out = pd.DataFrame(index=s.index)
# 1a 電子占比 − 過去 36 月中位數 ≥ 3 個百分點
out["1a_值"] = s["E_share"]
out["1a_門檻"] = past("E_share").median() + 3
out["1a"] = out["1a_值"] >= out["1a_門檻"]
# 1b 電子減非電子年增差 ≥ 20 個百分點，連續 2 個月
out["1b_值"] = s["gap_yoy_E_nonE"]
hit = out["1b_值"] >= 20
out["1b"] = hit & hit.shift(1, fill_value=False)
# 1c 上市＋大型占比 > 過去 36 月第 80 百分位
out["1c_值"] = s["L_share"]
out["1c_門檻"] = past("L_share").quantile(0.8)
out["1c"] = out["1c_值"] > out["1c_門檻"]
# C1：3 項中 2 項
ready = out["1a_門檻"].notna() & out["1c_門檻"].notna() & out["1b_值"].notna()
out["C1_亮燈數"] = out[["1a", "1b", "1c"]].sum(axis=1).where(ready)
out["C1"] = (out["C1_亮燈數"] >= 2).where(ready)
# 2b 非電子「近 3 個月合計」年增 < 0，且 < 過去 36 月第 20 百分位，連續 2 個月（版本 C）
#    用 3 個月合計，消除單月雜訊與農曆年月份錯位（2026-12-20 回測後修訂）
s["nonE_3m_yoy"] = (s["nonE"].rolling(3).sum() / s["nonE"].rolling(3).sum().shift(12) - 1) * 100
out["2b_值"] = s["nonE_3m_yoy"]
out["2b_門檻"] = past("nonE_3m_yoy").quantile(0.2)
#    已知誤判：2020-12~2021-05 是 2020 紓困貸款墊高基期，靠 C2「3 項中 2 項」與紅燈需 C1 同時成立來過濾
hit2b = (out["2b_值"] < 0) & (out["2b_值"] < out["2b_門檻"])
out["2b"] = (hit2b & hit2b.shift(1, fill_value=False)).where(out["2b_門檻"].notna())

# 2a 中型＋小型新增授信「近 3 個月合計」年增 < 0，且 < 過去 36 月第 20 百分位，連續 2 個月
#    取代規格書原訂的金管會中小企業放款（無開放資料、無法回測），2026-12-20 定案
s["M_3m_yoy"] = (s["M"].rolling(3).sum() / s["M"].rolling(3).sum().shift(12) - 1) * 100
out["2a_值"] = s["M_3m_yoy"]
out["2a_門檻"] = past("M_3m_yoy").quantile(0.2)
hit2a = (out["2a_值"] < 0) & (out["2a_值"] < out["2a_門檻"])
out["2a"] = (hit2a & hit2a.shift(1, fill_value=False)).where(out["2a_門檻"].notna())

out.round(2).to_csv(D / "signals_jcic.csv", index_label="ym")

bt = out.loc["2019-01":]
print(f"可判定起點：{out.index[ready.values][0]}；回測期 {bt.index.min()} ~ {bt.index.max()}（{len(bt)} 個月）")
print("回測期亮燈月數：", {k: int(bt[k].fillna(False).astype(bool).sum()) for k in ["1a", "1b", "1c", "C1", "2a", "2b"]})

on = bt["C1"].fillna(False).astype(bool)
runs, start = [], None
for p, v in on.items():
    if v and start is None:
        start = p
    if not v and start is not None:
        runs.append((start, prev)); start = None
    prev = p
if start is not None:
    runs.append((start, prev))
print("C1 成立的連續區間：", [f"{a}~{b}" for a, b in runs] or "無")
print("2b 亮燈月份：", [str(p) for p, v in bt["2b"].items() if v == True] or "無")
print("2a 亮燈月份：", [str(p) for p, v in bt["2a"].items() if v == True] or "無")
print("2a、2b 同時亮燈：", [str(p) for p in bt.index if bt.loc[p, "2a"] == True and bt.loc[p, "2b"] == True] or "無")

show = ["1a_值", "1a_門檻", "1a", "1b_值", "1b", "1c_值", "1c_門檻", "1c", "C1", "2b_值", "2b_門檻", "2b"]
pd.set_option("display.width", 200)
print("--- 最近 12 個月\n", out[show].tail(12).round(1).to_string())
