# -*- coding: utf-8 -*-
"""
fetch.py — 取數層。

兩個來源就覆蓋了九成的題目：
  FRED   總經、利率、利差、信用、匯率、通膨預期
  Yahoo  指數、個股、期貨、匯率的日收盤價

用法：
    python3 ~/kb-core/scripts/chart/fetch.py DGS10 BAMLH0A0HYM2 '^GSPC' '^SOX' 'GC=F'
    python3 ~/kb-core/scripts/chart/fetch.py --since 2015-01-01 SP500
    python3 ~/kb-core/scripts/chart/fetch.py --check-key          # 檢查 FRED key 有沒有被讀到、能不能用

取回的序列會存進 data/series/<id>.csv 當快取，重跑同一天不會重複打外部站台。

──────────────────────────────────────────────────────────────
FRED 有兩條路，程式會自動選：

  A. 官方 API（api.stlouisfed.org）—— 有 key 時走這條
     文件化、有明確流量上限（120 req/min）、回傳 JSON，長期最穩。
  B. 繪圖端點（fredgraph.csv）—— 沒有 key 時的退路
     不需認證，但那是 FRED 的繪圖端點而非文件化 API，哪天改版就會斷。

**key 絕對不要寫進程式碼，也不要進版控。** 放這兩個地方之一即可：
     export FRED_API_KEY=xxxx          （寫進 ~/.zshrc）
     ~/.config/fred/api_key            （檔案內容就是 key 本身）

【注意：API key 不能解決 ICE BofA 的三年限制】
`BAMLxxx` 系列在 FRED 上只有近三年，那是資料授權政策（序列頁面明載
"Starting in April 2026, this series will only include 3 years of observations"），
不是技術限制。有 key 也一樣只有三年。分位數請一律標明「近三年」。

【備援：本機完全連不出去時】
改由瀏覽器同源 fetch，細節見 AGENT_BRIEF 第 3.3 節。
"""
from __future__ import annotations
import csv, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _repo  # noqa: E402
from kbcore.series import cache_filename  # noqa: E402  （_repo 匯入時已把 kb-core 根加進 sys.path）
from kbcore import nyse  # noqa: E402
REPO = _repo.repo()
CACHE = os.path.join(REPO, "data", "series")
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

_KEY_RE = re.compile(r"((?:api_key|token)=)[^&\s]+")


def _redact(s) -> str:
    """任何要往外吐的字串都先過這裡。

    FRED 官方 API 只接受 query string 形式的 key，沒有 header 選項；
    因此錯誤訊息、log、例外裡都可能夾帶 key。所有對外輸出一律遮蔽。
    """
    return _KEY_RE.sub(r"\1***", str(s))


def fred_key():
    """依序找 key：環境變數 → ~/.config/fred/api_key → repo 內 .fred_key（已列入 .gitignore）。"""
    k = os.environ.get("FRED_API_KEY")
    if k and k.strip():
        return k.strip()
    for p in (os.path.expanduser("~/.config/fred/api_key"),
              os.path.join(REPO, ".fred_key")):
        try:
            if os.path.exists(p):
                v = open(p, encoding="utf-8").read().strip()
                if v:
                    return v
        except OSError:
            pass
    return None


def _get(url: str, tries: int = 3) -> bytes:
    """取數並重試。

    **429 要用完全不同的節奏退避。** 2026-08-05 實測：連續抓多個 Yahoo 標的後被限流，
    原本 1.5／3／4.5 秒的退避完全不夠，連打只會讓限流延長。429 屬於「照規矩等」的
    狀況，不是「換條路繞過去」的狀況——所以這裡是等更久，不是換端點。
    """
    last = None
    for k in range(tries):
        try:
            return urllib.request.urlopen(
                urllib.request.Request(url, headers=UA), timeout=30).read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 429:
                wait = 20 * (k + 1)          # 20s / 40s，最後一輪不再等
                if k < tries - 1:
                    print(f"  [限流] 對方回 429，等 {wait}s 再試（第 {k + 1}/{tries} 次）")
                    time.sleep(wait)
                continue
            time.sleep(1.5 * (k + 1))
        except Exception as e:
            last = e
            time.sleep(1.5 * (k + 1))
    hint = ""
    if isinstance(last, urllib.error.HTTPError) and last.code == 429:
        hint = ("\n  ★ 429 有兩種成因，處置相反（brief §3.2 1.5）："
                "\n    · 打了一陣子才 429 ＝ 累積型限流 → **等，不要繞**。"
                "\n    · 第一個請求就 429 ＝ 這個用戶端被擋 → 等再久也沒用，"
                "**改用有授權的其他供應商**（換供應商不是規避限流）。"
                "\n  Yahoo 對本機屬後者（2026-08-14 首測、08-16 複測，零流量下單一標的仍 429）。"
                "\n  替代對照見 brief §3.2：指數用 FRED 等價或 ETF 代理、美股走 Tiingo、台股走證交所。")
    raise RuntimeError(f"取數失敗 {_redact(url)}\n  {_redact(last)}{hint}")


# ────────────────────────────────────────────────── FRED
def fred_via_api(series_id: str, since: str, key: str) -> dict:
    url = ("https://api.stlouisfed.org/fred/series/observations"
           f"?series_id={urllib.parse.quote(series_id)}"
           f"&api_key={key}&file_type=json&observation_start={since}")
    j = json.loads(_get(url))
    d, v = [], []
    for o in j.get("observations", []):
        if o["value"] not in ("", "."):
            d.append(o["date"]); v.append(float(o["value"]))
    if not d:
        raise RuntimeError(f"{series_id}：FRED API 回傳 0 筆")
    return {"id": series_id, "source": "FRED (api)", "d": d, "v": v}


def fred_via_graph(series_id: str, since: str) -> dict:
    """繪圖端點。一次只能一條——多條會被打包成 zip。"""
    url = ("https://fred.stlouisfed.org/graph/fredgraph.csv"
           f"?id={urllib.parse.quote(series_id)}&cosd={since}")
    raw = _get(url)
    if raw[:2] == b"PK":
        raise RuntimeError(f"{series_id}：FRED 回傳 zip，代表一次請求了多條序列")
    d, v = [], []
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        date = row.get("observation_date") or row.get("DATE")
        val = row.get(series_id)
        if date and val not in (None, "", "."):
            d.append(date); v.append(float(val))
    if not d:
        raise RuntimeError(f"{series_id}：FRED 回傳 0 筆")
    return {"id": series_id, "source": "FRED (graph)", "d": d, "v": v}


class NotFredSeries(RuntimeError):
    """FRED 明確表示「沒有這個序列代號」。**與「連不上」是兩回事，處置也不同。**"""


def fred(series_id: str, since: str = "2015-01-01") -> dict:
    """有 key 走官方 API；**連不上**才退回繪圖端點。兩條路都斷才拋錯。

    **400 是「查無此序列」，不是「連不上」，不該退回繪圖端點。**
    2026-08-14 實測踩到：`SOXQ`／`FEZ` 是美股 ETF 不是 FRED 序列，API 回 400，
    但這裡把 400 也當成「API 失敗」而去打 fredgraph，fredgraph 再逾時 30 秒，
    最後拋出來的是逾時錯誤——**外層負責「400 就改試 Tiingo」的判斷因此完全認不出來**，
    只看到一個逾時。**回退機制把原始錯誤變形，外層就失去了判斷依據。**
    現在 400 直接拋 `NotFredSeries`，讓呼叫端知道「這代號不屬於 FRED」。
    """
    key = fred_key()
    if key:
        try:
            return fred_via_api(series_id, since, key)
        except Exception as e:
            if "400" in str(e) or "Bad Request" in str(e):
                raise NotFredSeries(f"{series_id} 不是 FRED 序列代號") from None
            print(f"  [fred] API 失敗，退回繪圖端點：{_redact(e)}")
    return fred_via_graph(series_id, since)


# ────────────────────────────────────────────────── Yahoo
_ANCHORS = None


def anchors() -> dict:
    """門檻的家是 `kb-core/chart/anchors.json`，不是這支程式。

    **讀不到就大聲失敗**：允許清單取不到時若安靜回空集合，
    握手那條路會整條變成「沒有人在清單裡」，而症狀是取數靜靜少幾條。
    """
    global _ANCHORS
    if _ANCHORS is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "..", "chart", "anchors.json")
        with open(os.path.abspath(p), encoding="utf-8") as f:
            _ANCHORS = json.load(f)
    return _ANCHORS


def handshake_allowlist() -> dict:
    return (anchors().get("rate_limits") or {}).get("handshake_allowlist") or {}


def tw_route_months() -> int:
    """台股路線要幾個月的歷史。**家在 `anchors.history_limits.tw_route_months`。**

    2026-09-02 之前這個值不存在，於是走的是 `fetch_tw_price.series()` 的預設 24，
    而七條台股快取**全部剛好 2.00 年**，同一天其他路線是 5.22–11.66 年。
    **上限只活在一個函式的預設參數裡，`history_limits` 那一格沒有它** ——
    所以讀表的人不會知道台股的分位跟其他列不是同一把尺。

    取不到就用 24：**回退到「現狀」而不是「更深」**，因為更深會在無人值守的預抓裡
    悄悄放大請求量，而 2026-08-30 的證交所節流事故正是請求量造成的。
    """
    try:
        return int((anchors().get("history_limits") or {})["tw_route_months"])
    except (KeyError, TypeError, ValueError):
        return 24


def drop_unclosed(rows, today: str = "") -> list:
    """丟掉日期 ≥ 今天（台北）的列 —— **那是盤中價，不是收盤。**（2026-09-28 加）

    預抓 11:00（台北）跑，那時日韓股市都在盤中，而 yfinance 的日線對「今天」
    回的是**當下的成交價**，日期欄照樣寫今天。2026-09-28 實測四條握手序列
    （`^KS11`、`005930.KS`、`8035.T`、`6857.T`）都帶著一筆 09-28 的列，
    `^KS11` 那筆 6,908.5 是台北 11:03 的盤中值（韓國 9/24–26 休市、9/28 開盤中）。
    **它藏住的方式**：快取裡盤中列與收盤列長得一模一樣，新鮮度檢查還會因為它
    判「末日是今天」而更綠；隔天全量重抓（`period="10y"`）會把它覆寫成收盤，
    所以**事後回頭看快取永遠是對的** —— 只有當天那一輪的圖會把盤中當收盤畫。
    **取保守的一側**：台北傍晚手動重抓時，今天的日韓收盤其實已經定了，也一樣丟掉；
    代價是晚一天才進快取，換來的是這條規則不必知道每個交易所的收盤時刻。
    美股的日線在台北 11:00 時日期還是昨天，不受影響。
    """
    import datetime as _dt
    today = today or _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=8))).strftime("%Y-%m-%d")
    return [(a, b) for a, b in rows if a < today]


def yahoo_handshake(symbol: str) -> dict:
    """做完 cookie／crumb 握手再取 Yahoo 日線。**只走允許清單上的代號。**

    2026-08-22 實測：同一台機器、同一個 IP、相隔幾秒 —— 裸 urllib＋固定 UA
    第一個請求就 429，做完握手的客戶端拿得到 `^GSPC`（5 點，末日 08-21）。
    **封鎖是客戶端層，不是機器。**

    這條路與 `anchors.rate_limits` 的「等，不要繞」**不衝突，因為它處理的不是同一件事**：
    限流退避處理的是「對方叫我們慢一點」，握手處理的是「對方要求先完成認證流程」。
    兩者的界線寫在 `rate_limits.handshake_vs_evasion`，**而那條界線有一半沒有量到**
    （Yahoo 是針對我們，還是對所有無 cookie 的客戶端一律 429），去改它之前先讀那一段。

    **失敗要大聲。** yfinance 每隔幾個月被 Yahoo 改壞一次，而它壞掉的樣子是回空表；
    這裡把空表當失敗拋出去，讓預抓記成 `failed` —— **靜靜少幾條與今天的 skipped 長得一樣。**
    """
    if symbol not in handshake_allowlist():
        raise RuntimeError(
            f"{symbol} 不在 anchors.rate_limits.handshake_allowlist 裡 —— "
            "**握手不是通用退路**，要用就先把它連同理由寫進允許清單")
    try:
        import yfinance as yf
    except ImportError as e:
        raise RuntimeError(f"{symbol} 需要握手客戶端，但沒有安裝 yfinance：{e}") from e
    df = yf.Ticker(symbol).history(period="10y", auto_adjust=False)
    if df is None or not len(df):
        raise RuntimeError(f"{symbol}：握手客戶端回空表 —— **空不是「沒有資料」**，"
                           "多半是 yfinance 又被改壞或該代號不存在")
    d = [x.strftime("%Y-%m-%d") for x in df.index]
    v = [round(float(x), 4) for x in df["Close"].tolist()]
    keep = [(a, b) for a, b in zip(d, v) if b == b]          # 濾掉 NaN
    keep = drop_unclosed(keep)
    return {"id": symbol, "source": "Yahoo Finance（握手客戶端 yfinance）",
            "d": [a for a, _ in keep], "v": [b for _, b in keep]}


def yahoo(symbol: str, rng: str = "5y") -> dict:
    """指數用 ^GSPC / ^SOX / ^TWII，期貨用 GC=F / BZ=F，匯率用 JPY=X。"""
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
           f"{urllib.parse.quote(symbol)}?range={rng}&interval=1d")
    j = json.loads(_get(url))
    if j.get("chart", {}).get("error"):
        raise RuntimeError(f"{symbol}：{j['chart']['error']}")
    r = j["chart"]["result"][0]
    ts, close = r["timestamp"], r["indicators"]["quote"][0]["close"]
    d, v = [], []
    for i, t in enumerate(ts):
        if close[i] is not None:
            d.append(time.strftime("%Y-%m-%d", time.gmtime(t)))
            v.append(round(float(close[i]), 4))
    return {"id": symbol, "source": "Yahoo Finance",
            "currency": r["meta"].get("currency"), "d": d, "v": v}


# ────────────────────────────────────────────────── 對外
def tiingo_key():
    """Tiingo 的 key，比照 FRED：環境變數或 ~/.config/tiingo/api_key，**不進版控**。"""
    k = os.environ.get("TIINGO_API_KEY", "").strip()
    if k:
        return k
    p = os.path.expanduser("~/.config/tiingo/api_key")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return f.read().strip()
    return ""


# 沒有免費來源提供費城半導體指數本身（指數授權限制，不是技術問題）。
# SOXQ 直接追蹤 PHLX Semiconductor Sector Index，是最貼近的代理；
# **但它是 ETF 不是指數**——用了就要在 note 寫明，比照既有的 XLE 註記。
# **這張表是給人看的，不是給取數層自動替換用的。** 要用代理就在 series_spec
# 直接寫 ETF 代號，並依 §3.2 在 note 標明「ETF 非指數」——替換必須是有意識的決定。
# 已知在本機不可用的來源代號。**這不是「暫時失敗」，是複測確認過的封鎖**：
# 2026-08-14 首測 13 條全 429，08-16 複測單一標的、零流量、仍第一個請求就 429。
# 預抓不再每天對它們白試（見 prefetch.CANARY 的例外），但**保留在這裡而不是刪掉**——
# 哪天恢復了要看得出來，而且讀程式的人需要知道為什麼這些代號從清單裡消失。
def drop_us_closed(rows, source: str) -> list:
    """丟掉 Tiingo 在美股休市日補的列；其他來源原樣放行。（2026-12-26 加）

    2026-12-25 休市，Tiingo 卻對十檔美股與 ETF 各回一列、收盤與 12-24 相同。
    **它藏住的方式**：值是對的、日期是平日、末日還更新，新鮮度檢查只會更綠；
    而 `scan_moves` 的 1 日變動變成 +0.00%，5 日變動少算一天
    （XLE 印 +4.06%，實際 +6.47%）。
    只認 Tiingo：台股與日韓的休市日不同，拿美股的表去濾會刪掉真資料。
    """
    if source != "Tiingo":
        return list(rows)
    return [(a, b) for a, b in rows if not nyse.is_closed(a)]


BLOCKED = {
    "^GSPC": "SP500", "^VIX": "VIXCLS", "^IXIC": "NASDAQCOM",
    "^TNX": "DGS10", "^TYX": "DGS30", "^IRX": "DTB3",
    "JPY=X": "DEXJPUS", "^N225": "NIKKEI225", "BZ=F": "DCOILBRENTEU",
    "^SOX": "SOXQ（ETF 代理）", "^STOXX50E": "FEZ（ETF 代理）", "HG=F": "CPER（ETF 代理）",
    # 2026-09-17 加。`prep_chart._uncovered()` 上線後盤了一次「快取有、涵蓋沒有」的 27 條，
    # 逐條問「有沒有等價序列，而且我們真的在抓」—— **只有這一條答得出來**
    # （`^DJI`／`^NDX`／`^RUT`／`^FVX`／`CL=F`／`RB=F`／`TWD=X` 都沒有在抓的等價序列，
    # 所以它們不是「被取代」，是「沒人在用」，那是去留問題不是登錄問題）。
    # **這一格現在有第二個讀者**：`_uncovered` 拿它把「已有替代來源」與
    # 「沒有人在管」分開印 —— 登錄一條，清單就短一行，**讓登錄有立即可見的回報**。
    "DX-Y.NYB": "DTWEXBGS",
    # 2026-09-17 晚間加，與上面的 `BZ=F → DCOILBRENTEU` 成對。
    # 在此之前 `CL=F` 是孤兒：它的雙胞胎已經登錄了，它自己沒有，
    # 而**同一類的東西登錄了一半，比兩個都沒登錄更難發現** —— 表上看起來已經處理過了。
    # 這一條要成立的前提是我們真的在抓 `DCOILWTICO`，所以它與 `prefetch.CORE`
    # 那一行是同一次改動的兩半，**拆開做會得到一條指向空氣的登錄**。
    "CL=F": "DCOILWTICO",
}

PROXY = {"^SOX": ("SOXQ", "SOXQ ETF（追蹤 PHLX 半導體指數；ETF 非指數本身）"),
         "^STOXX50E": ("FEZ", "FEZ ETF（追蹤歐洲 Stoxx 50；ETF 非指數本身）"),
         "HG=F": ("CPER", "CPER ETF（追蹤銅期貨；ETF 非期貨本身，有轉倉成本）")}


def tiingo(symbol: str, since: str = "2015-01-01") -> dict:
    """美股個股與 ETF 日線。**有文件、有認證的來源**，優於非文件化的 Yahoo 端點。

    免費方案實測上限：每日 1,000 次、每小時 50 次，歷史 30 年以上。
    """
    key = tiingo_key()
    if not key:
        raise RuntimeError("找不到 Tiingo API key（TIINGO_API_KEY 或 ~/.config/tiingo/api_key）")
    url = (f"https://api.tiingo.com/tiingo/daily/{urllib.parse.quote(symbol)}/prices"
           f"?startDate={since}&token={key}")
    rows = json.loads(_get(url).decode("utf-8"))
    if not isinstance(rows, list) or not rows:
        raise RuntimeError(f"Tiingo 回傳空資料：{symbol}")
    d, v = [], []
    for r in rows:
        # adjClose 已還原除權息，跨期比較要用它；close 是原始收盤
        c = r.get("adjClose", r.get("close"))
        if c is not None:
            d.append(str(r["date"])[:10]); v.append(float(c))
    rows = drop_us_closed(zip(d, v), "Tiingo")
    return {"id": symbol, "source": "Tiingo",
            "d": [a for a, _ in rows], "v": [b for _, b in rows]}


def _cached_source(path: str) -> str | None:
    """從快取檔頭讀出上次是從哪裡抓到的。

    檔頭長這樣：`# GLD | Yahoo (browser) | fetched 2026-08-13`
    **這一行本來就存在，只是從來沒被拿來當路由用。** 它比任何字串啟發式都可靠，
    因為它記的是「實際成功過」的來源，不是猜的。
    """
    try:
        with open(path, encoding="utf-8") as f:
            head = f.readline()
    except OSError:
        return None
    if not head.startswith("#"):
        return None
    parts = [p.strip() for p in head.lstrip("#").split("|")]
    if len(parts) < 2:
        return None
    src = parts[1].lower()
    if "yahoo" in src:
        return "yahoo"
    if "fred" in src:
        return "fred"
    if "tiingo" in src:
        return "tiingo"
    if "twse" in src or "tpex" in src:
        return "tw"
    return None


def _guess_source(ident: str) -> str:
    """沒有快取可參考時的猜測。

    FRED 的序列代號是純大寫英數（DGS10、BAMLH0A0HYM2、CPIAUCSL），
    **不含 `.`、`^`、`=`，也沒有小寫**。所以：
      有 `^` `=` `.` 或小寫  → Yahoo
      其餘                 → FRED

    2026-08-14 修正：原本漏了 `.`，使 `2330.TW`／`8069.TWO` 被送去 FRED。
    **仍有無法分辨的一類**：`GLD`、`XLE`、`MU`、`STX` 這種純大寫的美股代號，
    長得與 FRED 序列代號一模一樣。那一類靠快取檔頭路由，或由下面的 400 回退接住。
    """
    if ident in ("^TWII", "TAIEX") or ident.upper().endswith((".TW", ".TWO")):
        return "tw"
    return "yahoo" if (any(c in ident for c in "^=.") or ident != ident.upper()) else "fred"


def _ambiguous(ident: str) -> bool:
    """這個代號分不分得出來源？

    **純大寫英數、無標點的代號是唯一分不出來的一類**：`GLD`（美股 ETF）與
    `DGS10`（FRED 序列）長得一模一樣。只有這一類才需要靠快取檔頭拆解。

    其餘代號的樣式本身就明確（`.TW`、`^`、`=`、小寫），**樣式要優先於檔頭**——
    檔頭記的是「過去從哪抓到的」，而換來源的時候，過去正是我們要離開的東西。
    2026-08-14 踩到：台股快取檔頭都寫 Yahoo（先前用瀏覽器抓的），
    差點讓新接的證交所官方端點完全不會被走到。
    """
    return ident.isalnum() and ident == ident.upper()


def route_of(ident: str) -> str:
    """這個代號會走哪個來源。**單一實作**——prefetch 與診斷都用它，
    不要各自重算一份，否則兩邊對同一個代號的判斷會漂移。"""
    safe = ident.replace("^", "_").replace("=", "-").replace("/", "-")
    path = os.path.join(CACHE, f"{safe}.csv")
    src = (_cached_source(path) or _guess_source(ident)) if _ambiguous(ident) \
        else _guess_source(ident)
    # 判定為 Yahoo 的**美股個股與 ETF**（沒有 `^` 也沒有 `=`），若有 Tiingo key 就走 Tiingo。
    # 理由不是「Yahoo 現在不通」，而是 §3.1 的既有偏好：**有文件、有認證的來源優先**。
    # 指數（`^...`）與期貨／匯率（`...=...`）Tiingo 沒有，維持 Yahoo。
    #
    # 2026-08-14 踩到：`GLD`／`XLE`／`MU`／`STX` 原本判為 yahoo，而 prefetch 的熔斷
    # **在呼叫之前就攔截**，於是 `_route_and_fetch` 裡的 Tiingo 回退永遠到不了。
    # **回退路徑若只存在於例外處理裡，任何提前中止的機制都會讓它形同不存在。**
    if src == "yahoo" and not any(c in ident for c in "^=") and tiingo_key():
        return "tiingo"
    return src


def _route_and_fetch(ident: str, since: str, path: str) -> dict:
    """決定來源並取數；FRED 說「查無此序列」時改試 Yahoo。

    **FRED 回 400 代表代號不是它的，不是認證問題**——原本會退回 fredgraph 繪圖端點，
    在發布機上那條又是不通的，於是每條白等 30 秒逾時才失敗。
    2026-08-14 實測：9 條 Yahoo 代號因此各耗 30 秒且全部失敗。
    """
    src = route_of(ident)

    # 允許清單上的代號走握手客戶端。**它排在所有路由之前**，因為那幾條的處境就是
    # 「裸客戶端一定 429」——先跑一次路由再回退，等於每條白等一次限流退避。
    if ident in handshake_allowlist():
        return yahoo_handshake(ident)

    if src == "tw":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import fetch_tw_price as TW
        # 快取的末日交給它做增量：每天重下 24 個月是 2026-08-30 那場證交所節流的成因
        # （六個代號 ×24 個月＝144 次請求）。快取空的時候 `have_through` 是空字串，
        # 它自己會走全量那條。
        #
        # `months` 2026-09-02 起明寫（值在 `anchors.history_limits.tw_route_months`）。
        # **在此之前這裡不傳，於是吃 `series()` 的預設 24**，而那個 24
        # 是七條台股快取剛好 2.00 年的唯一成因。
        # **傳了不代表歷史會補回來**：`have_through` 非空時走的是增量那條，
        # 只從快取末日數到本月 —— 這裡的 `months` 只是增量的上限。
        # 補歷史要走 `scripts/chart/backfill_tw_history.py`（一次性、全量、分批）。
        return TW.series(ident, months=tw_route_months(), have_through=cached_last(path))

    if src == "tiingo":
        return tiingo(ident, since)

    if src == "yahoo":
        # **不做靜默的代理替換。** 曾經寫成「`^SOX` 取不到就改抓 `SOXQ`」，
        # 但那會把 ETF 的資料寫進 `^SOX` 的快取檔，圖上標的是指數、數字卻是 ETF——
        # **正是 brief §3.2 要求「用代理必須在 note 標明」所要防的事。**
        # 代理要換就在 series_spec 明寫 `SOXQ`，由判讀負責說明，不由取數層偷偷決定。
        return yahoo(ident)

    try:
        return fred(ident, since)
    except NotFredSeries:
        # 純大寫代號分不出是 FRED 序列還是美股代號（`GLD` 與 `DGS10` 長得一樣），
        # 所以第一次用一定會先白打一次 FRED。**抓到之後快取檔頭就記住來源，不會再繞。**
        if tiingo_key() and not any(c in ident for c in "^="):
            return tiingo(ident, since)         # 有文件、有認證的優先
        return yahoo(ident)


class SeriesRegressed(RuntimeError):
    """來源這次回的末日比快取還舊 —— 大聲失敗，而不是把快取覆寫成比較短的那一份。"""


def read_cache(path: str) -> tuple[list, list]:
    """讀快取的 (dates, values)。檔不存在或壞掉回兩個空 list —— 讀不到不是錯誤。"""
    if not os.path.exists(path):
        return [], []
    d, v = [], []
    try:
        with open(path, encoding="utf-8") as f:
            next(f); next(f)                     # 檔頭兩行
            for line in f:
                a, _, b = line.strip().partition(",")
                if a and b:
                    d.append(a); v.append(float(b))
    except (StopIteration, ValueError, OSError):
        return [], []
    return d, v


def cached_last(path: str) -> str:
    """快取的末日，沒有就回空字串。增量取數靠它決定從哪個月開始補。"""
    d, _ = read_cache(path)
    return d[-1] if d else ""


def merge_write(path: str, ident: str, s: dict, today: str) -> tuple[int, list, dict]:
    """把這次取到的與快取取聯集再寫回，然後對末日倒退大聲失敗。

    **這是「只能長不能縮」那道守衛的唯一實作。** 2026-09-02 從 `get()` 裡抽出來，
    因為補歷史（`backfill_tw_history.py`）需要同一道守衛：它強制走全量，
    而全量拿到的**末日可能比快取舊**（來源當月還沒收盤、或那幾個月被節流回空），
    正是這道守衛存在的情境。**在腳本裡另寫一份合併，就是再造一次 2026-08-30 那場資料損失** ——
    那次的成因就是「同一個意義有兩個實作，而只修了看得見的那一個」。

    回傳 `(合併前點數, 合併後的 dates, 合併後的 {date: value})` ——
    **合併後的那一份是回傳的，不是叫呼叫端自己再讀一次檔**：
    `get()` 要回傳的是聯集，不是這次抓到的那一段，兩者不同（增量取數時差很多）。
    呼叫端自己重讀會讓「寫進去的」與「回傳的」變成兩條路，那正是漂移的起點。

    先寫、後拋，**順序不能反**（先寫資料才保得住，後拋失敗才仍然是大聲的）。

    **「只能長不能縮」有一個刻意的例外**（2026-12-26）：Tiingo 在美股休市日補的列。
    聯集會把已經寫進快取的假列永遠留著，所以快取那一側也要濾。
    **濾要在比末日之前做**：否則假列會讓隔天的真資料看起來像「末日倒退」而整批拋錯。
    """
    old = drop_us_closed(zip(*read_cache(path)), s["source"])
    old_d, old_v = [a for a, _ in old], [b for _, b in old]
    merged = dict(zip(old_d, old_v))
    merged.update(zip(s["d"], s["v"]))           # 同一天以這次取到的為準
    dates = sorted(merged)

    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {ident} | {s['source']} | fetched {today}\n")
        f.write("date,value\n")
        for a in dates:
            f.write(f"{a},{merged[a]}\n")

    if old_d and s["d"] and s["d"][-1] < old_d[-1]:
        raise SeriesRegressed(
            f"{ident} 來源末日 {s['d'][-1]} 比快取的 {old_d[-1]} 還舊"
            f"（來源 {len(s['d'])} 點、快取 {len(old_d)} 點）—— "
            "快取已保留聯集不會變短，但這條序列今天不可信，不要用。"
            "多半是來源對最近幾期回空而不是回錯誤碼（SOURCES.md：空不是「沒有資料」，是被擋）")
    return len(old_d), dates, merged


def cache_path(ident: str) -> str:
    """代號對應的快取檔路徑。**唯一的檔名轉換實作**，補歷史腳本也走它 ——
    `^TWII` → `_TWII.csv` 這種轉換寫錯不會報錯，只會安靜地寫到另一個檔。"""
    # 轉換本體 2026-11-25 搬到 `kbcore/series.cache_filename()`（理由在那裡），這裡只接目錄。
    return os.path.join(CACHE, cache_filename(ident))


def get(ident: str, since: str = "2015-01-01", use_cache: bool = True) -> dict:
    """自動判斷來源。路由優先序：快取檔頭記錄的來源 → 字串啟發式 → FRED 400 時回退 Yahoo。

    ## 寫回快取的規矩：**只能長，不能縮**（2026-08-30 加）

    原本這裡是 `open(path, "w")` 整檔覆寫，於是**來源回一份比較短的序列時，
    快取裡的歷史就被刪掉了，而且沒有任何訊號**。2026-08-30 實測到兩個不同的入口：

    1. **來源安靜地回空。** `fetch_tw_price._twse_month()` 在 `stat != "OK"` 或
       沒有 `data` 時回空 list（註解寫著「非交易月回空 list，那不是錯誤」——
       對「上個月」而言那句話是對的，對「這個月」就不是）。`2382.TW` 的七、八兩個月
       整段回空，於是重建出 441 點、末日 2026-06-30 的序列，覆寫掉原本到 08-25 的 483 點。
       **08-26 已發布的 `taiex-quarter-line-without-the-king` 畫得出廣達到 08-25，
       08-30 的快取卻只到 06-30** —— 資料是被我們自己刪掉的。
       而預抓把它算成 `ok`，因為 `series()` 沒有拋錯。
    2. **`since` 被當成截斷。** `build_series.materialize()` 會用圖上寫的 `since`
       呼叫這支（例如 `get("SOXQ", since="2026-05-29")`）。當天若預抓已經跑過，
       檔頭日期相同會走上面那條快取捷徑而逃過一劫；**預抓沒跑的那天就會把
       整條 SOXQ 的歷史截成三個月**。這一條到 2026-08-30 為止沒有真的發生過，
       但它跟第 1 條是同一個洞的兩張臉。

    所以改成：**先與快取取聯集（同日以新的為準）再寫**，聯集只會變長不會變短；
    寫完之後如果**來源的末日比快取舊**，拋 `SeriesRegressed`。
    兩件事順序不能反 —— 先寫再拋，資料才保得住而失敗仍然是大聲的。

    **「大聲的失敗保護了快取，安靜的失敗銷毀了快取」是這次要反過來的那件事。**
    `2408.TW` 全月皆空 → `series()` 拋錯 → 這裡的寫入根本沒執行 → 快取完好；
    `2382.TW` 只有尾端兩個月空 → 沒拋錯 → 快取被覆寫。同一場故障，兩種下場。
    """
    os.makedirs(CACHE, exist_ok=True)
    path = cache_path(ident)
    today = time.strftime("%Y-%m-%d")
    if use_cache and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            head = f.readline().strip()
        if head.startswith("#") and today in head:
            d, v = read_cache(path)
            return {"id": ident, "source": "cache", "d": d, "v": v}

    s = _route_and_fetch(ident, since, path)
    _, dates, merged = merge_write(path, ident, s, today)

    return {"id": ident, "source": s["source"], "d": dates,
            "v": [merged[a] for a in dates]}


def selftest_cache() -> int:
    """合併守衛的回歸案例 —— **不連外**（來源用假的），所以沙箱裡也驗得了。

    五個案例各自對應一個真實或差一點就發生的坑，**不要為了精簡把哪一個拿掉**：
    案例 2 是 `2382.TW` 2026-08-30 那次（快取被砍掉 42 個交易日），
    案例 3 是 `build_series` 帶 `since` 呼叫時的同一個洞（還沒真的發生過），
    案例 5 保證守衛不會把「第一次取數」誤判成倒退。
    """
    import tempfile
    global CACHE, _route_and_fetch
    tmp = tempfile.mkdtemp()
    real_cache, real_fetch = CACHE, _route_and_fetch
    CACHE = tmp
    path = os.path.join(tmp, "TEST.csv")
    ok = True

    def fake(rows):
        d = [r[0] for r in rows]; v = [r[1] for r in rows]
        return lambda ident, since, p: {"id": ident, "source": "fake", "d": d, "v": v}

    def chk(cond, msg):
        nonlocal ok
        print(("  ✓ " if cond else "  ✗ ") + msg)
        ok = ok and bool(cond)

    try:
        _route_and_fetch = fake([("2026-06-01", 1.0), ("2026-07-01", 2.0), ("2026-08-01", 3.0)])
        s = get("TEST", use_cache=False)
        chk(len(s["d"]) == 3, "1／初次取數建立快取（3 點）")

        _route_and_fetch = fake([("2026-06-01", 1.0)])
        try:
            get("TEST", use_cache=False)
            chk(False, "2／末日倒退應該拋 SeriesRegressed")
        except SeriesRegressed:
            chk(True, "2／末日倒退拋 SeriesRegressed（2382.TW 那一次）")
        d, _ = read_cache(path)
        chk(len(d) == 3 and d[-1] == "2026-08-01", "2／而快取沒有被縮短")

        _route_and_fetch = fake([("2026-08-01", 3.5)])
        get("TEST", use_cache=False)
        d, v = read_cache(path)
        chk(len(d) == 3, "3／since 造成的短序列不縮快取、也不拋錯")
        chk(v[-1] == 3.5, "3／同一天以這次取到的值為準")

        _route_and_fetch = fake([("2026-08-01", 3.5), ("2026-09-01", 4.0)])
        s = get("TEST", use_cache=False)
        d, _ = read_cache(path)
        chk(len(d) == 4 and d[-1] == "2026-09-01", "4／新資料照常寫入")
        chk(len(s["d"]) == 4, "4／回傳的是合併後的完整序列")

        _route_and_fetch = fake([("2026-01-01", 9.0)])
        s = get("NEW", use_cache=False)
        chk(len(s["d"]) == 1, "5／空快取第一次取數不被誤判為倒退")

        # 6：2026-12-25 休市補列已在快取裡，隔天來源只到 12-24
        def src(rows, name):
            f = fake(rows)
            return lambda *a: {**f(*a), "source": name}
        hol = [("2026-12-23", 61.54), ("2026-12-24", 62.08), ("2026-12-25", 62.08)]
        with open(os.path.join(tmp, "HOL.csv"), "w", encoding="utf-8") as f:
            f.write("# HOL | Tiingo | fetched 2026-12-26\ndate,value\n"
                    + "".join(f"{a},{b}\n" for a, b in hol))
        _route_and_fetch = src(hol[:2], "Tiingo")
        try:
            s = get("HOL", use_cache=False)
            chk(s["d"][-1] == "2026-12-24", "6／快取裡的休市補列被清掉，且不誤判為末日倒退")
        except SeriesRegressed:
            chk(False, "6／清掉休市補列時不該拋 SeriesRegressed")
        _route_and_fetch = src([("2026-12-24", 1.0), ("2026-12-25", 1.0)], "證交所")
        s = get("TWX", use_cache=False)
        chk(len(s["d"]) == 2, "6／非 Tiingo 來源不套美股休市表")
        _route_and_fetch = src([("2026-12-23", 157.14), ("2026-12-24", 157.14)], "Tiingo")
        s = get("FLAT", use_cache=False)
        chk(len(s["d"]) == 2, "6／平常交易日平盤不刪（XBI 12-24）")
        chk(nyse.is_closed("2026-04-03") and nyse.is_closed("2021-12-24")
            and not nyse.is_closed("2021-12-31") and not nyse.is_closed("2021-06-18")
            and not nyse.is_closed("2026-11-27"),
            "6／休市表：受難日、聖誕補假休市；元旦遇週六、2022 前六月節、感恩節隔天開市")
    finally:
        CACHE, _route_and_fetch = real_cache, real_fetch
    print("合併守衛自檢：" + ("全部通過 ✓" if ok else "★ 有錯"))
    return 0 if ok else 1


def rebase(s: dict, base_date: str = None) -> dict:
    """把序列改成「基期 = 100」。跨市場比較強弱時一律用這個，不要比絕對點數。"""
    i = 0
    if base_date:
        i = next((k for k, d in enumerate(s["d"]) if d >= base_date), 0)
    b = s["v"][i]
    return {**s, "d": s["d"][i:], "v": [round(x / b * 100, 2) for x in s["v"][i:]]}


def align(*series: dict) -> tuple:
    """取多條序列的交集日期，回傳 (dates, [values...])。跨市場（台美）務必先對齊再計算。"""
    common = set(series[0]["d"])
    for s in series[1:]:
        common &= set(s["d"])
    dates = sorted(common)
    return dates, [[dict(zip(s["d"], s["v"]))[d] for d in dates] for s in series]


def check_key() -> int:
    """自我檢查：key 讀不讀得到、能不能用、拿不拿得到比繪圖端點更長的歷史。"""
    key = fred_key()
    if not key:
        print("✗ 找不到 FRED API key。請設定其中之一：")
        print("    export FRED_API_KEY=你的key        （寫進 ~/.zshrc 後開新視窗）")
        print("    echo 你的key > ~/.config/fred/api_key")
        return 1
    print(f"✓ 讀到 key（{len(key)} 字元，開頭 {key[:4]}…，不顯示全文）")
    try:
        a = fred_via_api("DGS10", "1962-01-01", key)
        print(f"✓ 官方 API 可用：DGS10 取得 {len(a['d'])} 筆，{a['d'][0]} → {a['d'][-1]}")
    except Exception as e:
        print(f"✗ 官方 API 失敗：{_redact(e)}")
        return 1
    try:
        b = fred_via_graph("DGS10", "1962-01-01")
        print(f"  對照繪圖端點：{len(b['d'])} 筆，{b['d'][0]} → {b['d'][-1]}")
        print(f"  → API 多拿到 {len(a['d']) - len(b['d'])} 筆")
    except Exception as e:
        print(f"  繪圖端點失敗（不影響，API 已可用）：{_redact(e)}")
    try:
        h = fred_via_api("BAMLH0A0HYM2", "1996-01-01", key)
        yrs = int(h["d"][-1][:4]) - int(h["d"][0][:4])
        print(f"  ICE BofA 高收益 OAS：{len(h['d'])} 筆，{h['d'][0]} → {h['d'][-1]}")
        print("  → 仍受三年授權限制，分位數請標明「近三年」" if yrs <= 4
              else "  → ★ 取得長於三年的歷史，請更新 AGENT_BRIEF 第 3.2 節與 MAINTENANCE")
    except Exception as e:
        print(f"  ICE BofA 檢查略過：{_redact(e)}")
    return 0


if __name__ == "__main__":
    if "--check-tiingo" in sys.argv:
        k = tiingo_key()
        print(f"Tiingo key：{'找到，' + str(len(k)) + ' 字元，前四碼 ' + k[:4] if k else '找不到'}")
        if k:
            try:
                s_ = tiingo("SPY", "2026-08-01")
                print(f"  實測 SPY：{len(s_['d'])} 點，末日 {s_['d'][-1]}，末值 {s_['v'][-1]:,.2f}")
            except Exception as e:                    # noqa: BLE001
                print(f"  ✗ 實測失敗：{_redact(e)}")
                sys.exit(1)
        sys.exit(0 if k else 1)
    if "--check-key" in sys.argv:
        sys.exit(check_key())
    if "--selftest-cache" in sys.argv:
        _rc = selftest_cache()
        # drop_unclosed 的回歸（不連外）：今天那一列是盤中價，必須被丟掉；昨天以前原樣保留。
        _r = drop_unclosed([("2026-09-25", 1.0), ("2026-09-28", 2.0)], today="2026-09-28")
        _ok = _r == [("2026-09-25", 1.0)]
        print(("  ✓ " if _ok else "  ✗ ") + "drop_unclosed 丟掉今天（盤中）那一列、保留昨天以前")
        sys.exit(_rc if _ok else 1)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    since = "2015-01-01"
    if "--since" in sys.argv:
        since = sys.argv[sys.argv.index("--since") + 1]
        args = [a for a in args if a != since]
    print(f"FRED 取數路徑：{'官方 API（已讀到 key）' if fred_key() else '繪圖端點（未設定 key）'}")
    # 連續打同一個站台是招來 429 的主因（2026-08-05 實測）。標的之間隔一下，
    # 五個標的也才多花 4 秒，遠比被限流之後整輪重跑划算。快取命中則不必等。
    for n, ident in enumerate(args):
        if n:
            time.sleep(1.0)
        try:
            s = get(ident, since=since)
            print(f"OK   {ident:<16} {len(s['d']):>5} 筆  {s['d'][0]} → {s['d'][-1]}  最新 {s['v'][-1]}")
        except Exception as e:
            print(f"FAIL {ident:<16} {_redact(e)}")
