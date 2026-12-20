"""固定圖表。讀 series/*.csv，寫 out/charts/<資料月>/*.png。

圖 0　燈號歷史條（2019 起）
圖 1　C1 資金集中：電子占比與門檻、電子與非電子年增
圖 2　C2 其他企業受排擠：2a、2b、2c 三項與門檻
圖 3　C3 銀行資金：短期利率、3b 利差年變動、3c 超額準備
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager as fm

D = Path.home() / "ai-credit-data/series"
FONTS = ["PingFang TC", "Noto Sans CJK TC", "Heiti TC", "Arial Unicode MS"]
have = {f.name for f in fm.fontManager.ttflist}
plt.rcParams["font.family"] = [f for f in FONTS if f in have][:1] or ["sans-serif"]
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 10, "axes.edgecolor": "#C9D3DC",
                     "axes.labelcolor": "#172F45", "xtick.color": "#4A5D70", "ytick.color": "#4A5D70",
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
BLUE, GREY, GREEN, OCHRE, GRID, INK, RED = "#126CB3", "#8696A4", "#168B85", "#B97514", "#E7EDF2", "#172F45", "#C8362F"
LIGHT = {"綠": "#2E9E6B", "黃": "#E8B730", "橙": "#E0782F", "紅": "#C8362F", "深紅": "#7E1F1A", "灰": "#9AA6B2"}
MONTHS = 24


def load(name):
    df = pd.read_csv(D / name, index_col="ym")
    df.index = pd.PeriodIndex(df.index, freq="M")
    return df


L, J, SJ, C, SC, F, S2 = (load(n) for n in ["lights.csv", "jcic_monthly.csv", "signals_jcic.csv", "cbc_monthly.csv",
                                            "signals_cbc.csv", "five_banks.csv", "signals_2c.csv"])
end = L.index.max()
OUT = Path.home() / f"ai-credit-data/out/charts/{end}"
OUT.mkdir(parents=True, exist_ok=True)
t = lambda idx: idx.to_timestamp()
win = lambda df: df.loc[end - MONTHS + 1: end]


def style(ax, unit=""):
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    if unit:
        ax.set_ylabel(unit, fontsize=9)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%y/%m"))


def finish(fig, title, sub, src, name):
    h = fig.get_figheight()
    fig.subplots_adjust(top=1 - 1.0 / h, bottom=0.75 / h)
    fig.text(0.02, 1 - 0.28 / h, title, ha="left", va="center", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.02, 1 - 0.58 / h, sub, ha="left", va="center", fontsize=9.5, color="#4A5D70")
    fig.text(0.02, 0.18 / h, f"資料來源：{src}。資料截至 {end}。", ha="left", va="center", fontsize=8, color=GREY)
    fig.savefig(OUT / name, bbox_inches="tight")
    plt.close(fig)
    print("寫入", OUT / name)


# 圖 0　燈號歷史條
rows = [("正式燈號", None), ("C1 資金集中", "C1"), ("　1a 電子占比", "1a"), ("　1b 電子減非電子", "1b"), ("　1c 上市＋大型", "1c"),
        ("C2 其他企業受排擠", "C2"), ("　2a 中小量縮", "2a"), ("　2b 非電子量縮", "2b"), ("　2c 週轉金變貴", "2c"),
        ("C3 銀行資金趨緊", "C3"), ("　3a 拆款利差", "3a"), ("　3b CP 利差", "3b"), ("　3c 超額準備", "3c")]
fig, ax = plt.subplots(figsize=(11, 5.6))
x = t(L.index)
w = pd.Timedelta(days=31)
for i, (lab, col) in enumerate(rows):
    y = len(rows) - i
    if col is None:
        ax.bar(x, 0.9, bottom=y - 0.45, width=w, color=[LIGHT[v] for v in L["正式燈號"]], align="edge", lw=0)
    else:
        on = L[col].astype(str) == "True"
        main = col.startswith("C")
        ax.bar(x[on.values], 0.7 if main else 0.5, bottom=y - (0.35 if main else 0.25), width=w, align="edge", lw=0,
               color=INK if main else BLUE, alpha=1 if main else 0.55)
    ax.text(x[0] - pd.Timedelta(days=20), y, lab, ha="right", va="center", fontsize=9,
            fontweight="bold" if (col is None or col.startswith("C")) else "normal", color=INK)
for y in (len(rows) - 0.5 - 0, len(rows) - 4.5, len(rows) - 8.5):
    ax.axhline(y, color=GRID, lw=1)
ax.set_yticks([])
ax.set_ylim(0.3, len(rows) + 0.6)
ax.set_xlim(x[0], x[-1] + w)
ax.spines["left"].set_visible(False)
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
handles = [plt.Rectangle((0, 0), 1, 1, color=LIGHT[k]) for k in LIGHT]
ax.legend(handles, list(LIGHT), ncol=6, loc="lower right", bbox_to_anchor=(1, 1.0), frameon=False, fontsize=9, handlelength=1.2)
cur = L["正式燈號"].iloc[-1]
streak = (L["正式燈號"][::-1] != cur).cumsum().eq(0).sum()
finish(fig, f"燈號：連續 {streak} 個月{cur}燈",
       "上排為正式燈號（原始燈號連續 2 個月相同才換燈）；深色列為三個條件，淺色列為各項指標，有色塊代表當月亮燈。",
       "聯徵中心 1-49／1-50／1-51、中央銀行；本研究計算", "0_燈號歷史.png")

# 圖 1　C1
j, s = win(J), win(SJ)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6.4), sharex=True, gridspec_kw={"hspace": 0.32})
a1.bar(t(j.index), j["E_share"], width=20, color=BLUE, label="電子業占新增授信")
a1.plot(t(s.index), s["1a_門檻"], color=OCHRE, lw=1.6, ls="--", label="1a 門檻：過去 36 月中位數＋3 個百分點")
a1.set_ylim(0, max(j["E_share"].max(), s["1a_門檻"].max()) * 1.25)
a1.legend(loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8.5, ncol=2)
style(a1, "%")
a2.plot(t(j.index), j["E_yoy"], color=BLUE, lw=2, marker="o", ms=3, label="電子業新增授信年增")
a2.plot(t(j.index), j["nonE_yoy"], color=GREY, lw=2, marker="o", ms=3, label="非電子業新增授信年增")
a2.axhline(0, color=INK, lw=0.6)
a2.legend(loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8.5, ncol=2)
style(a2, "年增 %")
e, n = j["E_yoy"].iloc[-1], j["nonE_yoy"].iloc[-1]
finish(fig, f"C1 資金集中：電子業年增 {e:.0f}%，非電子業 {n:.0f}%",
       f"{end} 電子業占新增授信 {j['E_share'].iloc[-1]:.1f}%，上市＋大型企業占 {j['L_share'].iloc[-1]:.1f}%。電子業是 AI 相關活動的代理，不等於純 AI。",
       "聯徵中心 1-49、1-50、1-51 企業新增授信", "1_C1資金集中.png")

# 圖 2　C2
s, f2 = win(SJ), win(S2)
fig, axs = plt.subplots(3, 1, figsize=(10, 8.2), sharex=True, gridspec_kw={"hspace": 0.45})
for ax, v, th, lab, col in [(axs[0], "2a_值", "2a_門檻", "2a 中型＋小型企業新增授信（近 3 月合計年增）", GREEN),
                            (axs[1], "2b_值", "2b_門檻", "2b 非電子業新增授信（近 3 月合計年增）", GREY)]:
    ax.plot(t(s.index), s[v], color=col, lw=2, marker="o", ms=3, label=lab)
    ax.plot(t(s.index), s[th], color=OCHRE, lw=1.4, ls="--", label="門檻：過去 36 月第 20 百分位")
    ax.axhline(0, color=INK, lw=0.6)
    hit = s[v.split("_")[0]].astype(str) == "True"
    ax.scatter(t(s.index[hit.values]), s[v][hit.values], color=RED, s=40, zorder=3, label="亮燈")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8, ncol=3)
    style(ax, "%")
ax = axs[2]
ax.bar(t(f2.index), f2["2c_年變動bp"], width=20, color=[RED if v >= 10 else OCHRE for v in f2["2c_年變動bp"]],
       label="2c 五大行週轉金利率減重貼現率：較去年同月變動")
ax.axhline(10, color=RED, lw=1.2, ls="--", label="門檻 10bp")
ax.set_ylim(min(-5, f2["2c_年變動bp"].min() * 1.2), max(15, f2["2c_年變動bp"].max() * 1.2))
ax.axhline(0, color=INK, lw=0.6)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8, ncol=2)
style(ax, "bp")
n2 = int(sum(str(x) == "True" for x in [SJ["2a"].iloc[-1], SJ["2b"].iloc[-1], S2["2c"].reindex([end]).iloc[0]]))
finish(fig, f"C2 其他企業受排擠：3 項中 {n2} 項亮燈，{'成立' if n2 >= 2 else '未成立'}",
       "2a、2b 看「量縮」，2c 看「變貴」；3 項中 2 項亮燈才成立。亮燈需連續 2 個月符合條件。",
       "聯徵中心 1-50、1-51；中央銀行五大銀行新承做放款統計", "2_C2其他企業.png")

# 圖 3　C3
c, sc = win(C), win(SC)
fig, axs = plt.subplots(3, 1, figsize=(10, 8.2), sharex=True, gridspec_kw={"hspace": 0.45})
ax = axs[0]
ax.plot(t(c.index), c["CP30"], color=OCHRE, lw=2, label="商業本票 1-30 天初級利率")
ax.plot(t(c.index), c["ON"], color=BLUE, lw=2, label="金融業拆款利率")
ax.step(t(c.index), c["DR"], where="mid", color=GREY, lw=1.6, ls="--", label="重貼現率（月內日加權）")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8, ncol=3)
style(ax, "%")
ax = axs[1]
ax.bar(t(sc.index), sc["3b_變動bp"], width=20, color=[RED if v >= 25 else BLUE for v in sc["3b_變動bp"]],
       label="3b CP 減拆款利差：較去年同月變動")
ax.axhline(25, color=RED, lw=1.2, ls="--", label="門檻 25bp")
ax.axhline(0, color=INK, lw=0.6)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8, ncol=2)
style(ax, "bp")
ax = axs[2]
ax.bar(t(sc.index), sc["3c_值億"], width=20, color=GREEN, label="3c 銀行超額準備")
ax.plot(t(sc.index), sc["3c_門檻億"], color=RED, lw=1.4, ls="--", label="門檻：過去 24 月第 20 百分位")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8, ncol=2)
style(ax, "億元")
n3 = int(sc[["3a", "3b", "3c"]].iloc[-1].astype(str).eq("True").sum())
finish(fig, f"C3 銀行資金：3 項中 {n3} 項亮燈，{'成立' if n3 >= 2 else '未成立'}",
       f"{end} CP 減拆款利差較去年擴大 {sc['3b_變動bp'].iloc[-1]:.0f}bp；超額準備 {sc['3c_值億'].iloc[-1]:.0f} 億元。",
       "中央銀行貨幣市場利率、央行利率、金融機構準備金", "3_C3銀行資金.png")
sys.exit(0)
