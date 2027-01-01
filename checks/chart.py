"""每日五圖的檢查。

payload 形狀（由 `tools/chart_verify.py` 組出來，檢查本身不做 IO）：

    {"doc":      當日的 data/<date>.json,
     "prev":     前一版的 doc（沒有就 None）,
     "anchors":  chart/anchors.json,
     "advisory_anchors": advisory/anchors.json —— **theme 值域的家在那裡**,
     "size_kb":  當日 JSON 的實際大小,
     "png":      {slug: 位元組數 or None} —— **None 是「檔案不在」，不是 0**,
     "prefetch": data/_prefetch_status.json 的內容（讀不動就 None）,
     "recent_data_paths": 當日之前 14 期的 about.data_path，新到舊,
     "now":      ISO8601}

後面三樣都要摸磁碟，所以由 `systems/chart.py` 的 `build()` 負責取，
**檢查只讀它拿到的東西**。取不到一律留 None 讓檢查判 SKIPPED——
給 0 或給空 dict 會讓「沒量到」長得跟「量到了而且沒問題」一模一樣。

## theme 的值域刻意不寫在 chart/anchors.json

`theme` 必須是投顧知識庫那十五個子類別之一——它們是同一份東西，
因為每日五圖的選題就是從投顧庫來的。舊系統把十五個字串硬寫進 `check_day.py` 的
`THEMES`，2026-08-20 比對發現**兩邊逐字相同**——但那是運氣：
沒有任何機制在維持它，投顧那邊改一個組名，這裡不會有任何徵兆。

## 數字一個都不寫在這裡

門檻全部從 `anchors` 讀。檢查程式是它的**讀者**而不是第二份副本。
"""
import datetime as dt
import unicodedata

from kbcore.check import Check, fail, ok, register, skipped, warn
from kbcore.wording import brief, reader_words
# 純函式（就是 json.dumps 的一個固定寫法），不做 IO——**檢查不做 IO 這條沒有破**。
# 用它是因為「日檔長什麼樣」只有一個家，逐圖歸因若自己另寫一種序列化就不可比。
from kbcore.repo import day_json
from kbcore.series import is_monthly

TPE = dt.timezone(dt.timedelta(hours=8))


def _A(p, *path):
    """取不到就 KeyError——**門檻取不到是設定壞了，不是資料壞了。**"""
    cur = p["anchors"]
    for k in path:
        cur = cur[k]
    return cur


def _charts(doc):
    return doc.get("charts") or []


def _vis(s: str) -> int:
    """視覺寬：中日韓全形算 2，其餘算 1。頁尾行數是照這個算的。"""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in s or "")


# ── 1. 五張圖、slot 順序 ─────────────────────────────────────────────
def _structure(p):
    doc = p["doc"]
    want_n = _A(p, "structure", "charts_per_day")
    slots = _A(p, "structure", "slots")
    cs = _charts(doc)
    bad = []
    if len(cs) != want_n:
        bad.append(f"{len(cs)} 張圖（應為 {want_n}）")
    for i, c in enumerate(cs[:len(slots)]):
        got = (c.get("slot") or "")
        # 第五個 slot 在資料裡寫成「軌道圖｜<軌道名>」，取分隔前那一段比。
        head = got.split("｜", 1)[0]
        if head != slots[i]:
            bad.append(f"第 {i+1} 張的 slot 是「{got}」，該位置應為「{slots[i]}」")
    if bad:
        return fail("；".join(bad))
    return ok(f"{len(cs)} 張、slot 順序正確")


register(Check(
    id="chart.structure",
    covers="當日五張圖、且 slot 依 anchors 的順序逐位對上",
    blind_to=[
        "slot 名字對但那張圖的內容其實屬於別的 slot",
        "**軌道圖分隔後面那一段是哪一條軌道**——那是 chart.track_of_the_day 的事",
        "圖的順序對但當天根本不該出這個題目",
        "已發布的舊日期檔（檢查只跑當日的 doc）",
    ],
    run=_structure,
    fixture={"anchors": {"structure": {"charts_per_day": 5,
                                       "slots": ["當日主圖", "市場異動圖", "重製圖", "主題深掘", "軌道圖"]}},
             "doc": {"charts": [{"slot": "當日主圖"}, {"slot": "重製圖"}]}},
    near_miss={"anchors": {"structure": {"charts_per_day": 2,
                                         "slots": ["當日主圖", "市場異動圖"]}},
               "doc": {"charts": [{"slot": "當日主圖"}, {"slot": "市場異動圖"}]}},
    suite="chart",
))


# ── 2. theme 不重複、且在投顧那十五組裡 ──────────────────────────────
def _themes(p):
    vocab = {g["name"] for g in p["advisory_anchors"]["groups"]}
    cs = _charts(p["doc"])
    got = [c.get("theme") for c in cs]
    bad = []
    unknown = [t for t in got if t not in vocab]
    if unknown:
        bad.append(f"theme 不在投顧的十五組裡：{'、'.join(str(x) for x in unknown)}")
    dupe = sorted({t for t in got if got.count(t) > 1 and t in vocab})
    if dupe:
        bad.append(f"同一天有兩張圖用同一個 theme：{'、'.join(dupe)}")
    if bad:
        return fail("；".join(bad))
    return ok(f"{len(got)} 個 theme 互不重複")


register(Check(
    id="chart.theme_unique",
    covers="五張圖的 theme 互不重複，且每個都在投顧 anchors 的 groups 裡（值域的唯一的家）",
    blind_to=[
        "theme 合法但**選得不對**（一張講利率的圖標成台灣）",
        "投顧那邊改了組名——這條會立刻變紅，但它說不出是誰改的",
        "週末的 theme 分布是否合理（規則只說不重複）",
        "已發布的舊日期檔",
    ],
    run=_themes,
    fixture={"advisory_anchors": {"groups": [{"name": "台灣"}, {"name": "中國"}]},
             "doc": {"charts": [{"theme": "台灣"}, {"theme": "台灣"}]}},
    near_miss={"advisory_anchors": {"groups": [{"name": "台灣"}, {"name": "中國"}]},
               "doc": {"charts": [{"theme": "台灣"}, {"theme": "中國"}]}},
    suite="chart",
))


# ── 3. 每一種圖型的資料欄位都在 ──────────────────────────────────────
def _kind_data(p):
    """**`series` 只是 timeseries 的欄位。** scatter 用 `pts`、heatmap 用 `matrix`。

    2026-08-20 盤點時我只找 `series`，於是 18 張非折線圖全被算成沒有資料——
    而它們的資料一直都在。這條檢查照 `anchors.kinds` 逐圖型驗，
    就是為了讓「資料掉了」與「我找錯欄位」分得出來。
    """
    kinds = _A(p, "kinds")
    bad = []
    for c in _charts(p["doc"]):
        k = c.get("kind")
        spec = kinds.get(k)
        if not isinstance(spec, dict) or "data" not in spec:
            bad.append(f"{c.get('slug', '?')} 的 kind「{k}」不在 anchors.kinds 裡 —— "
                       "**新圖型要先告訴檢查程式它的資料長什麼樣**，否則守門會把選擇窄化成一種")
            continue
        miss = [f for f in spec["data"] if not c.get(f)]
        if miss:
            bad.append(f"{c.get('slug', '?')}（{k}）缺 {'、'.join(miss)}")
    if bad:
        return fail("；".join(bad))
    return ok()


register(Check(
    id="chart.kind_data_present",
    covers="每張圖依 anchors.kinds 該有的資料欄位都在，且 kind 本身有登記",
    blind_to=[
        "**欄位在但內容是錯的**（點數對、數字錯）",
        "資料點數夠不夠——那是 chart.series_shape 的事",
        "欄位在但與 title／takeaway 講的不是同一件事",
        "同一個 kind 在渲染層是否真的畫得出來（檢查不餵 ECharts）",
        "已發布的舊日期檔",
    ],
    run=_kind_data,
    fixture={"anchors": {"kinds": {"scatter": {"data": ["pts"]}}},
             "doc": {"charts": [{"slug": "x", "kind": "scatter"}]}},
    near_miss={"anchors": {"kinds": {"scatter": {"data": ["pts"]}}},
               "doc": {"charts": [{"slug": "x", "kind": "scatter", "pts": [[1, 2]]}]}},
    suite="chart",
))


# ── 4. 份量 ─────────────────────────────────────────────────────────
def _lengths(p):
    L = _A(p, "lengths")
    known = _A(p, "known_exceptions")
    date = p["doc"].get("date", "")
    exempt = " ".join(known.get(date) or [])
    bad = []
    for c in _charts(p["doc"]):
        slug = c.get("slug", "?")
        if slug in exempt:
            continue          # 已登錄的歷史例外：封存不改寫，門檻也不為它調鬆
        def band(field, lo, hi):
            n = len(c.get(field) or "")
            if not (lo <= n <= hi):
                bad.append(f"{slug} {field} {n} 字，不在 {lo}–{hi}")
        band("title", *L["title"])
        band("reading", *L["reading"])
        band("so_what", *L["so_what"])
        n = len(c.get("takeaway") or "")
        if n > L["takeaway_max"]:
            bad.append(f"{slug} takeaway {n} 字，超過 {L['takeaway_max']}")
        paras = len((c.get("reading") or "").split("\n\n"))
        if paras < L["reading_paragraphs_min"]:
            bad.append(f"{slug} reading 只有 {paras} 段，應 ≥{L['reading_paragraphs_min']}")
        for field, key in (("watch", "watch_items"), ("tags", "tags")):
            lo, hi = L[key]
            k = len(c.get(field) or [])
            if not (lo <= k <= hi):
                bad.append(f"{slug} {field} {k} 條，不在 {lo}–{hi}")
    for field in ("headline", "standfirst"):
        lo, hi = L[field]
        n = len(p["doc"].get(field) or "")
        if not (lo <= n <= hi):
            bad.append(f"{field} {n} 字，不在 {lo}–{hi}")
    if bad:
        return fail("；".join(bad))
    return ok()


register(Check(
    id="chart.lengths",
    covers="每張圖的 title／takeaway／reading（含段數）／so_what／watch／tags，"
           "以及當日的 headline／standfirst，全部落在 anchors.lengths 的區間",
    blind_to=[
        "**字數對但內容空洞**——`title` 是不是一個判斷、`so_what` 有沒有寫成空話，這條看不出來",
        "reading 分了三段但三段講同一件事",
        "已登錄在 known_exceptions 的舊日檔會被整張跳過",
        "已發布的舊日期檔",
    ],
    run=_lengths,
    fixture={"anchors": {"lengths": {"title": [12, 30], "takeaway_max": 70,
                                     "reading": [200, 620], "reading_paragraphs_min": 3,
                                     "so_what": [60, 120], "watch_items": [1, 3], "tags": [2, 5],
                                     "headline": [20, 30], "standfirst": [60, 100]},
                         "known_exceptions": {}},
             "doc": {"date": "2026-08-20", "headline": "短", "standfirst": "短",
                     "charts": [{"slug": "x", "title": "太短"}]}},
    near_miss={"anchors": {"lengths": {"title": [2, 30], "takeaway_max": 70,
                                       "reading": [1, 620], "reading_paragraphs_min": 1,
                                       "so_what": [1, 120], "watch_items": [1, 3], "tags": [1, 5],
                                       "headline": [1, 30], "standfirst": [1, 100]},
                           "known_exceptions": {}},
               "doc": {"date": "2026-08-20", "headline": "有", "standfirst": "有",
                       "charts": [{"slug": "x", "title": "剛好", "reading": "一",
                                   "so_what": "一", "watch": ["a"], "tags": ["b"]}]}},
    suite="chart",
))


# ── 5. 序列條數 ─────────────────────────────────────────────────────
def _series_cap(p):
    cap = _A(p, "series", "max_per_chart")
    warn_at = _A(p, "series", "warn_at")
    over, edge = [], []
    for c in _charts(p["doc"]):
        n = len(c.get("series") or [])
        if n > cap:
            over.append(f"{c.get('slug', '?')} {n} 條")
        elif n == warn_at:
            edge.append(f"{c.get('slug', '?')}")
    if over:
        return fail(f"{'、'.join(over)} —— 超過 {cap} 條會讓第 {cap+1} 條繞回主角紅，"
                    "**一張圖出現兩個主角。超過就拆圖，不是換色**")
    if edge:
        return warn(f"{'、'.join(edge)} 用滿 {warn_at} 條，四個角色全用掉了，再加一條就會撞色")
    return ok()


register(Check(
    id="chart.series_cap",
    covers="每張圖的 series 條數不超過 anchors 的上限；用滿上限時警示",
    blind_to=[
        "**非 timeseries 圖型的分項數**——stacked/grouped 的 `groups` 這條不看",
        "條數合格但顏色是手寫且撞在一起",
        "四條之內但其中兩條講同一件事",
        "已發布的舊日期檔",
    ],
    run=_series_cap,
    fixture={"anchors": {"series": {"max_per_chart": 4, "warn_at": 4}},
             "doc": {"charts": [{"slug": "x", "series": [{}, {}, {}, {}, {}]}]}},
    near_miss={"anchors": {"series": {"max_per_chart": 4, "warn_at": 9}},
               "doc": {"charts": [{"slug": "x", "series": [{}, {}, {}, {}]}]}},
    suite="chart",
))


# ── 6. 不要五張全折線 ───────────────────────────────────────────────
def _diversity(p):
    liney = set(_A(p, "diversity", "line_kinds"))
    need = _A(p, "diversity", "min_non_line_per_day")
    since = _A(p, "known_exceptions", "diversity_from")
    date = p["doc"].get("date", "")
    if date < since:
        return skipped(f"{date} 早於規則生效日 {since}")
    kinds = [c.get("kind") for c in _charts(p["doc"])]
    non = [k for k in kinds if k not in liney]
    if len(non) < need:
        return fail(f"五張全是 {'／'.join(sorted(set(kinds)))} —— 至少要有 {need} 張非折線。"
                    "**但若當天真的每個題目都是兩條線的關係，要換的是選題角度，不是硬換圖型**")
    return ok(f"{len(non)} 張非折線（{'、'.join(non)}）")


register(Check(
    id="chart.diversity",
    covers="當日至少有 anchors 指定張數的非折線圖（2026-08-10 起生效，之前的日檔跳過）",
    blind_to=[
        "**圖型換了但不適合那份資料**——為了滿足規則塞進雷達圖比五張折線更糟",
        "非折線那張是不是硬湊的",
        "同一種非折線圖型連續用了一個月",
        "生效日之前的日檔（回傳 SKIPPED 而不是 PASS）",
    ],
    run=_diversity,
    fixture={"anchors": {"diversity": {"line_kinds": ["timeseries"], "min_non_line_per_day": 1},
                         "known_exceptions": {"diversity_from": "2026-08-10"}},
             "doc": {"date": "2026-08-20", "charts": [{"kind": "timeseries"}] * 5}},
    near_miss={"anchors": {"diversity": {"line_kinds": ["timeseries"], "min_non_line_per_day": 1},
                           "known_exceptions": {"diversity_from": "2026-08-10"}},
               "doc": {"date": "2026-08-20",
                       "charts": [{"kind": "timeseries"}] * 4 + [{"kind": "heatmap"}]}},
    suite="chart",
))


# ── 7. 頁尾行數 ─────────────────────────────────────────────────────
def _footer(p):
    """**有量測就用量測，沒有才估。**

    2026-08-22 拿當期五張圖對過：估算與 `render_static` 量到的 3／3／2／3／3 一致，
    **估算沒有失準**。改用量測不是因為估算算錯，而是因為**估算照不到截斷** ——
    超過上限時 render 會切字補刪節號，估算只回一個大於上限的數字，
    說不出「已經被切了」，而被切掉的正是頁尾要自帶的來源標註。
    `render_static` 現在把截斷前的行數寫進 `chart.footer_lines`，這裡優先讀它；
    舊日檔沒有這個欄位就退回估算，所以回測不會因為改這裡變紅。
    """
    w = _A(p, "footer", "visual_width_per_line")
    warn_n = _A(p, "footer", "lines_warn")
    over, edge = [], []
    for c in _charts(p["doc"]):
        measured = c.get("footer_lines")
        if isinstance(measured, int):
            lines = measured
        else:
            lines = -(-_vis(c.get("source")) // w) + -(-_vis(c.get("note")) // w)
        if lines > warn_n:
            over.append(f"{c.get('slug', '?')} {lines} 行")
        elif lines == warn_n:
            edge.append(c.get("slug", "?"))
    if over:
        return fail(f"{'、'.join(over)} —— 頁尾超過 {warn_n} 行。"
                    "**下游直接把 PNG 貼進簡報，頁尾要自帶來源標註**，但它不能吃掉半張圖")
    if edge:
        return warn(f"{'、'.join(edge)} 的頁尾剛好 {warn_n} 行，再多一個字就超過")
    return ok()


register(Check(
    id="chart.footer_lines",
    covers="每張圖的頁尾行數不超過 anchors 的上限。**有 chart.footer_lines（render_static 量到的"
           "截斷前行數）就用它**，沒有才退回視覺寬估算（中日韓 2、其餘 1）",
    blind_to=[
        "**來源標註是否正確**——只算長度，不看它指的是不是真的來源",
        "**有沒有被截斷**——量測值是截斷前的行數，這條只判它超不超過上限，"
        "不會告訴你 PNG 上那一行結尾的刪節號吃掉了什麼",
        "沒有 footer_lines 的舊日檔仍然只有估算（2026-08-22 對過一次，五張圖估算與量測一致）",
        "量測值是 render_static 回報的，**它與最後存進 PNG 的是同一次呼叫，但仍是自述**"
        "——真正的證據是看圖",
        "note 寫了但講的不是這張圖的事",
        "已發布的舊日期檔",
    ],
    run=_footer,
    # **兩條路徑各放一張圖**：`m` 走量測（footer_lines=4），`e` 走估算。
    # 只放量測那一張的話，估算那條退路會變成沒有人驗的程式碼。
    fixture={"anchors": {"footer": {"visual_width_per_line": 10, "lines_warn": 3}},
             "doc": {"charts": [{"slug": "m", "footer_lines": 4},
                                {"slug": "e", "source": "中" * 25, "note": "中" * 25}]}},
    # 貼著邊界的合格側：量測 2 行；估算那張 source 20 視覺寬＝2 行、note 空＝0 行，合計 2 < 3。
    near_miss={"anchors": {"footer": {"visual_width_per_line": 10, "lines_warn": 3}},
               "doc": {"charts": [{"slug": "m", "footer_lines": 2},
                                  {"slug": "e", "source": "中" * 10, "note": ""}]}},
    suite="chart",
))


# ── 8. 序列新鮮度 ───────────────────────────────────────────────────
def _weekdays_after(last: "dt.date", now: "dt.date", include_now: bool = True) -> int:
    """`last` 之後、到 `now` 為止有幾個平日。**只扣週末，不認國定假日。**

    邊界刻意這樣訂：末日就是今天回 0，末日是昨天（平日）回 1。
    上限一年，避免月頻資料誤走這條時把迴圈拉爆。

    `include_now=False`（2026-12-18 加，生效日 `anchors.freshness.trading_days_exclude_today_from`）：
    **`now` 那一天本身不算**。輪次在台北 11:30 跑，那一刻沒有任何一個市場收完「今天」的盤
    （台股 13:30、美股要到台北隔天 05:00），把今天算進落後天數等於每天先扣一天。
    理由與量測在 `anchors.freshness.trading_days_exclude_today_source`。
    """
    if now <= last:
        return 0
    end = now if include_now else now - dt.timedelta(days=1)
    n, d = 0, last + dt.timedelta(days=1)
    while d <= end and n <= 400:
        if d.weekday() < 5:
            n += 1
        d += dt.timedelta(days=1)
    return n


def _freshness(p):
    F = _A(p, "freshness")
    now = dt.datetime.fromisoformat(p["now"]).astimezone(TPE).date()
    # **週頻發布的日頻序列**：觀測每天都有，但一週只發一次（H.10 每週一）。
    # 日頻門檻只看得到「最後一筆觀測有多舊」，於是它們週三就過硬失敗——
    # 資料沒壞，是門檻的形狀不對。識別靠 series_spec 的 id：序列名稱是寫給讀者看的。
    weekly_ids = F.get("weekly_release_series") or {}
    since_wk = F.get("weekly_release_from") or "9999-12-31"
    # **逐條的生效日優先於全域那一個**（2026-09-13，理由在
    # `anchors.freshness.weekly_release_series_from_source`）：清單是逐條長出來的，
    # 而全域日期是第一條上線的日子。沿用它等於回頭把新登錄的那一條套到
    # 08-22 以後每一份封存上，於是舊期的警示會在回測時安靜消失。
    since_by_id = F.get("weekly_release_series_from") or {}
    doc_date = p["doc"].get("date", "")

    def _weekly_on(sid):
        return bool(sid) and sid in weekly_ids and \
            doc_date >= (since_by_id.get(sid) or since_wk)
    # 日頻改以交易日計，帶生效日；生效日之前的封存維持日曆日判定（舊期不回溯）。
    trading_on = bool(F.get("daily_counts_trading_days")) and \
        p["doc"].get("date", "") >= (F.get("trading_days_from") or "9999-12-31")
    # 今天那一天不算（帶生效日；之前的封存維持「含今天」的舊尺，舊期不回溯）。
    count_today = p["doc"].get("date", "") < (F.get("trading_days_exclude_today_from") or "9999-12-31")
    day_bad, day_warn, mon_bad, mon_warn, wk_bad, wk_warn = [], [], [], [], [], []
    for c in _charts(p["doc"]):
        spec_id = {sp.get("name"): sp.get("id")
                   for sp in (c.get("series_spec") or []) if isinstance(sp, dict)}
        for s in c.get("series") or []:
            # **序列的真實形狀是 `dates`／`values` 兩個平行陣列。**
            # 這條檢查原本只認 `data`／`points`，而 build_series.py 與
            # render_day.py 從來沒有寫過那兩個鍵 —— 於是 `last` 永遠是 None、
            # 每條序列都被 continue 掉，整條檢查回 ok()。2026-08-21 發現時，
            # 它已經對著 13 天封存與當期產出「全綠」了一整輪都沒讀到一個數字。
            # BRIEF 第六節第 3 條（序列落後超過硬失敗門檻）等於沒有守門人。
            #
            # 兩種形狀都認，因為 `pts` 那條路是給手工序列與未來圖型留的；
            # 但 `dates` 擺在前面，那才是每天實際走的那一條。
            seq = []
            dates = s.get("dates")
            if isinstance(dates, list):
                seq = [d[:10] for d in dates if isinstance(d, str) and len(d) >= 10]
            else:
                pts = s.get("data") or s.get("points") or []
                for pt in pts:
                    d = pt[0] if isinstance(pt, (list, tuple)) else pt.get("d") or pt.get("date")
                    if isinstance(d, str) and len(d) >= 10:
                        seq.append(d[:10])
            last = max(seq) if seq else None
            if not last:
                continue
            # **月頻要看整條序列，不是看末日那一筆**（2026-09-10 訂正）。
            # 原本是 `last.endswith("-01")` —— 任何日頻序列每個月都有一天落在 1 號，
            # 那一天它的門檻會從「5 個交易日」鬆成「3 期（約 90 天）」。
            # 2026-09-10 實際發作：`DCOILBRENTEU` 末日 2026-09-01、落後 7 個交易日，
            # 而 `9 // 30 = 0` 期，這條檢查與 `prep_chart` 同時判它沒事。
            # 判準的家在 `kbcore/series.py`，`build_series` 用的一直是那一份。
            monthly = is_monthly(seq)
            gap_days = (now - dt.date.fromisoformat(last)).days
            tag = f"{c.get('slug', '?')}／{s.get('name', '?')} 末日 {last}"
            sid = spec_id.get(s.get("name"))
            if _weekly_on(sid) and not monthly:
                periods = gap_days // 7
                if periods >= F["weekly_fail_periods"]:
                    wk_bad.append(f"{tag}（{sid}，週頻發布，落後 {periods} 期）")
                elif periods >= F["weekly_warn_periods"]:
                    wk_warn.append(f"{tag}（{sid}，週頻發布，落後 {periods} 期）")
                continue
            if monthly:
                months = gap_days // 30
                if months >= F["monthly_fail_periods"]:
                    mon_bad.append(f"{tag}（落後 {months} 期）")
                elif months >= F["monthly_warn_periods"]:
                    mon_warn.append(f"{tag}（落後 {months} 期）")
            else:
                # **日頻用交易日數，不是日曆日數**（2026-08-30，理由在
                # `anchors.freshness.daily_trading_days_source`）。FRED 慢一個交易日，
                # 所以日曆日在每個週末與週一都必響 —— 近十期七期 WARN，而資料完全正常。
                # 換尺之後週末歸零，週三只有週一的資料仍然 WARN。門檻數字不動。
                gap, unit = gap_days, "天"
                if trading_on:
                    gap, unit = _weekdays_after(dt.date.fromisoformat(last), now, count_today), "個交易日"
                if gap >= F["daily_fail_days"]:
                    day_bad.append(f"{tag}（落後 {gap} {unit}）")
                elif gap >= F["daily_warn_days"]:
                    day_warn.append(f"{tag}（落後 {gap} {unit}）")
    if day_bad or mon_bad or wk_bad:
        return fail("；".join(day_bad + mon_bad + wk_bad) + " —— 硬失敗，不得發布")
    if day_warn or mon_warn or wk_warn:
        return warn("；".join(day_warn + mon_warn + wk_warn) +
                    " —— subtitle 或 note 必須寫出實際基準日")
    return ok()


register(Check(
    id="chart.series_freshness",
    covers="每條 series 的末日與今天的距離，日頻／月頻／週頻發布各一套門檻（值在 anchors.freshness）。"
           "日頻自 anchors.freshness.trading_days_from 起改以**交易日**計（只扣週末）。"
           "序列形狀認 `dates`（實際產出的那一種）與 `data`／`points`（手工序列）兩種",
    blind_to=[
        "**國定假日**——交易日只扣週末，台美行事曆不同，連假之後仍會多算一到兩個交易日"
        "（`anchors.freshness.trading_days_blind_to` 記著這個限制與不引入行事曆的理由）",
        "**生效日之前的封存走的是舊的日曆日尺**，同一份資料在新舊尺下判定不同，"
        "回測舊期時不要拿新尺去讀那些 WARN",
        "**今天那一天不算是一把『台北上午』的尺**（`trading_days_exclude_today_from` 起）——"
        "台北 13:30 之後才跑的維護回測，對收盤已出來的台股序列會寬一天；"
        "那是刻意的取捨：規則只認日期不認市場，而每日輪次固定在 11:30 跑",
        "**週頻發布只認得出 series_spec 裡有 id 的序列**——手工序列（沒有 spec）會回頭走日頻門檻，"
        "而週頻那兩條若被寫成手工序列就會照舊硬失敗",
        "**這份週頻清單是人工登錄的**——FRED 改了某條的發布頻率，這裡不會自己知道",
        "**週頻登錄是逐條帶生效日的**（`weekly_release_series_from`），所以同一條序列在生效日前後會得到不同判定。回測跨過那個日期的舊期時，看到的是那一期當時的尺，不是現在的尺",
        # ~~「只看 timeseries 的 series——scatter 的 pts、heatmap 的 matrix 沒有日期軸，這條看不到它們」~~
        # **2026-11-25 撤回：那是「還沒修」不是「驗不到」**，手工序列的圖改由
        # `chart.manual_series_freshness` 量（宣告代號、讀快取末日、呼叫同一份 `_freshness`）。
        "**只看 timeseries 的 `series`**——手工序列的圖交給 `chart.manual_series_freshness`",
        "**第三種序列形狀**——2026-08-21 之前它只認 `data`／`points`，而真實產出是 `dates`／`values`，"
        "於是它對著 13 天封存全綠、一個數字都沒讀到。fixture 現在用真實形狀，但**再冒出第四種鍵名，"
        "它一樣會安靜地全部跳過**；形狀變了要回來改這裡",
        # ~~「月頻的判準是『末日以每月 1 號標記』，**日頻資料剛好落在 1 號會被誤判成月頻**」~~
        # **2026-09-10 撤回：已經修掉，不再是盲點。** 判準改成看整條序列
        # （`kbcore/series.is_monthly`）。留這一行是因為它示範了一個更難看見的形狀：
        # **這個缺陷被正確地登錄成 blind_to，然後就以「已知限制」的身分活了下來** ——
        # 登錄讓它不再意外，不讓它不再發生，而它真的在 2026-09-10 發作了
        # （`DCOILBRENTEU` 末日 2026-09-01、落後 7 個交易日，兩側同時判它沒事）。
        # 寫 blind_to 的時候要順手問一句：**這一條是「驗不到」還是「還沒修」？**
        "**點數少於 3 的序列一律當日頻**（`kbcore/series.MIN_POINTS`）——"
        "分不出頻率時寧可用嚴的那把尺，但真的只有兩個點的月頻序列會被誤判成日頻",
        "序列是新的但值是錯的",
        "末日很新但中間有缺口",
        "已發布的舊日期檔",
    ],
    run=_freshness,
    fixture={"anchors": {"freshness": {"daily_warn_days": 2, "daily_fail_days": 5,
                                       "monthly_warn_periods": 2, "monthly_fail_periods": 3,
                                       "weekly_warn_periods": 2, "weekly_fail_periods": 3,
                                       "weekly_release_from": "2026-01-01",
                                       "daily_counts_trading_days": True,
                                       "trading_days_from": "2026-08-31",
                                       "weekly_release_series": {"DTWEXBGS": "H.10 每週一"}}},
             "now": "2026-09-01T12:00:00+08:00",
             # **fixture 用的是實際產出的 `dates`／`values` 形狀**，不是 `data`。
             # 舊 fixture 用 `data`，於是自檢照樣觸發、照樣 selftest OK，
             # 而真實資料一條都讀不到 —— fixture 對得上程式、對不上產出。
             "doc": {"date": "2026-09-01", "charts": [
                 {"slug": "x", "series": [
                     {"name": "s", "dates": ["2026-08-01", "2026-08-10"], "values": [1, 2]}]},
                 # 週頻那一條：落後 55 天＝7 期，週頻門檻也擋得下來
                 {"slug": "w", "series_spec": [{"id": "DTWEXBGS", "name": "美元指數"}],
                  "series": [{"name": "美元指數",
                              "dates": ["2026-07-01", "2026-07-08"], "values": [1, 2]}]}]}},
    # **合格側刻意跨過一個週末**：`x` 末日 2026-08-28（週五），now 是 2026-09-01（週二），
    # 日曆日 4 天照舊制是 WARN，交易日只有 08-31 與 09-01 兩天……不對，是 2 天，
    # 所以 `x` 用 08-31（週一）→ 交易日 1 天 → PASS。**這一組就是新舊兩把尺會給出不同答案的地方**，
    # 拿掉它等於讓交易日那條路沒有人驗。`w` 那一條維持原本的用意：
    # 落後 6 天，照日頻是硬失敗，照週頻是 0 期 —— 週頻規則就是為它加的。
    near_miss={"anchors": {"freshness": {"daily_warn_days": 2, "daily_fail_days": 5,
                                         "monthly_warn_periods": 2, "monthly_fail_periods": 3,
                                         "weekly_warn_periods": 2, "weekly_fail_periods": 3,
                                         "weekly_release_from": "2026-01-01",
                                         "daily_counts_trading_days": True,
                                         "trading_days_from": "2026-08-31",
                                         "trading_days_exclude_today_from": "2026-08-31",
                                         "weekly_release_series": {"DTWEXBGS": "H.10 每週一"}}},
               "now": "2026-09-01T12:00:00+08:00",
               # 2026-12-18：near_miss 改走「今天不算」那條路。`x` 末日 08-28（週五）、
               # now 09-01（週二）→ 含今天是 2 個交易日（舊尺 WARN），不含今天只有 08-31 一天 → PASS。
               # 這正是每個平日 FRED 序列的形狀（末日＝台北前兩天）。
               "doc": {"date": "2026-09-01", "charts": [
                   {"slug": "x", "series": [
                       {"name": "s", "dates": ["2026-08-27", "2026-08-28"], "values": [1, 2]}]},
                   {"slug": "w", "series_spec": [{"id": "DTWEXBGS", "name": "美元指數"}],
                    "series": [{"name": "美元指數",
                                "dates": ["2026-08-19", "2026-08-26"], "values": [1, 2]}]}]}},
    suite="chart",
))


# ── 8b. 手工序列的新鮮度（2026-11-25 加，生效日 anchors.freshness.manual_series_from）──
def _manual_freshness(p):
    """**沒有 `series` 的圖，資料一樣會過期。**

    `chart.series_freshness` 只讀 timeseries 的 `series`，所以 grouped_bar／heatmap／
    scatter／waterfall 這幾張**從來沒有人量過它們的資料有多舊** —— 那一條的 `blind_to`
    原本寫著「scatter 的 pts、heatmap 的 matrix 沒有日期軸，這條看不到它們」。
    **那一句是「還沒修」，不是「驗不到」**：圖沒有日期軸，但算出它的序列有。
    2026-11-25 那一期五張有三張是手工序列，其中 slot 4 的散點圖用的是末日 11/23
    （落後 2 個交易日）的 SP500 與高收益 OAS —— 同一期 slot 3 用同樣末日的 FRED 序列響了 WARN，
    slot 4 一聲都沒有。**同一個落後，畫成折線就被量、畫成散點就不被量。**

    做法：手工圖在 `provenance.series_ids` 宣告用到的快取代號，`systems/chart.build()`
    去 `data/series/` 讀那幾條的日期（量測，不是自述），**再丟回 `_freshness` 本身判** ——
    週頻、月頻、交易日、逐條生效日全部沿用同一份實作，不另寫一份門檻邏輯。
    """
    F = _A(p, "freshness")
    since = F.get("manual_series_from") or "9999-12-31"
    doc = p["doc"]
    date = doc.get("date", "")
    if date < since:
        return skipped(f"生效日 {since} 之前的日檔不要求 provenance.series_ids")
    cache = p.get("manual_series") or {}
    missing, absent, synth = [], [], []
    for c in _charts(doc):
        if c.get("series"):
            continue
        slug = c.get("slug", "?")
        ids = [x for x in ((c.get("provenance") or {}).get("series_ids") or [])
               if isinstance(x, str) and x]
        if not ids:
            missing.append(slug)
            continue
        for sid in ids:
            dates = cache.get(sid)
            if not dates:
                absent.append(f"{slug}／{sid}")
                continue
            synth.append({"slug": slug,
                          "series_spec": [{"id": sid, "name": sid}],
                          "series": [{"name": sid, "dates": dates}]})
    if missing:
        return fail("手工序列的圖沒有寫 provenance.series_ids（用到哪幾條快取代號）："
                    + "、".join(missing))
    if absent:
        return fail("provenance.series_ids 的代號在 data/series 快取裡找不到：" + "、".join(absent))
    if not synth:
        return ok()
    return _freshness({**p, "doc": {"date": date, "charts": synth}})


_MF = {"daily_warn_days": 2, "daily_fail_days": 5,
       "monthly_warn_periods": 2, "monthly_fail_periods": 3,
       "weekly_warn_periods": 2, "weekly_fail_periods": 3,
       "weekly_release_from": "2026-01-01",
       "daily_counts_trading_days": True, "trading_days_from": "2026-08-31",
       "weekly_release_series": {}, "manual_series_from": "2026-11-26"}

register(Check(
    id="chart.manual_series_freshness",
    covers="沒有 `series` 的圖（grouped_bar／heatmap／scatter／waterfall…）必須在 "
           "`provenance.series_ids` 宣告用到的快取代號；那幾條在 `data/series/` 的末日"
           "照 `chart.series_freshness` 同一套門檻判（直接呼叫同一份實作）。"
           "生效日在 anchors.freshness.manual_series_from",
    blind_to=[
        "**圖實際用到的末日比快取末日舊**——例如刻意畫到上週五為止的 5 日報酬；"
        "這條量的是「那幾條序列現在有多新」，不是「圖裡最後一格是哪一天」"
        "（矩陣與長條沒有日期欄位可讀，那一半只能靠 subtitle 寫出基準日）",
        "**series_ids 漏列了某一條**——宣告了三條、實際用了四條，第四條不會被量",
        "**回測舊期時讀的是今天的快取**，跟 `chart.series_freshness` 回測時 `now` 取當下是同一個形狀",
        "生效日之前的日檔整條跳過（SKIPPED）",
    ],
    run=_manual_freshness,
    # 觸發側：散點圖宣告 A，A 末日 11/18（週三），now 11/26（週四）→ 6 個交易日 → 硬失敗
    fixture={"anchors": {"freshness": _MF}, "now": "2026-11-26T12:00:00+08:00",
             "manual_series": {"A": ["2026-11-16", "2026-11-17", "2026-11-18"]},
             "doc": {"date": "2026-11-26", "charts": [
                 {"slug": "s", "kind": "scatter", "pts": [[1, 2]],
                  "provenance": {"series_ids": ["A"]}}]}},
    # 合格側：同一張圖，A 末日 11/25 → 1 個交易日 → PASS
    near_miss={"anchors": {"freshness": _MF}, "now": "2026-11-26T12:00:00+08:00",
               "manual_series": {"A": ["2026-11-23", "2026-11-24", "2026-11-25"]},
               "doc": {"date": "2026-11-26", "charts": [
                   {"slug": "s", "kind": "scatter", "pts": [[1, 2]],
                    "provenance": {"series_ids": ["A"]}}]}},
    suite="chart",
))


# ── 9. option 有沒有忠實地把 spec 編碼進去 ────────────────────────
CAT_KINDS = ("grouped_bar", "stacked_bar", "pct_stacked_bar", "waterfall")


def _waterfall_bases(vals):
    """瀑布圖每一根的底。**這是從 vals 反推的，不是從 option 抄的** ——
    抄過來比對就變成拿它自己驗它自己。"""
    base, run = [], 0.0
    for v in vals:
        base.append(round(min(run, run + v), 6))
        run = round(run + v, 6)
    base.append(0.0)      # 合計那一根從 0 起
    return base


def _option_spec(p):
    if _A(p, "rendering", "stored_option") is not True:
        return skipped("anchors 目前不存 option —— 沒有第二軌可比")
    want_color = [_A(p, "palette", k) for k in ("lead", "contrast", "overflow", "background")]
    bad = []
    for c in _charts(p["doc"]):
        slug, kind = c.get("slug", "?"), c.get("kind")
        o = c.get("option")
        if not o:
            bad.append(f"{slug} 沒有 option —— 互動軌畫不出來，而網頁不會有人回報")
            continue
        srs = o.get("series") or []
        if o.get("color") and o["color"] != want_color:
            bad.append(f"{slug} option.color 不是 anchors 的四個角色")

        # ①類別軸對齊：ECharts 按位置貼資料，錯位不報錯、整條位移
        if kind in CAT_KINDS:
            cats = c.get("cats") or []
            want = list(cats) + ([c.get("total_label", "合計")] if kind == "waterfall" else [])
            got = ((o.get("xAxis") or {}) if isinstance(o.get("xAxis"), dict)
                   else (o.get("xAxis") or [{}])[0]).get("data")
            if got is not None and len(got) != len(want):
                bad.append(f"{slug} xAxis.data {len(got)} 項，cats 是 {len(want)} 項")
            for si in srs:
                if si.get("type") == "bar" and si.get("data") is not None \
                        and len(si["data"]) != len(want):
                    bad.append(f"{slug} 序列「{si.get('name', '?')}」{len(si['data'])} 筆，"
                               f"軸上是 {len(want)} 格")

        # ②瀑布圖的 stackStrategy：漏掉時**資料完全不變**，只有渲染行為變
        if kind == "waterfall":
            bars = [si for si in srs if si.get("type") == "bar"]
            off = [si.get("name", "?") for si in bars if si.get("stackStrategy") != "all"]
            if off:
                bad.append(f"{slug} 的 bar 序列缺 stackStrategy=all（{'、'.join(str(x) for x in off)}）"
                           " —— 網頁上每根會從 0 往上長，**結論與 takeaway 相反**")
            vals = c.get("vals")
            if vals and bars and isinstance(bars[0].get("data"), list):
                want_base = _waterfall_bases(vals)
                got_base = [x if isinstance(x, (int, float)) else None for x in bars[0]["data"]]
                if len(got_base) == len(want_base):
                    diff = [i for i, (g, w) in enumerate(zip(got_base, want_base))
                            if g is None or abs(g - w) > 0.01]
                    if diff:
                        bad.append(f"{slug} 底柱與 vals 反推的對不上（第 {diff[:3]} 格）")

        # ③長條幾何：barWidth 是「每一條」不是「一整組」
        if kind in ("grouped_bar", "stacked_bar", "pct_stacked_bar"):
            hand = [si.get("name", "?") for si in srs if si.get("barWidth")]
            if hand and len(srs) > 1:
                bad.append(f"{slug} 用了逐序列的 barWidth（{'、'.join(str(x) for x in hand)}）"
                           " —— 那是每一條的寬度，兩條各 62% 會讓一組實佔 143%。用 barCategoryGap")

        # ④zero_line 兩軌都要有。gauge 與 heatmap 排除 ——
        #   靜態軌 render_static() 就是這樣寫的，兩邊的排除條件要逐字相同。
        if c.get("zero_line") and kind not in ("gauge", "heatmap"):
            has = any(any((d or {}).get("yAxis") == 0
                          for d in ((si.get("markLine") or {}).get("data") or []))
                      for si in srs)
            if not has:
                bad.append(f"{slug} 標了 zero_line 但 option 裡沒有 yAxis=0 的 markLine"
                           " —— **這條當初只有 PNG 有**")
    if bad:
        return fail("；".join(bad))
    return ok(f"{len(_charts(p['doc']))} 張圖的 option 與 spec 一致")


register(Check(
    id="chart.option_matches_spec",
    covers="每張圖的 ECharts option 忠實編碼了 spec：類別軸對齊、waterfall 的 stackStrategy 與底柱、"
           "長條幾何用 barCategoryGap、zero_line 兩軌都有、配色是 anchors 的四個角色",
    blind_to=[
        "**驗不到「matplotlib 畫錯了」** —— 靜態軌被當成參考實作，"
        "因為 PNG 每天有人看、網頁沒有人複查，會藏住的是後者",
        "純排版問題（heatmap 中文列標籤在 PNG 被切掉那種）—— 那是像素層的事",
        "option 合法但 ECharts 版本不支援那個鍵（`stackStrategy` 需 ≥5.3.3）",
        "類別軸格數對但**內容順序**錯了（只比長度，不比字串）",
        "非類別軸圖型的資料是否對齊（timeseries／scatter 走日期或數值軸）",
        "gauge 與 heatmap 的 zero_line（兩軌都刻意不畫）",
    ],
    run=_option_spec,
    fixture={"anchors": {"rendering": {"stored_option": True},
                         "palette": {"lead": "#D70C18", "contrast": "#1F4E79",
                                     "overflow": "#8A8F95", "background": "#B8BBBE"}},
             "doc": {"charts": [{"slug": "w", "kind": "waterfall",
                                 "cats": ["a", "b"], "vals": [1.0, -2.0],
                                 "option": {"series": [{"type": "bar", "data": [0, 1, 0]}]}}]}},
    near_miss={"anchors": {"rendering": {"stored_option": True},
                           "palette": {"lead": "#D70C18", "contrast": "#1F4E79",
                                       "overflow": "#8A8F95", "background": "#B8BBBE"}},
               "doc": {"charts": [{"slug": "w", "kind": "waterfall",
                                   "cats": ["a", "b"], "vals": [1.0, -2.0],
                                   "option": {"xAxis": {"data": ["a", "b", "合計"]},
                                              "series": [{"type": "bar", "stackStrategy": "all",
                                                          "data": [0.0, -1.0, 0.0]}]}}]}},
    suite="chart",
))


# ── 10. 軌道對得上星期 ──────────────────────────────────────────────
_WD = ["monday", "tuesday", "wednesday", "thursday", "friday"]


def _track(p):
    """**軌道綁死星期，不是輪流。**

    「同一條軌道每週固定同一天出現」才有跨期可比。
    週末若往下數第六、七條，**一輪之後全部錯位**——而錯位不會有任何徵兆，
    只會讓幾週後的跨期比較悄悄變成在比不同的東西。
    """
    T = _A(p, "tracks")
    cs = _charts(p["doc"])
    if not cs:
        return skipped("沒有圖")
    slot = (cs[-1].get("slot") or "")
    if "｜" not in slot:
        return fail(f"最後一張的 slot 是「{slot}」，軌道圖要寫成「軌道圖｜<軌道名>」")
    name = slot.split("｜", 1)[1]
    d = dt.date.fromisoformat(p["doc"]["date"])
    wd = d.weekday()
    if wd >= 5:
        tag = T["weekend_mode"]
        if tag not in name:
            return fail(f"{d}（週{'六日'[wd-5]}）的軌道圖沒有標「{tag}」——"
                        "**週末不推進輪盤**，寫成「軌道圖｜<軌道名>（%s）」" % tag)
        base = name.split("（", 1)[0]
        if base not in T.values():
            return fail(f"週線複查挑的「{base}」不是五條軌道之一")
        # **週六與週日不得挑同一條**（anchors.tracks.weekend_distinct_days）。
        # 這條規則到 2026-08-22 為止沒有任何程式在守 —— 當天那輪只能把
        # 「明天要挑另一條」寫進 about.run，而**自述不是守門人**。
        # payload 本來就帶著前一期（systems/chart.py 的 prev_doc），拿來比就好。
        if T.get("weekend_distinct_days") and wd == 6:
            prev = p.get("prev") or {}
            pslot = ((prev.get("charts") or [{}])[-1].get("slot") or "")
            pdate = prev.get("date") or ""
            if pdate and (d - dt.date.fromisoformat(pdate)).days == 1 and "｜" in pslot:
                pbase = pslot.split("｜", 1)[1].split("（", 1)[0]
                if pbase == base:
                    return fail(
                        f"週日複查挑了「{base}」，與前一天（{pdate}）同一條 —— "
                        "**同一個週末看兩次同一條軌道，等於少看一條**，"
                        "而跨期可比是靠不同軌道各自連續才成立的")
        return ok(f"{d} 週末，複查「{base}」")
    want = T[_WD[wd]]
    if name != want:
        return fail(f"{d} 是週{'一二三四五'[wd]}，軌道應為「{want}」，實際是「{name}」——"
                    "**錯位一輪就毀掉跨期可比性**")
    return ok(f"{d} → {want}")


register(Check(
    id="chart.track_of_the_day",
    covers="第五張圖的軌道名對得上星期幾（平日綁死五條），週末標「週線複查」且挑的是五條之一；"
           "週日再比對前一期（payload 的 prev），不得與週六同一條",
    blind_to=[
        "**週六那一天看不出來**——同一條的判定要等週日那期才成立，"
        "週六當下沒有任何訊號說「明天不能再挑這條」",
        "**前一期不是週六時整條略過**（例如週六那期根本沒產出），此時週日挑什麼都不會紅",
        "軌道名對但那張圖畫的不是那條軌道的東西",
        "軌道圖是否換了算法或基期（規則說不要換，這條驗不到）",
        "已發布的舊日期檔",
    ],
    run=_track,
    fixture={"anchors": {"tracks": {"monday": "利率與匯率", "tuesday": "台股與資金流",
                                    "wednesday": "AI 與半導體", "thursday": "原物料與能源",
                                    "friday": "信用與風險偏好", "weekend_mode": "週線複查"}},
             "doc": {"date": "2026-08-20", "charts": [{"slot": "軌道圖｜台股與資金流"}]}},
    near_miss={"anchors": {"tracks": {"monday": "利率與匯率", "tuesday": "台股與資金流",
                                      "wednesday": "AI 與半導體", "thursday": "原物料與能源",
                                      "friday": "信用與風險偏好", "weekend_mode": "週線複查"}},
               "doc": {"date": "2026-08-20", "charts": [{"slot": "軌道圖｜原物料與能源"}]}},
    suite="chart",
))


# ── 11. 體積 ────────────────────────────────────────────────────────
def _size_blame(doc, top=3):
    """逐圖的位元組數，由大到小。**與總量走同一種序列化**（`day_json`），否則不可比。

    2026-09-04 加的。在此之前這條只給總量，而 `blind_to` 自己寫著「不歸因」——
    於是超標的那一輪要靠人手算五張圖的 `series`＋`option` 長度才知道該砍哪一張，
    **每一輪都要重做一次**，而它是十行程式的事。

    加總會**小於**總量：`about`（含 `qa_flags`／`qa_dispositions`／`run`）與外層欄位
    不屬於任何一張圖。所以回傳的百分比是「佔全檔的比例」，五張加起來不會是 100%——
    **那個差額本身就是資訊**（它大到不成比例時，撐大檔案的不是圖）。
    """
    out = [(c.get("slug", "?"), len(day_json(c).encode())) for c in _charts(doc)]
    return sorted(out, key=lambda t: -t[1])[:top]


def _size(p):
    kb = p.get("size_kb")
    if kb is None:
        return skipped("payload 沒有帶 size_kb —— **這不是「沒問題」**")
    warn_kb, fail_kb = _A(p, "size", "json_warn_kb"), _A(p, "size", "json_fail_kb")
    if kb <= warn_kb:
        return ok(f"{kb:.0f}KB")
    total = kb * 1024
    blame = "；".join(f"{s} {b / 1024:.0f}KB（{100 * b / total:.0f}%）"
                      for s, b in _size_blame(p["doc"]))
    if kb > fail_kb:
        return fail(f"單日 JSON {kb:.0f}KB，超過 {fail_kb} —— 前端載入會明顯卡頓。"
                    f"最大三張：{blame}")
    return warn(f"單日 JSON {kb:.0f}KB，超過 {warn_kb} —— 最大三張：{blame}")


def _spec_runnable(p):
    """`series_spec[].t` 落在文法內，且 `id`／`name` 都在。

    **這條驗的是「照這份 spec 跑得動嗎」，不是「跑出來對不對」。**

    為什麼需要它：`build_series.py` 只碰帶 `series_spec` 的圖，而手工序列的圖本來就合法 ——
    於是「spec 寫錯」與「spec 正確但這張圖沒走那條路」在輸出上完全一樣。
    2026-09-03 的 `gold-day-up-week-down` 寫了 `"t": "pct_change_5d"`，
    `_transform` 對它會直接 `raise ValueError`，而那張圖的 `series` 是手寫的，
    所以**沒有任何一輪會發現**；`build_series --selftest` 也全綠（它沒涵蓋那個值）。
    這條檢查不用執行任何轉換、不碰資料，光比字串就抓得到。
    """
    since = _A(p, "known_exceptions", "series_spec_t_from")
    if not since:
        return skipped("anchors.known_exceptions.series_spec_t_from 是 null —— 開關還沒翻")
    if p["doc"].get("date", "") < since:
        return skipped(f"{p['doc'].get('date')} 早於這個欄位生效的 {since}")
    g = _A(p, "series", "spec_transforms")
    exact, prefixed = set(g["exact"]), tuple(g["prefixed"])
    bad, n = [], 0
    for c in _charts(p["doc"]):
        for i, sp in enumerate(c.get("series_spec") or [], 1):
            n += 1
            tag = f"{c.get('slug', '?')} 第 {i} 條"
            if not isinstance(sp, dict):
                bad.append(f"{tag}不是物件")
                continue
            for k in ("id", "name"):
                if not sp.get(k):
                    bad.append(f"{tag}缺 `{k}`")
            t = sp.get("t", "raw")
            if t in exact:
                continue
            head = next((x for x in prefixed if t.startswith(x)), None)
            if head is None:
                bad.append(f"{tag}的 `t` 是 {t!r}，不在文法內 —— "
                           f"跑 build_series 會 ValueError")
            elif not t[len(head):].isdigit() or int(t[len(head):]) < 1:
                bad.append(f"{tag}的 `t` 是 {t!r}，{head}後面要接正整數")
    if bad:
        return fail("；".join(bad) + " —— **一份跑不動的 spec 是假文件**："
                    "它看起來記錄了「這條線怎麼來的」，照它跑卻會當掉")
    return ok(f"{n} 條 series_spec 的 t 都在文法內" if n else "本期沒有 series_spec")


register(Check(
    id="chart.series_spec_runnable",
    covers="每一條 series_spec 的 `t` 落在 anchors.series.spec_transforms 的文法內"
           "（`ma:`／`vol:`／`pct:` 後面接正整數），且 `id` 與 `name` 非空",
    blind_to=[
        "**`id` 存不存在**——只看非空，不查那個代號取不取得到",
        "**轉換出來的值對不對**——文法對不代表數字對",
        "**spec 與同一張圖的 `series` 是否一致**：spec 保留、series 手改過的話這條看不出來，"
        "而那正是 2026-09-03 那份假 spec 能活下來的環境",
        "沒有 series_spec 的圖（手工序列仍然合法，這條不要求每張圖都有）",
        "生效日之前的封存整條跳過（SKIPPED），既有的假 spec 登錄在 "
        "known_exceptions.fake_series_spec_t",
    ],
    run=_spec_runnable,
    fixture={"anchors": {"known_exceptions": {"series_spec_t_from": "2026-09-05"},
                         "series": {"spec_transforms": {"exact": ["raw", "rebase"],
                                                        "prefixed": ["ma:", "pct:"]}}},
             "doc": {"date": "2026-09-05",
                     "charts": [{"slug": "g", "series_spec": [
                         {"id": "GLD", "name": "金", "t": "pct_change_5d"}]}]}},
    near_miss={"anchors": {"known_exceptions": {"series_spec_t_from": "2026-09-05"},
                           "series": {"spec_transforms": {"exact": ["raw", "rebase"],
                                                          "prefixed": ["ma:", "pct:"]}}},
               "doc": {"date": "2026-09-05",
                       "charts": [{"slug": "g", "series_spec": [
                           {"id": "GLD", "name": "金", "t": "pct:5"}]}]}},
    suite="chart",
))


register(Check(
    id="chart.size",
    covers="當日 JSON 的實際位元組數落在 anchors.size 的兩道門檻內；超標時**逐圖歸因**，"
           "列出最大的三張與各自佔全檔的比例（與總量同一種序列化）",
    blind_to=[
        "**是哪一條序列撐大那一張圖的**——歸因只到圖為止，不到序列",
        "**五張加起來不等於 100%**：about（qa_flags／qa_dispositions／run）與外層欄位"
        "不屬於任何一張圖，差額不歸因給任何人",
        "**該不該砍**——它只說誰最大，而最大的那一張可能正是當天的結論所在"
        "（2026-09-04 就是這樣：最大的兩張帶的是三年分位，砍掉等於砍結論）",
        "體積小但內容是空的",
        "PNG／SVG 的體積（那些不在 JSON 裡）",
        "**兩側量的是不是同一把尺**——2026-09-04 之前 publish 量 compact、"
        "chart_verify 量檔案大小，差 1.65 倍而這條完全看不出來（已修，病歷在 systems/chart.py）",
    ],
    run=_size,
    fixture={"anchors": {"size": {"json_warn_kb": 250, "json_fail_kb": 600}}, "size_kb": 700,
             "doc": {"charts": [{"slug": "big", "series": [{"values": [1.5] * 400}]},
                                {"slug": "small", "series": [{"values": [1.5] * 10}]}]}},
    near_miss={"anchors": {"size": {"json_warn_kb": 250, "json_fail_kb": 600}}, "size_kb": 200,
               "doc": {"charts": [{"slug": "big"}]}},
    suite="chart",
))


# ── 12. 取數路徑要具名 ──────────────────────────────────────────────
def _data_path(p):
    order = _A(p, "data_paths", "order")
    since = _A(p, "known_exceptions", "data_path_from")
    if p["doc"].get("date", "") < since:
        return skipped(f"{p['doc'].get('date')} 早於這個欄位生效的 {since}")
    got = (p["doc"].get("about") or {}).get("data_path")
    if not got:
        return fail(f"about.data_path 沒填 —— 三條路徑（{'／'.join(order)}）"
                    "走了哪一條要具名，否則「今天走的是備援」這件事沒有人看得到")
    if got not in order:
        return fail(f"about.data_path 是「{got}」，不在 {order} 裡")
    if got == order[-1]:
        return warn(f"本期走 {got} —— **真正該響的是這一條**：它需要人在場，"
                    "無人值守輪次實際上不可用（2026-08-14 那輪就因為沒有 Chrome 而完全沒有產出）")
    return ok(f"data_path = {got}")


register(Check(
    id="chart.data_path_named",
    covers="about.data_path 有填、在值域內；走到最後一條（需要人在場的那條）時警示",
    blind_to=[
        "**填的跟實際走的是不是同一條**——這是自述，不是量測",
        "prefetch 的狀態檔是否還在有效期內",
        "2026-08-15 之前的日檔沒有這個欄位（回傳 SKIPPED 而不是 PASS）",
        "同一天不同圖走了不同路徑（只有一個欄位）",
    ],
    run=_data_path,
    fixture={"anchors": {"data_paths": {"order": ["prefetch", "direct", "browser"]},
                         "known_exceptions": {"data_path_from": "2026-08-15"}},
             "doc": {"date": "2026-08-20", "about": {}}},
    near_miss={"anchors": {"data_paths": {"order": ["prefetch", "direct", "browser"]},
                           "known_exceptions": {"data_path_from": "2026-08-15"}},
               "doc": {"date": "2026-08-20", "about": {"data_path": "prefetch"}}},
    suite="chart",
))


# ── 13. 重製圖的出處 ─────────────────────────────────────────────────
def _provenance(p):
    doc = p["doc"]
    slot = _A(p, "structure", "slots")[2]          # 「重製圖」——名字的家在 anchors
    lim = _A(p, "structure", "slot_freshness", "within_days")[slot]
    day = dt.date.fromisoformat(doc["date"])
    bad = []
    for c in _charts(doc):
        if (c.get("slot") or "").split("｜", 1)[0] != slot:
            continue
        who = c.get("slug") or "?"
        ib = ((c.get("provenance") or {}).get("inspired_by") or {})
        if not ib.get("url"):
            bad.append(f"{who} 缺 provenance.inspired_by.url")
        pub = ib.get("published") or ""
        if not pub:
            bad.append(f"{who} 缺 provenance.inspired_by.published（原文日期）")
            continue
        try:
            pd = dt.date.fromisoformat(pub)
        except ValueError:
            bad.append(f"{who} published 不是 YYYY-MM-DD：{pub}")
            continue
        lag = (day - pd).days
        if lag < 0:
            bad.append(f"{who} 原文日期 {pub} 在未來")
        elif lag > lim:
            bad.append(f"{who} 原文 {pub} 距今 {lag} 天，超過 {lim} 天上限")
    if bad:
        return fail("；".join(bad) + " —— **重製的是「題」，不是「圖」**："
                    "原題可以是七天內的專題，我們的圖必須用最新資料，"
                    "而沒有出處就分不出這兩者")
    return ok("重製圖出處齊備")


register(Check(
    id="chart.provenance",
    covers="重製圖 slot 的 provenance.inspired_by 有 url 與 published，日期格式正確、不在未來、"
           "且落在 anchors.structure.slot_freshness.within_days 的天數內",
    blind_to=[
        "**url 指的是不是真的那一篇**——這條只看欄位在不在，不連外驗證",
        "**我們的圖有沒有用最新資料**——原題七天內合格，圖用三天前的資料這條看不出來（那是 series_freshness 的事）",
        "非重製圖 slot 的出處（其他四張本來就沒有 provenance）",
        "付費牆內的圖被當成資料來源（SOURCES.md 的規則，程式判不了）",
    ],
    run=_provenance,
    fixture={"anchors": {"structure": {"slots": ["當日主圖", "市場異動圖", "重製圖", "主題深掘", "軌道圖"],
                                       "slot_freshness": {"within_days": {"重製圖": 7}}}},
             "doc": {"date": "2026-08-20",
                     "charts": [{"slot": "重製圖", "slug": "x",
                                 "provenance": {"inspired_by": {"url": "u", "published": "2026-08-01"}}}]}},
    near_miss={"anchors": {"structure": {"slots": ["當日主圖", "市場異動圖", "重製圖", "主題深掘", "軌道圖"],
                                         "slot_freshness": {"within_days": {"重製圖": 7}}}},
               "doc": {"date": "2026-08-20",
                       "charts": [{"slot": "重製圖", "slug": "x",
                                   "provenance": {"inspired_by": {"url": "u", "published": "2026-08-14"}}}]}},
    suite="chart",
))


# ── 14. 序列本身的形狀 ───────────────────────────────────────────────
def _series_wellformed(p):
    doc = p["doc"]
    lo = _A(p, "series", "min_points_timeseries")
    can_mark = _A(p, "kinds", "marker_support")
    bad = []
    for c in _charts(doc):
        who = c.get("slug") or "?"
        kind = c.get("kind") or "timeseries"
        # 類別軸圖型寫了 marker 不會報錯、也不會畫出來——**規則要求標記卻靜默丟掉**，
        # 比沒有 marker 更糟，因為 reading 會照著寫「已標在圖上」。
        if c.get("markers") and kind not in can_mark:
            bad.append(f"{who} kind={kind} 是類別軸，標不出日期 marker —— "
                       f"請改把錨點寫進 note，或換成 {can_mark} 之一")
        for s in c.get("series") or []:
            n, v = len(s.get("dates") or []), len(s.get("values") or [])
            if n != v:
                bad.append(f"{who}／{s.get('name','?')} 日期({n})與值({v})長度不符")
            elif n < lo:
                bad.append(f"{who}／{s.get('name','?')} 只有 {n} 點，不足 {lo}")
    if bad:
        return fail("；".join(bad))
    return ok("序列長度對齊、點數足夠")


register(Check(
    id="chart.series_wellformed",
    covers="每條 series 的 dates 與 values 等長且點數不少於 anchors.series.min_points_timeseries；"
           "markers 只出現在 anchors.kinds.marker_support 列的圖型上",
    blind_to=[
        "**值本身對不對**——長度對齊不代表數字是對的",
        "非 series 圖型的資料點數（cats／groups／matrix 這條不看）",
        "序列末日夠不夠新（那是 series_freshness）",
        "dates 是不是遞增、有沒有重複日期",
    ],
    run=_series_wellformed,
    fixture={"anchors": {"series": {"min_points_timeseries": 20},
                         "kinds": {"marker_support": ["timeseries", "range_area"]}},
             "doc": {"date": "2026-08-20",
                     "charts": [{"slug": "x", "kind": "grouped_bar", "markers": [{"date": "2026-08-01"}]}]}},
    near_miss={"anchors": {"series": {"min_points_timeseries": 2},
                           "kinds": {"marker_support": ["timeseries", "range_area"]}},
               "doc": {"date": "2026-08-20",
                       "charts": [{"slug": "x", "kind": "timeseries", "markers": [{"date": "2026-08-01"}],
                                   "series": [{"name": "s", "dates": ["a", "b"], "values": [1, 2]}]}]}},
    suite="chart",
))


# ── 15. PNG 真的落地了 ───────────────────────────────────────────────
def _png_present(p):
    sizes = p.get("png")
    if sizes is None:
        return skipped("payload 沒帶 png —— 組 payload 的人才摸得到磁碟，"
                       "**這裡不自己去看**，也不當成通過")
    lo = _A(p, "quality", "png_min_bytes")
    missing = [k for k, v in sizes.items() if v is None]
    tiny = [f"{k} {v}B" for k, v in sizes.items() if v is not None and v < lo]
    if missing:
        return fail(f"PNG 不存在：{'、'.join(missing)} —— JSON 說有、磁碟上沒有，"
                    "**網站會顯示一張破圖，而檢查以外的每個訊號都是正常的**")
    if tiny:
        return fail(f"PNG 過小：{'、'.join(tiny)}（下限 {lo}B）—— "
                    "**空白圖不會拋例外**，matplotlib 照樣寫出一張合法的 PNG，只是上面沒有線")
    return ok(f"{len(sizes)} 張 PNG 都在，最小 {min(sizes.values())}B")


register(Check(
    id="chart.png_present",
    covers="每張圖宣稱的 files.png 在磁碟上存在，且大於 anchors.quality.png_min_bytes",
    blind_to=[
        "**圖畫得對不對**——位元組數只證明它不是空白，不證明它畫的是對的資料",
        "PNG 與 option 是不是同一份 spec（那是 option_matches_spec）",
        "SVG 那一份（只看 files.png）",
        "檔案是不是這一輪產的（沒有比對時間戳，舊圖留在原地會通過）",
    ],
    run=_png_present,
    fixture={"anchors": {"quality": {"png_min_bytes": 20000}},
             "doc": {"date": "2026-08-20"},
             "png": {"a": 120000, "b": None}},
    near_miss={"anchors": {"quality": {"png_min_bytes": 20000}},
               "doc": {"date": "2026-08-20"},
               "png": {"a": 120000, "b": 20000}},
    suite="chart",
))


# ── 16. 預抓狀態 ─────────────────────────────────────────────────────
def _prefetch_fresh(p):
    doc = p["doc"]
    claimed = ((doc.get("about") or {}).get("data_path")) or ""
    if claimed != "prefetch":
        return skipped(f"本期 data_path 是「{claimed or '（未填）'}」，不走預抓")
    st = p.get("prefetch")
    if not st:
        return fail("本期宣稱走 prefetch，但讀不到 data/_prefetch_status.json —— "
                    "**沒有狀態檔＝預抓沒跑，不是「都成功」**，無從確認快取何時刷新")
    hours = _A(p, "prefetch", "status_valid_hours")
    try:
        fin = dt.datetime.fromisoformat(st["finished"])
    except Exception:
        return fail(f"狀態檔的 finished 讀不動（{st.get('finished')!r}）—— 當成沒有預抓處理")
    # 參照點是**這一輪的名目時刻**（日期＋anchors.schedule.run），不是 now。
    # 用 now 的話，拿舊封存回測時每一天都會判「快取過期」——**那是回測本身的產物，
    # 不是那天的事實**，而一條在回測裡永遠紅的檢查，看的人很快就會學會忽略它。
    hh, mm = (_A(p, "schedule", "run") or "11:30").split(":")
    ref = dt.datetime.combine(dt.date.fromisoformat(doc["date"]),
                              dt.time(int(hh), int(mm)), tzinfo=TPE)
    age = (ref - fin).total_seconds() / 3600
    unavailable = set(st.get("failed") or {}) | set(st.get("skipped") or {})
    used = {s.get("id") or s.get("name") for c in _charts(doc) for s in (c.get("series") or [])}
    miss = sorted(x for x in used if x and x in unavailable)
    if age < 0:
        # 狀態檔只有一份、會被後面的輪次覆寫，所以回測舊日期時它常常來自未來。
        # **那種情況答不出「當時新不新鮮」——答不出就要說答不出**，
        # 判 PASS 等於拿一份根本不是那一輪用的快取替它背書。
        return skipped(f"狀態檔（{st['finished']}）晚於這一輪的名目時刻 {ref:%Y-%m-%d %H:%M}，"
                       "已被後來的輪次覆寫 —— 這一輪用的是哪一份快取，現在查不到了")
    if age > hours:
        return fail(f"預抓已 {age:.0f} 小時未更新（上限 {hours}h，狀態檔停在 {st['finished']}，"
                    f"跑在 {st.get('host','?')}）—— launchd 可能沒在跑，"
                    "而**這一輪照樣會成功**，用的是舊快取")
    if miss:
        return fail(f"本期用到的序列有 {len(miss)} 條在預抓的失敗／跳過清單裡：{miss} —— "
                    "那些值不可能來自這次預抓，data_path 填錯了")
    return ok(f"預抓 {age:.1f} 小時前完成（{st.get('ok')}/{st.get('requested')} 條，{st.get('host','?')}）")


register(Check(
    id="chart.prefetch_fresh",
    covers="宣稱走 prefetch 時，狀態檔存在、在 anchors.prefetch.status_valid_hours 之內，"
           "且本期用到的序列不在它的 failed／skipped 裡",
    blind_to=[
        "**不宣稱 prefetch 的輪次整條跳過**（回 SKIPPED，不是 PASS）",
        "**狀態檔說成功不代表值是對的**——它只記「抓到了」",
        "跑預抓的機器對不對（會把 host 印出來，但不判）",
        "序列在 doc 裡沒有 id／name 時對不上清單，會被當成沒用到",
        "**用的是名目輪次時刻**（日期＋schedule.run），不是實際起跑時刻——輪次延後幾小時這條看不出來",
    ],
    run=_prefetch_fresh,
    fixture={"anchors": {"prefetch": {"status_valid_hours": 30}, "schedule": {"run": "11:30"}},
             "doc": {"date": "2026-08-20", "about": {"data_path": "prefetch"}},
             "prefetch": {"finished": "2026-08-18T11:06:21+08:00", "host": "old", "ok": 34,
                          "requested": 46, "failed": {}, "skipped": {}}},
    near_miss={"anchors": {"prefetch": {"status_valid_hours": 30}, "schedule": {"run": "11:30"}},
               "doc": {"date": "2026-08-20", "about": {"data_path": "prefetch"}},
               "prefetch": {"finished": "2026-08-20T11:06:21+08:00", "host": "mini", "ok": 34,
                            "requested": 46, "failed": {}, "skipped": {}}},
    suite="chart",
))


# ── 17. 連續走備援 ───────────────────────────────────────────────────
def _data_path_streak(p):
    order = _A(p, "data_paths", "order")
    cap = _A(p, "data_paths", "browser_streak_max")
    last = order[-1]
    hist = [((p["doc"].get("about") or {}).get("data_path")) or ""] + list(p.get("recent_data_paths") or [])
    n = 0
    for x in hist:
        if x != last:
            break
        n += 1
    if n >= cap:
        return fail(f"取數已連續 {n} 期走 {last} 備援（上限 {cap}）—— "
                    "**問題不在失敗那天，在成功的前幾天**："
                    "那條路需要有人指定 Chrome，無人值守輪次實際上不可用，"
                    "而它每天都「降級但成功」，於是結構性故障從來不會被當成故障")
    if n:
        return warn(f"已連續 {n} 期走 {last} 備援（上限 {cap}）")
    return ok(f"本期走 {hist[0] or '（未填）'}")


register(Check(
    id="chart.data_path_streak",
    covers="含當日在內連續走最後一條（browser）備援的期數，不到 anchors.data_paths.browser_streak_max",
    blind_to=[
        "**這是自述的統計**——每一期填的都是自己說的，不是量測出來的",
        "沒有 data_path 欄位的舊日檔（空字串會中斷連續計數，看起來像恢復了）",
        "連續走 prefetch 或 direct（那兩條不是備援，不計）",
        "同一期不同圖走了不同路徑",
    ],
    run=_data_path_streak,
    fixture={"anchors": {"data_paths": {"order": ["prefetch", "direct", "browser"],
                                        "browser_streak_max": 3}},
             "doc": {"date": "2026-08-20", "about": {"data_path": "browser"}},
             "recent_data_paths": ["browser", "browser", "prefetch"]},
    near_miss={"anchors": {"data_paths": {"order": ["prefetch", "direct", "browser"],
                                          "browser_streak_max": 3}},
               "doc": {"date": "2026-08-20", "about": {"data_path": "prefetch"}},
               "recent_data_paths": ["browser", "browser", "browser"]},
    suite="chart",
))


# ── 18. 三大數據發布日的當日主圖 ─────────────────────────────────────
def _release_day(p):
    doc = p["doc"]
    mr = (doc.get("about") or {}).get("macro_release")
    if mr is None:
        return skipped("about.macro_release 未寫入 —— 沒有人跑過偵測，"
                       "**發布日漏圖在這一輪偵測不到**（偵測要網路，判定不要，"
                       "所以這裡不自己去問 FRED）")
    # 兩種方言：2026-08-22 之前是一個 list，之後是 prefetch 寫的
    # `_macro_release.json` 整份（dict，含 checked_at 與可能的 error）。
    # **偵測失敗時 items 是空的，而空 list 與「今天沒發布」在下游長得一模一樣** ——
    # 所以帶 error 的那一種要判 SKIPPED 並把錯誤原樣說出來，不能讓它安靜地綠。
    if isinstance(mr, dict):
        if mr.get("error") and not mr.get("items"):
            return skipped(f"偵測失敗（{str(mr['error']).splitlines()[0][:90]}）—— "
                           "**這不是「今天沒發布」**，發布日漏圖這一輪一樣偵測不到")
        mr = mr.get("items") or []
    rd = _A(p, "structure", "release_day")
    slot1_name = _A(p, "structure", "slots")[0]
    fresh = [r for r in mr if r.get("fresh")]
    if not fresh:
        return ok("今日無三大數據發布")
    s1 = next((c for c in _charts(doc)
               if (c.get("slot") or "").split("｜", 1)[0] == slot1_name), {})
    bad = []
    for r in fresh:
        want = f"{str(r.get('kind','')).lower()}{rd['slug_suffix']}"
        if s1.get("slug") != want:
            bad.append(f"{r.get('label')}（{r.get('kind')}）今日發布，"
                       f"{slot1_name}必須是它：預期 slug `{want}`，實際 `{s1.get('slug')}`")
    if s1.get("theme") != rd["theme"]:
        bad.append(f"發布日的{slot1_name} theme 應為「{rd['theme']}」，實際「{s1.get('theme')}」")
    if bad:
        return fail("；".join(bad))
    return ok(f"發布日圖到位：{'、'.join(str(r.get('label')) for r in fresh)}")


register(Check(
    id="chart.release_day",
    covers="當 about.macro_release 標記今日有三大數據發布時，當日主圖的 slug 與 theme 對得上 "
           "anchors.structure.release_day",
    blind_to=[
        "**今天到底有沒有發布**——這條讀的是 doc 自述的欄位，偵測那一半需要網路，不在檢查裡",
        "欄位沒寫時整條跳過（SKIPPED），所以「忘了跑 --check」不會變成 FAIL",
        "圖畫的是不是真的那份數據（只比 slug 與 theme）",
        "非美國的數據發布（清單只有非農／CPI／PCE）",
    ],
    run=_release_day,
    fixture={"anchors": {"structure": {"slots": ["當日主圖", "市場異動圖", "重製圖", "主題深掘", "軌道圖"],
                                       "release_day": {"slug_suffix": "-release", "theme": "央行、利率與匯率"}}},
             "doc": {"date": "2026-08-20",
                     "about": {"macro_release": [{"kind": "CPI", "label": "消費者物價", "fresh": True}]},
                     "charts": [{"slot": "當日主圖", "slug": "tw-export", "theme": "總體經濟"}]}},
    near_miss={"anchors": {"structure": {"slots": ["當日主圖", "市場異動圖", "重製圖", "主題深掘", "軌道圖"],
                                         "release_day": {"slug_suffix": "-release", "theme": "央行、利率與匯率"}}},
               "doc": {"date": "2026-08-20",
                       "about": {"macro_release": [{"kind": "CPI", "label": "消費者物價", "fresh": True}]},
                       "charts": [{"slot": "當日主圖", "slug": "cpi-release", "theme": "央行、利率與匯率"}]}},
    suite="chart",
))


# ── 19. QA 旗標的處置 ────────────────────────────────────────────────
def _qa_disposed(p):
    since = _A(p, "known_exceptions", "qa_disposed_from")
    if not since:
        return skipped("anchors.known_exceptions.qa_disposed_from 是 null —— "
                       "欄位加了但開關還沒翻。SKILL 第 4 步改成會寫 "
                       "`about.qa_dispositions` 之後再填生效日")
    doc = p["doc"]
    if doc.get("date", "") < since:
        return skipped(f"{doc.get('date')} 早於這個欄位生效的 {since}")
    about = doc.get("about") or {}
    if "qa_flags" not in about:
        # **「沒有經過 render_day」與「檢查過而且沒有旗標」不是同一件事**，
        # 而空 list 與缺欄位在下游長得一樣——所以缺欄位回 SKIPPED 不回 PASS。
        return skipped("about.qa_flags 不在 —— 這一期沒有經過 render_day，"
                       "**那不是「沒有旗標」**")
    flags = about.get("qa_flags") or []
    disp = about.get("qa_dispositions")
    cats = _A(p, "quality", "disposition_categories")
    roll = _A(p, "quality", "disposition_rollover")
    rare = _A(p, "quality", "rollover_spread_rare_pct")

    def key(f, star=False):
        d = "*" if star else f.get("date", "?")
        return f"{f.get('chart', '?')}|{f.get('series', '?')}|{d}"

    if not flags:
        if disp:
            return fail(f"本期 0 筆旗標，卻有 {len(disp)} 筆處置 —— "
                        "**處置指不到旗標**，多半是序列在出圖之後又改過")
        return ok("本期 0 筆旗標，沒有要處置的")
    if not isinstance(disp, list) or not disp:
        return fail(f"{len(flags)} 筆旗標，而 about.qa_dispositions 是空的 —— "
                    "第 4 步的完成條件是「每個旗標都有具名的處置」")

    bad, got = [], {}
    for i, d in enumerate(disp, 1):
        if not isinstance(d, dict):
            bad.append(f"第 {i} 筆處置不是物件")
            continue
        k = d.get("key")
        if not k:
            bad.append(f"第 {i} 筆處置沒有 key")
            continue
        got[k] = d
        if d.get("category") not in cats:
            bad.append(f"`{k}` 的分類是「{d.get('category')}」，不在 {cats} 裡")
        note = (d.get("note") or "").strip()
        if not note:
            bad.append(f"`{k}` 沒有 note —— 分類只是標籤，"
                       "「具名的處置」要說得出是哪一次")
        elif "不確定" in note:
            bad.append(f"`{k}` 的 note 寫「不確定」—— **那不是處置**（SKILL 第 4 步）")

    uncovered, wrong_roll, used = [], [], set()
    for f in flags:
        k, ks = key(f), key(f, star=True)
        used.add(k)
        if f.get("derived"):
            used.add(ks)
        d = got.get(k) or (got.get(ks) if f.get("derived") else None)
        if d is None:
            uncovered.append(k + (f"（衍生序列可用 `{ks}` 整條涵蓋）"
                                  if f.get("derived") else ""))
            continue
        # **先看幅度再看故事。** 轉倉價差極少超過 rare，所以超過的旗標
        # 在數量級上就不可能是轉倉。`abs_chg` 不受這條約束——它的 pct
        # 是絕對變動不是百分比，拿去比是兩把不同的尺。
        if d.get("category") == roll and not f.get("abs_chg") \
                and abs(f.get("pct") or 0) > rare:
            wrong_roll.append(f"`{k}` 幅度 {f.get('pct')}% 超過 {rare}%，"
                              f"分類卻是「{roll}」")

    orphan = [k for k in got if k not in used]
    if uncovered:
        bad.append("沒有處置的旗標：" + "、".join(uncovered))
    if wrong_roll:
        bad.append("；".join(wrong_roll) + " —— **先看幅度再看故事**")
    if orphan:
        bad.append("指不到任何旗標的處置：" + "、".join(orphan)
                   + " —— 多半是序列在出圖之後又改過，或鍵打錯了")
    if bad:
        return fail("；".join(bad))
    return ok(f"{len(flags)} 筆旗標、{len(disp)} 筆處置，分類都在值域內")


register(Check(
    id="chart.qa_disposed",
    covers="每一筆 about.qa_flags 都有對得上的 about.qa_dispositions（衍生序列可用 "
           "`<slug>|<series>|*` 整條涵蓋）、分類落在 anchors.quality.disposition_categories、"
           "note 非空且不是「不確定」、被分類成轉倉的旗標幅度不超過 "
           "anchors.quality.rollover_spread_rare_pct",
    blind_to=[
        "**分類對不對**——除了轉倉那條幅度約束，其餘四類之間互換這條看不出來",
        "note 寫得對不對（只看非空、且沒有寫「不確定」）",
        "衍生序列用 `|*` 整條涵蓋時，那一段說明有沒有真的講到每一筆",
        "**qa_flags 本身算得對不對**——那是 chartkit.qa_series 的事，這條只讀它的產物",
        "第 4 步當場看到的旗標與這裡比對的是不是同一份——序列若在中間改過，"
        "這條只看得到「處置指不到旗標」那一半",
        "qa_disposed_from 還沒填生效日時整條跳過（SKIPPED），不會變成 FAIL",
    ],
    run=_qa_disposed,
    fixture={"anchors": {"quality": {"disposition_categories": ["真實事件", "轉倉", "錯價", "窗口效應"],
                                     "disposition_rollover": "轉倉",
                                     "rollover_spread_rare_pct": 2},
                         "known_exceptions": {"qa_disposed_from": "2026-08-25"}},
             "doc": {"date": "2026-08-26",
                     "about": {"qa_flags": [{"chart": "gold", "series": "黃金",
                                             "date": "2026-01-30", "pct": -11.37, "z": -5.6}],
                               "qa_dispositions": [{"key": "gold|黃金|2026-01-30",
                                                    "category": "轉倉", "note": "換月價差"}]}}},
    near_miss={"anchors": {"quality": {"disposition_categories": ["真實事件", "轉倉", "錯價", "窗口效應"],
                                       "disposition_rollover": "轉倉",
                                       "rollover_spread_rare_pct": 2},
                           "known_exceptions": {"qa_disposed_from": "2026-08-25"}},
               "doc": {"date": "2026-08-26",
                       "about": {"qa_flags": [{"chart": "gold", "series": "黃金",
                                               "date": "2026-01-30", "pct": -11.37, "z": -5.6}],
                                 "qa_dispositions": [{"key": "gold|黃金|2026-01-30",
                                                      "category": "真實事件",
                                                      "note": "2026-01-30 金價單日重挫，"
                                                              "幅度上不可能是轉倉"}]}}},
    suite="chart",
))


# ── 讀者看得到的文字不寫代號（2027-01-01） ───────────────────────────
def _reader_words(p):
    d = p["doc"]
    pairs = [(k, d.get(k)) for k in ("headline", "standfirst")]
    for i, c in enumerate(_charts(d), 1):
        pairs += [(f"第 {i} 張 {k}", c.get(k)) for k in ("title", "subtitle", "takeaway", "reading", "so_what", "note")]
        pairs += [(f"第 {i} 張 watch", w) for w in (c.get("watch") or [])]
    hits = reader_words(pairs)
    return warn(f"{len(hits)} 處代號會被讀者看到：{brief(hits)}") if hits else ok()


register(Check(
    id="chart.reader_words",
    covers="headline／standfirst 與每張圖的判讀文字，沒有卡號、檔名、欄位名",
    blind_to=[
        "代號以外的行話：沒解釋的縮寫、只有我們懂的簡稱",
        "`about` 與 `provenance` 裡的代號——那兩處是維護紀錄，本來就該寫",
        "網站另外畫的字（圖說、按鈕）",
    ],
    run=_reader_words,
    fixture={"doc": {"charts": [{"reading": "美銀估殖利率升到 5.6%（卡 28）。"}]}},
    near_miss={"doc": {"charts": [{"reading": "美銀估殖利率升到 5.6%（12 月 27 日）。能效是顯示卡 7 倍。"}]}},
    suite="chart",
))
