"""把執行報告裡的子代理「近似表」抄成一份可以排序、畫線的 CSV。

    python3 ~/kb-core/tools/usage_approx.py            # 重建 metrics/usage_approx.csv，內容沒變就不寫
    python3 ~/kb-core/tools/usage_approx.py --print    # 只印，不寫

## 為什麼是另一份檔，不是 usage.csv 的新欄位

2026-12-09 起雲端容器不再保存逐字稿，`usage.csv` 的 token 欄從那天起只能留空
（`bounded=sidecar-notx`，見 `metrics/MEASURE.md`〈2026-12-09 起沒有逐字稿可搬〉）。
輪次在執行報告〈用量〉一節另寫一張近似表：每個 Agent 呼叫回傳的 `<usage>` 區塊。

**近似值不進 `usage.csv`** —— 2026-12-12 定的規矩，理由是它跟舊列量的不是同一個東西：
- 舊列的 `subagent_tokens_k` 是逐字稿逐輪加總的**有效 token**（每一次來回的輸入都算一次）；
- 近似表的 `subagent_tokens` 是 Agent 工具回傳的數字，量級小一個數量級
  （2026-12-20：近似表合計 1,645,626，而 12-08 以前的子代理有效 token 中位數約 11,170k）。
**兩者接在同一條線上，會畫出一個不存在的「省了 85%」。** 所以分開放，欄名也分開。

這份檔只答一件事：**雲端輪次之間互相比**（哪一天、哪一個角色變重了）。不能跟 12-08 以前的列比。

## 讀什麼

`~/outbox/<日期>-run-report.md`（advisory 的報告在 outbox 根目錄）。
表頭含 `subagent_tokens` 欄的 Markdown 表格就是近似表；欄名歷來換過三種寫法
（`分鐘`／`duration_ms`、有沒有 `agentId`、有沒有 `角色`），這裡按欄名找、不按位置。
`合計` 那一列不採信，**自己加總**；兩者不一致時 `note` 欄寫出來。
"""
from __future__ import annotations

import csv
import glob
import io
import os
import re
import sys

HOME = os.path.expanduser("~")
OUTBOX = os.path.join(HOME, "outbox")
KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(KB, "metrics", "usage_approx.csv")
COLS = ["date", "system", "agents", "approx_subagent_tokens_k", "tool_uses",
        "agent_minutes", "source", "note"]


def _num(x: str):
    x = x.strip().replace(",", "").replace("`", "")
    try:
        return float(x)
    except ValueError:
        return None


def parse(path: str):
    """回傳 dict 或 None（沒有近似表）。"""
    lines = open(path, encoding="utf-8").read().splitlines()
    for i, ln in enumerate(lines):
        if not ln.lstrip().startswith("|"):
            continue
        head = [c.strip() for c in ln.strip().strip("|").split("|")]
        if "subagent_tokens" not in head:
            continue
        it = head.index("subagent_tokens")
        iu = head.index("tool_uses") if "tool_uses" in head else None
        im = head.index("分鐘") if "分鐘" in head else None
        idm = head.index("duration_ms") if "duration_ms" in head else None
        tok = uses = mins = 0.0
        n, stated = 0, None
        for row in lines[i + 2:]:
            if not row.lstrip().startswith("|"):
                break
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if len(cells) <= it:
                continue
            t = _num(cells[it])
            if "合計" in row:
                stated = t
                continue
            if t is None:
                continue
            n += 1
            tok += t
            if iu is not None and len(cells) > iu and _num(cells[iu]) is not None:
                uses += _num(cells[iu])
            if im is not None and len(cells) > im and _num(cells[im]) is not None:
                mins += _num(cells[im])
            elif idm is not None and len(cells) > idm and _num(cells[idm]) is not None:
                mins += _num(cells[idm]) / 60000
        if n == 0:
            return None
        note = ""
        if stated is not None and abs(stated - tok) > 1:
            note = f"報告的合計 {stated:,.0f} 與逐列加總 {tok:,.0f} 不一致，採逐列加總"
        return {"agents": n, "approx_subagent_tokens_k": round(tok / 1000, 1),
                "tool_uses": int(uses), "agent_minutes": round(mins, 1), "note": note}
    return None


def build() -> str:
    rows = []
    for p in sorted(glob.glob(os.path.join(OUTBOX, "*-run-report.md"))):
        m = re.match(r"(\d{4}-\d{2}-\d{2})-run-report\.md$", os.path.basename(p))
        if not m:
            continue
        r = parse(p)
        if r:
            rows.append({"date": m.group(1), "system": "advisory",
                         "source": os.path.relpath(p, HOME), **r})
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def main(argv) -> int:
    text = build()
    if "--print" in argv:
        print(text, end="")
        return 0
    old = open(CSV_PATH, encoding="utf-8").read() if os.path.exists(CSV_PATH) else None
    if old == text:
        return 0
    with open(CSV_PATH + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(CSV_PATH + ".tmp", CSV_PATH)
    print(f"usage_approx.csv 更新：{text.count(chr(10)) - 1} 列")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
