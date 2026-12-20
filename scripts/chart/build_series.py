# -*- coding: utf-8 -*-
"""
build_series.py — 把當日 JSON 裡的 `series_spec` 實體化成 `series`。

**為什麼存在**：2026-08-09 量測，執行者每天親手把 ~34,000 字元的資料點打進 JSON，
是整輪最大的單一 token 成本——而那些數字機器本來就有（`fetch.py` 的快取與轉換函式）。
執行者該做的是「決定畫什麼」，不是「抄寫資料點」。

用法：
    在 chart 裡寫 `series_spec`（見下），然後：
        python3 ~/kb-core/scripts/chart/build_series.py <day>            # 實體化所有含 spec 的圖
        python3 ~/kb-core/scripts/chart/build_series.py <day> --dry-run  # 只印會產生什麼，不寫檔
        python3 ~/kb-core/scripts/chart/build_series.py <day> --doc <工作檔>  # 每日輪次用這個
        python3 ~/kb-core/scripts/chart/build_series.py --selftest       # 離線驗證轉換邏輯

spec 格式（每條序列一個物件）：
    {"id": "^SOX",              ← fetch.py 認得的代號（Yahoo 或 FRED）
     "name": "費城半導體",       ← 圖例名稱，必填
     "t": "rebase",             ← 轉換：值域的家在 anchors.series.spec_transforms
     "since": "2026-01-02",     ← 起日（rebase 的基期＝起日）
     "style": "bar",            ← 選填，同 series 的欄位
     "axis": "right", "dash": true, "color": "#..."（同上，都選填）}

    chart 層可加 "series_align": true → 先取所有序列交易日交集再轉換
    （跨市場比較必須開，否則台美假日錯位）。

轉換說明：
    raw    原值
    rebase 起日＝100（用 fetch.rebase）
    diff   一階差分（月增；非農用）
    yoy    對 12 期前的年增率 %（CPI／PCE 用；**前 12 期會被消耗掉**）
    ma:N   N 期移動平均，**自動標 derived**
    vol:N  N 期日報酬標準差 %，**自動標 derived**（衍生序列的 QA 四分法見 brief 3.4）
    pct:N  N 期百分比變動 %，**自動標 derived**；**前 N 期會被消耗掉**；
           月頻按日曆回推 N 個月（缺月的下一期回 None，同 yoy），日頻按位置；
           而且窗口互相重疊（相鄰點共用 N−1 個觀測）——引用相關係數或分位時要說出來

**跨序列的運算（相減、比值）不在這個文法裡**，理由在
`anchors.series.spec_transforms._why_no_subtraction`：`_transform` 只拿得到一條序列。
那一類一律手工組 `series` 並寫 `provenance.computed`，**不要寫一份跑不動的 spec**。

設計原則：
    · `series_spec` 寫進 JSON 後**保留**，與 `series` 並存——spec 是「這條線怎麼來的」
      的紀錄，讓任何一天的圖連轉換方式都可考。
    · 已有 `series` 且無 `series_spec` 的圖**完全不碰**（手工序列仍合法）。
    · 取數走 `fetch.get()`：同日已抓過就吃快取，不重複打外部站台。
"""
from __future__ import annotations
import json, os, statistics, sys

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _repo  # noqa: E402
from kbcore.repo import write_day_json  # noqa: E402  （_repo 匯入時已把 kb-core 根加進 sys.path）
from kbcore.series import is_monthly as _is_monthly  # noqa: E402
REPO = _repo.repo()
# 同目錄的兄弟模組。舊制是 os.path.join(REPO, "tools")——
# 那綁在「程式住在資料 repo 底下」這個佈局上，搬家就斷。
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch as F                                       # noqa: E402


# `_is_monthly` 2026-09-10 搬進 `kbcore/series.py`（見上面的 import）。
# **這一份本來就是三份實作裡唯一對的那一份** —— 另外兩份（`prep_chart._stale`、
# `checks/chart.py` 的 `series_freshness`）只看末日那一筆，
# 於是 2026-09-01 那天的日頻序列被當成月頻。搬家是為了讓那兩份 import 得到它，
# 名字保留是因為這個檔內部有四處在用。


def _shift_months(day: str, n: int) -> str:
    y, m = int(day[:4]), int(day[5:7])
    t = y * 12 + (m - 1) - n
    return f"{t // 12:04d}-{t % 12 + 1:02d}{day[7:]}"


def _transform(d: list, v: list, t: str) -> tuple[list, list, bool]:
    """回傳 (dates, values, derived)。

    **`diff` 與 `yoy` 對月頻序列一律按「日曆」回推，不是按「往回數幾個觀測值」。**

    2026-08-09 實測抓到的真實例子：`CPIAUCSL` 缺 2025-10（官方那個月沒發布），
    而原本的 `v[i] / v[i-12]` 是位置對應——跨過缺口就變成**13 個月變動**，
    卻仍標示為「年增率」。當時受影響的是 2025-11 起共 8 個點，
    正好蓋住總體 CPI 由 2.66 跳到 4.27 的那段加速。
    **數字看起來完全正常，不會露餡**——這正是本系統一再遇到的那類錯。

    找不到對應月份就回 `None`（圖上斷開），**不要拿相鄰的月份頂替**。
    """
    if t == "raw":
        return d, v, False
    if t == "rebase":
        s = F.rebase({"d": d, "v": v})
        return s["d"], s["v"], False
    if t == "diff":
        if _is_monthly(d):
            mp = dict(zip(d, v))
            out = [(mp[x] - mp[_shift_months(x, 1)]) if _shift_months(x, 1) in mp else None
                   for x in d[1:]]
            return d[1:], [None if x is None else round(x, 2) for x in out], False
        return d[1:], [round(v[i] - v[i - 1], 2) for i in range(1, len(v))], False
    if t == "yoy":
        if not _is_monthly(d):
            raise ValueError("yoy 只支援月頻序列（FRED 以每月 1 號標記）。"
                             "日頻資料請改用 rebase 或自行指定比較基期。")
        mp = dict(zip(d, v))
        dd, out = [], []
        for x in d:
            b = _shift_months(x, 12)
            if b not in mp:
                continue                      # 前 12 個月本來就沒有基期，跳過
            dd.append(x)
            out.append(None if mp[b] in (0, None) else round((mp[x] / mp[b] - 1) * 100, 2))
        # **yoy 也標 derived。** 年增率是導出量，而 `qa_series` 抓的是「相鄰觀測的
        # 百分比變動」——當年增率本身接近零（2020-05 總體 CPI 年增 0.2%），
        # 下一個月 0.72% 就會被算成 +260%、z＝7.4，固定誤報。這與 MAINTENANCE §2
        # 記過的「不要餵原始報酬率給 qa_series」是同一個坑：**分母趨近零的導出序列**。
        # 標了之後旗標改為整條說明一次，序列本身仍然正確、照常出圖。
        return dd, out, True
    if t.startswith("ma:"):
        # **歷史不足 N 點的那一段回 None，不回「累積平均」**（2026-12-20 修）。
        # 舊寫法 `/ min(i + 1, n)` 讓前 N−1 點變成「到目前為止的平均」，標的仍是 N 日均線；
        # 搭配 materialize 先截 `since` 再算，`ma:200` 的前 199 點全是假的（2026-09-02 GLD）。
        n = int(t[3:])
        return d, [round(sum(v[i - n + 1:i + 1]) / n, 2) if i >= n - 1 else None
                   for i in range(len(v))], True
    if t.startswith("vol:"):
        n = int(t[4:])
        r = [v[i] / v[i - 1] - 1 for i in range(1, len(v))]
        out, dd = [], []
        for i in range(n - 1, len(r)):
            out.append(round(statistics.pstdev(r[i - n + 1:i + 1]) * 100, 3))
            dd.append(d[i + 1])
        return dd, out, True
    if t.startswith("pct:"):
        # N 期百分比變動。**標 derived**：它跟 `yoy` 是同一類——分母是另一個觀測值，
        # 趨近零時 `qa_series` 會固定誤報（見 `yoy` 那一段的病歷）。
        # **窗口互相重疊**（相鄰點共用 N−1 個觀測），引用相關係數或分位時要說出來。
        n = int(t[4:])
        if n < 1:
            raise ValueError(f"{t!r} 的期數要是正整數")
        dd, out = [], []
        if _is_monthly(d):
            # **月頻按日曆回推 N 個月，跟 `diff`／`yoy` 同一套。**（2026-11-11 加）
            # 原本一律按位置 `v[i - n]`，月頻序列跨過缺月（`CPIAUCSL` 缺 2025-10）時，
            # 2025-11 的「1 期變動」實際是兩個月，卻照樣標成月增 —— 與 2026-08-09
            # 修掉的 yoy 是同一類錯，**數字看起來完全正常、不會露餡**。
            # 封存裡用過的 `pct:` 全在日頻序列上，所以還沒咬到；2026-11-11 的 CPI 發布圖
            # 因為官方沒有年增率而改畫月增，就是因為這一條只能手算。
            # 前 N 個月沒有基期就跳過（同 yoy 的「被消耗掉」）；中段找不到基期回 None（圖上斷開）。
            mp = dict(zip(d, v))
            first = _shift_months(d[0], -n)
            for x in d:
                if x < first:
                    continue
                b = _shift_months(x, n)
                base = mp.get(b)
                dd.append(x)
                out.append(None if base in (0, None) or mp[x] is None
                           else round((mp[x] / base - 1) * 100, 3))
            return dd, out, True
        for i in range(n, len(v)):
            base = v[i - n]
            dd.append(d[i])
            out.append(None if base in (0, None) or v[i] is None
                       else round((v[i] / base - 1) * 100, 3))
        return dd, out, True
    raise ValueError(f"未知的轉換 {t!r} —— 值域的家在 "
                     f"anchors.series.spec_transforms：{_grammar_hint()}")


def _grammar_hint() -> str:
    """值域從 anchors 讀，**這裡不抄一份**。取不到就說取不到，不要退回硬寫的清單。

    2026-09-04 加。在此之前這個錯誤訊息裡有一份手寫的
    `raw/rebase/diff/yoy/ma:N/vol:N` —— 而它就是第二份真相：
    加了 `pct:` 之後，忘了改它的話，訊息會叫人不要用一個其實可以用的值。
    """
    try:
        g = (F.anchors().get("series") or {})["spec_transforms"]
        return "、".join(list(g["exact"]) + [x + "N" for x in g["prefixed"]])
    except Exception:                                    # noqa: BLE001
        return "（anchors.series.spec_transforms 讀不到 —— 那是設定壞了，不是這個值錯了）"


def materialize(c: dict) -> list:
    """把一張圖的 series_spec 變成 series。回傳 series 清單。"""
    specs = c["series_spec"]
    fetched = []
    for sp in specs:
        s = F.get(sp["id"], since=sp.get("since", "2015-01-01"))
        d, v = s["d"], s["v"]
        # **窗口類轉換（ma／vol／pct／diff／yoy）要用 `since` 之前的歷史暖身**（2026-12-20 修）。
        # 以前一律先截 `since` 再算，`ma:N` 的前 N−1 點因此是錯值、`vol`／`pct` 起點晚 N 點。
        # 只有 `raw` 與 `rebase` 先截：rebase 的基期**就是** `since` 那一天。
        if sp.get("since") and sp.get("t", "raw") in ("raw", "rebase"):
            k = next((i for i, x in enumerate(d) if x >= sp["since"]), 0)
            d, v = d[k:], v[k:]
        fetched.append((sp, d, v))

    if c.get("series_align"):
        common = set(fetched[0][1])
        for _, d, _v in fetched[1:]:
            common &= set(d)
        dates = sorted(common)
        fetched = [(sp, dates, [dict(zip(d, v))[x] for x in dates]) for sp, d, v in fetched]

    out = []
    for sp, d, v in fetched:
        t = sp.get("t", "raw")
        dd, vv, derived = _transform(d, v, t)
        if sp.get("since") and t not in ("raw", "rebase"):
            k = next((i for i, x in enumerate(dd) if x >= sp["since"]), len(dd))
            dd, vv = dd[k:], vv[k:]
        item = {"name": sp["name"], "dates": dd, "values": vv}
        for k in ("style", "axis", "dash", "color", "width"):
            if k in sp:
                item[k] = sp[k]
        if derived or sp.get("derived"):
            item["derived"] = True          # ma/vol 自動標，免得忘了（QA 四分法靠它）
        out.append(item)
    return out


def run(day: str, dry: bool = False, doc_path: str = "") -> bool:
    # `doc_path`（`--doc`）：實體化**工作檔**而不是 `data/<day>.json`（2026-09-28，
    # 理由同 render_day.main：日檔只由 publish 寫）。
    path = doc_path or os.path.join(REPO, "data", f"{day}.json")
    doc = json.load(open(path, encoding="utf-8"))
    changed = []
    for c in doc.get("charts", []):
        if "series_spec" not in c:
            continue
        series = materialize(c)
        n = sum(len(s["values"]) for s in series)
        changed.append(f"{c.get('slug','?')}（{len(series)} 條，{n} 點）")
        if not dry:
            c["series"] = series            # spec 保留，與 series 並存
    if not changed:
        print(f"·  {day}：沒有任何圖帶 series_spec，未變更")
        return True
    if dry:
        print(f"·  {day}：（dry-run）會實體化：{'；'.join(changed)}")
        return True
    # 格式的家在 `kbcore/repo.day_json()`，見那裡的 2026-08-29 病歷。
    write_day_json(path, doc)
    print(f"✓  {day}：已實體化 {'；'.join(changed)}")
    return True


def selftest() -> int:
    ok = True
    d = [f"2026-{m:02d}-01" for m in range(1, 13)] + ["2027-01-01"]
    v = [float(100 + i) for i in range(13)]
    for t, exp_len, exp_last, exp_derived in [
            ("raw", 13, 112.0, False), ("rebase", 13, 112.0, False),
            ("diff", 12, 1.0, False), ("yoy", 1, 12.0, True),
            ("ma:3", 13, 111.0, True)]:
        dd, vv, der = _transform(d, v, t)
        if len(vv) != exp_len or abs(vv[-1] - exp_last) > 1e-9 or der != exp_derived:
            print(f"✗ {t}: len={len(vv)} last={vv[-1]} derived={der}"); ok = False
    dd, vv, der = _transform(d, [100.0] * 13, "vol:5")
    if any(x != 0.0 for x in vv) or not der:
        print(f"✗ vol: {vv[:3]} derived={der}"); ok = False
    # `pct:N`：13 個點、100…112，5 期變動的末筆是 112/107−1 = +4.673%，
    # 前 5 期被消耗掉所以剩 8 筆，且必須標 derived（分母是另一個觀測值）。
    dd, vv, der = _transform(d, v, "pct:5")
    if len(vv) != 8 or abs(vv[-1] - 4.673) > 1e-3 or not der or dd[0] != d[5]:
        print(f"✗ pct:5 len={len(vv)} last={vv[-1]} derived={der} first={dd[0]}"); ok = False
    # 分母是 0 要回 None（圖上斷開），**不可以拋例外、也不可以拿相鄰值頂替**。
    _dd, vv0, _ = _transform(d[:3], [0.0, 5.0, 7.0], "pct:1")
    if vv0 != [None, 40.0]:
        print(f"✗ pct 遇到 0 分母：{vv0}"); ok = False
    # **月頻 pct 按日曆、不跨缺月**（2026-11-11 回歸，形狀取自真實的 `CPIAUCSL` 缺 2025-10）：
    # 缺月的下一個月沒有前月可比，必須回 None，不可以拿兩個月前頂替。
    dg = ["2025-08-01", "2025-09-01", "2025-11-01", "2025-12-01"]
    dd, vv, _ = _transform(dg, [100.0, 101.0, 103.0, 104.03], "pct:1")
    if dd != dg[1:] or vv[0] != 1.0 or vv[1] is not None or abs(vv[2] - 1.0) > 1e-9:
        print(f"✗ 月頻 pct:1 跨缺月：{list(zip(dd, vv))}"); ok = False
    # 日頻照舊按位置（交易日沒有「缺一天」的概念）。
    dd, vv, _ = _transform(["2026-11-06", "2026-11-09", "2026-11-10"], [100.0, 110.0, 99.0], "pct:1")
    if dd != ["2026-11-09", "2026-11-10"] or vv != [10.0, -10.0]:
        print(f"✗ 日頻 pct:1：{list(zip(dd, vv))}"); ok = False
    try:
        _transform(d, v, "nope"); print("✗ 未知轉換沒有拋錯"); ok = False
    except ValueError:
        pass
    # **2026-09-03 那份假 spec 的回歸**：`pct_change_5d` 不是文法的一員，
    # 而它曾經被寫進一份已發布的 `series_spec`。它必須繼續拋錯 ——
    # 加別名會讓下一個人抄它，處置寫在 anchors.known_exceptions.fake_series_spec_t。
    try:
        _transform(d, v, "pct_change_5d"); print("✗ pct_change_5d 應該要拋錯"); ok = False
    except ValueError:
        pass
    # **ma 歷史不足的那一段回 None**（2026-12-20 回歸）：舊寫法把前 N−1 點算成累積平均。
    _dd, vm, _ = _transform(d, v, "ma:3")
    if vm[:2] != [None, None] or vm[2] != 101.0:
        print(f"✗ ma:3 暖身段：{vm[:3]}"); ok = False
    # **窗口類轉換先用 since 之前的歷史算，再截**（2026-12-20 回歸，形狀取自 2026-09-02 GLD ma:200）：
    # since 落在第 5 點時，ma:3 的第一個輸出點必須是真的 3 點平均（103.0），不是 104.0 那一點自己。
    real_get = F.get
    try:
        F.get = lambda ident, since=None: {"id": ident, "source": "cache", "d": list(d), "v": list(v)}
        out = materialize({"series_spec": [{"id": "X", "name": "x", "t": "ma:3", "since": d[4]},
                                           {"id": "X", "name": "r", "t": "rebase", "since": d[4]}]})
    finally:
        F.get = real_get
    m, r = out
    if m["dates"][0] != d[4] or m["values"][0] != 103.0 or None in m["values"]:
        print(f"✗ materialize ma:3 since：{list(zip(m['dates'], m['values']))[:3]}"); ok = False
    if r["dates"][0] != d[4] or r["values"][0] != 100.0:
        print(f"✗ materialize rebase since 基期：{r['dates'][0]} {r['values'][0]}"); ok = False
    print("selftest 全部通過 ✓" if ok else "★ selftest 有錯")
    return 0 if ok else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        sys.exit(selftest())
    doc = ""
    if "--doc" in a:
        i = a.index("--doc")
        doc = os.path.expanduser(a[i + 1])
        del a[i:i + 2]
    days = [x for x in a if not x.startswith("--")]
    if not days or (doc and len(days) != 1):
        print(__doc__); sys.exit(1)
    sys.exit(0 if all(run(x, "--dry-run" in a, doc) for x in days) else 1)
