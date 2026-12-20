"""本期狀態摘要：燈號、三條件、九項指標的最新值與各自的資料期別。

讀 series/*.csv，寫 out/status.json 與 out/status.md（給月報與排程判讀用）。
燈號只算到三條件都有資料的月份（通常卡在 JCIC）；較新的央行、五大行資料列為「先行讀數」。
"""
import json
from datetime import date
from pathlib import Path

import pandas as pd

D = Path.home() / "ai-credit-data/series"
OUT = Path.home() / "ai-credit-data/out"


def load(name):
    df = pd.read_csv(D / name, index_col="ym")
    df.index = pd.PeriodIndex(df.index, freq="M")
    return df


L, SJ, SC, S2 = load("lights.csv"), load("signals_jcic.csv"), load("signals_cbc.csv"), load("signals_2c.csv")
lm = L.index.max()
cur = L.loc[lm]
streak = int((L["正式燈號"][::-1] != cur["正式燈號"]).cumsum().eq(0).sum())

SPEC = [  # id, 名稱, 表, 值欄, 單位, 門檻說明（{t} 帶入門檻值）, 門檻欄
    ("1a", "電子業占新增授信", SJ, "1a_值", "%", "≥ {t:.1f}%（36 月中位數＋3）", "1a_門檻"),
    ("1b", "電子減非電子新增授信年增", SJ, "1b_值", "個百分點", "≥ 20，連續 2 月", None),
    ("1c", "上市＋大型占新增授信", SJ, "1c_值", "%", "> {t:.1f}%（36 月 P80）", "1c_門檻"),
    ("2a", "中型＋小型新增授信 3 月年增", SJ, "2a_值", "%", "< 0 且 < {t:.1f}%（P20），連續 2 月", "2a_門檻"),
    ("2b", "非電子新增授信 3 月年增", SJ, "2b_值", "%", "< 0 且 < {t:.1f}%（P20），連續 2 月", "2b_門檻"),
    ("2c", "五大行週轉金利差年變動", S2, "2c_年變動bp", "bp", "≥ 10，連續 2 月", None),
    ("3a", "拆款減重貼現率 6 月變動", SC, "3a_變動bp", "bp", "≥ 10", None),
    ("3b", "CP 減拆款利差年變動", SC, "3b_變動bp", "bp", "≥ 25", None),
    ("3c", "銀行超額準備", SC, "3c_值億", "億元", "< {t:.0f} 億元（24 月 P20）", "3c_門檻億"),
]
ind = []
for i, name, df, col, unit, txt, tcol in SPEC:
    ok = df[col].dropna()
    p = ok.index.max()
    th = df.loc[p, tcol] if tcol else None
    ind.append({"id": i, "名稱": name, "值": round(float(ok.loc[p]), 2), "單位": unit,
                "門檻": txt.format(t=th) if th is not None else txt,
                "亮燈": str(df.loc[p, i]) == "True", "資料期別": str(p), "晚於燈號月": p > lm})

cond = {c: {"成立": str(cur[c]) == "True",
            "亮燈數": int(sum(str(cur[k]) == "True" for k in ks))}
        for c, ks in [("C1", ["1a", "1b", "1c"]), ("C2", ["2a", "2b", "2c"]), ("C3", ["3a", "3b", "3c"])]}
status = {"產出日": str(date.today()), "燈號月": str(lm), "正式燈號": cur["正式燈號"], "原始燈號": cur["原始燈號"],
          "待確認": str(cur["待確認"]) == "True", "連續月數": streak, "條件": cond, "指標": ind,
          "燈號近 12 月": {str(k): v for k, v in L["正式燈號"].tail(12).items()}}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8")

md = [f"# 本期狀態（產出 {status['產出日']}）", "",
      f"- 燈號月：{lm}；正式燈號：**{cur['正式燈號']}**（連續 {streak} 個月）；原始燈號：{cur['原始燈號']}"
      + ("；**待確認換燈**" if status["待確認"] else ""),
      "- 條件：" + "；".join(f"{c} {'成立' if v['成立'] else '未成立'}（{v['亮燈數']}/3）" for c, v in cond.items()), "",
      "| 代號 | 指標 | 最新值 | 門檻 | 亮燈 | 資料期別 |", "|---|---|---|---|---|---|"]
for x in ind:
    md.append(f"| {x['id']} | {x['名稱']} | {x['值']:,} {x['單位']} | {x['門檻']} | {'●' if x['亮燈'] else '·'} | "
              f"{x['資料期別']}{'（先行）' if x['晚於燈號月'] else ''} |")
(OUT / "status.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
