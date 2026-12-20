"""三條件 → 燈號。依 SPEC.md 第三節。

讀 series/signals_jcic.csv（1a 1b 1c C1 2a 2b）
   series/signals_2c.csv（2c）
   series/signals_cbc.csv（3a 3b 3c C3）
寫 series/lights.csv。
換燈規則：原始燈號連續 2 個月相同才正式換燈；第 1 個月標「待確認」。
"""
from pathlib import Path

import pandas as pd

D = Path.home() / "ai-credit-data/series"


def read(name, cols):
    df = pd.read_csv(D / name, index_col="ym")
    df.index = pd.PeriodIndex(df.index, freq="M")
    return df[cols]


s = pd.concat([read("signals_jcic.csv", ["1a", "1b", "1c", "C1", "2a", "2b"]),
               read("signals_2c.csv", ["2c"]),
               read("signals_cbc.csv", ["3a", "3b", "3c", "C3"])], axis=1).loc["2019-01":]
B = lambda c: s[c].map({True: True, False: False, "True": True, "False": False})
for c in s.columns:
    s[c] = B(c)

c2_n = s[["2a", "2b", "2c"]].notna().sum(axis=1)
s["C2"] = (s[["2a", "2b", "2c"]].fillna(False).astype(int).sum(axis=1) >= 2).where(c2_n == 3)
done = s[["C1", "C2", "C3"]].notna().all(axis=1)
s = s[done].copy()


def light(r):
    c1, c2, c3 = bool(r.C1), bool(r.C2), bool(r.C3)
    if c2 and not c1:
        return "灰"
    if c1 and c2:
        return "深紅" if c3 else "紅"
    if c1:
        return "橙" if c3 else "黃"
    return "綠"


s["原始燈號"] = s.apply(light, axis=1)
conf, cur = [], None
raw = s["原始燈號"].tolist()
for i, v in enumerate(raw):
    if cur is None:
        cur = v
    elif v != cur and i > 0 and raw[i - 1] == v:
        cur = v
    conf.append(cur)
s["正式燈號"] = conf
s["待確認"] = (s["原始燈號"] != s["正式燈號"])

s.to_csv(D / "lights.csv", index_label="ym")

print(f"燈號期間 {s.index.min()} ~ {s.index.max()}（{len(s)} 個月）")
print("原始燈號月數：", s["原始燈號"].value_counts().to_dict())
runs, start = [], None
for i, (p, v) in enumerate(s["正式燈號"].items()):
    if i == 0 or v != prev_v:
        if start is not None:
            runs.append(f"{start}~{prev_p} {prev_v}")
        start = p
    prev_p, prev_v = p, v
runs.append(f"{start}~{prev_p} {prev_v}")
print("--- 正式燈號區間")
for x in runs:
    print("  ", x)
show = ["1a", "1b", "1c", "C1", "2a", "2b", "2c", "C2", "3a", "3b", "3c", "C3", "原始燈號", "正式燈號"]
print("--- 最近 6 個月\n", s[show].tail(6).replace({True: "●", False: "·"}).to_string())
