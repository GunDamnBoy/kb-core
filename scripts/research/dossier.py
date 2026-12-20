#!/usr/bin/env python3
"""一份報告 → 一份給撰稿子代理讀的卷宗。**這支會寫檔。**

用法：dossier.py <slug> [--extracted DIR] [--out DIR]

## 為什麼要有它

2026-08-22 量出來的：一次工具往返約 1.5 萬到 2 萬有效 token，
而**真正寫出來的字只佔 0–1%**。最貴的那個子代理跑了 85 輪，其中

- **第 3 到 20 輪在讀同一個檔**，每次切不同片段；
- **第 21 到 30 輪在逆向工程規格** —— 找字數規則、找閘門怎麼比對、找 chartkit 支援哪些圖型。

兩段都是文件問題。前者是**每個分支都要的東西被藏在一個檔案路徑後面**，
於是它只能盲切；後者是**規格說了規則存在、沒說規則是什麼**
（有個子代理明講「發布閘門的實作我找不到」）。

卷宗把兩件事一起解掉：規格內嵌在最前面，內文附**頁次目錄**，
所以要跳哪一頁是看得出來的，不是猜的。

## 為什麼不整份塞進派工單

內文平均 6.3 萬 token，最大一份 20.8 萬 —— 整份塞會撐爆子代理的脈絡。
**卷宗是讓它不必盲切，不是讓它不必選。**
"""
from __future__ import annotations
import argparse, json, os, re, sys

_KB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _paths  # noqa: E402

A = json.load(open(os.path.join(_KB, "research", "anchors.json"), encoding="utf-8"))
ADV = json.load(open(os.path.join(_KB, "advisory", "anchors.json"), encoding="utf-8"))

# 揭露頁佔內文 10%，而它對撰稿沒有任何用處。**剃掉它是為了讓目錄短，不是為了省那 10%。**
#
# **2026-09-14：這裡曾經有一條 `Global Investment Research`，而那是高盛印在
# 每一頁的頁尾，不是揭露頁標記。** 它一條從卷宗目錄裡靜默刪掉了 **153 頁**，
# 全部是高盛（高盛總共掉 214 頁，花旗 15、野村 13、JPM 6）。
# 實例：農業分析 13 頁內文只留 5 頁，被剃的 8 頁裡有 7 頁是被它打中的，
# 而那 7 頁裝著三個風險中兩個的全部量化憑據。
#
# 它能安靜一個月的原因很具體：**卷宗從來沒有印出它剃掉幾頁。**
# `extract.py` 的檔頭寫著「一個剃太多的清洗器，跟一個乾淨的文件，輸出長得一樣」——
# 這支沒有繼承那條紀律，所以下面的目錄標頭現在會把剃掉的頁數印出來。
#
# 被歸因錯過一次：當輪子代理猜是「首行不是標題／以 Exhibit 開頭」，
# 那個猜測被寫進 W37 的 notes 發布出去了。**真因是一個券商專屬的字串
# 混進了一張宣稱通用的表。** 換下來的這幾條全部取自實測樣本：
# 153 頁中 25 頁是真法遵頁，新規則抓 25/25，**誤殺內文 0/128**。
DISC = re.compile(r"Disclosure Appendix|Reg AC|analyst certification|"
                  r"Distribution of ratings|"
                  # ↓ 高盛真正的法遵頁開頭語（實測，不是預防性地想出來的）
                  r"Differing Levels of Service|"
                  r"Rating Distribution\s+Investment Banking|"
                  r"conducts a global full-service, integrated investment banking|"
                  r"Certain transactions, including those involving futures, options|"
                  r"options and futures disclosure documents|"
                  r"Additional disclosures required under the laws|"
                  # **不是裸的 `Global Investment Research`** —— 那是頁尾。
                  # 要連著 `had investment ratings` 才是評等分佈那一頁。
                  r"Global Investment Research had investment ratings|"
                  r"views attributed to third party presenters", re.I)

# **揭露頁是一整段尾巴，不是散落的幾頁。**（2026-09-28）
#
# 上面那張表逐頁比對開頭語，只抓得到**每一段法遵文字的第一頁**：後面接著的
# 「Regulatory disclosures」「not registered as a dealer in … Canada」等頁
# 開頭語不在表裡，於是留在目錄。W39 兩位撰稿子代理各自回報（航太 body[12–13]、
# 非住宅營建 body[8–9]）。所以改成：**第一個命中頁之後全部視為揭露頁。**
#
# 這條規則只有一個陷阱，而且是實測出來的：高盛長報告的**目錄頁**把
# 「Disclosure Appendix」列成一個章節（`Table of Contents … Disclosure Appendix`），
# 逐頁比對時它就已經被誤剃（4 份，body[0]），改成「之後全剃」會變成**整份剃光**。
# 所以目錄頁不算命中。
#
# 量測（2026-09-28，extracted/ 全部 165 份）：155 份有命中；尾巴規則多剃 574 頁；
# 多剃的頁裡含 `Exhibit／Figure N` 而又不是評等或目標價歷史表的：**0 頁**。
# 看不到的：揭露段之後還接著真內文的報告（量測樣本裡沒有，但券商改版會有）。
TOC = re.compile(r"Table of Contents", re.I)

# **目錄不一定只有一頁（2026-12-21 補）。** 高盛《Strategy in Style》（70 頁）的目錄跨兩頁，
# 第二頁沒有「Table of Contents」字樣，卻有一列 `Disclosure Appendix             68` ——
# 於是第 2 頁就被當成揭露段的開頭，**67 頁內文全被剃掉**，目錄只剩兩頁目錄頁。
# 判準：那一頁的命中**全都是**「Disclosure Appendix ＋ 兩個以上空白 ＋ 頁碼」這種目錄列，
# 就不算命中。量測（extracted/ 全部 302 份）：切點改變 1 份（就是這一份，2 → 66，
# 66 正是真的 Disclosure Appendix）；其餘 301 份 0 份改變。
TOC_LINE = re.compile(r"Disclosure Appendix\s{2,}\d{1,3}\s*$", re.M | re.I)


def _only_toc_hits(head_text):
    hits = list(DISC.finditer(head_text))
    return bool(hits) and all(
        m.group(0).lower() == "disclosure appendix" and TOC_LINE.match(head_text, m.start())
        for m in hits)


# **摩根士丹利的法遵段以一頁「Disclosure Section」標題開頭**（2026-12-17，10/10）。
# 上面那張表對它只抓到 3/10 —— 另外 7 份的揭露頁整段留在目錄裡。
# 要錨在**頁的第一行**：同一個詞也出現在第一頁的導引語裡
# （TAIWAN 那份 `refer to the Disclosure Section` 在 body[1] 之前就有）。
# 第一行先去掉右欄（三個以上空白之後）與那個單獨的 `M` 字標。
# 量測：10 份各恰好一頁命中；已被舊表抓到的 3 份切點完全相同；
# 新切點之後含 `Exhibit N` 的頁 0 頁；既有 259 份切點 0 份改變。
MS_DISC_HEAD = "Disclosure Section"


def _first_line(pg):
    for l in pg.splitlines():
        left = re.split(r"\s{3,}", l.strip())[0]
        if left and left != "M":
            return left
    return ""


def disclosure_start(body):
    """第一個揭露頁的索引；沒有就回 len(body)。目錄頁不算命中。"""
    for i, pg in enumerate(body):
        if (DISC.search(pg[:1200]) and not TOC.search(pg[:300])
                and not _only_toc_hits(pg[:1200])):
            return i
        if _first_line(pg).startswith(MS_DISC_HEAD):
            return i
    return len(body)


CH = json.load(open(os.path.join(_KB, "chart", "anchors.json"), encoding="utf-8"))["kinds"]

# **圖型的值域與選型判準都住在每日五圖的 anchors 裡**，這裡讀它、不抄它。
# 抄一份的代價 2026-08-22 付過了：`waterfall` 的數字被寫進 `groups`，
# 而 `_draw_waterfall` 讀的是 `vals` —— 圖畫成空白、不丟例外、檢查全綠。
KINDS = {k: v for k, v in CH.items() if isinstance(v, dict) and "data" in v}
PICK = {k: v for k, v in (CH.get("_pick") or {}).items() if not k.startswith("_")}


def tier_of(pages):
    for t in A["summary_tiers"]["tiers"]:
        if t["under_pages"] is None or pages < t["under_pages"]:
            return t
    return A["summary_tiers"]["tiers"][-1]


def content_pages(d):
    """實質頁數：第一頁 ＋ 揭露段之前的內文頁（`anchors.summary_tiers.quick_note`）。"""
    return 1 + disclosure_start(d.get("body") or [])


def tier_for(d):
    """**篇幅層的唯一判準**（2026-12-21 起 assemble／check_part／卷宗都走這一支）。

    `extracted_at` 不早於 `quick_note.effective_from`、且實質頁數 ≤ `max_content_pages`
    的報告走快評層；其餘照總頁數走原三層。不回溯的理由寫在 anchors 的 `_effective_from`。
    """
    q = A["summary_tiers"].get("quick_note")
    if q and (d.get("extracted_at") or "")[:10] >= q["effective_from"] \
            and content_pages(d) <= q["max_content_pages"]:
        return {"under_pages": None, "target": q["target"], "chars": q["chars"],
                "quick_note": True}
    return tier_of(d["pages"])


def head(line, n=68):
    """每一頁的第一句可讀的話，當目錄用。"""
    for raw in line.split("\n"):
        s = raw.strip()
        if len(s) > 24 and re.search(r"[a-z]{4}", s):
            return s[:n]
    return (line.strip().replace("\n", " ")[:n]) or "（無可讀文字）"


def build(d):
    pages, t = d["pages"], tier_for(d)
    lo, hi = t["chars"]
    themes = "\n".join(f"  - {g['name']}" for g in ADV["groups"])
    body = d.get("body") or []
    keep = [(i, pg) for i, pg in enumerate(body[:disclosure_start(body)])]

    L = [f"# 卷宗｜{d.get('broker','?')}　{d.get('title','?')}", "",
         f"- slug：`{d['slug']}`",
         f"- 日期：{d.get('date','?')}　頁數：**{pages}**　抽取器：{d.get('engine','?')}",
         f"- **精華目標 {t['target']:,} 字（區間 {lo:,}–{hi:,}）**"
         + ("　—— 快評層：扣掉揭露頁後實質內容只有 "
            f"{content_pages(d)} 頁（`anchors.summary_tiers.quick_note`）" if t.get("quick_note") else ""),
         "",
         "---", "",
         "## 規格：你需要的規則全在這裡，不用去別的地方找", "",
         "**字數怎麼算**（`assemble.py` 的 `count()`，會覆寫你自報的數字）：",
         "剝掉標題記號與 `**` `__` `` ` `` `*` 與行首破折號，"
         "再去掉**所有**空白，數剩下的字元。中英文一視同仁。", "",
         "**原句與 grounding 怎麼比對**（發布閘門 `checks/research.py` 的 `_norm`）：",
         "比對前會把連續空白塌縮成單一空格、把彎引號與各式破折號折疊成直的。",
         "所以**跨行可以**，跨頁不行（中間夾著頁尾與頁碼）。用子字串包含，不是整行相等。", "",
         "**選型：先問資料長什麼形狀，不是先問哪張好看。**", "",
         "| 你的資料是 | 用 | 數字填在這些欄位 |", "|---|---|---|"]
    for desc, kind in PICK.items():
        flds = "、".join(f"`{x}`" for x in KINDS.get(kind, {}).get("data", []))
        L.append(f"| {desc} | `{kind}` | {flds} |")
    L += ["",
          "**填錯欄位不會報錯，會畫出一張空白圖。** "
          f"{CH.get('_pick', {}).get('_anti', '')}", "",
         "**`theme` 只能從這 15 組挑，一字不差**：", themes, "",
         "---", "",
         f"## 第一頁（分析師自己寫的立場，{len(d.get('page_one') or ''):,} 字元）", "",
         "```", (d.get("page_one") or "").rstrip(), "```", "",
         "---", ""]
    if d.get("page_one_columns"):
        L += ["## 第一頁（右側分析師欄已切開的版本）", "",
              "**這一份是機械切欄的結果，不保證對。** 上面那一份 `page_one` 才是"
              "閘門拿來比對的正本 —— `quote` 與 `grounding` 一律從**上面那份**取。",
              "",
              "第一頁右側常是分析師姓名與電話，逐行抽取會把它插進句子中間"
              "（`…quarters, yet its` ／ `Niklas Garnadt` ／ `labour market remains weak.`）。"
              "**兩份讀起來哪一份是通順的，你一眼看得出來，偵測程式看不出來。**",
              "", "```", (d.get("page_one_columns") or "").rstrip(), "```", "",
              "---", ""]
    # **剃掉多少要印出來，跟 `extract.py` 同一條紀律。**
    # 2026-09-14 之前這裡只印保留了幾頁 —— 於是一條把 153 頁誤判成揭露頁的規則
    # 安靜了一個月，而卷宗讀起來完全正常。**剃太多與文件本來就短，長得一樣。**
    cut = len(body) - len(keep)
    L += [f"## 內文目錄（內文 {len(body)} 頁，**剃除揭露頁 {cut} 頁**，"
         f"列出 {len(keep)} 頁；合計 {sum(len(p) for _, p in keep):,} 字元）", "",
         "**要哪一頁就取哪一頁，不要整份載入。** 下面每一行是那一頁的第一句可讀的話。", "",
         "剃除的判準是：**第一個法遵頁（看開頭語，目錄頁不算）之後整段都剃**。**如果你取頁時發現目錄少了你需要的那一頁，"
         "那就是這條規則又誤判了 —— 直接取那個 `body[i]`，並在回報裡具名說出來。**", ""]
    for i, pg in keep:
        L.append(f"- **第 {i + 2} 頁**（`body[{i}]`，{len(pg):,} 字元）　{head(pg)}")
    # **這一行不能寫死絕對路徑。** 卷宗會活過產生它的那個工作階段，而
    # `_paths.extracted()` 在 Cowork 裡展開成
    # `/sessions/<階段 id>/mnt/broker-research/extracted` —— 階段 id 每次都不一樣。
    # 2026-08-23 讀到的卷宗裡就還留著上一個階段的 id，
    # **照著它跑會拿到「檔案不存在」，而那看起來像資料掉了，不像路徑過期。**
    # 改成執行時才決定：跟 `_paths.root()` 同一套規則（環境變數優先，沒設才退回 `~`）。
    L += ["", "取單頁：", "```",
          "python3 -c \"import json,os;"
          f"r=os.environ.get('{_paths.ENV}') or os.path.expanduser('~/broker-research');"
          f"d=json.load(open(r+'/extracted/{d['slug']}.json',encoding='utf-8'));"
          "print(d['body'][N])\"", "```", ""]

    tb = d.get("tables") or []
    if tb:
        L += ["---", "", f"## 表格（{len(tb)} 個，抽取器解出來的）", "",
              "**欄位常常錯位**，所以它們不是重製圖的來源 —— "
              "圖裡的數字要從內文明確寫出來的地方取。表格列可以當 `grounding`，"
              "但要整列原文複製。", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    ap.add_argument("slug")
    ap.add_argument("--extracted", default=None)
    ap.add_argument("--out", default=None)
    a, unknown = ap.parse_known_args()
    if unknown:
        print(f"不認得的旗標：{' '.join(unknown)}", file=sys.stderr)
        return 12
    E = os.path.expanduser(a.extracted) if a.extracted else _paths.extracted()
    O = os.path.expanduser(a.out) if a.out else _paths.under("dossier")
    src = os.path.join(E, f"{a.slug}.json")
    if not os.path.exists(src):
        print(f"找不到 {src}", file=sys.stderr)
        return 12
    d = json.load(open(src, encoding="utf-8"))
    os.makedirs(O, exist_ok=True)
    out = os.path.join(O, f"{a.slug}.md")
    open(out, "w", encoding="utf-8").write(build(d))
    print(f"→ {out}（{os.path.getsize(out):,} bytes）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
