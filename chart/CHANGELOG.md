# 每日五圖｜重建紀錄

## 2027-01-02（六）｜開工盤點多一行磁碟空間，低於 1 GB 就通知

使用者確認。

**起因**：當天第一次算圖失敗，`render_day.py` 寫不進 `~/.cache`（Errno 28），VM 的 `/sessions` 100% 滿。改用 `/tmp` 當家目錄後照常發布。
**它藏住的方式**：草稿與圖檔寫在 Mac 的資料夾，那顆磁碟是好的，所以前五步都正常，到算圖才爆。
**量測**：使用者清理後 `/sessions` 由 100% 降到 71%、可用 2.8 GB；字型快取每輪 33 MB。多久會再滿沒有量過。
**動到哪些檔**：`scripts/chart/prep_chart.py` 加 `_disk()`；門檻放 `anchors.workspace_disk.free_warn_gb`；`skills/chart/SKILL.md` 第 1 步加〈磁碟快滿〉。檢查與發布沒有動，排程 prompt 不必改（它叫輪次整份讀 SKILL）。
**怎麼驗的**：`prep_chart.py --selftest-offline`，含夠、不夠、全滿、量不到、沒門檻五個案例；實跑一次看那一行。
**看不到的**：只量家目錄那顆，`/tmp` 與 Mac 本身沒有量；輪次沒跑時它也不會響。
**怎麼倒回去**：`~/outbox/chart/maint-2027-01-02/` 的四份備份。

## 2027-01-01（五）下午（三）｜預抓多六條：DFEDTARU、PCE、PCEC96、IWD、IWF、KRE

使用者確認。

**起因**：Grok 好圖週報第一期有四個題目畫不出來，缺的就是這六條。
**動到哪些檔**：`scripts/chart/prefetch.py` 的 `CORE`。門檻與檢查沒有動。
**怎麼驗的**：FRED 三條用公開端點實測有資料（DFEDTARU 末日 12-31，PCE 與 PCEC96 末日 2026-11）；代號路由與自檢見執行輸出。Tiingo 三條沙箱沒有金鑰，**沒有實測**。
**驗收點**：2027-01-02 11:00 的預抓，落進 `failed` 就拿掉。
**怎麼倒回去**：`~/outbox/chart/maint-2027-01-01/prefetch.py`。

## 2027-01-01（五）下午（二）｜改判：Grok 週報管的是整體方向，不是重製圖的題庫

使用者糾正。

**起因**：下面那一筆把週報寫成 slot 3 的候選來源。使用者要的是靈感與方向：被挑出來的圖各自代表某種意義，我們的圖要往那裡走，不要再做不痛不癢的圖。
**量到的**：2026-12-08 至 12-31 共 120 個標題，逐條讀過，多數是漲跌幅加上離高低點的距離。
**動到哪些檔**：SKILL 第 2 步拆成 2a（先定方向，含七種問法）與 2b；完成條件改為寫得出「檢驗的說法」與「看完會改變什麼」；BRIEF 第四節加一條；SOURCES 改一句。每張圖多寫 `provenance.claim`／`provenance.changes`。程式與檢查沒有動。
**看不到的**：沒有檢查能判斷一張圖有沒有意義，兩個欄位填了也可能是空話，要靠使用者看圖回饋。
**怎麼倒回去**：`~/outbox/chart/maint-2027-01-01/` 的 `SKILL.v2.md`、`SOURCES.v2.md`、`CHANGELOG.v2.md` 與 `BRIEF.md`。

## 2027-01-01（五）下午｜選題多一個來源：Grok 好圖週報

使用者要求並確認。

**起因**：使用者請 Grok 的 Silver Surfer 每週從 X 收 10 張好圖，希望拿來改進選題方向。
**動到哪些檔**：`skills/chart/SKILL.md` 第 2 步加一段、`chart/SOURCES.md` 題材來源表加一列、新增帳本 `~/outbox/chart/grok_topics.jsonl`（不進版控）。程式、門檻與檢查都沒有動。
**怎麼驗的**：2027-01-01 的測試檔經 Drive 連接器讀到，10 張入選都有題目、數列名稱、原帖網址與發文日期。排程輪次無人在場時讀 Drive 會不會被要求核准，**還沒驗過**，第一次排程要看 `about.run`。
**看不到的**：沒有檢查會發現「一直沒讀」，只能看 `about.run` 那一句。
**怎麼倒回去**：還原 `~/outbox/chart/maint-2027-01-01/` 裡的三份備份。

## 2026-12-31（四）下午（二）｜站名移到圖的右上角，每張都畫

使用者確認。

**起因**：站名畫在頁尾右側，頁尾超過一行就讓位；730 張舊圖只有 1 張真的有站名。
**動到哪些檔**：`scripts/chart/chartkit.py` 的 `render_static()`。站名改畫在標題上方的右側，8 級灰字。
外資週報傳進來的 `brand`（依報告內文數字重製）不等於 `BRAND`，照舊走頁尾。
**怎麼驗的**：730 張封存圖新舊各畫一次，逐像素比對。畫出站名 730、碰到其他文字 0、站名以外有變的 1 張（09-18 圖 4，舊位置的站名拿掉）。`chartkit_smoke.py` 9／9。
**看不到的**：量測用 Noto Sans CJK 跑在容器裡，Mac 的字型不同，第一期上線後要實看。
**怎麼倒回去**：刪掉 `if brand == BRAND` 那兩行，頁尾的條件改回 `if brand:`。

## 2026-12-31（四）下午｜靜態圖右下角的品牌字改名

使用者確認的全站統一命名：每日五圖 → 顯影 Exposure（市場圖表日報）。

**動到哪些檔**：`scripts/chart/chartkit.py` 的 `BRAND` 一行。沿革、內部說明與 `rebuild_index.py` 的索引 `title` 沒有動。
**影響**：下一期起的 PNG 用新名；已發布的圖不回頭重畫。外資週報的圖用自己的 `anchors.charts.brand`，不受影響。
**怎麼倒回去**：`BRAND` 改回「每日五圖 · Chart of the Day」。

## 2026-12-29（二）下午（二）｜網頁互動圖：軸標題不再被畫布切掉

同日上一筆量測時發現的既有問題，使用者接著要求修。

**起因**：ECharts 把縱軸標題置中放在軸線上方，標題一長，左右就超出畫布（例如「SPDR 黃金 ETF（美元）」）。
**它藏住的方式**：只少掉頭尾一兩個字，看起來像本來就那樣寫；PNG 正常。
**動到哪些檔**：`chart-of-the-day/index.html` 新增 `fitAxisNames()`（超出多少往內推多少，比畫布寬才縮字級）；`stackMarkLabels()` 在沒有註記的圖也檢查軸標題與圖例。資料、PNG、`chartkit.py` 都沒改。
**量測**（720 張互動圖，單位是圖數）：軸標題被切 390px 123 → 0、1280px 123 → 0；其他重疊沒有變多，其餘 597 張版面完全不變，網頁例外 0 筆。
**怎麼驗的**：同上一筆；另實看 08-05 圖 3、08-06 圖 1 與圖 2、12-25 圖 4。
**怎麼倒回去**：`~/outbox/chart/maint-2026-12-29/index.html.bak2`。
**當時已知的風險**：同上一筆，讀 ECharts 內部物件，升版要重測。
**上線**：使用者在終端機提交 `7ecfa22`，14:14 線上 `index.html` 與測過的檔逐位元組相同。

## 2026-12-29（二）下午｜網頁互動圖：註記與點名不再壓到圖例、軸標題、刻度

使用者在 `/maintain` 帶著原因與原型來，看過實測後確認的一項。

**起因**：12-29 圖 2 的點名互疊、圖 4 與圖 5 的註記壓到軸標題與圖例。
**它藏住的方式**：PNG 有避讓、網頁沒有，而每日輪次只看 PNG 預覽；`chart.option_matches_spec` 也只問 option 對不對，不問畫出來撞不撞。
12-16 的錯層只比對註記彼此，第一層碰到軸標題或圖例不算；圖例避讓又只在圖寬小於 560px 時啟動。

**動到哪些檔**
- `chart-of-the-day/index.html`：重寫 `stackMarkLabels()`（軸標題抬高、繪圖區下移，不分圖寬；最左最右的註記壓到刻度或超出畫布時改從線的內側起排），新增 `placePointLabels()`（散點點名換側，選位方式取自使用者原型）。只動顯示，`data/*.json`、PNG、`chartkit.py` 都沒改。

**量測**（容器內 Chromium＋ECharts 5.5.0，全部封存 720 張互動圖，現況 → 修正版，單位是圖數）
- 390px：註記碰軸標題 100 → 0、碰刻度 55 → 0、超出畫布 5 → 0、點名互疊 26 → 2。
- 1280px：註記碰圖例 127 → 0、碰軸標題 27 → 0、碰刻度 23 → 0、超出畫布 2 → 0、點名互疊 11 → 0。
- 重疊變多的圖 0 張，網頁例外 0 筆。

**怎麼驗的**：逐期載入、讀 ECharts 實際畫出的文字方框兩兩比對；`<script>` 過 `node --check`；12-29 圖 2、4、5 實看。
**怎麼倒回去**：`~/outbox/chart/maint-2026-12-29/index.html.bak`。
**當時已知的風險**：軸標題與圖例位置讀 ECharts 內部物件，升版要重測。09-15 圖 1、12-25 圖 4 在手機上點名仍略微相碰。
點名碰到軸標題或刻度的少數幾張未處理。另有 123 張圖的軸標題太長、被畫布切掉，是既有問題，這次沒動。
**上線**：使用者在終端機提交 `2f728c3`，14:07 線上 `index.html` 與測過的檔逐位元組相同；圖 2、4、5 在 Mac 的 Chrome 看過（電腦版寬度）。

## 2026-12-26（六）下午｜美股休市日的補列不再進快取

使用者在 `/maintain` 確認的一項。

**起因**：Tiingo 在 2026-12-25（休市）對十檔美股與 ETF 各補一列、收盤與 12-24 相同。當天那一輪靠人工剔除。
**它藏住的方式**：值沒錯、日期是平日、末日看起來更新，新鮮度檢查只會更綠。1 日變動印 +0.00% 還看得出怪，
**5 日變動少算一天就看不出來**（XLE 印 +4.06%，實際 +6.47%）。而且 `merge_write()` 是只長不縮的聯集，來源撤掉了快取也不會好。

**動到哪些檔**
- `kbcore/nyse.py`（新）：美股休市日，規則推算、無外部相依。
- `scripts/chart/fetch.py`：新增 `drop_us_closed()`（只認 Tiingo）；`tiingo()` 與 `merge_write()` 兩處都濾。後者是「只能長不能縮」的刻意例外，濾在比末日之前，否則隔天十檔會全部誤拋 `SeriesRegressed`。`--selftest-cache` 加案例 6。
- `chart/SOURCES.md`：新增一節。

**量測**：對 11 份快取（十檔加 SP500）共 31,114 筆試算，只會剔除那十筆 12-25。曆上開市而快取沒有的只有 2018-12-05、2025-01-09（國葬日）。
**怎麼驗的**：見同日維護對話的輸出 —— `py_compile`、`kbcore.report.selftest`、`fetch --selftest-cache`、`build_series --selftest`、`scan_moves --selftest`、`fetch_tw_price --selftest-offline`、`chart_verify` 2026-12-26；另拿真快取的複本跑 `merge_write()`。
**怎麼倒回去**：備份在 `~/outbox/chart/_work/_bak-2026-12-26/`；刪掉 `kbcore/nyse.py`。
**當時已知的風險**：臨時休市推不出來；NYSE 若新增假日要改 `nyse.py`。真快取要等下一次預抓（12-27 11:00）才會清，**在那之前掃描仍會印 +0.00%**。`chart.series_freshness` 的交易日計算仍只扣週末，這次沒有動。

## 2026-12-20（日）晚｜讀取預算、均線暖身、kbusage 不再永遠重試、子代理近似表另存

使用者在 `/maintain` 一次確認的五項（另兩項：刪檔許可已由同日下午那一筆做完；空輪次警示查證後不改——
12-19 那天 13:10 排程缺口檔記了 ❌、15:20 上線檢查也推播了，publish.log 的「空輪次」只是它自己看得到的範圍）。

### 1. 讀取預算（`skills/chart/SKILL.md` 步驟開頭、`prep_chart.py`、新增 `anchors_get.py`／`preview.py`）

**起因**：2026-12-20 在外接碟的實驗室（`/Volumes/Media/Projects/chart-lab`，12-19 的輸入凍結重播、`claude -p` 量用量）
拆了每一輪的寫快取。**最貴的不是必讀文件，是輪次自己去翻的東西**：整份 `anchors.json`、掃過去的日檔
（一份約 4 萬字元）、一次讀 15–21 張上游卡片全文、看原尺寸 PNG（一張約 2,200 token）。
其中三種會超過工具輸出上限、被轉存成檔案再讀一次。

**它藏住的方式**：用字元數排名會排錯。中文約一字一 token，JSON／程式約三到四字元一 token；
第一版（只換成中文摘要）字元少了 28%，寫快取一個 token 都沒少。要用每一次 API 呼叫的實際寫快取歸因才看得出來。

**動到哪些檔**
- `scripts/chart/prep_chart.py`：新增「近 7 期一覽」（slot／theme／kind／標題，軌道圖附 watch）；新增 `--cards 3,7,12` 精簡印多張卡（只有標題、本文、要點）。`--card N` 照舊。
- `scripts/chart/anchors_get.py`（新）：只取指定幾格、去掉 `*_source`／`*_note` 等說明鍵；`--list`、`--full`。
- `scripts/chart/preview.py`（新）：圖縮成 1000 寬再看；`--out` 必填、放資料 repo 外面（`~/outbox/chart/_work/_preview`）。
- `skills/chart/SKILL.md`：步驟開頭加〈讀取預算〉六條。卡片上限 12 張，**超過也不寫進 `about.run`**（實驗室四輪都超過 8 張、都寫進了 about.run，那一欄會上網站）。

**量測**（實驗室，Opus，同一份 12-19 輸入）：基準線 3 輪平均 $2.84、30 次來回、讀快取 2.52M、寫快取 208k；
套用後 2 輪平均 $2.37（−16.5%）、25.5 次（−15%）、1.80M（−29%）、169k（−19%），`chart_verify` 都 0 FAIL。
雜訊：基準線三輪標準差約 $0.29（10%），所以差距約兩個標準誤，**站得住但不是大勝**。
實驗室的固定成本比雲端輪次低（同樣來回次數，讀快取約只有正式的三分之一），**正式輪次的省幅要以次日起的執行報告驗收**。

**怎麼驗的**：`py_compile` 全過、`kbcore.report.selftest` 0 失敗、`build_series --selftest`、`fetch --selftest-cache`、
`fetch_tw_price --selftest-offline` 全過；prep 對 12-19 實跑、`--cards` 實跑、`anchors_get --list` 實跑；兩 repo 零 symlink。

**怎麼倒回去**：備份在 `/Volumes/Media/Projects/chart-lab/_bak-maint-1220/`（`prep_chart.py`、`SKILL.md`）；刪掉兩支新檔。

**當時已知的風險**：e2-a 那一輪五張全是手工序列，5σ QA 只看有 `series` 的圖，等於沒做 QA。可能是隨機，不一定是這一版造成的 —— 前幾期回報要看一眼。

### 2. 均線暖身（`scripts/chart/build_series.py`）

**起因**：`materialize()` 先截 `since` 再算，`ma:N` 又在歷史不足時回累積平均 —— 標「N 日均線」的線，開頭 N−1 點是假的。
2026-09-02 GLD `ma:200` 錯 123 點（最大 −1.9%）、2026-11-14 GLD `ma:50` 錯 6 點（+0.8%），登錄在 `chart/ERRATA.md`。
`vol`／`pct` 只是起點晚 N 點，值沒錯。

**動到哪些檔**：`_transform` 的 `ma:` 不足 N 點回 None；`materialize` 對窗口類轉換先用全歷史算、再截 `since`（`raw`／`rebase` 照舊先截，rebase 的基期就是 since）。`selftest` 加兩條回歸。
**怎麼倒回去**：`/Volumes/Media/Projects/chart-lab/_bak-maint-1220/build_series.py`。
**已知風險**：之後同一份 spec 畫出來的 ma 線會比舊期長出開頭那一段（以前是假的、現在是真的），跨期對照時不是同一條線。

### 3. `kbusage.sh` 不再永遠重試（`launchd/kbusage.sh`）

**起因**：「逐字稿不存在」那一支直接 `continue`，沒走失敗分支的 `STALE_DAYS` 判斷。09-26 那份寫了容器路徑的 sidecar
因此從 09-26 起每 10 分鐘重試、寫一行日誌、讓 kbusage exit 12，**重試了 85 天**。
**改法**：那一支也算年紀，超過 `STALE_DAYS` 就搬成 `.failed`。09-26 那份會在下一輪自己搬走。
**怎麼驗的**：在暫存 HOME 放一份 09-26（85 天）與一份今天的 sidecar 跑一次：前者搬成 `.failed`、後者留著，日誌兩行各對。
**怎麼倒回去**：`/Volumes/Media/Projects/chart-lab/_bak-maint-1220/kbusage.sh`。

### 4. 子代理近似表另存（新增 `tools/usage_approx.py`、`kbusage.sh` 每輪呼叫、`metrics/MEASURE.md`）

advisory 雲端輪次執行報告裡的近似表抄成 `metrics/usage_approx.csv`（12-12 起 9 列）。**不進 usage.csv**：
它量的不是同一個東西（2026-12-20 近似合計 1,645.6k，12-08 前子代理有效 token 中位數約 11,170k），接在同一條線上會畫出不存在的「省了 85%」。
內容沒變就不寫；失敗不改 kbusage 的 exit code。

### 5. `usage.csv` 已知異常列（`metrics/MEASURE.md`）

2026-12-19 chart `minutes=1295.7` 照實留著，登錄在 MEASURE〈已知異常列〉：多出的 21.5 小時是等刪檔許可，不是工作。
`scripts/chart/RUN-PROMPT.md`〈這一輪不做的事〉同步補「不刪檔、不請求刪檔許可」（與 SKILL 同一句）。
**雲端排程 prompt 本身這一次沒改** —— 輪次照 prompt 讀 kb-core 的 SKILL 正本，規則已在正本裡。

## 2026-12-20（日）｜publish 只推列到的圖檔，排程不再為刪舊圖停下來

**起因**：2026-12-19 11:30 那一輪 11:39 已畫好五張圖，但改題前的兩個舊圖檔
（`02-micron-down-6pct-after-earnings-soxq-flat.png／.svg`）還在 `charts/2026-12-19/`。
`staged_paths` 會 add 整個目錄，輪次只好請求刪檔許可，停到 12-20 09:08 才有人按，
晚 21.5 小時發布。12-19 21:17 的哨兵看到最新一期仍是 12-18（45 小時），exit 10 判紅。

**動到哪些檔**
- `systems/chart.py`：`staged_paths()` 改成只宣告 `charts[].files` 列到、而且存在的圖檔；一個都列不出時退回整個目錄。
- `skills/chart/SKILL.md`〈這一輪不做的事〉：加「不刪檔、不請求刪檔許可」。

**怎麼倒回去**：`cp ~/chart.py.bak-2026-12-20 ~/kb-core/systems/chart.py`，再刪掉 SKILL.md 那一條。

**當時已知的風險**：孤兒檔會留在本機 `charts/<date>/`，不會自己消失；它們沒進版控，也不擋 rebase。

## 2026-12-18（五）｜新鮮度不算「今天」、回執留歷史、publish.log 輪換、三條快取收回預抓

使用者要求「修正和優化都全做」。四件事，起因都是 12-18 維護盤點量到的。

### 1. 新鮮度：落後的交易日數不算今天（生效日 2026-12-19）

**起因**：2026-12-05 至 12-18 十四期，用到 FRED 日頻序列的平日 `chart.series_freshness`／
`manual_series_freshness` **期期 WARN**，只有週末不響；`scan_moves` 天天把 SP500／VIXCLS／DGS10／
BAMLH0A0HYM2 標 ⚠︎。08-30 那筆寫「假警報消失」——週末消失了，平日沒有。

**它藏住的方式**：08-30 驗收用的例子是週日（08-30 對末日 08-27 → 1 → PASS），**剛好是新尺唯一一定會轉綠的那種日子**。
平日的形狀是：輪次在台北 11:30 跑，`_weekdays_after` 把台北的今天也算進落後天數，而那一刻美股今天還沒開盤、
FRED 又慢一天 → 末日永遠是台北前兩天 → 2 → 剛好等於 `daily_warn_days`。每天響的 WARN 被讀成背景噪音，
執行報告每期抄一次「基準日已寫」。

**動到哪些檔**
- `checks/chart.py`：`_weekdays_after(last, now, include_now=True)` 加參數；`_freshness` 依
  `anchors.freshness.trading_days_exclude_today_from` 決定是否算今天（`manual_series_freshness` 呼叫同一份）。
  blind_to 加一條取捨（台北 13:30 後的維護回測對台股寬一天）。near_miss 改走新路徑（末日 08-28 週五、now 09-01 週二：舊尺 2、新尺 1）。
- `scripts/chart/prep_chart.py`：`_stale()` 同一個鍵、同一份實作；`scan_moves` 經它委外，不必另改。
- `chart/anchors.json`：`freshness.trading_days_exclude_today_from`（2026-12-19）與 `_source`。門檻數字不動。

**量測**：以 12-18 日檔改日期實算——12-18（生效前）WARN 照舊；12-21 對末日 12-16 仍 WARN（真的慢 2 天）；
`_stale` 在 12-21 對末日 12-17 不再警示、12-22 對末日 12-17 警示。

**怎麼倒回去**：刪掉 anchors 的 `trading_days_exclude_today_from` 即回舊尺（缺鍵＝9999-12-31＝含今天）。

**當時已知的風險**：硬失敗門檻也一起寬一天（5 個交易日不含今天）。規則只認日期不認市場。

### 2. 回執留歷史（`tools/publish.py`，三套共用）

**起因**：12-17 一場維護對話在 `chart-of-the-day` 留了未提交的 `index.html`，publish 連 15 輪
`exit 15 @ worktree-dirty`，16 分鐘後提交才自癒；最後一份回執 `exit 0 @ already-published`，
**跟一次順利的發布一模一樣**，當期 `about.run` 也沒寫，只有 publish.log 看得到。

**動到哪些檔**：`tools/publish.py` 新增 `_receipt_history()`，`write_receipt()` 把同一份草稿之前的回執摺成
`history`（同 exit／stage 合併，記 `n`、`first_at`、`last_at`、detail 前 160 字，最多 20 筆）。讀壞或不同草稿就不帶。
`skills/chart/SKILL.md` 第 8 步、`skills/maintain/chart/MAIN.md` 硬規矩（11:25–12:05 不留未提交改動）。

**怎麼驗的**：單元——三次 15、一次 14、一次 0 → `history` 兩筆（n=3、n=1）；壞掉的舊回執不帶 history。
端到端——暫存目錄另建 bare origin＋工作 repo（真 repo 未碰），草稿為 12-18 日檔、工作區弄髒 `index.html`：
兩輪 `exit 15`、清掉後 `exit 0 @ already-published`，回執帶 `history[{exit 15, n 2}]`，origin 有 `data/2026-12-18.json`。
回執的其他讀者（`usage_gaps`、`schedule_gaps`、`push_kbcore` 等）只讀既有鍵，多一個鍵不影響。

**怎麼倒回去**：`write_receipt()` 拿掉 `hist` 那三行。

### 3. publish.log 輪換

**起因**：五個 outbox 的 publish.log 8.7–10.1 MB，chart 那份 18.5 萬行，絕大多數是每 60 秒一行的空輪次。
**空輪次那一行刻意保留**——它是「publish 有被啟動」的證據；只輪換，不靜音。

**動到哪些檔**：`tools/publish.py` 的 `_rotate_log()`：`main()` 一開始，`<outbox>/publish.log` 超過 5 MB 就改名
`publish.log.1`（覆蓋舊的）。launchd 每次起行程才開 StandardOutPath，下一輪自動開新檔。輪換失敗吞掉，不擋發布。
`MAIN.md` 補「翻舊事件兩份都看」。

**怎麼驗的**：暫存目錄 5 MB+1 位元組 → 改名；小檔 → 不動。

**當時已知的風險**：podcast 的 `DIGEST-PROMPT.md` 寫 `grep '回執：' publish.log | tail -5`，輪換後的頭幾輪可能只剩新檔的幾行。

### 4. `2408.TW`、`2344.TW`、`STX` 收回 `prefetch.CORE`

**起因**：三條快取 12-07 起連 12 輪印在「沒有人在管」，末日 11-25／11-25／11-13；12-17、12-18 兩輪上游盤面焦點都是記憶體，
市場異動圖兩次因此沒做族群拆解。**需求證據**：封存命中 2408.TW 29 期、2344.TW 21 期、STX 13 期。

**驗收點**：2026-12-19 11:00 的預抓——落進 `failed` 就拿掉。

### 沒做的

- 圖型多樣性（近 14 期 grouped_bar 11 期）：維持「量測不是閘門」，不加硬規則（`anchors.diversity.source`：硬塞比重複更糟）。
- token 用量：雲端容器不保存逐字稿是平台面，沿用 12-14 的 `sidecar-notx`。

## 2026-12-14（一）｜雲端容器不再保存逐字稿：用量改記「只有時間」的列

**起因**：12-14 輪次收尾找不到主逐字稿，沒寫 sidecar 並推通知。實查容器：`/root/.claude/projects` 不存在、
全機沒有任何 `.jsonl`、`/tmp/claude-0/-home-claude/<sessionId>/` 只有 `scratchpad`，環境變數帶 `CLAUDE_CODE_TRANSCRIPT_LOCAL_GC=1`。
**不是逐字稿換了位置，是本機不再保存它**，所以 `MEASURE.md` 那套「搬回 Mac」做不了。
`usage.csv` 上 chart 與 advisory 都停在 12-08（broker-research 停在 12-06）。

**它藏住的方式**：輪次找不到逐字稿 → 不寫 sidecar；`kbusage` 沒有 sidecar ＝空輪次，**刻意不寫日誌**；
`usage_scan` 只看 Mac 上的 Cowork 逐字稿。三個執行者各自都「沒事」，於是 12-09 至 12-13 五列安靜地不存在，
直到 12-14 那一輪在報告裡寫出來。

**動到哪些檔**
- `launchd/kbusage.sh`：sidecar 的 `transcript` 為字面值 `unavailable` 時只記時間 ——
  `started_at`／`ended_at`／`minutes` 照 since／until，token 九欄留空，`bounded=sidecar-notx`，`transcript` 欄 `unavailable`。
  此時 `until` 必填，沒給搬成 `.bad`。其餘路徑未動。plist 直接呼叫 repo 內這支，不必重裝。
- `metrics/MEASURE.md`：新增〈輪次跑在雲端容器時：2026-12-09 起沒有逐字稿可搬〉一節（舊的 09-28 那節標「前提不成立」但保留，
  平台若恢復寫本機會自動走回去）；必填說明補 `unavailable`；`bounded` 出處表加 `sidecar-notx`。
- `skills/chart/SKILL.md` 第 9 步、`scripts/chart/RUN-PROMPT.md` 用量段、雲端排程「Chart daily 1130」prompt：找不到逐字稿就寫 `unavailable`，不要不寫。

**量測**：12-14 那一列由這條路寫入（since 11:32:15、until 11:39:46，7.5 分）。12-09 至 12-13 沒有 sidecar、也沒有逐字稿，**補不回**，缺口照實留著。

**怎麼驗的**：`bash -n`；以 `KBUSAGE_HOME`／`KBUSAGE_KB`／`KBUSAGE_PY` 指到暫存目錄跑真腳本三種情形 ——
`unavailable`＋until 寫出 15 欄的列、`csv.DictReader` 讀得開、`usage_gaps.has_row` 回 True；`unavailable` 無 until 搬成 `.bad`（exit 12）；
同一份 sidecar 重跑不長第二列（冪等）。`usage.csv` 的其他讀者（`usage_gaps`／`usage_scan`／`drift_check`）只看列在不在，沒有把 token 欄轉數字的地方。

**怎麼倒回去**：`kbusage.sh` 刪掉 `if [ "$TRANSCRIPT" = "unavailable" ]` 那一整塊；已寫入的 `sidecar-notx` 列可留（它們只是有時間沒 token）。

**當時已知的風險**：token 稽核從 12-09 起對雲端輪次沒有數字，`sidecar-notx` 的列不能拿來比用量。
**advisory、broker-research 等其他雲端排程也同樣受影響**，這一輪只改了共用的 `kbusage.sh`／`MEASURE.md` 與 chart 自己的流程；
其他各套的 run skill／排程 prompt 要各自補一句「找不到就寫 unavailable」，否則它們仍會不寫 sidecar。
（同日稍後補上：advisory 的 `skills/advisory/SKILL.md`、research 的 `RUN-PROMPT.md` 與「Broker weekly 2300」排程，見各自的 CHANGELOG。podcast／bubble／convergence／houseview 走 commit 或掃描，未動。）

## 2026-11-25（三）｜push 成功不等於上線、晚 7–12 小時的哨兵、畫成散點就不被量的落後

**起因**：使用者回報「網站今天沒有更新」。回執 exit 0、commit `8c63672` 已在 origin，
而 Pages 的 `deploy.yml` 在 `actions/deploy-pages@v4` 那一步回「No artifacts named "github-pages" were found」
（上傳那一步成功）。同一次執行按 Re-run 兩次都同樣失敗；**另開一次 workflow_dispatch 三十秒就上線**。
回頭查：11-24 同一個錯誤，重跑到第 4 次才過、網站晚約三小時（14:31 才上線）；11-07 也失敗過一次。
**兩天都是使用者自己發現的** —— 回執、看門狗、哨兵都沒出聲。

**動到哪些檔**
- `chart-of-the-day/.github/workflows/deploy.yml`（**待使用者推送**，提案檔在 `~/outbox/chart/maint-2026-11-25/deploy.yml`）：
  `upload-pages-artifact` v3→v5、`deploy-pages` v4→v5；新增 `retry` job（deploy 失敗時用 GITHUB_TOKEN 另開一次
  workflow_dispatch，最多兩次，仍失敗開 issue）；permissions 加 `actions: write`、`issues: write`；dispatch 加 `retry` input。
  **沒有直接改工作樹**：`publish.py` 遇到 data 以外的未提交變更會回 exit 15（worktree-dirty），改了不推等於擋住明天的發布。
- `skills/chart/SKILL.md`：第 8 步加「exit 0 之後八分鐘內確認線上 `days[0].date` 是今天，不是就 PushNotification」；
  第 3 步加手工序列的圖要寫 `provenance.series_ids`。
- `scripts/chart/RUN-PROMPT.md` ＋ 雲端排程「Chart daily 1130」（`trig_019WXtHMHaAZxNvwy8hJTQ2j`）prompt 整份取代
  （`update_trigger` 回「prompt re-signed by Mac mini」，已生效）。
- `checks/chart.py`：新增 `chart.manual_series_freshness`；`series_freshness` 的 blind_to 撤回
  「scatter／heatmap 沒有日期軸，這條看不到它們」那一條（那是「還沒修」不是「驗不到」）。
- `systems/chart.py`：`build()` 加 `manual_series`（`manual_series_dates()` 讀 `data/series/` 的日期欄）。
- `kbcore/series.py`：新增 `cache_filename()`（快取檔名轉換的唯一實作，從 `fetch.cache_path()` 搬來）與 `read_cache_dates()`；
  `scripts/chart/fetch.py` 的 `cache_path()` 改呼叫它。
- `chart/anchors.json`：`freshness.manual_series_from` = 2026-11-26 與 `manual_series_source`。
- `tools/dispatch_sentinel.py`、`launchd/com.kenny.kbsentinel.chart.plist`（新，**待使用者安裝與建權杖**）；
  `kbcore/env.py` 的 `REQUIRED_BY_LABEL` 先登記 `com.kenny.kbsentinel.chart: []`（裝之前先登記）。
- `skills/maintain/chart/MAIN.md`：守望鏈那一段改寫（哨兵實際時刻、dispatch、push≠上線）。
- **同日改案（使用者選定）**：Mac 端 dispatch 需要使用者自建 GitHub 權杖，改用**不需要權杖**的雲端排程
  「Chart 上線檢查 1520」（`trig_01HhC8Ko45RTmYTLK5V65BjR`，台北每天 15:20，只讀 Pages 的 `data/index.json`，
  `days[0].date` 不是今天才推通知到手機）。`tools/dispatch_sentinel.py` 與 plist 保留在版控、**沒有安裝**；
  `REQUIRED_BY_LABEL` 的登記也留著（登記了沒安裝不會紅）。GitHub 自己的哨兵照舊當備援。
  實測：雲端容器 `curl` Pages 索引可以讀到（11-25 回 `2026-11-25`、`11/25 11:40`）。

**量測**
- 部署：`deploy.yml` 近 25 次 —— 11-07 失敗 1 次、11-24 attempt 4 才成功（03:39Z→06:31Z）、11-25 attempt 1–3 失敗、
  workflow_dispatch（run 45542865401）成功。githubstatus 當時全綠。
- 哨兵：`sentinel.yml` 排程 `20 7 * * *`，2026-11-11 至 11-24 十四次的建立時刻 14:12Z–19:16Z（晚 6h52m–11h56m）。
- 手工序列：近 14 期每期 1–3 張圖沒有 `series`；11-25 那期 slot 4（scatter）用的 SP500 與 BAMLH0A0HYM2 末日 11-23。

**怎麼驗的**
- `py_compile`（tools／checks／systems／kbcore／scripts/chart）全過；檢查自檢 0 失敗（新檢查的 fixture／near_miss 夾在
  6 個交易日 vs 1 個交易日兩側）；`build_series --selftest`、`fetch --selftest-cache`、`fetch_tw_price --selftest-offline` 全過；
  `fetch.cache_path` 對 `^TWII`、`GLD`、`CL=F`、`2330.TW` 的檔名與改前相同。
- 新檢查實測（暫存複本，日期改成 11-26）：不寫 series_ids → FAIL 指名三張；寫了 → WARN 指名 SP500／BAMLH0A0HYM2 落後 2 個交易日
  （與同期 slot 3 的 WARN 同一把尺）；寫了一個不存在的代號 → FAIL 指名。11-25 與 11-24 封存回 SKIPPED（生效日之前）。
- `chart_verify` 11-25：17 PASS · 3 WARN · 0 FAIL · 1 SKIPPED（新的那條）。
- `deploy.yml` 提案以 PyYAML 解析得到 `deploy`、`retry` 兩個 job；**v5 與 retry 還沒在 GitHub 上跑過**，推上去那一次 push 就是第一次實跑。
- 線上確認那段迴圈在 device_bash 實跑過一次（11-25 回 `2026-11-25`）。

**怎麼倒回去**
- 改前版本在 Mac 的 device_bash 家目錄 `~/*.bak.20261125`（`systems_chart.py.bak.20261125` 是 systems 那份；
  **checks/chart.py 的改前版本沒有留到**（備份時兩份同名互蓋），撤回方式是刪掉 `# ── 8b.` 那一整段與
  `series_freshness` blind_to 裡標 2026-11-25 的三行、把原句「只看 timeseries 的 `series`——scatter 的 pts、
  heatmap 的 matrix 沒有日期軸，這條看不到它們」放回去）。
- `deploy.yml` 原檔在 `~/outbox/chart/maint-2026-11-25/deploy.yml.orig`。
- 排程 prompt 的舊文就是 `~/RUN-PROMPT.md.bak.20261125`，用 `update_trigger` 整份貼回。
- launchd：`launchctl bootout gui/$(id -u)/com.kenny.kbsentinel.chart` 後刪 plist。

**當時已知的風險**
- `deploy-pages@v5`／`upload-pages-artifact@v5` 是不是真的修好那個錯誤**沒有證據**，只知道 v4 連兩天壞、另開一次就好；
  `retry` job 才是保證。v5 的 upload 預設排除 dotfile，`_site/` 裡目前沒有。
- `retry` 另開的執行會因 `concurrency.cancel-in-progress` 把正在收尾的那一次標成 cancelled —— 那是預期的。
- 內容守衛（`verify_site_index`）擋下時也會重開兩次才開 issue（多花兩次執行，出口仍對）。
- `manual_series_freshness` 量的是「那幾條序列現在多新」，**不是圖裡最後一格是哪天**；series_ids 漏列的那一條不會被量（blind_to 已寫）。
- 哨兵 dispatch 與晚到的排程各跑一次，紅的那天可能出現兩則 issue／留言。
- **撤回一個錯的判斷**：同一場維護一度報「美股 ETF 快取的除權息口徑混用」——實際上 `prefetch` 每天
  `use_cache=False` 全量重抓 `adjClose`，各檔「長小數」截止日（MU 10-13、XBI 06-18、FXI 06-12、GLD 無）各自對應最近一次除息，
  口徑一致。**一個看起來整齊的截止日（四檔都是 09-18）會讓人以為是同一次增量的斷點**，換幾檔看就知道不是。
- 11-25 那期 `about.run` 寫「FEZ 11/24 收盤與 11/23 逐位相同，疑來源未更新」——**那一句過度推論**：快取顯示這類 ETF 一年本來就有
  1–6 次逐位相同的收盤，而 `merge_write` 同日以新取到的為準、來源若修正會自己覆蓋。封存不改寫，記在這裡。

## 2026-11-11（三）｜同一個發布兩把尺、一個按位置數的月增、一條沒人有權處置的待辦

**動到哪些檔**
- `chart/anchors.json`：`freshness.weekly_release_series` 加 `DCOILWTICO`（附序列頁實測與帳），
  `weekly_release_series_from` 加 `"DCOILWTICO": "2026-11-11"`。程式沒動 —— 兩個讀者（`checks/chart.py` 的 `_freshness`、
  `prep_chart._stale`）本來就讀這兩格。
- `scripts/chart/build_series.py`：`_transform` 的 `pct:N` 遇到月頻序列改按日曆回推 N 個月（缺月的下一期回 None），
  日頻照舊按位置；`selftest()` 加兩個案例（月頻跨 2025-10 缺口、日頻照舊）；模組說明的文法表同步。
- `scripts/chart/prefetch.py`：`CORE` 加 `2382.TW`（附需求證據與驗收點）。
- `skills/chart/SKILL.md`：第 3 步週頻那一段加一句 WTI。

**量測**
- WTI：FRED 序列頁 `Updated: November 4, 2026, 12:18 PM CST`、`Next Release Date: November 12, 2026`、release「Spot Prices」——
  與已登錄週頻的 `DCOILBRENTEU` 同一個 release。`_prefetch_history.jsonl` 近 30 輪兩條末日每次同日同步跳動
  （10-06→10-14→10-20→10-27→11-03）。改前它在 11-03、11-04、11-10、11-11 四輪被判硬失敗；改後 11-11 的 prep 為「0 條硬失敗」。
- pct：`CPIAUCSL` 實跑，改後 2025-11 回 None、2026-10 為 0.35（與 11-11 cpi-release 手算一致）；改前 2025-11 會印成 0.25 左右的「月增」
  （實為 2025-09→11 兩個月）。封存裡用過 `pct:` 的 4 期（09-12、10-15、10-16、10-24）全是日頻，結果不變。
- 2382.TW：`_prefetch_history.jsonl` 的 `last` 自 2026-10-23 起為空（快取末日 10-21），prep「沒有人在管」那一段連印約 20 輪。

**怎麼驗的**
- `py_compile` 全過；檢查自檢 0 失敗；`build_series --selftest`、`fetch --selftest-cache`、`fetch_tw_price --selftest-offline` 全過。
- `chart_verify` 2026-11-11：18 PASS · 2 WARN · 0 FAIL（同改前）。回測 11-05、11-01、10-15、09-12、10-24：各 1 FAIL 皆為
  `series_freshness`（回測時 `now` 取當下，MAIN 已記的形狀），`option_matches_spec` 對用過 `pct:` 的 10-15、10-24 照舊 PASS。
- `prefetch --list` 含 2382.TW；99 份日檔全可 `json.load`；兩個 repo 零 symlink。

**怎麼倒回去**
- 三個檔的改前版本在 Mac 的 device_bash 家目錄 `~/*.bak.20261111`（sandbox 外、不進版控）；或照本段逐項反向編輯。
- 只倒 WTI：刪 anchors 那兩格的 `DCOILWTICO`。

**當時已知的風險**
- WTI 改用週頻的尺之後，**若 EIA 真的漏發一週**，要到落後 3 期才硬失敗 —— 與布蘭特同一個代價，換掉的是每週三四天的假警報。
- 2382.TW 加進 CORE 當下沒有實測抓取（排程外不連證交所）；驗收點是 2026-11-12 11:00 的預抓。
- 月頻 `pct:` 的新路徑目前沒有任何封存用過，第一次實用時仍要對一次手算。

**它藏住的方式**
- WTI：2026-09-17 加進 CORE 時註解寫「FRED，日頻」，而布蘭特三天前才因為**同一個 release** 改成週頻。兩條並排在同一張帳上、
  末日每次一起跳，但 prep 每次把 WTI 印成「新的」硬失敗（中間恢復過一兩天，連續計數歸零）——
  **每週固定響、又每次都被標成新的**，執行報告連寫三期「看明天是否恢復」，11-07 的油價題材因此沒選。
- pct：yoy 在 2026-08-09 就修成按日曆，而 2026-09-04 加 `pct:` 時抄的是日頻的寫法；selftest 用的月份序列剛好沒有缺口，所以照樣全綠。
- 2382.TW：prep 把它列在「要嘛加進 CORE、要嘛刪掉、要嘛登錄」，而執行輪次三件都無權做，只能抄進報告。

## 2026-10-17（六）｜熱力圖標籤錯開半格、一條登錄過的失效序列每天仍在響

**動到哪些檔**
- `scripts/chart/chartkit.py`：`_fit_ticks` 加 `offset`，`_draw_heatmap` 改傳 `offset=.5`、拿掉被覆蓋的 `set_xticks`。
- `scripts/chart/prep_chart.py`：新增 `_known_failure()`；`_failure_streaks` 與「握手失敗」那一行把
  「`dead_series` 登錄過、失敗訊息含 `failure_match`」的序列收成一行；`--selftest-offline` 加四個案例。
- `chart/anchors.json`：`dead_series.^TWOII` 加 `failure_match`（「握手客戶端回空表」）與 `failure_shape_history`。
- `skills/chart/SKILL.md`：地形表改成雲端容器、第 1 步加 dead_series 例外、第 7 步加 `device_bash` E2BIG 提醒。
- `skills/maintain/chart/MAIN.md`／`MODIFY.md`／`FILES.md`：排程改指雲端排程（`list_triggers`／`update_trigger`）。
- `chart-of-the-day/charts/`：12 期封存的熱力圖 PNG／SVG 重繪（09-14、09-16、09-19、09-22、09-26、10-03、10-04、
  10-05、10-06、10-08、10-10、10-14）＋當期 10-17。只重繪 `kind == heatmap` 那一張，日檔一個位元都沒動。

**量測**
- 熱力圖：`_fit_ticks` 無條件 `set_xticks(range(n))`，蓋掉 `_draw_heatmap` 的 `i + .5`。每個欄標籤落在格子左邊界、
  最後一欄右半格沒有標籤。封存裡 15 張熱力圖，08-22 之後的 13 張受影響（08-13、08-15 未查、未動）。互動軌不受影響。
- `^TWOII`：`_prefetch_history.jsonl` 顯示它 2026-09-16 起每輪都在 `failed`，到 10-17 連續 32 輪；
  `dead_series` 那一格寫的仍是 09-04 登錄時的形狀（「取得到、末日停在 07-17」）。

**它當初藏住的方式**
- 熱力圖：數字與配色都對、圖看起來完整，`chart_verify` 不看刻度位置。**看起來完整的錯，比缺一塊更難發現**
  —— 跟 `_fit_ticks` 自己要防的「糊成一團」同一類，而且就是它造成的。
- `^TWOII`：`dead_series` 只接進了 `_stale()`/`_dead()`，沒接進 `_failure_streaks()`。登錄表說「不必每輪重寫」，
  計數器說「已達門檻，具名寫一句」，兩邊都對、互相不知道。結果是 32 期 `about.run` 各多一句同樣的話
  （2026-09-13 從 `failed` 搬走哨兵時記過的同一個形狀）。
- 附帶更正：10-16、10-17 兩期 `about.run` 寫「連續 N 輪（為下界）」，但 prep 當天並沒有印「下界」——
  帳從 09-01 起、連續從 09-16 起，那兩個數字是答案不是下界。已發布，不改寫，記在這裡。

**怎麼驗的**
- 重繪 10-17、10-03 兩張熱力圖並實際看圖：標籤落在格心。
- `prep_chart.py --selftest-offline` 全過（含新的四案：相符收合、相符不逐條列、沒登錄仍逐條、形狀變了要響）；
  實跑 prep：`^TWOII` 收成一行，「握手失敗」那一行不再出現。
- MODIFY.md 驗證清單（見本次維護報告）。

**怎麼倒回去**
- 拿掉 `dead_series.^TWOII.failure_match` 即恢復逐條報（程式不必動）。`chartkit` 倒回只要把 `offset=.5` 拿掉。
- 封存 PNG：用舊 `chartkit` 再跑一次同樣的重繪即可；或不推送工作樹裡的這些檔（見下）。

**當時已知的風險**
- **重繪的封存 PNG 只在 `chart-of-the-day` 的工作樹裡**：`rebuild_option.py` 與 publish 都不會把它們帶上遠端，
  要另外處理推送（本次維護沒跑 git）。在那之前網站與 House View 拿到的仍是舊圖。
- `failure_match` 是子字串比對：錯誤訊息改了措辭也會被當成「形狀變了」而重新響 —— 那是偏嚴的一側，刻意的。

## 2026-09-28（一）｜四個「每天都有人繞過去、所以沒有人修」的地方

維護對話，接在當天 11:30 那一輪（exit 0，commit `053336b`）之後。四項都不是當天才壞的，
共同點是**每一輪都靠執行者當場繞過，繞得過就不算問題**。

### 1. 日檔只由 publish 寫：`render_day`／`build_series`／`chart_verify` 加 `--doc`

- **動到哪些檔**：`scripts/chart/render_day.py`（`main(day, doc_path)` 與 CLI 的 `--doc`）、
  `scripts/chart/build_series.py`（`run(..., doc_path)`、`--doc`）、`tools/chart_verify.py`（`--doc`）、
  `skills/chart/SKILL.md` 第 6、7 步、`scripts/chart/RUN-PROMPT.md` 的 exit 11 段。
- **量測**：回執 `already-published-prewritten` 09-23 起**連六期**（09-23 至 09-28），
  成因是 `render_day` 只認 `data/<日>.json`，每一輪都得先寫日檔；08-29 的 exit 11 假警報同一個根因。
- **怎麼驗的**：在 `$HOME` 的暫存 repo（複製 `data/`，拿掉 09-28 日檔）以 09-28 的內容重建工作檔
  （拿掉 option／files／qa_flags／實體化序列），跑 `build_series --doc` → `render_day --doc` → `chart_verify --doc`：
  兩支 exit 0、暫存 repo **沒有長出** `data/2026-09-28.json`、`chart_verify` 19 PASS · 1 WARN · 0 FAIL（與已發布那期相同）、
  產出的工作檔除 `rendered_at` 外**與已發布的日檔完全相等**。
- **怎麼倒回去**：不帶 `--doc` 行為與舊版逐字相同；SKILL 第 6 步那段拿掉即可。
- **已知的風險**：工作檔放 `~/outbox/chart/_work/`，靠的是 publish **非遞迴**掃 `*.draft.json`
  （`tools/publish.py` 的 `outbox.glob`）。哪天改成遞迴，寫到一半的工作檔會被撿走。
  **下一輪要驗**：回執的 `stage` 應回到 `pushed`。

### 2. 握手路線丟掉「今天」那一列（盤中價）

- **動到哪些檔**：`scripts/chart/fetch.py`（新 `drop_unclosed()`，`yahoo_handshake()` 呼叫；`--selftest-cache` 多一條回歸）、
  `chart/SOURCES.md`（新一節）。
- **量測**：09-28 11:03 預抓後 `^KS11`、`005930.KS`、`8035.T`、`6857.T` 都帶一筆 09-28 的盤中列
  （`^KS11` 6,908.5、韓國 9/24–26 休市後開盤中）。那一輪刻意避開韓國題材才沒有畫進去。
- **怎麼驗的**：`fetch.py --selftest-cache` 全過（含新的 drop_unclosed 那條）。
  **沒有實跑握手路線**：維護端的 VM 沒有 yfinance，實測要等 09-29 11:00 的預抓 ——
  看 `_prefetch_status.json` 那四條是否仍 `ok`、末日是否為 09-28（不是 09-29）。
- **怎麼倒回去**：`yahoo_handshake()` 裡拿掉 `keep = drop_unclosed(keep)` 一行。
- **已知的風險**：09-28 當天若手動重跑預抓，四條會因來源末日早於快取末日撞 `SeriesRegressed`（快取不縮短，只是那一輪判不可信）；
  09-29 起自然消失。台北傍晚重抓會把已收盤的日韓當天也丟掉 —— 刻意取保守側。

### 3. 雲端容器執行時的用量量測

- **動到哪些檔**：`metrics/MEASURE.md`（新一節〈輪次跑在雲端容器時〉）、`skills/chart/SKILL.md` 第 9 步、`RUN-PROMPT.md` 用量段。
- **量測**：09-26 的 sidecar 把 `transcript` 寫成容器路徑，四欄齊全所以沒被搬成 `.bad`，**只是永遠撿不走**，
  `usage.csv` 缺 09-26 那一列、檔案仍躺在 `outbox/chart/`。09-27、09-28 靠臨時做法（快照 commit 到 `_transcripts/`）
  都長出 `bounded=sidecar` 的列 —— 做法有效，只是不在任何文件裡。
- **怎麼驗的**：09-28 那一列實際進帳（5.7 分、`sidecar`、`8a8435d8-….jsonl`）。
- **怎麼倒回去**：刪那一節。**已知的風險**：09-26 那一列補不回來（容器已回收）。

### 4. 路徑、`CHART_REPO` 與副本漂移

- **動到哪些檔**：`skills/chart/SKILL.md`（新〈路徑與環境〉、第 2 步指令帶 `CHART_REPO`、「砍什麼」定義補齊）、
  `scripts/chart/RUN-PROMPT.md`（第 0 步工具名、「砍什麼」對齊正本）、`skills/maintain/chart/MAIN.md`（連線工具名）。
- **量測**：`scan_moves` 不帶 `CHART_REPO` 直接 exit —— 09-20、09-21 兩份報告列為待修、09-28 又撞一次；
  雲端容器裡 `~/kb-core` 不存在（在 `~/mnt/`）；第 0 步寫的 `mcp__cowork__request_cowork_directory` 在雲端容器不存在；
  RUN-PROMPT 的砍序（reading 在前、「重製圖改為並列摘要」）與 SKILL 正本（slot 3 換輕圖型在前）不同，定義清單兩邊各少一項。
- **怎麼驗的**：逐字對過兩份；以 SKILL 為準（MODIFY.md：正本先改、副本整份貼過去），定義取聯集。
- **排程 prompt 已整份取代**（排程「Chart daily 1130」，2026-09-28 16:04 UTC 更新，Mac 桌面版已重新簽署），
  內容與新的 `RUN-PROMPT.md` 逐字相同。
- **已知的風險**：`maintain` 技能裡的 `chart/MAIN.md` 是副本，要重新打包安裝才會跟上正本。

## 2026-09-17（四）｜五個修正，其中一個是把當天自己寫錯的診斷收回來

當天 11:30 的執行輪次收工後接維護。**五項改動，動機全部來自當期執行報告** ——
而其中第一項，是那份報告自己判錯的。

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `tools/usage_scan.py` | `index_transcripts()` 的 glob：`local_*` → `*` |
| `tools/usage_report.py` | `pick_transcript()` 錯誤訊息裡那行 `BASE=$(ls -dt …)` 同上，並標訂正 |
| `scripts/chart/prep_chart.py` | 新增 `_uncovered()` 與它在預抓段的輸出；`selftest_offline()` 加四案例 |
| `scripts/chart/prefetch.py` | `CORE` 加 `T10YIE`（帶驗收點） |
| `chart/SOURCES.md` | 新節「同一個商品，兩個報價」 |
| `chart/anchors.json` | `kinds.scatter.optional` 加 `pts_labels`，附 `_pts_labels` 說明 |
| `scripts/chart/chartkit.py` | `Chart.pts_labels`；`render_static` 與 `echarts_option` **兩軌同步** |
| `scripts/chart/render_day.py` | `to_chart()` 的欄位自動帶清單加 `pts_labels` |
| `tools/chartkit_smoke.py` | 新增 `pts_labels` 雙軌斷言，通過也印一列 |
| `skills/chart/SKILL.md` | 第 9 步的逐字稿找法改成只指路；第 1 步補「沒抓的序列」那一段 |

### 一、用量：**壞的是掃描主線，不是「找不到逐字稿」**

當期報告第十節寫著「這一輪沒有量到用量」，並把根因歸給
「`MEASURE.md` 的 `Glob` 樣式與現行目錄佈局不符」與「輪次無法得知自己的完整 uuid」。
**兩條都是錯的。** 逐字稿一直掛在沙箱裡：
`/sessions/<session>/mnt/.claude/projects/session/<uuid>.jsonl`，一個 `find` 就列得出來。

那一輪試了 `Glob`（邊界只到 `outputs`）與 `list_sessions`（不含自己），
兩條都撞牆，**然後把「我找不到」當成了「它不存在」** ——
這個形狀在這份 CHANGELOG 裡記過好幾次，而它在同一份報告的第九節還引用過其中一次。
sidecar 已於同日補寫（`~/outbox/chart/2026-09-17.usage.json`，`bounded` 會是 `sidecar`），
報告第十節加了更正框、第十一節第 3 點加了刪節線與撤回理由，**原文照留**。

**但同一天真的找到一個壞掉的東西，而它比 sidecar 嚴重**：
`tools/usage_scan.py` 的 `index_transcripts()` glob 寫死 `local_*/.claude` ——
而 Cowork 的 session 目錄格式在 09-15 至 09-17 之間換成了 8 碼短前綴。
**掃描是七套系統共用的用量主線**，對新格式的 session 一份都掃不到，
**回傳空 hits，而空 hits 與「那天沒跑」在輸出上一模一樣。**

量測（`metrics/usage.csv`，改動前）：chart 最後一列停在 **2026-09-15**，
09-16 那輪有回執、有日檔、有 `window.to`，今天 12:00 的 `kbscan` 照樣沒補；
podcast 09-15 同缺。advisory 09-16 有列，因為那一場還是舊格式。
**所以它不是「還沒跑到」，是跑了而且掃不到。**

改成 `*` 而不是再列一個 `[0-9a-f]{8}` 的樣式：那一層底下只有 session 目錄，
真正把候選收斂掉的是後面的 `.claude/projects/*/*.jsonl`。
**用格式去猜目錄名，就是在賭下一次改名 —— 而這已經賭輸一次了。**

**同一個寫死當時存在於三個地方**（`usage_scan`、`usage_report` 的錯誤訊息、
`MEASURE.md` 的找法），所以 sidecar 與掃描**在同一天一起斷**。
`MEASURE.md` 那一份當天稍早已由另一場維護對話改好（並且把正確的沙箱路徑寫了進去）；
本輪補的是另外兩處，以及 `skills/chart/SKILL.md` 第 9 步那份抄過去的副本 ——
**改成只指路、不抄步驟**。這正是 `MEASURE.md` 開頭那段警告的形狀，
只是這次過期的不是一段話，是一個 glob 樣式。

**倒回去**：三處各自還原成 `local_*` 即可，無資料遷移。

### 二、`prep_chart._uncovered()`：「沒被試過」比「試了失敗」更安靜

當期的當日主圖原訂是「把 5% 的十年期拆成實質利率＋通膨預期」，
選完題、寫到一半才發現 `T10YIE` 末日是 **2026-08-12**、落後 24 個交易日。
**它不在 `failed`、不在 `skipped`、不在「不能用」那一段，一個字都沒印出來** ——
因為它根本不在涵蓋清單裡（不在 `CORE`，也掉出了近 14 天的窗口）。

量測：`data/series/` 有 **79** 個 `.csv`，而涵蓋清單 **52** 條，
差額 **27** 條在磁碟上跟新鮮的那些完全一樣 —— 一樣有檔案、一樣 `tail` 得出數字、
一樣讀得進 `build_series`。

這與 `anchors.prefetch.failure_streak_source` 是同一形狀的反面：
那一條問「這件事失敗多久了」，**這一條問「這件事根本沒被試過」**。

**判準兩邊都用正規 id**（涵蓋側取狀態檔的 `series`／`failed`／`skipped`／`canary`，
快取側取每個 `.csv` 第一行 `# <id> | <route> | fetched <date>` 的 id）。
**刻意不由檔名反推 id**：`fetch.cache_path()` 的 `^`→`_`、`=`→`-` 是有損的，
而那支自己就寫著「這種轉換寫錯不會報錯，只會安靜地寫到另一個檔」。

排序用末日由新到舊 —— 最像還能用的排最前面（`8069.TWO` 末日 09-01 比 `GDP` 的 04-01 危險）。
**量測不是閘門**：不擋產出、不要求寫 `about.run`；真要用到哪一條，
新鮮度仍由 `chart.series_freshness` 判。

回歸四案例（`selftest_offline`），各對應一種「應該算有涵蓋」的來源，
**其中 `canary` 是最容易漏的**：`^GSPC` 依設計每天紅，而它 2026-09-13 起就不在 `failed` 裡，
只比 `series`／`failed`／`skipped` 會把它天天列進來 ——
**一份天天有假陽性的清單，跟一份不存在的清單在輸出上長得一模一樣。**
案例裡另有兩條檔名帶 `^`／`=` 的，盯的正是「有沒有人又去反推檔名」。

**倒回去**：拿掉 `_uncovered()` 的定義與那一行呼叫，純新增、無狀態。

### 三、`T10YIE` 進 `CORE`

上一條讓這種序列現形，這一條讓它不會變舊。與 `DGS10` 同源（FRED，日頻），風險低。
**驗收點是 2026-09-18 11:00 的第一次預抓**：落進 `failed` 就拿掉，
照 2026-09-13 那四條新增的同一條規矩 —— 不要留著讓它每天貢獻一條假的失敗。

### 四、布蘭特：同一個商品，兩個報價

| 口徑 | 資料日 | 值 |
|---|---|---|
| FRED 歐洲布蘭特**現貨**（`DCOILBRENTEU`，我們的序列） | 09-15 | **130.80** |
| CME 布蘭特 11 月**期貨**官方結算（上游卡 76） | 09-16 | **108.75** |
| NYT 行文「布蘭特約 …」（上游卡 99） | 09-16 | **約 107** |

**差 22%，而這不是正常基差**（同一批卡自己寫著近月價差只有 5.08 美元）。

**我們的序列沒有壞，這一點先講清楚**，否則下一個人會去「修」一條沒壞的快取：
2015 年至今連續、2025 同期在 67 上下、今年 7/2 低點 68.53 一路走到 130.80，
沒有跳點、沒有量級斷層。而且變動幅度與媒體**對得上**：
自 8/26 低點 87.77 起算 **+49.03%**，NYT 同日寫「較戰前高 **50%**」。
**只有水準對不上。**

所以處置是**限制引用方式**，不是換來源、也不是改資料：
釐清前，布蘭特相關的圖只用變動幅度，`note` 寫明口徑，
非提水準不可就兩個都寫（`BRIEF.md` 第五節本來就這樣要求）。
當期的軌道圖已經這樣做了 —— 而這一節存在的理由是**那件事不該靠每輪自己記得**。

**它藏住的方式**：兩邊各自都合理，而沒有任何一輪會同時看到兩個數字 ——
執行輪次只讀快取，上游的卡只寫期貨結算。同
`anchors.size.measure_corrected` 的形狀，只是這次兩側是我們的資料與我們的題材來源。

**尚無結論，刻意留著**：該問的不是「哪一個對」，是「`DCOILBRENTEU` 在 FRED 上的定義是什麼」
（單位、報價地點、交割品級）。有答案就改寫那一節，**不要靜默刪掉**。

### 五、`pts_labels`：scatter 的每一點都可以有名字

當期的 `nine-tickers-one-red-week` 是九個各自有名字的標的，
而 scatter 原本只替 `hi_pts` 標籤 —— 讀者看得到分布、認不出哪個是哪個，
判讀只好在文字裡逐一寫出座標讓人自己對回去。

**預設 `false`**：點數多時標全部會糊成一團，那比不標更糟
（同 `_fit_ticks` 的病歷：「標籤糊成一團跟沒有標籤一樣糟，而且更難發現」）。

**兩軌同時改**，並在 `tools/chartkit_smoke.py` 加一條雙軌斷言 ——
這是 `anchors.rendering` 記的頭號缺陷（改了靜態軌忘了互動軌，兩邊都跑得動、都不丟例外，
而網頁那一側沒有人每天複查）。**斷言是實測過會紅的**：把 option 那一半的 `label` 拔掉，
它從 `OK` 變 `漂移` 並讓整支回 exit 1；還原後回 `OK`。
`render_day.to_chart()` 的欄位自動帶清單也加了它 ——
**那正是 2026-08-09 加 `derived` 時漏接的同一個位置**，
而 `rebuild_option.py` 是 import 這支的 `to_chart`，所以不會有第二份。

**已發布的 2026-09-17 沒有回頭套用這個旗標**：日檔是封存，
而 `render_day.py` 回補舊期會重算 `qa_flags`、跟 `about.run` 已寫的處置對不上。
驗證改走「把當期那張 scatter 的真實資料複製一份、`pts_labels: true`、
**畫到 outputs 不碰任何一個 repo**」，九個點全部標出、強調點仍然唯一。
**這個旗標從 2026-09-18 起可用。**

**倒回去**：`pts_labels` 預設 false，既有日檔一律沒有這個欄位，
所以拿掉它不影響任何一期的重畫。

### 追加（同日稍晚）：布蘭特去問了 FRED，`weekly_release_series` 有一句是錯的

上面第四項寫「該問的是 `DCOILBRENTEU` 在 FRED 上的定義」。**當天稍晚就去問了**，
一次 `web_fetch` 序列頁，砍掉兩個可能性、也順手推翻了 anchors 裡的一句話。

**一、我們沒有抓錯，也不是單位問題。** FRED 頁上末五筆
（09-15 `130.80`、09-14 `121.25`、09-11 `118.06`、09-10 `120.98`、09-09 `109.51`）
**與我們的快取逐筆相同**；單位是 `Dollars per Barrel`、`NSA`、`Daily`，
來源 EIA、release「Spot Prices」（rid=212）。
所以「現貨 vs 期貨」這個解釋只剩一半成立 —— 單位與品級都相同時，
**兩個月的價差 22% 不是口徑能解釋的量級**。
下一步因此轉向上游那兩張卡的出處，不再查我們這一側。`SOURCES.md` 已改寫成這個結論。

**二、`anchors.freshness.weekly_release_series.DCOILBRENTEU` 原本寫著
「它與 H.10 那兩條不同的地方是**沒有公告的發布日**」—— 那是錯的。**
同一頁就印著 `Updated: Sep 16, 2026 12:17 PM CDT` 與 **`Next Release Date: Sep 23, 2026`**，
而那個 release 有自己的發布行事曆。

2026-09-13 由 `_prefetch_history.jsonl` 的 13 輪帳推出「7 天與 8 天兩次跳動」——
**結論是對的，方法是繞遠路的**。週頻成立，只是我們用觀測到的間隔，
去反推一件對方已經公告的事。

**它藏住的方式**：帳算出來的答案合理，於是沒有人再去問「對方有沒有直接說」。
這是 `release_cadence_ledger` 那條病歷的反面 —— 那一條講「帳早就在了，缺的只是讀者」，
**這一條講讀了帳就不會再去讀公告**。那一格已改寫，並加了一句
「下一個人要改這一格之前先去序列頁看一眼，那是第一手的，帳是第二手的」。

**兄弟條目也問了一次。** 既然三條週頻登錄裡有一條寫錯，另外兩條就不該只靠信任。`DTWEXBGS` 的序列頁：`Updated: Sep 14, 2026 3:16 PM CDT`（週一）、`Next Release Date: Sep 21, 2026`（週一）、末筆 2026-09-11（週五）、release H.10（rid=17）——**「每週一發布上一週的每日觀測」是對的**，那一格已加註「實地核對過」。

**順帶量掉一個沒有成立的疑慮**：本輪也懷疑過 `chart.series_freshness` 的 WARN
是不是又變成「天天都在響」（2026-08-30 換交易日尺治過一次的那個形狀）。
拿近 14 期封存實測 DGS10 的落後交易日數：**WARN 2 期、FAIL 0 期、乾淨 12 期**。
**沒有失效，不改。** 今天那一筆 WARN 是 FRED 09-16 沒有觀測值造成的真實落後。
記在這裡是因為**「查過而且沒問題」與「沒查」在輸出上長得一模一樣**。

### 追加（同日深夜）：`_uncovered` 分兩段，而「要開新登錄表」是我自己沒量就下的判斷

上面第二項上線後盤了一次那 27 條，本來的說法是「約 12 條是永遠不會再刷新的，
而 `dead_series` 管不到這一類，所以要開一格新的登錄」。**兩句都不準。**

**一、家已經存在，不用開新的。** `scripts/chart/fetch.py` 的 `BLOCKED`
（12 條，`別名 → 取代它的序列`）就是在回答「這條已經被誰取代」，
只是在此之前它**只有取數層一個讀者**。

**二、真正符合「已被取代」的只有 1 條，不是 12 條。**
逐條問「有沒有等價序列，而且我們真的在抓」：

| 別名 | 可能的等價 | 我們在抓嗎 |
|---|---|---|
| `DX-Y.NYB` | `DTWEXBGS` | **是** |
| `^DJI`／`^NDX`／`^RUT`／`^FVX`／`CL=F`／`RB=F`／`TWD=X` | DJIA／無／無／DGS5／DCOILWTICO／—／DEXTAUS | 都沒有 |
| `GDP` ＋ 三條 BEA 季頻 | — | 沒有 |

所以那 11 條**不是登錄問題，是「這份快取還要不要留」的問題** ——
它們沒有被取代，只是沒有人在用。
**把「沒人用」講成「已被取代」，是沒量就先分類** —— 與同一天早上那次誤判同形。

### 改了什麼

- `fetch.BLOCKED` 加 `"DX-Y.NYB": "DTWEXBGS"`（唯一答得出來的那條）。
- `_uncovered()` 讀 `BLOCKED`，分兩段印：已登錄的收進一行摘要，沒登錄的逐條列，
  **標題仍然數全部**（少印不等於變少）。
- `_blocked_map()` 包成「讀不到就回空字典」：`fetch` import 時解析資料 repo，
  取不到會 `sys.exit`，而這支是唯讀盤點表。**接的是 `BaseException`** ——
  `SystemExit` 不是 `Exception` 的子類，只接 `Exception` 會讓它跟著死。
  實測 `CHART_REPO=/nonexistent` 時 `fetch` 確實 exit 1，而 `_blocked_map()` 回空字典、不掛。

**為什麼要讓 `BLOCKED` 有第二個讀者**：登錄一條，清單就短一行 ——
**一個沒有回報的登錄動作不會有人去做**。

**量測（實跑）**：27 條 → 摘要行 2 條（`^STOXX50E→FEZ`、`DX-Y.NYB→DTWEXBGS`）
＋ 逐條列 25 條。**立即的縮減很小，這一點要說清楚**：真正的縮減在那 11 條的去留決定，
而那是使用者的決定，不是這一輪能代做的。`T10YIE` 還在清單上，
因為狀態檔是今天 11:00 的（早於它進 `CORE`），明天預抓之後會自己掉出去。

**回歸**：`selftest_offline()` 加四條 —— 標題仍數全部、已登錄的收進摘要行、
已登錄的不逐條列、沒登錄的仍逐條列。**只驗「有沒有變短」不夠：把整段刪掉也會變短。**

### 順帶補進帳的一列

`usage.csv` 的 `2026-09-16 chart` 缺列已在 Mac 上用
`usage_scan.py --date 2026-09-16` 補回（**25.7 分鐘／3,153k／84 輪，`bounded=window`**，
逐字稿 `d3cfc3a5-…`）。**它同時是那個 glob 修正的端到端驗收**：
09-16 那一場正是短格式 session 目錄，修之前掃描對它一份都掃不到。
乾跑印的上界 `2026-09-16T11:56:53+08:00` 與該日日檔的 `window.to` 逐秒相符 ——
**挑錯逐字稿不會剛好對上另一個檔案裡的時刻。**

### 追加（同日深夜之二）：清掉 23 條沒人在管的快取，而量測推翻了我自己的分堆

上一段把 25 條分成三堆並給了建議。**照建議執行之前先量了一次，第一堆當場垮掉。**

**量法**：近 28 期日檔（2026-08-21 至 09-17）逐份找 `"id": "<代號>"`，
也就是真的被畫成圖的那種引用。**先跑控制組確認量尺有效** ——
`SOXQ` 17 期、`^TWII` 16 期、`GLD` 13 期、`SP500` 12 期、`MU` 7 期，量尺沒問題。

**結果：24 個候選全部是 0 期。** 包括我上一段說「可能還想用」的
`HYG`／`LQD`／`RSP`。**沒有需求訊號就加進 `CORE`，是每天替沒人看的東西打一次外部站台** ——
這與 2026-09-13 那四條的加法剛好相反，那一次的理由是「上游天天有卡而我們畫不出圖」，
是**有**需求訊號的。

**我上一段的分堆是憑印象分的，而量測把第一堆整個推翻。** 這是同一天第三次同形的錯：
早上把「我找不到」當成「它不存在」，傍晚把「沒人用」當成「已被取代」，
現在是把「聽起來像會用到」當成「需求」。**共同點是都沒有先量。**

### 最後做了什麼

**進 `CORE` 兩條，各有具體證據**（不是「可能會用到」）：

- **`DCOILWTICO`**（西德州原油）：週四軌道是原物料與能源而我們只有布蘭特；
  上游每天有 WTI 官方結算的卡（09-17 是卡 75）畫不出來；
  以及那個未結的布蘭特口徑落差 —— **有第二條油的序列才有得對照**。
- **`8069.TWO`**：它是 `anchors.dead_series.^TWOII` 逐字寫著的**對照組**
  （「同一天 8069.TWO 末日正常，所以不是櫃買資料拿不到」），
  而它從 2026-09-02 之後就沒再被抓 —— **一個沒有在更新的對照組證明不了任何事**，
  那句登錄會安靜地變成舊聞。它也是台股路線、深度補過，刪掉要重跑 backfill。

**`fetch.BLOCKED` 加 `"CL=F": "DCOILWTICO"`**，與既有的 `BZ=F → DCOILBRENTEU` 成對。
在此之前 `CL=F` 是孤兒：**同一類的東西登錄了一半，比兩個都沒登錄更難發現** ——
表上看起來已經處理過了。這一條與上面 `CORE` 那一行是同一次改動的兩半，
**拆開做會得到一條指向空氣的登錄**。

**23 份快取搬進 `chart-of-the-day/_to_delete/series-stale-20260917/`，不是 `rm`** ——
照這個 repo 處理舊 checkout 的同一套做法（`~/_to_delete/advisory-knowledge-hub-stale-20260818`）。
保留 `DX-Y.NYB` 與 `^STOXX50E`：它們已登錄替代來源，現在只佔摘要行的兩個名字，
**留著正好示範「登錄一條、清單就短一行」**。

### 量測與驗收

**那一段從 27 行變成 4 行**（摘要行 2 條 ＋ 逐條 2 條），
而剩下的 `8069.TWO` 與 `T10YIE` 兩條都已經進了 `CORE` ——
**明天 11:00 預抓之後逐條那一段會是空的**，這同時是那兩條的驗收點：
明天 prep 若它們還在，代表預抓失敗了，照 2026-09-13 的規矩把它們從 `CORE` 拿掉。

**確認不會自己長回來**：`recent_ids()` 只看近 14 天用過的序列（現為 33 條），
搬走的 23 條**沒有任何一條**落在 `CORE ∪ recent`，所以明天不會被重新抓。

**確認不影響封存**：日檔把 `series` 存在自己裡面，快取只服務新圖。
41 份日檔全部 `json.load` 正常，抽驗 09-15 五張圖的資料點數仍是 751／4／3／1／4。

**下一次 publish 會把那 23 個刪除提交上去**（`staged_paths` 回傳 `["data", ...]`，
而 `data/series/` 有進版控）。`_to_delete/` 不在 `staged_paths` 裡，留在本機。

### 怎麼驗的

`py_compile` 全數通過；`kbcore.report.selftest()` 0 失敗；
`build_series --selftest`、`fetch --selftest-cache`、`fetch_tw_price --selftest-offline`、
`prep_chart --selftest-offline`、`chartkit_smoke`（9/9 ＋ 雙軌斷言 2 列）全綠；
`chart_verify` 對 2026-09-17 仍是 **19 PASS · 1 WARN · 0 FAIL · 0 SKIPPED**
（WARN 是那三條落後 2 個交易日的序列，與改動無關）；
41 份日檔與 `anchors.json` 全部可 `json.load`；兩個 repo 的 symlink 各為 0。

### 當時已知的風險

- **`_uncovered` 每輪多印 27 行。** 它會隨涵蓋清單縮小而變長，
  而**一份太長的清單會變成沒有人看的清單** —— 這正是警示段當初只給摘要的理由。
  下次回頭看時要量一次：有沒有人真的在用它改過選題。若沒有，
  該做的是縮短涵蓋差額（把該抓的抓起來、該刪的快取刪掉），不是把這段藏起來。
- **`T10YIE` 沒有在沙箱裡實測過**（連不到 FRED），同 2026-09-13 那四條。
- **布蘭特那一節沒有結論**，留著的是一條靠人遵守的引用限制，沒有程式在守。
  真正的守門要等口徑釐清之後才知道該守什麼。
- **`pts_labels` 的標籤沒有碰撞避讓**：預覽圖上「中國大型股」與「金融類股」
  兩個標籤有輕微重疊。點數再多就會糊，而**預設 false 是目前唯一的保護**。


## 2026-09-16（三）｜`git` 整支壞掉，而三套系統的回報機制同時把它讀成別的東西

這一輪從當天執行輪次結束後的維護進來，症狀是「今天沒有發布」。
**根因不在 chart，也不在任何一個 repo**：`git` 這支指令在這台 Mac 上對**每一個**
子指令回 `exit 69`，而三支 `kbpublish` 與 `kbcorepush` 用了兩種不同的方式把它讀成別的東西。

### 量測

| | 量到的事 | 出處 |
|---|---|---|
| 最後一次成功的 git | 2026-09-15 **10:44**，`kb-core` commit `1c1d8bc` | `kb-core/.push-receipt.json` |
| 次後一次 | 2026-09-15 **09:18**，advisory commit `b828d9e` | `~/outbox/2026-09-15.receipt.json` |
| 第一次失敗 | 2026-09-15 **11:46** 之後，`chart-of-the-day/.git/index` 的 mtime 再也沒動 | 檔案 mtime |
| 卡住的草稿 | **4 份**：advisory `2026-09-16`、chart `2026-09-15`＋`2026-09-16`、podcast `2026-09-16` | outbox |
| 失敗的 repo | **3 個**，路徑參數各不相同，退出碼都是 69 | 三份 `publish.log` |

`launchd` 給的 `PATH` 是 `/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin`（**沒有 `/opt/homebrew/bin`**），
所以 `git` 幾乎確定解析到 `/usr/bin/git`，也就是 Xcode CLT 的 shim。

**根因（改動上線後 60 秒內量到的，不是推論）**：新的回執把 git 的 stderr 原文帶了出來 ——

> `You have not agreed to the Xcode license agreements. Please run 'sudo xcodebuild -license'
> from within a Terminal window to review and agree to the Xcode and Apple SDKs license.`

三套系統的回執逐字相同，只有 repo 路徑不同。修法是在 Mac 上跑一次
`sudo xcodebuild -license accept`（需要人，需要 sudo）。

**這一段值得留痕。** 本輪動手前的假設是「developer path 失效的 `xcrun` shim」，
而真正的訊息是「Xcode 授權條款沒同意」。**機制家族猜對了、字句猜錯了**，
而兩者的修法完全不同（`xcode-select --install` vs `xcodebuild -license`）。
假設當時已經很有說服力：退出碼對、時間點對、三個 repo 同時壞也對 ——
**這正是這份 CHANGELOG 一再記的那種形狀，只是這一次它在造成代價之前就被量測推翻了。**
把 stderr 放進回執之所以值得做，理由全在這裡：**它不需要任何人猜對。**

### 它藏住的方式（兩層，兩種相反的寫法）

1. **`tools/publish.py` 的 `git()` 是 `capture_output=True, check=True`。**
   git 的 stderr 被裝進 `CalledProcessError.stderr` **而沒有任何人讀它**，
   例外一路拋到 `main` 之外、整支行程帶著 traceback 死掉，**於是回執一份都沒寫**。
   而 `publish.py` 的設計原則 4 明寫「每一輪都寫回執……『沒有回執』代表 publish 根本沒跑」——
   **這個例外剛好製造出那條原則想排除的狀態**：它跑了、跑到最後一步、
   卻留下一個「它根本沒被啟動」的現場。09-15 的執行報告只能寫「這是第七種情形，
   exit 對照表上一個都不適用」。**對照表沒有錯，是它從來沒有機會被讀到。**

   第二個代價比較難看見：`for d in drafts` 在第一份草稿丟例外時就斷了，
   **後面的草稿連試都沒試**。chart 的 outbox 裡剛好有兩份。

2. **`tools/push_kbcore.py` 的 `git()` 預設 `check=False`，寫法完全相反，結果一樣糟。**
   `git status --porcelain` 回 69、stdout 空 → `dirty=False`；
   `rev-list --count` 同理 → `ahead=0` → 它印
   「kb-core 乾淨且未領先 origin —— 空輪次，不是失敗」然後回 `EMPTY_ROUND`。
   **git 全掛與「真的沒事做」在這支的輸出上長得一模一樣**，而它每 300 秒說一次，
   說了一天多都沒有人發現 —— **因為那句話本身是設計成常態的**。

   兩層合起來是這個 repo 記過很多次的同一個形狀：
   **一個永遠說得出話的檢查，與一個不存在的檢查，在輸出上沒有差別。**

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `kbcore/repo.py` | 新增 `git_failure_detail()` —— 把一次失敗的 git 呼叫寫成回執讀得懂的一句話。**它只有一件事要做得對：把 stderr 放進回執。** 分類、猜原因、給修法都不是它的工作（那些會過期，stderr 不會）。兩支共用它，不各寫一份 |
| `tools/publish.py` | `main()` 的迴圈攔 `subprocess.CalledProcessError` → 寫 `exit 14 @ stage `git``，detail 帶 argv／退出碼／git 的 stderr。**每份草稿各自獨立**，一份壞的不再擋住後面的 |
| `tools/push_kbcore.py` | 先問 `status` 的退出碼、再讀 stdout；非 0 就寫 `.push-receipt.json`（`exit 14 @ git`），不再印「乾淨且未領先」 |
| `skills/chart/SKILL.md` | 第 8 步的 exit 表：14 加註「除非 `stage` 是 `git`」，並補一段說明「沒有回執」曾經是假的 |
| `scripts/chart/RUN-PROMPT.md` | 同上，一行 |

**碼取 ENVIRONMENT(14) 不是 CONFLICT(15)**：git 修好之後下一輪就會自己完成，
草稿不必改、也不該掛 errata。兩者的差別是「要不要動草稿」，不是「要不要找人」——
要找人這件事寫在 detail 裡，而 SKILL 的表現在指得到它。

### 怎麼驗的

`/tmp` 另建 bare origin ＋ 工作 repo，**沒有碰真 repo**（照 MAIN.md 的硬規矩）。
用今天已驗過的 `2026-09-16.json` 當草稿，並放一支對每個子指令回 exit 69 且
寫 `xcrun: error: invalid active developer path` 的假 `git` 到 PATH 最前面：

| 情境 | 結果 |
|---|---|
| A. git 壞掉 | `exit 14 @ git`，**回執裡有 git 的 stderr 原文**，行程乾淨結束、沒有 traceback |
| B. 同一份草稿、git 恢復 | `exit 0 @ **already-published**`，草稿被 unlink；origin 上 `data/2026-09-16.json` ＋ `charts/2026-09-16/` **10 個檔**都在 |
| C. git 失敗但沉默（exit 127、空 stderr） | 走「**git 一個字都沒說**」分支，明說那本身是線索 |
| D. `push_kbcore` 對壞掉的 git | 寫 `.push-receipt.json` `exit 14 @ git`；git 正常時仍正確落到靜置閘門（exit 13），**沒有製造新的假警報** |

**B 是這次最重要的一條**：它證明真機上的四份草稿在 git 修好之後會自己被收掉，
不需要人去動草稿、也不會撞 exit 11。

其餘照 `MODIFY.md` 的驗收清單：`py_compile` 全綠、檢查自檢 0 失敗、
`build_series --selftest`／`fetch --selftest-cache`／`fetch_tw_price --selftest-offline` 全過、
`chart_verify` 對 2026-09-16 是 19 PASS · 1 WARN · 0 FAIL（WARN 是 `DGS10` 落後 2 個交易日，
subtitle 已寫基準日）、回測 09-14 與 09-13 判定未變（各 18 PASS · 1 WARN · 0 FAIL · 1 SKIPPED）、
43 份 `data/*.json` 與 `anchors.json` 全部 `json.load` 得開、
`index.html` 抽 script 後 `node --check` 通過、兩個 repo 符號連結各 0。

### 怎麼倒回去

三處都是加法，沒有刪掉任何既有分支：
`kbcore/repo.py` 刪掉 `git_failure_detail()`、`tools/publish.py` 把 `try/except` 拆回
單行呼叫、`tools/push_kbcore.py` 把 `st = git(...)` 那一段還原成原本的一行。
文件那兩處各刪一段。**沒有資料格式變更，已發布的封存一個位元都沒動。**

### 當時已知的風險

- **根因未修，而且不是這一輪修得了的。** 這一輪只讓失敗變大聲。git 本身要人在 Mac 上
  跑 `git -C ~/chart-of-the-day status --porcelain` 看 stderr 才能確診。
  **在 git 恢復之前，這三個檔的改動推不上 origin** —— 而且 `kbcorepush` 現在會
  誠實地寫一份 `exit 14` 的回執說明它推不動（改動前它會說「乾淨」）。
- **`exit 14` 現在有兩種意思**，靠 `stage` 分辨。SKILL 與 RUN-PROMPT 已同步，
  但**排程裡那份 prompt 副本還沒**（`update_scheduled_task` 是整份取代，本輪未動）。
  在它同步之前，排程輪次讀到 `exit 14 @ git` 會照舊表理解成「它會自己完成」——
  **而 detail 第一句就是「重跑不會好，要人看」，所以代價是讀到矛盾、不是讀到錯誤。**
  這是本輪刻意留下的缺口，下一輪要補。
- `git_failure_detail()` 的 detail 裡寫了「2026-09-15 起三個 repo 同時卡住就是這一種」，
  **那是一個會過期的例子**。留著是因為它給的是查法不是結論；哪天它不再是最有用的
  那個例子，換掉它。
- 另外三套系統（research／convergence／houseview）也吃同一支 `publish.py`，
  所以這個攔截對它們同時生效。**本輪沒有對它們做端到端測試**，理由是
  `publish_one` 的迴圈與例外處理不分系統，而 B 情境已證明它不改變成功路徑。

## 2026-09-13（日）｜三個「每天都在響、所以等於沒有響」的訊號

這一輪從當天執行輪次結束後的維護盤點進來。七項漂移裡動了五項，
而其中三項是同一個形狀 —— **一個訊號每天都出現，於是它不再是訊號**：

| | 訊號 | 它每天長什麼樣 | 它藏住了什麼 |
|---|---|---|---|
| 1 | `^GSPC` 連續失敗 | 「取數失敗 1 條，連續 N 輪」 | 那個連續失敗計數器本來要抓的**其他**結構性故障 |
| 2 | 「每期至少一張非折線」 | 天天滿足 | 那一張**永遠是同一種**（近 14 期 19 張只有兩型） |
| 3 | `DCOILBRENTEU` 的日頻警示 | 隔幾天響一次 | 它其實是**週頻發布**，門檻的形狀不對 |

第四項（`scan_moves` 的過期列）與第五項（四個 theme 畫不出圖）不是這個形狀，
但成因相同：**兩份各自維護的清單漂開了，而漂開的那一刻沒有任何東西會說話。**

### 1. 哨兵的失敗不再寫進 `failed`

`^GSPC` 從 2026-08-22 起就在 `fetch.BLOCKED` 裡，它每輪仍被試一次是因為它同時是
`CANARY` —— 守衛寫成 `if ident in F.BLOCKED and not (ident == CANARY and not canary_done)`。
`prefetch.py` 自己的註解當時就預言了結果：「**它會永遠紅，而永遠紅的訊號跟沒有訊號一樣**」。

**而它同時被記了兩次**：一次在 `canary.red`（正確的家），一次在 `failed["^GSPC"]`。
2026-09-10 蓋的 `anchors.prefetch.failure_streak_warn` 讀的是後者，
於是這個「用來抓藏起來的結構性故障」的計數器**整條被一個依設計會失敗的序列佔滿**：
09-10 至 09-13 連四輪的 `about.run` 都在寫「^GSPC 連續 N 輪」，每天多一個數字、沒有多一分資訊。

**當天的執行報告還為它開錯了藥**，建議「把 `^GSPC` 併進已知被擋清單」——
那會把哨兵殺掉，而且**照做之後不會有任何徵兆**，只會在幾週後發現它不見了。
那一筆已在報告裡以刪節線撤回並留痕，理由是：
**一個看起來合理、量級也對、還引用了九條前例的建議，錯在沒有去讀那九條前例的實作。**

### 2. 「每期至少一張非折線」正在窄化成「每期至少一張 grouped_bar」

`anchors.diversity.min_non_line_per_day` 立於 2026-08-10，起因是前五期 25 張圖有 24 張折線。
2026-09-13 回頭量近 14 期：規則**天天滿足**，而 19 張非折線圖只有
`grouped_bar`（12 期）、`scatter`（4 期）、`range_area`（1 期，上次 08-30）三種；
`heatmap`／`waterfall`／`gauge`／`stacked_bar`／`pct_stacked_bar` 14 期內**一次都沒出現**。
`chart.diversity` 的 `blind_to` 裡逐字寫著「同一種非折線圖型連續用了一個月」—— 它成真了。

**刻意不做成檢查。** 做成檢查就要決定「幾種算夠」，而那個數字沒有人量得出來；
`anchors.diversity.source` 自己就寫著「為了滿足規則把不適合的資料塞進雷達圖，比五張折線更糟」。
改成在 `prep_chart` 印一行 —— **放在選題發生之前，而不是發布之前**。

### 3. `DCOILBRENTEU` 的發布節奏帳到期了

`anchors.freshness.release_cadence_ledger` 2026-09-01 寫下「懸而未決，等帳上有兩三週再判」。
13 輪之後答案清楚：08-25 →（＋7 天）→ 09-01 →（停 7 輪，＋8 天）→ 09-09 →（停 2 輪）。
**與 H.10 那兩條同一個形狀：觀測每日、發布每週。**

留著當初那三筆互相矛盾的觀測是刻意的：它們不是錯的，是**樣本太小**。
08-27 那次「只落後 2 個交易日」正好落在跳動的隔天 ——
**照當時的三筆下結論會判成日頻，而那個結論會看起來完全合理。**

**登錄帶逐條的生效日，不共用全域的 `weekly_release_from`。**
那個全域日期是 2026-08-22（H.10 兩條上線的日子）；沿用它等於回頭把 08-22 之後
每一份封存裡的布蘭特改用寬的尺重判 —— 2026-09-03 與 09-05 的執行者手寫過
「布蘭特末日 2026-09-01、落後 3 個交易日」，那是日頻警示區，改成週頻後 `3 // 7 = 0`，
**那兩筆警示會在回測時安靜消失**。

### 4. `scan_moves` 會端出過期的列，而它不標

2026-09-13 實測：`NIKKEI225` 末日 2026-08-28、**落後 10 個交易日（硬失敗門檻 5 的兩倍）**，
在掃描表裡跟當天收盤的列長得一模一樣，那一列還印著「1日 +0.41%」。

根因是兩份各自維護的清單：`scan_moves.DEFAULT` 硬寫 11 條，
預抓涵蓋是「`CORE` ∪ 近 14 天用過」，而 `NIKKEI225` 兩邊都不在
（`^N225` 不在 `CORE`，所以 `FRED_EQUIV` 也帶不出它），連請求都沒發過。
`DEFAULT` 上面那句「全部在預抓核心清單內」**在量到的時候已經不成立**。

**閘門擋得住它上線**（`chart.series_freshness` 在 publish 前會紅），**但擋得住不等於看得見**：
中間會浪費一個選題，而且判讀可能已經把那個數字當成今天的事寫進去了。

兩邊都動了，而**兩個修法問的是不同的問題**：`CORE` 加 `^N225` 修的是**這一次**；
`scan_moves` 逐列判 freshness 修的是**下一次**，因為兩份清單還是會再漂開。

### 5. 四個 theme 近 14 期一次都沒出現，因為它們畫不出圖

中國、美國政治與政策、金融／併購與企業、生技健護 —— 14 期 0 次，
而央行、利率與匯率 12 次。**不是選題偏好，是那四組沒有任何一條快取序列畫得出來。**
投顧那十五組是題材的值域、預抓清單是序列的值域，兩者是兩個不同的宇宙，
**於是「天天有卡、天天畫不了」在輸出上長得像「那幾組今天沒題材」。**
各補一條代表：`FXI`／`XLF`／`XBI`（Tiingo，日頻）、`MTSDS133FMS`（FRED，月頻）。

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `scripts/chart/prefetch.py` | 哨兵失敗改記 `canary.error`／`canary.red`，不進 `failed`；收尾單獨印一行哨兵狀態；`CORE` 加 `^N225`（帶出 `NIKKEI225`）與 `FXI`／`XLF`／`XBI`／`MTSDS133FMS` |
| `scripts/chart/prep_chart.py` | 新增 `_kind_variety()`（近 14 期非折線圖型的種類與上次使用日）；印哨兵一行；`_stale()` 支援逐條的週頻生效日 |
| `scripts/chart/scan_moves.py` | 新增 `_mark_stale()`，逐列判 freshness 並加 ⚠︎（判準委外給 `prep_chart._stale()`）；`scan_one` 帶 `monthly`；selftest 加一條回歸；訂正 `DEFAULT` 上面那句已不成立的註解 |
| `checks/chart.py` | `_freshness` 改讀逐條的 `weekly_release_series_from`；`series_freshness` 的 `blind_to` 加一條 |
| `chart/anchors.json` | `weekly_release_series` 加 `DCOILBRENTEU`；新增 `weekly_release_series_from` 與它的 source；`release_cadence_ledger` 由「懸而未決」改寫成結論並留痕 |
| `chart/SOURCES.md` | 新增兩節：四條補進來的序列（含未實測的聲明與驗收點）、被掃描卻不在涵蓋內的序列 |
| `skills/chart/SKILL.md` | 第 1 步加哨兵不計入連續失敗；第 2 步加 ⚠︎ 的意義與圖型多樣性那一行；第 3 步加 `DCOILBRENTEU` 與逐條生效日的讀法 |
| `~/outbox/chart/2026-09-13-run-report.md` | 「下一輪要修 1」以刪節線撤回並寫出錯在哪 |

### 量測

- 近 14 期 theme 分布：央行、利率與匯率 12／台灣 10／AI 與半導體 10／能源與原物料 8／
  黃金 7／信用債 6／亞太 6／美股與財報 6／日本 2／歐洲 2／地緣政治 1／**其餘四組 0**。
- 近 14 期非折線圖型：`grouped_bar` 12 期、`scatter` 4 期、`range_area` 1 期，其餘五種 0。
- `DCOILBRENTEU` 帳 13 輪，兩次跳動 ＋7 天與 ＋8 天。
- `NIKKEI225` 末日 2026-08-28，落後 **10 個交易日**（門檻 5）。
- `^GSPC` 連續失敗 13 輪（下界，帳自 2026-09-01）。
- 預抓目標數 47 → **53**（`^N225` 略過不發請求，實際新增請求 5 條）。

### 怎麼驗的

- `py_compile` 五個目錄全過；檢查自檢（fixture ＋ near_miss）**0 失敗**。
- 六支 selftest 全綠：`build_series`、`fetch --selftest-cache`、
  `fetch_tw_price --selftest-offline`、`scan_moves --selftest`（含新加的過期回歸）、
  `chartkit --selftest-label`、`backfill_tw_history`。
- `scan_moves` 實跑：`NIKKEI225` 那一列**現在有 ⚠︎**，表尾多一行說明；其餘十列沒有。
- `prep_chart` 實跑：圖型多樣性那一行印出來了；哨兵單獨一行。
- `_stale` 逐日試算：09-13 判日頻（警示 2 個交易日）、09-14 起判週頻（0 期）、
  09-23 判 2 期警示 —— **假警報消失，牙齒還在**。
- `chart_verify` 當期 **20 PASS · 0 WARN · 0 FAIL · 0 SKIPPED**。
- 回測四期（09-12／09-10／09-05／09-03）：布蘭特在那四期**仍走日頻的尺**
  （09-05、09-03 印「落後 8 個交易日」），證明逐條生效日沒有回溯改寫舊期的判定。
  那幾期的 FAIL 全部是 `chart.series_freshness` 的 `now` 取執行當下，
  是這條檢查的形狀，不是舊期壞掉（`MAIN.md` 第 1 步第 5 項已記）。
- 37 份日檔與 `anchors.json` 全部可 `json.load`；兩個 repo 的 symlink 各為 0。

### 怎麼倒回去

每一項都是獨立的，可以逐項退：

- 哨兵：`except` 那個分支改回 `failed[ident] = msg`，`canary.red` 改回 `CANARY in failed`。
- 圖型量測：拿掉 `_kind_variety()` 與 `main()` 裡呼叫它的那三行。
- 週頻登錄：從 `weekly_release_series` 拿掉 `DCOILBRENTEU`；
  `weekly_release_series_from` 可以留著（空的時候兩個讀者都會退回全域日期）。
- `scan_moves` 的 ⚠︎：`run()` 拿掉 `_mark_stale()` 那一行即可，其餘欄位不影響輸出。
- 四條新序列：從 `CORE` 拿掉。**它們的快取檔不必刪** —— 留著不會被任何東西讀到。

### 當時已知的風險

1. **四條新序列沒有被實測過。** 寫它們的那一場在沙箱裡，FRED 與 Tiingo 都連不到。
   三條 ETF 與已經在跑的 `SOXQ`／`GLD`／`XLE` 同路同型（純大寫代號會先白打一次 FRED，
   `NotFredSeries` 之後回退 Tiingo），風險低但不是零。
   **驗收點是 2026-09-14 11:00 的第一次預抓：任何一條落進 `failed` 就把它從 `CORE` 拿掉。**
   留著讓它每天貢獻一條假的失敗，等於把同一天剛清掉的東西再種一次。
2. **`MTSDS133FMS` 是月頻，平常就會落在警示**（同 `PCEPI`）。那是門檻的形狀，不是資料壞了；
   但它會讓 prep 的「警示 N 條」那個數字長期多一。
3. **`_kind_variety` 讀的是 index 的 `kinds`，而那是逐日去重的** ——
   同一天用了兩張 `grouped_bar` 在這裡只算一次；2026-08-20 之前的 entry 沒有 `kinds`，整筆跳過。
4. **`scan_moves` 的 ⚠︎ 依賴 `prep_chart` 與 `fetch`**。委外失敗時它會印一行
   「這一輪沒有判 freshness」並要求逐列自己看末日 —— **但那一行本身也可能被略過**。
   這是把判準集中在一處的代價，選擇集中是因為兩份實作漂開的成本更高（2026-09-10 的病歷）。
5. **今天（09-13）的 `_prefetch_status.json` 是舊程式寫的**，所以 `^GSPC` 仍在 `failed` 裡，
   prep 今天照樣會印「取數失敗 1 條、連續 13 輪」。**第一個乾淨的輸出是 09-14 那一輪。**

## 2026-09-10（四）｜一條被正確登錄成「已知限制」的缺陷，然後就以那個身分活了下來

這一輪從當天的執行報告三條「下一輪要修」進來，三條都動了。**但真正值得記的不是修法，
是第一條藏住自己的方式**：它不是沒有人發現，是**有人發現、寫下來、歸檔，然後它就合法了**。

`chart.series_freshness` 的 `blind_to` 裡逐字寫著「日頻資料剛好落在 1 號會被誤判成月頻」。
那句話是對的、位置也是對的。**代價是它從「待修」變成「已知」** ——
`blind_to` 這張清單的用途是「這條檢查驗不到什麼」，而這一筆其實是「這條檢查寫錯了」。
兩者混在同一張清單上，前者會替後者提供掩護。
所以這一版同時改了一條寫作規矩：**寫 `blind_to` 之前先問「這是驗不到，還是還沒修」。**

它 2026-09-10 真的發作了。`DCOILBRENTEU` 末日 2026-09-01、以交易日計落後 7 個、
已過硬失敗門檻 5，而 `9 // 30 = 0` 期 —— **它在 `prep_chart` 的硬失敗與警示兩堆裡都沒出現**，
`chart_verify` 18 PASS · 0 FAIL。那一輪是執行者自己手算交易日數才看見的，
軌道圖因此改題（油破百的那一天畫不了油）。

**回頭盤了 37 份封存：13 條序列被用錯的尺量過**（2026-09-02 九條、09-03 兩條、09-05 一條、
還有一條 200 日均線），全部是末日剛好落在 2026-09-01 的日頻序列。
**沒有一份封存因此發錯** —— 那幾天的落後都在 1 到 3 個交易日之間，
就算用日頻的尺也只到警示。09-05 與 09-03 那兩期的執行者甚至自己在 note 裡寫了
「布蘭特末日 2026-09-01、落後 3 個交易日」，**人比閘門更小心**。
所以這個洞的唯一實害是：**它在需要說話的那一天沒有說話。**

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `kbcore/series.py` | **新檔。** `is_monthly(dates)` —— 月頻判準唯一的家，含三份實作分歧的病歷 |
| `scripts/chart/build_series.py` | `_is_monthly` 改成從 `kbcore.series` 匯入（它本來就是三份裡唯一對的那份） |
| `checks/chart.py` | `series_freshness` 改用整條日期判月頻；撤回那條 `blind_to` 並留痕 |
| `scripts/chart/prefetch.py` | 狀態檔每條序列多寫一個 `monthly` —— **頻率在拿得到整條日期的那一層量** |
| `scripts/chart/prep_chart.py` | 新增 `_cadence()`（答案＋答案的出處）與 `_failure_streaks()`；`_stale()` 改用前者 |
| `scripts/chart/chartkit.py` | 新增 `_end_label()` 與 `--selftest-label`；雙軸圖在資料軸留 4% 白 |
| `chart/anchors.json` | `freshness.monthly_detection_home` 與 `_corrected`、`prefetch.failure_streak_warn=3`、`known_limits` 兩格 |
| `skills/chart/SKILL.md` | 第 1 步加第四件事（連續失敗要具名）；完成條件不再只認 ⚠︎ |

### 量測

- **月頻誤判**：拿當天真的狀態檔重跑 `_stale()` —— 修前硬失敗 1 條（`^TWOII`）、
  修後 2 條（多出 `DCOILBRENTEU`，落後 7 個交易日）。14 條警示一條沒變，
  四條真正的月頻 FRED 序列仍判月頻（來源 `cache`）。
- **封存回溯**：37 份日檔逐序列比新舊判定，**13 條翻轉，全部是日頻被誤判成月頻**，
  沒有任何一條真月頻被誤判成日頻 —— 也就是這次改動沒有製造假陽性。
- **末值標籤的作用範圍**：在 `/tmp` 的暫存 repo 重畫 2026-09-10 五張圖，
  逐張與已發布的 PNG 比位元組 —— **四張完全相同，只有雙軸那一張變了**
  （230,756 → 229,542 bytes）。標籤由 `0.1` 變成 `0.102`，且不再壓到右軸框線。
- **連續失敗**：`^GSPC` 在帳上是**連續 10 輪**，而 2026-09-10 的執行報告寫的是
  「連續第五天」（執行者翻前幾期報告數的）。**手數的數字少了一半**，
  而 10 本身還是下界 —— 帳從 2026-09-01 才開始記。

### 怎麼驗的

`py_compile`（五個目錄）、檢查自檢 0 失敗、`build_series --selftest`、
`fetch --selftest-cache`、`fetch_tw_price --selftest-offline`、`scan_moves --selftest`、
新增的 `prep_chart --selftest-offline`（多三個頻率案例與兩個來源案例）與
`chartkit --selftest-label`（九筆「|末值| ≥ 1 不得改變」＋五筆小數量級），
`chart_verify` 對 2026-09-10 仍是 18 PASS · 2 WARN · 0 FAIL · 0 SKIPPED，
三期舊封存回測（09-01／09-02／08-21）確認新判準有反應且判定方向不變，
37 份日檔全部 `json.load` 得開、`anchors.json` 讀得開、`index.html` 抽 `<script>` 後 `node --check` 通過、
兩個 repo 的 symlink 各為 0。

**`prep_chart` 的自檢原本自己就活在那個歧義裡**：五個案例有兩個的 `last` 是 `-01` 結尾
（`2026-06-01`、`2026-08-01`），期望值剛好兩種判法都成立。
**一個回歸測試如果它的案例對缺陷不敏感，它就只是在陪跑。** 新加的三個案例
`last` 完全相同、只有頻率不同，而期望值相反。

### 怎麼倒回去

四塊互相獨立，可以逐塊回退：

1. 月頻：把 `checks/chart.py` 的 `monthly = is_monthly(seq)` 改回 `last.endswith("-01")`、
   `prep_chart._stale` 改回同一句、拿掉兩處 import 與 `kbcore/series.py`。
   `prefetch` 多寫的 `monthly` 欄位留著無害（沒有讀者的欄位不會壞事，只會變成假的 —— 所以要一起拿掉）。
2. 末值標籤：`_end_label(last)` 改回 `f"{last:,.2f}".rstrip("0").rstrip(".")`。
3. 雙軸留白：刪掉 `_pad` 之後那段 `set_xlim`。
4. 連續失敗：刪掉 `_failure_streaks()` 與呼叫它的那一行。

**已發布的封存一份都沒動**，所以回退不需要重畫任何東西。

### 當時已知的風險

- **`kbcore/series.MIN_POINTS = 3`**：點數少於 3 的序列一律當日頻。
  真的只有兩個點的月頻序列會被判成日頻而多響一次警示。
  **這個不對稱是刻意的** —— 判錯成月頻會讓門檻鬆 30 倍而且安靜，判錯成日頻只是多響一聲。
- **`prep_chart._cadence` 的 `cache` 那條路要讀 47 個 CSV**。今天的狀態檔沒有 `monthly` 欄
  （它是這一版才開始寫的），所以整整一輪都會走那條路；明天起走 `status`。
  兩條路的答案在今天的實測裡一致。
- **雙軸留白 4% 是拿一張圖調出來的**。序列末段很陡的雙軸圖可能仍不夠，
  而不夠的樣子跟以前一樣：標籤壓在框線上，仍可讀。
- **`_failure_streaks` 的連續輪數是下界**，帳從 2026-09-01 起。
  行尾會標，但**讀的人要真的看到那五個字**才不會把下界當成答案。
- **`marker` 疊印那一半沒修**（`anchors.known_limits.static_end_label_vs_right_axis`），
  它跟末值標籤是同一個擺放邏輯。


## 2026-09-04（五）｜同一道門檻在兩側量的不是同一個東西，而沒有人會同時看到兩個數字

這一輪從當期執行報告的三條「下一輪要修」進來。三條都成立，但**第二條真正的問題
比報告寫的大一級**：報告說的是「`chart.size` 不歸因」，而查下去發現的是
**publish 與預檢量的根本不是同一個數字**。歸因是十行程式，那個才是閘門。

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `systems/chart.py` | `size_kb` 由 compact 改用 `kbcore/repo.day_json()`；模組 docstring 補整段病歷 |
| `tools/chart_verify.py` | 覆寫那一行的註解訂正（「差幾個百分點」→ 實測 1.65 倍），並說明它現在對新期冗餘、對舊方言那 12 份仍不冗餘 |
| `checks/chart.py` | 新增 `_size_blame()` 與逐圖歸因；`chart.size` 的 `blind_to` 換掉「不歸因」那條；**新增 `chart.series_spec_runnable`**；頂部 import `day_json` |
| `chart/anchors.json` | `size` 補 `measure`／`measure_corrected`／`two_dialects_note`／`blame_lives_in_the_check`，`source` 標明舊數字是 compact 尺；**新增 `dead_series`**（含 `^TWOII`）；`series` 新增 `spec_transforms`；`known_exceptions` 新增 `series_spec_t_from` 與 `fake_series_spec_t` |
| `scripts/chart/prep_chart.py` | 新增 `_dead()`（登錄／新硬失敗／復活三分）與 `--selftest-offline`（五個案例）；盤點區塊改為三段輸出 |
| `scripts/chart/build_series.py` | `_transform` 新增 `pct:N`、錯誤訊息改讀 anchors（新增 `_grammar_hint()`）；docstring 補文法與「跨序列運算不在文法裡」；`--selftest` 加三個案例 |
| `chart/SOURCES.md` | `^TWOII` 那節加 2026-09-04 追記（登錄治的是第三個問題）；「安靜失敗的那些」加兩條（假 spec、跨序列運算） |
| `skills/chart/SKILL.md` | 第 3 步補 `dead_series` 的用法與 `t` 的值域 |
| `skills/maintain/chart/MAIN.md` | 第 2 步漂移清單新增兩條：「同一道門檻兩側量的是不是同一個東西」與「一個欄位有沒有讀者」 |
| `skills/maintain/chart/FILES.md` | 檢查條數改成量出來的、補 `prep_chart.py` 一列、`build_series.py` 那列補值域的家 |

**沒有動任何門檻數字**（`json_warn_kb` 250／`json_fail_kb` 600 一個字都沒改）、
**沒有動任何已發布的日檔**、**沒有跑任何 git 指令**。

### 一、`chart.size`：閘門與預檢量的不是同一把尺

`systems/chart.py` 的 `build()` 給 `size_kb` 的是 `json.dumps(draft, ensure_ascii=False)`
—— **compact**。而 `tools/chart_verify.py` 拿到 payload 之後**覆寫**成 `src.stat().st_size`。
`publish.py` 只用前者。

實測 2026-09-04 那一期：

| 量法 | 數字 | 誰在用 |
|---|---|---|
| compact | 243.5 KB | `publish.py`（**發布閘門**） |
| `day_json`（`indent=1`） | 401.6 KB | —— |
| 實際檔案 | 401.6 KB | `chart_verify.py`（預檢） |

於是同一天有兩個答案：`chart_verify` 判 WARN（401.6 > 250），
而 publish 眼中它是 243.5、**連警示都沒有響**。
`json_fail_kb` 600 這道閘門實際上等於磁碟上的 985 KB。

**它藏住的方式**：那行覆寫的註解寫著「兩者會因為縮排與編碼而差幾個百分點」——
**那句話是這個缺陷的偽裝**，它讓每一個讀到的人都覺得「知道了、不重要」。
而兩邊各自都合理，**沒有任何一輪會同時看到兩個數字**：執行報告抄 `chart_verify` 的判定，
回執只說 publish 有沒有擋。

修法是讓 `build()` 用 `day_json()` —— publish 落地寫的就是它，所以那個長度**等於**
「這份草稿發布後在磁碟上會有多大」。`chart_verify` 那行覆寫留著，因為它對
2026-08-05 至 08-17 那 12 份 compact 方言的封存仍然不冗餘。**已發布的檔問「它多大」，
答案只能是檔案本身。**

> **這一段第一版寫錯了一個數字，當場更正，留痕在這裡。**
> 我原本寫「拿 `day_json` 重算會高估它們（08-06 檔案 247.2、重算 273.2 KB）」——
> **273.2 是 compact 重算的值，不是 `day_json` 的**。實際三把尺是
> **247.2／273.2／435.6 KB**，`day_json` 高估 188.4 KB（1.76 倍）。
> 錯的那個數字**落在另外兩個之間、量級也合理**，而它就是這一輪在修的那個缺陷本身的形狀——
> **我在寫「兩把尺不一樣」的那一段時，自己用錯了尺。**
> 抓到它的是把 `build()` 的輸出跟檔案大小並排跑一次，不是再推論一次。

逐檔三把尺（28 份，2026-09-04 實測）：

| | 檔案 | compact | `day_json` 重算 |
|---|---|---|---|
| 最大值 | 401.6（09-04） | 273.2（08-06） | 435.6（08-06） |
| 越過 warn 250 | 1 期 | 1 期 | 4 期 |
| 越過 fail 600 | **0** | **0** | **0** |

方言那 12 份逐檔驗過，**正好是 `rendering.legacy_json_format` 記的
「08-05 至 08-17 扣掉 08-10」** —— 08-10 在這張表上跟 08-21 之後的封存一樣（重算＝檔案），
獨立證實了那一格「08-10 例外，應是事後補發過」的判斷。

**沒有帶生效日，而這是一個判斷不是疏忽**：換尺不改寫任何舊期的判定 ——
`chart_verify` 本來就量檔案大小、這一側一個字都沒變，publish 也不回頭重跑舊期。
變的只有「從今天起 publish 也用同一把尺」。

### 二、歸因：十行程式，而它以前每一輪都要重做一次

`chart.size` 的 `blind_to` 自己寫著「哪一張圖把它撐大的——只給總量，不歸因」，
於是 2026-09-04 那輪超標時是**手算五張圖的 `series`＋`option` 長度**才知道要砍哪一張。

`_size_blame()` 用**同一種序列化**逐圖量，只在超標時附在 detail 裡。三件事寫進 `blind_to`：
歸因只到圖為止不到序列、五張加起來不等於 100%（差額是 `about` 與外層欄位，
**那個差額本身就是資訊**）、以及**它只說誰最大，而最大的那一張可能正是當天的結論所在**
—— 2026-09-04 就是這樣，最大的兩張帶的是三年分位，砍掉等於砍結論。

### 三、`^TWOII`：登錄治的是第三個問題

前兩個問題都解過了：「取不到」（08-29 裝 yfinance）與「取得到但看不見它死了」
（09-02 加 `handshake.stale`）。**第三個是它每一輪都要被重新解釋一次** ——
連續多期的執行報告在重寫同一段降級說明，而那條序列從 2026-07-17 起就沒有更新。
代價是新的降級被它淹掉：09-04 那期 `^GSPC` 的 429 就排在它後面。

`anchors.dead_series` 登錄它，`prep_chart._dead()` 把硬失敗拆成
「已登錄長期失效（一行帶過）」與「新的（逐條列）」。**門檻一個字都沒動**：
用它出圖照樣被 `chart.series_freshness` 判硬失敗。

**而登錄一條「不用再報」的規則，就是一條會藏住復活的規則。**
所以反向那一半跟登錄**同時**寫進去，不是等哪天想起來再補（`handshake.failed_empty_means`
就是晚了一個多月才補上的那個對稱性）：每條必帶 `revive_if_last_after`，
末日一旦越過就大聲說「登錄的失效序列復活了，回頭把它拿掉」。
`--selftest-offline` 五個案例，最重要的是第五個 ——
**「今天沒抓它」不可以被讀成復活**，否則預抓清單一改就會噴一堆假的好消息，
而假的好消息會讓人把登錄拿掉。

### 四、`series_spec` 的 `t`：一個沒有讀者的欄位

2026-09-03 的 `gold-day-up-week-down` 第 2 條寫著 `"t": "pct_change_5d"` ——
`_transform` 對這個值會直接 `raise ValueError`。而那張圖的 `series` 是手寫的，
`build_series.py` 只碰帶 spec 的圖，**所以它安靜地活了一整期**；
`--selftest` 也全綠（沒涵蓋那個值）。逐檔掃 28 份封存：
`rebase` 111、`raw` 62、`yoy` 4、`ma:*` 5、**假值 1**。

三件事一起做：值域搬進 `anchors.series.spec_transforms`（`_transform` 的錯誤訊息與
新檢查都讀它，兩邊不各寫一份）、新增 `chart.series_spec_runnable`（純比字串、不執行轉換）、
`pct:N` 補進 `_transform`。

**刻意不為 `pct_change_5d` 加別名**，這一點偏離了當初提案裡的字面：
加了別名下一個人會抄它，而那份 spec 從來沒有被執行過、讓它「能跑」沒有實際價值。
封存不改寫，那一筆登錄在 `known_exceptions.fake_series_spec_t`，
靠 `series_spec_t_from`（2026-09-05）讓它回 SKIPPED。
`--selftest` 另有一條回歸：**`pct_change_5d` 必須繼續拋錯**。

**`sub:<id>`（相減）不做**，理由寫進 `spec_transforms._why_no_subtraction`：
`_transform(d, v, t)` 只拿得到一條序列。分工是**單條轉換寫 spec、跨序列運算寫
`provenance.computed`**。

### 怎麼驗的

| 驗收 | 結果 |
|---|---|
| `py_compile` 全部 | 通過 |
| 檢查自檢（fixture ＋ near_miss，20 條） | 0 失敗 |
| `build_series.py --selftest` | 通過（新增 `pct:5`、0 分母、`pct_change_5d` 必須拋錯三例） |
| `prep_chart.py --selftest-offline` | 通過（5 例） |
| `fetch.py --selftest-cache` | 通過（8 例） |
| `fetch_tw_price.py --selftest-offline` | 通過（8 例） |
| `scan_moves.py --selftest` | 通過 |
| **28 份封存 ＋ 當期逐期回測** | `chart.size` **沒有任何一期 FAIL**；`series_spec_runnable` 全部 SKIPPED（都早於生效日） |
| **把生效日暫時挪到 2026-08-01（只在記憶體裡）** | 2026-09-03 **FAIL 並逐字指出那條假 spec**、2026-09-04 PASS —— **證明新檢查對真實資料有牙齒，不是只有 fixture 過得去** |
| 兩個 repo 的 symlink | 各 0 |
| `anchors.json` 可 `json.load` | 是 |
| 28 份日檔可 `json.load` | 是 |

**量測值**：當期 compact 243.5 KB／`day_json` 401.6 KB（比 1.65）。
28 份封存三把尺的最大值 401.6／273.2／435.6 KB，**三把尺下都沒有任何一期超過 600**
（逐檔表在第一節）。逐圖歸因當期實測：`index-calm-bottom-cracking` 109 KB（27%）、
`europes-debt-is-not-in-its-stocks` 86 KB（21%）、`semis-sat-out-the-index-week` 55 KB（14%）。

**一個數字寫錯又當場改掉**（見第一節的引言區塊）。它不是打字錯誤，是**用錯了尺**——
而這一輪修的就是「兩把尺」。留在這裡不是自我檢討，是因為下一個引用 273.2 的人
需要知道它是 compact 的值。

### 怎麼倒回去

四件事互相獨立，可以逐項倒：

1. **size 量尺**：`systems/chart.py` 那一行改回 `json.dumps(draft, ensure_ascii=False)`。
   倒回去等於把發布閘門放鬆回 985 KB。
2. **逐圖歸因**：`_size` 只回總量、`_size_blame` 刪掉、`blind_to` 加回「不歸因」那條。
3. **`dead_series`**：刪 anchors 那一格即可，`_dead()` 會回 `(0 條登錄, 全部是新的, 0 復活)`，
   輸出退回原本的樣子。
4. **`series_spec_runnable`**：把 `known_exceptions.series_spec_t_from` 設回 `null`，
   整條回 SKIPPED（同 `qa_disposed_from` 的作法）。`pct:N` 留著不影響任何既有 spec。

### 當時已知的風險

- **`dead_series` 是這次唯一會「讓人少看到東西」的改動。** 復活偵測涵蓋了三種形狀
  （末日往前動仍硬失敗／完全恢復／今天沒抓它），但**涵蓋不到「登錄的理由變了」**
  —— 例如哪天 FRED 出了櫃買指數的等價序列，`^TWOII` 依然死著、依然一行帶過，
  而那時候正確的處置是改題不再需要它。這一格沒有辦法自己知道，
  **只有做第 2 步漂移比對的人會發現**。
- **`chart.size` 現在會更常響。** 今天 401.6 KB 就是 WARN，而近十期有兩期在 200 KB 以上。
  門檻沒動，所以這是量對了之後的正常結果；但**如果它變成每天都響，那條 WARN 就會被習慣性忽略**
  —— 到那天要問的是門檻該不該重新校準，不是把量尺調回去。
- **`_size_blame` 用 `day_json` 逐圖序列化，那是超標時才跑的額外一次 `json.dumps`。**
  對 400 KB 的日檔量到的成本可以忽略，但它在檢查裡，而**檢查本來的約定是不做 IO 也不做重活**。
  哪天日檔大一個量級要回頭看這一行。
- **`chart_verify` 的覆寫還在**，所以「兩側同尺」這件事是靠兩處各自寫對維持的，
  不是靠單一實作。第 2 步的漂移清單已經加了對應那一條。

## 2026-09-02（三）｜台股的兩年不是來源給的，是我們自己傳的；而我昨天那句「沒有人在看」是錯的

這一輪同樣從當期執行報告的三條「下一輪要修」進來 —— 而**那三條是同一個人（我）
在四十分鐘前寫的**，所以第一件事是把它們逐條拿去對證據。結果：
一條要照原判不動、一條**我寫的診斷本身是錯的**、一條的根因比報告寫的大得多。

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `chart/anchors.json` | `history_limits` 新增 `tw_route_months`（**先填 36，同日實跑後更正為 37**）、`tw_route_source`（含「改這個數字不會補到歷史」與「天花板是節流不是資料」）與 `tw_route_months_is_12n_plus_1` |
| `scripts/chart/fetch.py` | 新增 `tw_route_months()`（讀 anchors，取不到回退 24）；台股路線改明傳 `months=`；**把聯集寫入抽成 `merge_write()`**（原本內嵌在 `get()`）；新增 `cache_path()` |
| `scripts/chart/backfill_tw_history.py` | **新檔**。一次性補歷史：強制 `have_through=""` 全量、經 `merge_write()` 寫回、預設一次兩條、夠深自動跳過（冪等）；`--selftest-offline` 八個案例（含同日補上的 12N+1 那條） |
| `scripts/chart/prefetch.py` | `handshake` 區塊新增 `stale`（＋`failed_empty_means`／`stale_means` 兩段說明）；新增 `_handshake_stale()`，判定委外給 `prep_chart._stale()` |
| `skills/chart/SKILL.md` | 第 3 步補「`handshake.failed` 空的不代表那條路是好的」與 `handshake.stale` |
| `chart/SOURCES.md` | `^TWOII` 那節加 2026-09-02 追記；「安靜失敗的那些」加台股路線深度那一條 |
| `skills/maintain/chart/FILES.md` | 補 `backfill_tw_history.py` 一列 |
| `skills/maintain/chart/MAIN.md` | 第 2 步漂移清單新增「快取的深度是不是我們自己設的、而那個數字有沒有家」；「只能長不能縮」的守衛位置改指 `fetch.merge_write()` |

**沒有動任何門檻數字**（`freshness` 一個字都沒改）、**沒有動 `checks/chart.py`**、
**沒有動任何已發布的日檔**。

### 一、`DCOILBRENTEU`：證據沒有變，所以不動 —— 而「不動」是這一條的產出

帳現在 2 輪（09-01 首筆、09-02），兩輪末日都是 2026-08-25，`--history` 印「沒動（連續 1 輪）」。

09-01 的判定是「帳上有兩三週之後再判」。**今天沒有任何新證據**，兩輪分不出停更與延遲 ——
這正是當初決定記帳的理由。所以這一條今天的正確處置是把代價寫下來、
**不碰 `weekly_release_series`，也不碰 `daily_fail_days`**。

> **值得記的是「不動」為什麼難**：執行報告把它列成「下一輪要修的事」，
> 而一條列在待辦上的東西會產生要動它的壓力。09-01 已經明文擋過一次，
> 今天是第二次。**一個已經做過的判斷，如果沒有被重新提起的成本，
> 就會每一輪被重新做一次** —— 這也是為什麼 `release_cadence_ledger`
> 那段話要寫在 anchors 裡而不是只寫在 CHANGELOG 裡。

要看出週頻的形狀（連四五個工作日不動、然後跳一次）以一輪一行計約需 15–20 輪。

### 二、`^TWOII`：我在執行報告裡寫的診斷是錯的，當場被推翻

我寫的是「『握手成功但資料停更』目前沒有任何檢查在看」。**三個地方都在看：**

- `prep_chart._stale()` 每一輪把它印成「**不能用** `^TWOII` … 落後 33 個交易日，≥ 硬失敗門檻 5」。
  今天早上 11:31 那一輪就印了 —— **我自己讀過那行輸出，然後在報告裡寫它不存在。**
- `anchors.rate_limits.handshake_allowlist["^TWOII"]` 在 2026-08-29 就寫下整個失效模式，
  連「**它從 2026-08-29 起會變安靜**」「失敗沒有變好，只是變安靜了」都預測到了。
- 09-01 起的 `_prefetch_history.jsonl` 也在記它。

> **它藏住的方式**：不是缺偵測，是**缺對稱性**。狀態檔的 `handshake` 只寫了
> 「有東西＝那條路壞了」，沒有寫「空的不代表好」。這兩句話的資訊量差很多，
> 而缺的那一句正好是 `^TWOII` 的形狀。**寫報告的人（我）要把兩個段落接起來
> 才看得見它，於是在趕收尾的時候就沒接。**
> 這與 2026-09-01 抓到的表頭問題是同一種：緩解措施存在，只是放在寫程式的人
> 看得到的地方，沒有放在讀的人看得到的地方。

所以只補那一格：`handshake.stale`＝走握手、取數成功、但末日已過硬失敗門檻的那幾條。
判定**整段委外給 `prep_chart._stale()`**，這裡不抄門檻也不另寫一份 ——
兩份實作遲早會漂，而漂的那天 prep 與狀態檔會對同一條序列給出不同答案。
**它是量測不是閘門**（同 09-01 那本帳的理由）：不改門檻、不擋產出，`prep` 那一段仍是主要出口。

### 三、`^TWII`：根因比報告寫的大 —— 是整條台股路線，而且改預設值補不回來

報告寫的是「`^TWII` 快取只有 485 點」。量下去：**走 `fetch_tw_price` 的七條全部一樣。**

| 路線 | 起日 | 跨距 |
|---|---|---|
| `^TWII`／2330／2317／2344／2382／2408 | 2024-09-02 | **2.00 年** |
| 8069.TWO | 2024-09-02 | 1.98 年 |
| GLD／XLE | 2015-01-02 | 11.66 年 |
| SP500／`^KS11`／8035.T／005930.KS | 2016-08-29 | 10.01 年 |
| SOXQ | 2021-06-11 | 5.22 年 |

成因是 `fetch_tw_price.series()` 的 `months: int = 24`，而 `fetch.get()` **從來沒有覆寫過它**。

> **它藏住的方式**：這個上限只存在於一個函式的預設參數裡，
> 而 `anchors.history_limits`——**讀表的人唯一會來找的地方**——從來沒有它。
> BAML 的三年、SOXQ 的成立日都寫在那裡，只有台股的兩年沒有。
> 於是 `scan_moves` 的台股分位被當成跟其他列同一把尺用了，
> 而 2026-09-01 補的 ★ 只治了措辭：**它保證不會被寫成「近三年」，
> 但沒有讓那條序列真的變成三年。**

**而把預設改成 36 不會補到歷史，這是這一條最重要的發現。**
`series()` 在 `have_through` 非空時走 `_months_since()`，只從快取末日數到本月 ——
歷史那一段**永遠不會被要求**。快取的起日會一直停在它第一次被建起來的那一天。
所以拆成兩件事：

1. `anchors.history_limits.tw_route_months`＝36，`fetch.get()` 明傳（管**日常增量的上限**）。
2. `backfill_tw_history.py`（管**歷史**）：強制 `have_through=""` 全量，
   經 `fetch.merge_write()` 的聯集守衛寫回。

為了讓補歷史走同一道守衛，把 `get()` 裡內嵌的聯集寫入抽成 `merge_write()`。
**在腳本裡另寫一份合併，就是再造一次 2026-08-30 那場資料損失** ——
那次的成因正是「同一個意義有兩個實作，而只修了看得見的那一個」。

預設一次補兩條：一條全量 36 個月＝36 次證交所請求，七條全做 252 次，
而 **2026-08-30 的節流事故是 144 次／天造成的**，壞掉的是抓取順序的最後兩個。
`--all` 存在，但那要是一個決定，不是一個預設。

### 三之二、同日更正：36 個月不是 3 年，而它補完之後每個數字都變好了

**上面那個 36 是錯的，實跑第一條就抓到。** 留痕不改寫。

在 Mac 上跑 `--only '^TWII'`：485 → 708 點，起日 2024-09-02 → **2023-10-02**，
資料本身乾淨（遞增、無重複日期，三個 >7 天的缺口全是農曆年：
2024-02-05→02-15、2025-01-22→02-03、2026-02-11→02-23，最大 12 天 ——
**這也順帶把 `SHORT_TOLERANCE_DAYS = 14` 從「推出來的」變成量出來的**）。
接縫處 2024-08-29 → 2024-09-02 連續，沒有斷。

然後兩份實作對同一條序列給出不同答案：

| 判定者 | 拿 2023-10-02 對誰比 | 結論 |
|---|---|---|
| `backfill_tw_history` | 目標 `_target_start(36)`＝2023-10-01 | 差 1 天 → **已夠深** |
| `scan_moves` | 三年切點 2023-09-01 | `short_by_days`＝31 → **★ 還在** |

根因不是容差，是 36 這個數字：**`_months_back(n)` 含本月，而本月不完整**，
所以 36 個月只往回跨 35 個月界。**覆蓋 N 年要 12N+1 個月。** 改成 37。

> **它藏住的方式，是我昨天寫在風險欄裡的那一條真的發生了 ——
> 而且是往「看起來成功」的方向發生的。**
> 補完之後：點數 +223、起日早了 11 個月、`needs_backfill` 說夠深、
> 跨距從 2.00 年變成 2.92 年。**六個數字裡五個都在說成功。**
> 唯一說不對的是 `scan_moves` 的 ★，而那正是 2026-09-01 才加上去的東西 ——
> 沒有它，這個 off-by-one-month 會安靜地留在快取裡，
> 而所有人都會以為台股已經是三年了。
> 當初把兩邊的容差刻意取成同一個 14 天，以為那樣就對齊了；
> **對齊的是容差，不是基準點。** 一個問「有沒有補到我要的月數」，
> 一個問「有沒有覆蓋三年窗口」，兩個問題的答案本來就可以同時是對的。

修法不只是改數字，而是讓它下次是紅字：`backfill_tw_history.selftest_offline()`
新增案例（3）——`_target_start(F.tw_route_months())` 必須 ≤ 今天往回三年。
**有人哪天再填 36，那條會紅。** 同時 `anchors.history_limits` 新增
`tw_route_months_is_12n_plus_1` 把整段沿革寫下來。

代價：`^TWII` 要再補一次（現在判「要補」，因為目標起日變成 2023-09-01），
七條全做由 252 次變成 259 次請求。

### 量測

| 量的東西 | 值 | 怎麼量的 |
|---|---|---|
| 台股路線快取跨距 | 七條全部 1.98–2.00 年，起日全為 2024-09-02 | 逐檔讀 `data/series/*.csv` 首末列 |
| `^TWII` 補歷史（36 個月那次） | 485 → 708 點，起日 2024-09-02 → 2023-10-02，跨距 2.92 年 | Mac 上實跑 `--only '^TWII'` |
| 補完後的資料完整性 | 0 重複日期、嚴格遞增、最大相鄰間隔 12 天（農曆年 ×3） | 逐列讀補完的 `_TWII.csv` |
| 36 個月的缺口 | `short_by_days` ＝ 31（起日 2023-10-02 vs 切點 2023-09-01） | `scan_moves --json` 的 `^TWII` 那一列 |
| 七條補完後 | 全部 2023-09-01 ~ 2026-09-01、3.00 年、0 重複、嚴格遞增 | 逐檔重讀 `data/series/*.csv` |
| 補完後點數 | 728（`^TWII`、2330、2344、2382、2408、8069.TWO）／**727（2317.TW）** | 同上 |
| `^TWII` 驗收 | ★ 消失、`short_by_days` 31 → **0**、`truncated` → `False`、n 707 → 727 | `scan_moves` 文字與 `--json` 兩邊 |
| 補歷史實際請求量 | `^TWII` 兩趟（36＋37）＋ 六條各 37，分四次執行、每次至多兩條 | Mac 上的實跑輸出 |
| 其他路線跨距（對照） | 5.22（SOXQ）／10.01（SP500、`^KS11`、8035.T、005930.KS）／11.66（GLD、XLE） | 同上 |
| `^TWOII` 落後 | 33 個交易日，末日 2026-07-17，落在 `ok`、`handshake.failed` 為空 | `_prefetch_status.json` ＋ `prep_chart._stale()` |
| `handshake.stale` 實算 | 1 筆（`^TWOII`，「落後 33 個交易日，≥ 硬失敗門檻 5」） | 拿今天的狀態檔餵 `_handshake_stale()` |
| Brent 帳 | 2 輪，末日皆 2026-08-25，「沒動（連續 1 輪）」 | `prefetch.py --history DCOILBRENTEU` |
| 補歷史請求量（37 個月） | 一條 37 次；預設批次 2 條＝74 次（~1 分 14 秒）；全做 259 次 | `backfill_tw_history.py --dry-run` |
| 待補條數 | 改 37 之後 7／7（`^TWII` 補過一次但只到 36 個月，仍要再補） | 同上 |

### 三之三、補完之後留下的一個問號：`2317.TW` 少一天

七條補完後全部是 2023-09-01 ~ 2026-09-01、3.00 年、0 重複、嚴格遞增，
`>7` 天的缺口一律只有三個農曆年（10／12／12 天）。**只有 `2317.TW` 是 727 點，其餘六條 728。**

逐日比對：它比 `^TWII` 的交易日曆**正好少 2025-07-30 一天**，其餘完全相同。
那天市場是開的（`^TWII` 收 23,461.72、`2330.TW` 收 1,155.00），是鴻海自己沒有那一筆。

**這是補歷史之前就存在的**：補之前 2317 在 2024-09-02 起的窗口是 484 點、其餘六條 485，
而 2025-07-30 就落在那個窗口裡。聯集守衛把它原樣保留下來，**沒有製造也沒有修補**。

**分不出來是哪一種**：可能是鴻海當天真的沒有成交，也可能是證交所那一個月的回傳漏了那一列。
要判得回去對那一個月的原始回傳，而那需要連外。**所以這裡只記錄，不下結論** ——
一天佔 0.14%，目前沒有任何已發布的圖用到它（今天那期用 `2317.TW` 的窗口是 2026-07-01 起）。
下一輪若要追，查法是拿 `_twse_month('2317', 2025, 7)` 的原始回傳看那一列在不在。

### 怎麼驗的

`MODIFY.md` 的驗證清單全跑，全數通過：`py_compile`（tools／checks／systems／kbcore／
scripts/chart 全部）exit 0；檢查自檢 fixture 與 near_miss 兩側 **0 失敗**；
`build_series --selftest`、`fetch --selftest-cache`（8 條）、
`fetch_tw_price --selftest-offline`（7 條）、`scan_moves --selftest`、
`backfill_tw_history --selftest-offline`（新增 8 條，含 12N+1 那條）全過；
`chart_verify` 對 2026-09-02 仍是 **17 PASS · 2 WARN · 0 FAIL · 0 SKIPPED · 0 ENV**，
兩條 WARN 與改動前逐字相同；29 份日檔全部可 `json.load`；`anchors.json` 可 `json.load`；
`index.html` 抽 `<script>` 後 `node --check` exit 0；兩個 repo 的符號連結各為 0。

**`merge_write()` 的抽取由既有的 `--selftest-cache` 證明是行為保存的** ——
那八個案例裡有一條正是「回傳的是合併後的完整序列」，抽取當中一度寫錯
（`get()` 回傳用到的 `dates`／`merged` 沒有被傳回來），**是這個 fixture 當場抓到的**，
不是靠讀程式碼看出來的。

`backfill_tw_history.py` 的 `--dry-run` 在沙箱跑過（不連外），
七條全部被正確辨識為要補、代號從**檔頭**而非檔名讀出。
**全量那一段沒有實跑過** —— 沙箱連不到證交所，見下面的風險。

### 怎麼倒回去

四個改動彼此獨立：

1. `tw_route_months` —— 從 anchors 刪掉那個鍵，`fetch.tw_route_months()` 自己回退 24，
   行為與今天之前逐字相同。**回退值刻意是「現狀」不是「更深」**，
   因為更深會在無人值守的預抓裡悄悄放大請求量。
2. `merge_write()` 的抽取 —— 純重構，`--selftest-cache` 是它的回歸網。要倒就把
   函式體貼回 `get()`；**但補歷史腳本會跟著壞，兩者要一起倒。**
3. `backfill_tw_history.py` —— 刪掉即可。沒有任何東西 import 它，
   也不在任何排程或 launchd 裡，**它只在有人手動跑的時候存在**。
4. `handshake.stale` —— 拿掉 `_handshake_stale()` 那一行呼叫。
   沒有任何檢查在讀這個欄位（`checks/chart.py` 的 `_prefetch_fresh` 只讀
   `finished`／`ok`／`requested`／`host`），刪掉不影響任何判定。

### 當時已知的風險

- **補歷史那一條的全量路徑沒有實跑過。** 沙箱連不到證交所，所以
  「強制全量 → 拿到 36 個月 → 聯集寫回」這條路只驗到邏輯，沒有驗到真實形狀。
  **`MAIN.md` 的硬規矩說「進每日關鍵路徑的程式碼都先實測過」** ——
  這支不在每日關鍵路徑上（手動、一次性），所以我判斷可以先交出去，
  **但這是一個判斷，不是一個豁免**。第一次在 Mac 上跑務必先 `--only '^TWII'` 單條，
  對完起日與點數再放第二條。
- **37 是對齊出來的，不是量出來的。** 依據是「跟 `BAMLxxx_years` 與 `scan_moves`
  的三年窗口對齊」，不是「台股資料只有這麼多」或「證交所撐得住這麼多」。
  **而第一次對齊就對錯了**（填 36），見上面的同日更正 —— 現在有回歸案例守著。
  真正的天花板是節流，而**節流的門檻我們沒有量過** ——
  只知道 144 次／天會壞（2026-08-30），不知道 72 次會不會。
- ~~**補完之後 `scan_moves` 的台股 ★ 會消失，而那正是要盯的驗收點。**~~
  ~~★ 消失代表樣本真的變成三年了；若補歷史沒生效而 ★ 也消失了，那是更糟的狀況。~~
  **撤回：這條寫對了一半，而錯的那一半當天就實現了。**
  真的發生的是第三種——**補歷史生效了、★ 也沒消失**，因為兩份實作量的不是同一件事
  （目標月數 vs 三年窗口），而不是用了不同的容差。見上面的同日更正。
  現在 `^TWII` 補到 37 個月之後 ★ 應該消失，**這仍然是驗收點**，
  只是「★ 沒消失」現在有第二種解釋要先排除：先跑 `--dry-run` 看它判要不要補。
- **`handshake.stale` 讓 `^TWOII` 從「安靜」變成「每天都在的一行」。**
  一條每天都響而且短期內不會好的訊號，會被習慣成背景 ——
  這正是 `daily_trading_days_source` 記過的那種失效。
  它現在可以接受，因為那一格本來就沒有東西；**但如果三個月後它還在，
  該問的不是「要不要消音」，是「還要不要留 `^TWOII` 在允許清單裡」**。
- **`_handshake_stale()` 吞例外只印一行。** 與 `_append_history()` 同一個取捨
  （記帳不該擋產出），代價是**這一格可能無聲地變成空的**，
  而「空的」與「今天沒有停滯的序列」在輸出上長得一模一樣。

## 2026-09-01（二）｜表頭斷言了每一列都沒有的東西；而要判 Brent 的節奏時，帳是空的

這一輪從當期執行報告的三條「下一輪要修」進來。**量完之後有兩條要改判**——
一條證據不足不該動，一條根本不是問題。真正該修的第三條，
以及為第一條補上它一直缺的那本帳。

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `scripts/chart/scan_moves.py` | 新增 `sample_window()` 與 `_cut_date()`；文字輸出表頭改印「要求近 N 年」、逐列標樣本起日與實際年數、短樣本加 ★ 與表尾說明；JSON 列新增 `span_years`／`truncated`／`cut`／`short_by_days`；selftest 增五個案例；docstring 補 2026-09-01 那一段 |
| `scripts/chart/prefetch.py` | 新增 `HISTORY`＝`data/_prefetch_history.jsonl`、`_append_history()`（每輪 append 一行末日）、`_show_history()` 與 `--history [id]` 離線查法 |
| `chart/anchors.json` | `freshness` 新增 `release_cadence_ledger`：帳在哪、為什麼要有、以及 `DCOILBRENTEU` **懸而未決**不要照印象改門檻 |
| `skills/chart/SKILL.md` | 第 2 步補「★ 是要照著改措辭的」 |
| `skills/maintain/chart/FILES.md` | 補 `scan_moves.py`、`_prefetch_status.json`、`_prefetch_history.jsonl` 三列 |

### 一、表頭印「近 3 年分位」，而 `^TWII` 那一列只有 2.0 年

`scan_moves.py` 的檔頭 docstring **從第一版就寫著**「兩個都叫『近三年分位』，
但不是同一把尺」，`--json` 也逐列帶著 `since`。而人在看的那個文字輸出
把 `since` 丟掉了，只留 `n=`。

> **它當初藏住的方式**：緩解措施存在（`n` 與 `since`），只是放在**寫程式的人**
> 看得到的地方，沒有放在**讀表的人**看得到的地方。
> 表頭那句「近 3 年分位」是一句斷言，而它對 `^TWII` 是假的 ——
> 要拆穿它，讀者得先知道一年有幾個交易日，再把 `n=483` 換算回兩年。
> **一個要靠讀者自己心算才發現的錯，就是一個每天都在賭的錯。**
> 2026-09-01 那一輪賭贏了（當期完全沒有引用台股分位），這不構成證據。

修法是逐列把實際樣本印出來，短於要求的加 ★ 並在表尾單獨列一行。

**第一版的門檻寫錯了，當場就抓到**：原本逐字比 `since > cut`，於是
`BAMLH0A0HYM2`（首筆 2023-08-29、切點 2023-08-28）差一天就被標成短樣本 ——
**一條在資料完全正常時也會響的警示，跟沒有警示一樣**，正是
`anchors.freshness.daily_trading_days_source` 記過的那種失效。
改成容差 `SHORT_TOLERANCE_DAYS = 14`（台股農曆年可連休九天加前後週末約十一天，
而三年窗口裡差兩週是 0.4%，不足以構成另一把尺），並把這個假警報寫成 selftest 案例（3）。

### 二、要判 Brent 是不是週頻發布，手上只有三筆互相矛盾的觀測

執行報告建議「把 Brent 納入週頻門檻，或承認能源只有 ETF 代理」。**兩個都不做。**

湊得出來的證據只有三筆：日檔 2026-08-21 見末日 08-18（落後 2 個交易日）、
日檔 08-27 見 08-25（落後 2 個交易日）、09-01 見 08-25（落後 5 個）。
**08-27 那一筆就否掉了「固定週頻發布」**——H.10 那兩條的特徵是每週一次、
期間完全不動，而 Brent 在 08-27 是新鮮的。快取裡觀測日的間隔也是日頻
（間隔 1 天 2,342 筆、3 天 552 筆＝週末）。所以現在看起來像停更或延遲，
而三筆分不出是哪一種。

> **真正的發現不是 Brent，是那本帳不存在。**
> `_prefetch_status.json` 每天被覆寫，所以「某條序列的末日多久跳一次」
> 在這套系統裡**從來沒有任何資料可以回答**。
> `weekly_release_source` 當初為 H.10 解同一題時靠的是連續兩天手動比對；
> 同一個問題隔十天再問一次，手上還是什麼都沒有 ——
> **問題不在那兩次都很辛苦，在於第三次會一樣辛苦。**
> 日頻與週頻**在單一輪次看起來完全一樣**，這正是需要跨輪次的帳才分得出來的東西。

所以：不改任何門檻，改成開始記帳。`prefetch.py` 每輪 append 一行到
`chart-of-the-day/data/_prefetch_history.jsonl`，查法 `prefetch.py --history <id>`。
**刻意沒有任何檢查在讀它**——它是量測不是閘門；帳上有兩三週之後再判 Brent。

一行一輪（不是一行一序列）是因為 `data/` 整個目錄進版控，
append-only 的一行是這裡能產生的最小 diff（狀態檔每天是整檔重寫）。
`_append_history()` 吞例外只印一行：**記帳失敗不可以擋住預抓**。

**順帶解掉的一件事（但這一版沒有去接）**：回測舊期時
`chart.prefetch_fresh` 一定回 SKIPPED，訊息是「狀態檔已被後來的輪次覆寫 ——
這一輪用的是哪一份快取，現在查不到了」（實測 2026-08-26 回測）。
那句話從今天起不再為真：帳裡有每一輪的末日。**但檢查還是讀狀態檔，沒有改。**
要不要讓 `_prefetch_fresh` 在狀態檔對不上時退回查帳，是下一輪的題目 ——
這一場只拿到「記帳」的確認，沒有拿到「改檢查」的確認，
而**順手多改一條檢查，就是順手改掉一條每天在守門的東西**。

### 三、`series_cap` 的「刻意用滿」宣告——撤回，我判斷錯了

執行報告說這條 WARN「每次都要靠執行報告解釋一次」。盤 25 期 125 張圖：
用滿 4 條的只有 **4 張（3.2%）**——2026-08-22、08-24、08-26、09-01。
條數分布是 0 條 30 張、1 條 11、2 條 41、3 條 39、4 條 4。

**這不是每次都響的警示，是一年響幾次的警示。** 加一個「刻意用滿」的宣告欄位
等於給一條稀有而且有資訊量的警示裝消音器，而消音器一旦存在就會被順手用掉。
不改。

### 量測

| 量的東西 | 值 | 怎麼量的 |
|---|---|---|
| 用滿 4 條序列的圖 | 4／125 張（3.2%） | 掃 `data/2026-*.json` 全部 charts 的 `len(series)` |
| Brent 末日觀測 | 3 筆（08-21→08-18、08-27→08-25、09-01→08-25） | 掃日檔的 `series_spec.id == DCOILBRENTEU` ＋ 當天狀態檔 |
| Brent 觀測日間隔 | 1 天 2,342／2 天 5／3 天 552／4 天 41／5 天 15／6 天 1 | 快取 CSV 全序列逐日差 |
| `^TWII` 分位樣本 | 2024-09-02 起、2.0 年、n=483 | `scan_moves --json` |
| 歷史帳一行的大小 | 1,113 bytes（47 條序列）≈ 400 KB／年 | `wc -c` 補完第一行之後 |
| 假警報那一筆 | `BAMLH0A0HYM2` `short_by_days = 1` | 修門檻前後各跑一次文字輸出 |

`_prefetch_history.jsonl` 的第一行是**用當天的 `_prefetch_status.json` 補的**
（2026-09-01T11:03:20 那一輪，內容與 `_append_history()` 會寫的逐欄相同）——
預抓 11:00 已經跑過，這一版才寫出來，不補的話帳會從隔天才開始。

### 怎麼驗的

`MODIFY.md` 的驗證清單全跑，全數通過：`py_compile`（tools／checks／systems／kbcore／
scripts/chart 全部）exit 0；檢查自檢 fixture 與 near_miss 兩側 **0 失敗**；
`build_series --selftest`、`fetch --selftest-cache`（8 條）、
`fetch_tw_price --selftest-offline`（8 條）、`scan_moves --selftest`（新增 5 條）全過；
`chart_verify` 對 2026-09-01 仍是 **17 PASS · 2 WARN · 0 FAIL · 0 SKIPPED · 0 ENV**
（兩條 WARN 與改動前逐字相同，證明沒有順手動到判定）；
28 份日檔全部可 `json.load`；`anchors.json` 可 `json.load`；
`index.html` 抽 `<script>` 後 `node --check` exit 0；兩個 repo 的符號連結各為 0。

`--history` 三種形態各跑一次：**空帳**（印「還沒有末日歷史……不是壞掉」）、
**有帳**（1 輪）、**那一輪沒抓到的序列**（`^GSPC` 印「✗ 那一輪沒抓到 (failed)」）。

**沒有動 `checks/chart.py`、`chartkit.py`、`publish.py` 與 `staged_paths`**，
所以那三項條件式驗證（回測舊期、實際看圖、`/tmp` 端到端）本輪不適用。

### 怎麼倒回去

三個改動彼此獨立，可以分開倒：

1. `scan_moves.py` —— 還原該檔即可。它只被執行輪次的第 2 步呼叫，
   沒有任何檢查或程式讀它的輸出，倒回去不影響已發布的任何一期。
2. `prefetch.py` 的記帳 —— 拿掉 `_append_history()` 那一行呼叫就停止長帳；
   `_prefetch_history.jsonl` 留著不會有人讀（沒有檢查在讀它），刪掉也沒有下游會壞。
   **`--history` 與 `_show_history()` 是純讀，倒不倒都無害。**
3. `anchors.freshness.release_cadence_ledger` —— 純文字鍵，
   沒有任何程式讀它（`checks/chart.py` 的 `_freshness` 只取
   `weekly_release_series`／`weekly_release_from`／四個門檻數字），刪掉不影響判定。

**沒有改動任何門檻數字，也沒有改動任何已發布的日檔。**

### 當時已知的風險

- **`SHORT_TOLERANCE_DAYS = 14` 是推出來的，不是量出來的。** 依據是「台股農曆年
  可連休九天加前後週末」這個上界，不是實測過的假警報分布。
  真正短兩週的快取會被判成「同一把尺」而不出聲；三年窗口裡那是 0.4%，
  我判斷可接受，**但這是一個判斷，不是一個量測**。要收緊得先量各序列
  首筆與切點的實際落差分布 —— 而那份分布現在可以從新的那本帳長出來。
- **那本帳一天只長一行，所以它要兩三週才有話說。** 在那之前
  `--history` 印出來的東西看起來會很空，**而「帳很空」與「序列很穩定」
  在輸出上長得一樣**。判 Brent 之前先看輪次數。
- **帳沒有輪替機制。** 每年約 400 KB，五年 2 MB，進 GitHub Pages 的 repo。
  現在不處理，但若哪天 `data/` 的體積成為問題，這是其中一個來源。
- **`_append_history()` 吞例外。** 寫不成只印一行、預抓照樣成功 ——
  這是刻意的（記帳不該擋產出），代價是**帳可能無聲地缺幾行**。
  缺行的樣子與「那幾天沒跑預抓」在 `--history` 上長得一樣，
  要分辨得回頭對 `usage.csv` 或 launchd 日誌。
- **`^TWII` 的 ★ 治的是措辭，不是樣本。** 台股快取仍然只有兩年，
  短樣本的分位本身還是比較不穩；★ 只保證不會被寫成「近三年」。

## 2026-08-30（日）｜快取被自己刪掉了一段，而預抓說它 ok

這一輪從執行報告的兩條「下一輪要修」進來，追下去發現**那兩條是同一場故障的兩張臉**，
而其中安靜的那一張已經造成了資料損失。另外順手清掉四件從第 2 步漂移盤點掉出來的東西。

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `scripts/chart/fetch.py` | `get()` 改成**與快取取聯集再寫**（只能長不能縮）；末日倒退拋新的 `SeriesRegressed`；新增 `read_cache()`／`cached_last()`；新增 `--selftest-cache` 五個回歸案例 |
| `scripts/chart/fetch_tw_price.py` | `series()` 加 `have_through` 增量取數（失敗自動退回全量）；新增 `_months_since()`、`selftest_offline()` 與 `--selftest-offline`；CLI 加 `--have-through` |
| `scripts/chart/prep_chart.py` | 「末日最舊的五條」改成 `_stale()`：照日／週／月**各自的**門檻分成硬失敗與警示，硬失敗逐條列、警示只給摘要 |
| `checks/chart.py` | `_series_freshness` 日頻改以交易日計（新 `_weekdays_after()`），帶生效日；`covers`／`blind_to`／fixture／near_miss 一起更新 |
| `chart/anchors.json` | `freshness` 新增 `daily_counts_trading_days`／`trading_days_from`／兩段沿革；`kinds.range_area_is_heavy` 更正結尾那句錯誤預言 |
| `chart/BRIEF.md` | 第三節「不存 option」整段更正並留痕 |
| `skills/chart/SKILL.md` | 第 6 步更正 option；第 7 步加 `window.to` 秒精度；第 9 步**首次寫進 sidecar 那一步** |
| `scripts/chart/RUN-PROMPT.md` ＋ 排程 prompt | 用量那一節指到 sidecar 並附上量測依據 |
| `metrics/MEASURE.md` | 兩處過期宣稱更正，補上七套的 `bounded` 實際分布 |
| `skills/maintain/chart/MAIN.md`／`MODIFY.md` | 欄位名錯字；第 2 步加「快取有沒有變短」；驗證清單加兩支離線自檢 |

### 一、`2408.TW` 與 `2382.TW` 是同一場故障，而安靜的那一張臉刪掉了資料

執行報告寫的是「`2408.TW` 今天第一次回『一筆都沒抓到』」。追下去：

- **2026-08-26 已發布**的 `taiex-quarter-line-without-the-king` 畫得出廣達（`2382.TW`），
  46 點、末日 2026-08-25。
- **2026-08-30 的快取**是 441 點、末日 **2026-06-30**；同期 `2330.TW` 是 483 點。
  差 42 點 ≈ 七、八兩個月的交易日。
- 而預抓把 `2382.TW` 算成 **`ok`**。

機制是三行程式接在一起：`_twse_month()` 在 `stat != "OK"` 或沒有 `data` 時**回空 list**
（註解寫著「非交易月回空 list，那不是錯誤」——對「上個月」那句是對的，對「這個月」不是）；
`series()` 每次**從頭重建 24 個月**，於是尾端兩個月的空缺直接變成序列變短；
`get()` 用 `open(path, "w")` **整檔覆寫**。

> **它當初藏住的方式**：`2408.TW` 24 個月全空 → `series()` 拋錯 → 寫入根本沒執行 → 快取完好、失敗大聲。
> `2382.TW` 只有尾端兩個月空 → 沒拋錯 → 快取被覆寫、失敗安靜。
> **大聲的失敗保護了快取，安靜的失敗銷毀了快取。** 方向反了，而且反得很合理：
> 沒有人會為「成功回傳」寫守衛。

修法不是讓它拋錯就好，是**兩件事一起做，順序不能反**：先與快取取聯集寫回（資料保得住），
再判末日有沒有倒退、倒退就拋 `SeriesRegressed`（失敗仍然大聲，落進預抓的 `failed`）。
只做前者會變成又一個安靜的失敗；只做後者則資料照樣沒了。

**同一個守衛順便補掉第二張臉**：`build_series.materialize()` 會用圖上的 `since` 呼叫
`get()`（例如 `get("SOXQ", since="2026-05-29")`）。當天若預抓跑過，檔頭日期相同會走快取捷徑
而逃過一劫；**預抓沒跑的那天就會把整條 SOXQ 的歷史截成三個月**。這一條到今天為止沒有真的
發生過，`--selftest-cache` 的案例 3 就是它。

### 二、根因是請求量，而抓取順序是證據

台股代號的抓取順序是 `^TWII, 2330, 2317`（CORE）→ `2344, 2382, 2408`（`recent_ids()` 排序後）。
**壞的正是最後兩個，而且嚴重度隨順序遞增**：`2382` 只有尾端兩個月回空，`2408` 全部 24 個月回空。
前四個完好。6 個代號 × 24 個月 ＝ **每天 144 次證交所請求**，而 `anchors.rate_limits`
只訂了「每次間隔 1 秒」，沒有訂總量，也沒有對 `stat != "OK"` 退避
（熔斷只認訊息裡的 `429`，而證交所節流時回的是正常 JSON 加上非 OK 的 `stat`）。

**那是累積節流的形狀，不是代號的形狀。** 所以改增量取數：`get()` 把快取末日交給
`series(have_through=...)`，只補那個月起到本月。同樣六條約 6–8 次請求。
含末日當月而不是從下個月開始，否則會漏掉月中那幾筆。

**沒有量到的部分不寫成已知**：我在沙箱裡打不到證交所（出口只通 pypi），
所以「是節流不是代號」目前是**最強的假說**，不是實測結論。決定性測試一行：

```
python3 ~/kb-core/scripts/chart/fetch_tw_price.py 2408 --months 1
```

通 → 節流成立；不通 → 才是代號本身，那時要查的是證交所的 `stockNo`。

### 三、`chart.series_freshness` 七成時間在響

近十期實測：**七期 WARN、三期 PASS**（PASS 的是 08-21、08-25、08-27）。
原因是結構性的 —— FRED 日頻慢一個交易日，於是週六必然落後 2 個日曆日、
週日與週一落後 3 個，而門檻用日曆日在量。**資料完全正常，是尺不對。**

這與 `weekly_release_source` 是同一題（「同一份規範自己禁止自己」），只是那次只替
H.10 那兩條解掉。**一條七成時間都在響的 WARN，跟一條永遠 SKIPPED 的檢查是同一種失效**：
真的落後四天那天，看起來跟平常一模一樣。

改以交易日計，門檻數字不動、只換尺，帶 `trading_days_from: 2026-08-31`（舊期不回溯）。
換算實測（`_weekdays_after` 六個案例全過）：

| 情境 | 日曆日 | 交易日 | 判定變化 |
|---|---|---|---|
| 週日 08-30 對 FRED 末日 08-27 | 3 | **1** | WARN → PASS |
| 週日 08-30 對股價末日 08-28 | 2 | **0** | WARN → PASS |
| 週一 08-31 對上週五 08-28 | 3 | **1** | WARN → PASS |
| **週三 08-26 對末日 08-24** | 2 | **2** | **維持 WARN** |
| 落後整整一週 | 9 | **5** | 維持硬失敗 |

**假警報消失，牙齒還在** —— 週三只有週一的資料，本來就是落後兩個交易日。

### 四、`prep` 的「末日最舊的五條」把硬失敗擠出了畫面

舊寫法按字串排序取前五。2026-08-30 實測它印出來的是 `2382.TW`（06-30）加四條月頻 FRED
序列（07-01）——**那四條對月頻門檻完全正常**，而真正硬失敗的 `^TWOII`（07-17、落後 44 天）
排第六，**一次都沒有被印出來**。不是「沒有標示」，是根本不在畫面上。
`2382.TW` 雖然有出現，但跟旁邊四條長得一模一樣。

改成照各自門檻判定：硬失敗逐條列，警示只給按末日分組的摘要。
**警示為什麼不逐條列**：換完之後今天警示有 32 條（多數只是日曆日在週末的必然落後），
逐條列會反過來把三條硬失敗埋掉 —— 那等於把同一個病換一個地方犯。
門檻與交易日換算都**從 `anchors` 與 `checks.chart._weekdays_after` 讀**，不在 prep 再寫一份。

### 五、「日檔不存 option」錯了十天，而它寫在「什麼算對」的正本裡

`BRIEF.md` 第三節、`SKILL.md` 第 6 步、`anchors.kinds.range_area_is_heavy` 三處都說不存。
**實測 23 份封存日檔，每一份的 5 張圖都有 option**，近十期穩定佔檔案 21–23%（08-06 那期 50%）。
正確的沿革就在本檔 2026-08-20 深夜〈架構改判：兩軌都留〉：`stored_option` 當時改回 true、
`chart.no_stored_option` 換成 `chart.option_matches_spec`。**anchors 與程式跟上了，那三處沒有。**

> **它當初藏住的方式**：錯的文件不會讓任何檢查變紅。而這一份是「什麼算對的產出」的正本 ——
> 照它做把 option 拿掉，`chart.option_matches_spec` 那四條從真實事故反推的斷言會整組失效，
> **而失效的樣子是「檢查全綠」**（沒有 option 就沒有東西可以驗）。

順帶更正 `range_area_is_heavy` 結尾那句「不存 option 之後這一項會直接消失」——
那個前提從來沒有成立過。體積要算進 `anchors.size` 的預算裡：2026-08-30 那期 232 KB，
離 `json_warn_kb` 250 只剩 18 KB。

### 六、用量那一步以前不在任何文件裡

`usage.csv` 盤點：chart **6 列 `sidecar`、4 列 `commit`**（advisory 4 `sidecar`／7 `window`，
podcast 9 列全 `commit`）。`sidecar` 是可信度最高的那一級，`commit` 切的是 publish 成功的時刻、會偏晚。
差別不在於那幾天比較忙，而在於**這一步沒有寫在 SKILL 也沒有寫在 RUN-PROMPT** ——
六列是輪次自己讀完 `MEASURE.md` 後決定寫的，四列是沒決定的。
**一個每天都要靠執行者自己想起來的步驟，就是一個每天都在賭的步驟。**
現在寫進 SKILL 第 9 步（含完成條件：`usage.csv` 最後一列的 `bounded` 要是 `sidecar`）。

`MEASURE.md` 兩處過期宣稱一併更正（「只有 advisory 的正本有這一步」、
「七套裡只有 advisory 的日檔帶 `window`」——chart 自 08-25 起每期都有）。

### 量測

| 量的東西 | 值 | 怎麼量的 |
|---|---|---|
| 封存日檔存 option 的比例 | **23/23 份、每份 5/5 張** | 逐檔 `json.load` 數 `'option' in c` |
| option 佔日檔體積 | 近十期 20.4–23.1%，全期 20.4–50.1% | `len(json.dumps(option))` ÷ 檔案大小 |
| `series_freshness` 近十期 | **7 WARN／3 PASS** | 逐份執行報告的 `N PASS · N WARN` 那一行 |
| 台股每日請求數 | **144**（6 代號 × 24 月） | `targets()` 順序 × `_months_back(24)` |
| 增量之後 | 約 6–8 | `_months_since(今天, 24)` ＝ 1 個月／代號 |
| `2382.TW` 遺失的點數 | **42**（483 → 441） | 與 `2330.TW` 同期比對 |
| `usage.csv` 的 `bounded` 分布 | chart 6 sidecar／4 commit | `collections.Counter((system, bounded))` |
| `prep` 改法前後 | 硬失敗 0 條可見 → 3 條逐條列（08-31 起 2 條） | 實跑 `prep_chart.py` 與 `prep_chart.py 2026-08-31` |

### 怎麼驗的

- `python3 -m py_compile tools/*.py checks/*.py systems/*.py kbcore/*.py scripts/chart/*.py`
- 檢查自檢（fixture 與 near_miss 兩側）**0 失敗**
- `scripts/chart/fetch.py --selftest-cache` **5 案 8 斷言全過**
- `scripts/chart/fetch_tw_price.py --selftest-offline` **8 斷言全過**
- `scripts/chart/build_series.py --selftest`
- `_weekdays_after` 六個換算案例全過（表在第三節）
- `tools/chart_verify.py` 對 2026-08-30 無非預期 FAIL；並對 08-29 回測確認
  **生效日之前仍走日曆日那條**
- 兩個 repo `find . -type l` 歸零；`anchors.json` 與全部 `data/*.json` 可 `json.load`

### 怎麼倒回去

- 交易日門檻：`anchors.freshness.daily_counts_trading_days` 設 `false`，
  或把 `trading_days_from` 改成未來日期 —— **程式不用動**，這是它帶生效日的用意。
- 增量取數：`fetch.py` 那一行改回 `TW.series(ident)`（不傳 `have_through`），
  立刻回到全量重建。合併守衛與它是獨立的兩件事，可以只退一邊。
- 合併守衛：`get()` 末尾那個 `raise` 拿掉就退回「只合併不報錯」；
  整段拿掉才會回到覆寫。**不建議** —— 那正是這一輪要修的東西。
- 文件類全部是純文字，`git revert` 該檔即可。

### 當時已知的風險

1. **增量取數今天沒有實測過。** 沙箱出口只通 pypi，打不到證交所。
   明天 11:00 的預抓是它第一次跑真的。使用者選擇「直接上線但寫成壞不了的形狀」：
   增量拿不到東西會自動退回全量，而合併守衛保證快取不會變短，**最壞情況是白跑一趟**。
   **驗收方式要能分辨「沒生效」與「生效但沒效果」**：看預抓的耗時
   （今天 9 分 07 秒，六條台股各 24 個月是其中的大頭）與 `2408.TW` 還在不在 `failed`。
   若耗時明顯下降而 `2408` 仍失敗 → 增量生效了但根因不是節流，回頭查代號。
2. **交易日不認國定假日。** 台美行事曆不同，連假之後仍會多算一到兩個交易日。
   記在 `anchors.freshness.trading_days_blind_to`，沒有引入行事曆相依。
3. **月頻門檻有同一個病，這一輪沒有動。** `gap_days // 30` 算的是經過幾個月，
   不是漏了幾次發布：8 月底手上有 7 月的 CPI 是完全正常的，卻一律判 2 期＝WARN，
   於是五條月頻序列每個月下旬固定變黃。要改它需要跟這次一樣先量一遍，**不要順手改**。
4. **`2382.TW` 已經丟掉的那 42 個交易日，守衛救不回來** —— 它只保證從現在起不再變短。
   來源恢復之後全量重建會把它們補回來，或在 Mac 上跑
   `python3 ~/kb-core/scripts/chart/fetch_tw_price.py 2382 --months 24` 手動補。
5. **證交所熔斷仍然只認 `429`**。節流時回的是非 OK 的 `stat`，`streak` 抓不到。
   增量把請求量壓下去之後這件事的急迫性降低，但洞還在。

## 2026-08-29（六）｜清掉六件積欠的維護，其中三件都是「綠燈的失效」

這一輪處理的六項全部來自 08-25 至 08-29 的執行報告，**沒有一項是新發現的**——
它們每天都被寫進報告，然後每天原樣留到隔天。這件事本身就是這一輪最值得記的：
**寫進報告不等於進了修復佇列。**

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `requirements.txt` | 新增 `yfinance`（握手客戶端），連同 12 個相依的代價寫在原地 |
| `chart/anchors.json` | `known_exceptions.qa_disposed_from` `null` → `2026-08-25`；`rendering.legacy_json_format` 新增；`kinds._pick._anti` 補 scatter 零線那條 |
| `kbcore/repo.py` | 新增 `day_json()` 與 `write_day_json()`——日檔序列化的唯一的家 |
| `tools/publish.py` | `body` 改走 `day_json()` |
| `scripts/chart/_repo.py` | 把 kb-core 根加進 `sys.path`（讓 chart 腳本能 import `kbcore`） |
| `scripts/chart/render_day.py`／`build_series.py`／`rebuild_option.py` | 三支的寫檔全部改走 `write_day_json()` |
| `scripts/chart/chartkit.py` | 新增 `_date_axis()`；`_label_slots` 改跨軸；scatter 零線改讀 `ch.zero_line` |
| `skills/chart/SKILL.md` | 第 4 步補上 `about.qa_dispositions` 的確切形狀 |
| `scripts/chart/RUN-PROMPT.md` ＋ 排程 prompt | exit 11 的處置補上「先問那一天真的發布過嗎」 |

### 六件事各自「當初藏住的方式」

1. **yfinance 從來沒有被宣告過。** 握手那條路 08-22 就寫好了，`anchors` 登記了五條代號，
   `fetch.py` 也實作了——**唯獨沒有人把套件裝進去**。四天的執行報告都寫著
   「連續第 N 天同一個原因」，把症狀當成新聞記了四次。
   **藏住的方式**：失敗是大聲的（`handshake.failed` 每天都有東西），
   但它每天長得一模一樣，於是變成背景噪音。
   **`requirements.txt` 沒列的東西，不會有人幫你裝。**

2. **`qa_disposed_from` 空轉了五天。** SKILL 第 4 步實際上從 08-25 起每一期都在寫
   `about.qa_dispositions`，而檢查每天回 SKIPPED。
   **藏住的方式**：**一條永遠 SKIPPED 的檢查，與一條不存在的檢查，在輸出上長得一模一樣。**
   兩者都不會變紅，也都不會擋任何東西。

3. **日檔有兩種寫法，而守衛比的是字串。** `publish.py` 寫 `indent=1`，
   `render_day`／`build_series`／`rebuild_option` 三支寫 compact。
   **藏住的方式**：症狀是 exit 11「已存在且內容不同」，
   而 exit 11 的字面意思是「已發布的一期就是已發布的樣子」——
   **一個指向錯誤結論的正確訊息**。08-29 那輪差一點就去掛一份不存在的 errata。
   更糟的是 `rebuild_option.py`：它是修既有封存的唯一合法工具，
   卻會把封存整份重排，**資料沒變而 diff 是全檔重寫**。

4. **x 軸 formatter 與 locator 各自決定、沒有人對過帳。** locator 是自動的，
   formatter 被寫死 `%y/%m`，於是 49 個交易日的窗口印出 `26/07、26/07、26/08、26/08`。
   **藏住的方式**：檢查程式看不到像素；而長窗口的圖（大多數）完全正常，
   只有短窗口會現形。修法不是「標籤去重」——**去重會讓刻度消失，刻度是對的、格式才是錯的**。

5. **末值標籤的讓位以軸為鍵，而疊印跨軸。** 左右軸各一個清單，兩條線永遠不互相讓位。
   **藏住的方式**：08-28 撞上時是**換掉一條序列**繞過去的，
   當期圖看起來沒事，缺陷因此留下來——**繞過去的缺陷不會出現在任何紅字裡**。

6. **scatter 的零線是反方向的雙軌漂移。** 靜態軌無條件畫 `axhline(0)`＋`axvline(0)`、
   不讀 `zero_line`，互動軌卻老實走 `_apply_zero_line()`——**同一張圖 PNG 有、網頁沒有**。
   **藏住的方式**：08-24 那張 scatter 兩軸都是報酬率、原點有意義，看起來沒事；
   08-25 兩軸都是水準值，620 個點被壓進畫面六分之一，而檢查全綠
   （17 PASS · 1 WARN · 0 FAIL）。`option_matches_spec` 只問
   「option 有沒有忠實編碼 spec」，**它從來不問 PNG 有沒有多畫東西**。

### 怎麼驗的（全部是當場量的，沒有估算）

- `py_compile` 五個目錄、檢查自檢（fixture ＋ near_miss）**0 失敗**、
  `build_series.py --selftest` 通過。
- **`chart_verify` 2026-08-29：`17 PASS · 1 WARN · 0 FAIL · 1 SKIPPED`
  → `18 PASS · 1 WARN · 0 FAIL · 0 SKIPPED`。** 唯一的 SKIPPED 變成 PASS，
  這正是第 2 項的預期效果，沒有第二個檢查跟著動。
- 生效日回測：`chart.qa_disposed` 在 08-24 回 SKIPPED（早於生效日）、
  08-25／26／28／29 全部 PASS（1/1、6/6、6/6、1/1 筆）。08-25 之前那 12 期
  「有旗標、零處置」照 MAIN.md 的規矩回 SKIPPED，不是 FAIL。
- `chartkit_smoke.py` **9/9 種圖型畫得出來**。
- 三張圖在暫存 repo 重畫後**實際看過**（封存一個位元都沒動）：
  x 軸由 `26/07、26/07、26/08、26/08` 變成 `07/01、07/15、08/01、08/15`，
  長窗口的圖仍是 `%y/%m`（無回歸）；重現 08-28 的雙軸案例（高收益 OAS 2.63 對 VIX 14.51，
  軸內相對位置 0.000 對 0.015、差 0.015 遠小於門檻 0.06），兩個標籤**分開了**；
  重畫 08-25 的 scatter，620 個點填滿畫布，`reading` 說的「近乎垂直的線」現在看得見。
- **改了 `publish.py`，所以照 MODIFY.md 在 `/tmp` 另建 bare origin ＋ 工作 repo 跑端到端**
  （沒有碰任何真 repo）：第一次 `exit 0 @ pushed`，`git ls-tree` 確認遠端
  同時收到 `data/2026-08-30.json` 與 `charts/2026-08-30/` 的 10 個檔；
  再交同一份草稿 → `exit 0 @ already-published`。
  **針對 08-29 那個症狀的直接回歸**：同一份 doc，舊寫法（compact）與 publish 的
  `body` 不同 → 守衛開火 exit 11；新寫法相同 → 不開火。
- 22 份封存全部可 `json.load`；`anchors.json` 可 `json.load`；
  `index.html` 抽 script 後 `node --check` 通過；兩個 repo 的 symlink 各自歸零。

### 順帶量出來的一件事（沒有修，登錄在 anchors）

逐檔盤 22 份封存的字面格式：**08-05 至 08-17 有 12 份是 compact，08-21 之後全部 indent=1**
（08-10 例外，應是事後補發過）。**這條分界線與 `rendering.legacy_dialect` 完全重合**——
都是 08-20 重建的前後，因為重建之後寫入者換成了 `publish.py`。
封存不改寫，所以那 12 份維持原樣；代價寫進 `anchors.rendering.legacy_json_format`：
**現在拿 `rebuild_option.py` 修它們任何一份，會順手把整份重排，diff 變成全檔重寫。**

### 怎麼倒回去

六項互相獨立，可以逐項倒：

- yfinance：`requirements.txt` 刪那一段；已裝的套件留著不影響任何東西。
- `qa_disposed_from`：改回 `null`，`chart.qa_disposed` 立刻回到每天 SKIPPED。
- 共用寫入函式：`publish.py` 的 `body` 改回 `json.dumps(draft, ensure_ascii=False, indent=1)`，
  三支腳本改回 `separators=(",", ":")`——**但那等於把 exit 11 的假警報放回來**。
- chartkit 三項各自獨立：`_date_axis(ax)` 改回 `set_major_formatter(DateFormatter("%y/%m"))`、
  `_label_slots.setdefault("__all__", [])` 改回 `setdefault(axis_key, [])`、
  scatter 的 `if ch.zero_line:` 拿掉。**已發布的 PNG 不受影響**（封存不重畫）。

### 當時已知的風險

- **`chartkit.py` 不只 chart 在用。** `scripts/research/assemble.py`（外資報告週摘，
  週日 23:00）也 import 它，`checks/houseview.py` 會讀它的全文。
  三項改動都經過 `chartkit_smoke.py` 的九種圖型，但**那支不畫外資報告的實際版面**——
  **下一期週摘（08-30 深夜）是第一個真實驗收點**，值得看一眼它的圖。
- **`_date_axis()` 會在 `get_xticks()` 時觸發 locator**，所以必須在畫完資料之後呼叫。
  兩個呼叫點都放在繪圖之後，但**若之後有人在別的地方加第三個日期軸圖型，
  順序放錯的樣子是「格式退回 `%m/%d`」而不是報錯**。
- **`qa_disposed` 現在會擋發布。** SKILL 第 4 步已補上確切的 JSON 形狀，
  但那是文件，不是守門人——**下一輪如果把 key 拼錯，會拿到 exit 10 而不是靜默通過**。
  那是刻意的，但要有人知道。
- yfinance 未釘版本：壞掉的形態是「Yahoo 改了、舊版跟不上」，
  釘住只會讓我們卡在壞掉那一版。**壞掉是看得見的**（空表當失敗拋、記進 `handshake.failed`）。
- ~~**第 1 項還沒完成。** 宣告了不等於裝了~~ —— **當天稍後已在 Mac 上裝好並實測，見下。**

### 補記（同日 12:35）：yfinance 裝好了，而 `^TWOII` 是另一回事

在 Mac 上裝好之後逐條實測握手清單五條（唯讀探針，每條只打一次）：
`^KS11` 2,447 點末日 08-27（落後 2 天，警示）、`005930.KS` 2,447 點末日 08-28、
`8035.T` 與 `6857.T` 各 2,464 點末日 08-28（三條可用）。
**握手那條路本身是好的**，客戶端層的封鎖確實靠它解掉了。

**但 `^TWOII` 落後 43 天、末日凍在 2026-07-17。** 08-08 量到的是 22 天——
不是固定延遲，是**這條序列在 Yahoo 上停止更新了，而且還在惡化**。
對照組決定了結論：同日 `8069.TWO`（櫃買個股、走櫃買官方端點）末日 08-27，
所以不是櫃買資料拿不到，是**櫃買的「指數」在這條路上死了**。留在允許清單裡，
因為官方端點仍只給個股與加權指數，FRED 無等價、也沒有 ETF 代理——**還是沒有第二條路。**

**要記的是它的失敗形狀變了。** 在此之前它每天落在 `handshake.failed`，是大聲的失敗；
從明天起它會落進 `ok`，預抓涵蓋率從 33/48 往上跳，看起來像進步，
**而它依然過不了 `freshness` 的硬失敗門檻**。
**失敗沒有變好，只是變安靜了**——這正是 `data_paths.streak_note` 講的那個形狀，
換一個位置又長了一次。已登錄進 `SOURCES.md` 與 `rate_limits.handshake_allowlist`。

**驗證指令自己也錯過一次**：第一版漏了 `CHART_REPO`，而 `fetch.py` 在 import 時就
呼叫 `_repo.repo()`——**失敗訊息長得像資料 repo 找不到，實際上安裝是成功的**。
`yahoo_handshake()` 本身用不到資料 repo（它只讀 kb-core 的 anchors），
是模組層的副作用把環境變數變成了必需品。

## 2026-08-25（二）｜errata：scatter 的零線把水準尺度的散點壓進角落

`data/2026-08-25.json` 已於 11:46 發布（commit `447a515`，回執 exit 0），
**封存不改寫，errata 記在這裡**。

### 一、slot 4 的 scatter 在水準尺度下不可讀（**這一期的實質缺陷**）

當期第四張 `yen-nikkei-link-came-loose` 用美元兌日圓（約 140–164）對日經 225
（約 31,000–72,400）畫 620 個點。`chartkit.render_static` 的 scatter 分支
**無條件**畫 `ax.axhline(0)` 與 `ax.axvline(0)`（第 458 行），
matplotlib 因此把座標軸撐到原點，**620 個點全部擠在右上角約六分之一的畫面裡**。

- **資料是對的、欄位是齊的、檢查是全綠的（17 PASS · 1 WARN · 0 FAIL）。**
  `kind_data` 只驗 `pts` 在不在，`option_matches_spec` 只驗 option 有沒有忠實編碼 —— 
  沒有任何一條在問「這張圖看得出它要講的事嗎」。
- 更糟的是 `reading` 寫著「這一段在圖上是一條近乎垂直的線」。
  **圖上看不出來**，那句話因此變成一個讀者無法驗證的宣稱。
  這與 2026-08-05 waterfall 那次同型：**圖上的結論與文字對不上，而不丟任何例外**。
- **零線在 scatter 是有條件的，不是常態。** 08-24 那張 scatter 兩軸都是報酬率、
  原點有意義，所以看起來沒事；08-25 兩軸都是水準值，原點在資料範圍外好幾個數量級。
  `zero_line` 這個欄位在 scatter 分支根本沒有被讀。
- **下一輪要修的**：讓 scatter 的零線改讀 `chart.zero_line`（預設 false），
  與其他圖型一致；並在 `anchors.kinds._pick` 的 `_anti` 補一條
  「**兩軸都是水準值的 scatter 不要畫零線**」。修好之前，
  scatter 一律只用「變動對變動」（報酬、基點差、年增率），不用水準對水準。
- **選題層面的替代做法**（今天就該這樣做）：橫軸取日圓 20 日變動 %、
  縱軸取日經 20 日變動 %。原點自然落在資料中央，零線變成有意義的參考線，
  而且「變動對變動」本來就是檢驗連動關係比較誠實的問法 ——
  水準對水準的相關係數 0.699 有很大一部分只是兩條都在趨勢裡。

### 二、slot 3 的兩個 marker 標籤互壓（排版，次要）

`the-long-end-moved-least` 標了 2026-08-14 與 2026-08-21，相距 5 個交易日，
在 8 個月的 x 軸上幾乎重疊，「上週起點」與「上週終點」兩個標籤疊在一起。
`chart.footer_lines` 只量頁尾、marker 沒有任何檢查在看。
**下一輪**：相距少於某個比例的 marker 只留一個，或把第二個錨點寫進 `note`。

### 三、流程上真正的教訓：**看圖要排在交草稿之前**

SKILL 第 6 步的完成條件是「五張圖的 PNG 與 SVG 都產出了，且新圖型在瀏覽器裡看過」，
而 scatter 與 grouped_bar 都在 08-24 用過，**照字面走就不必看圖**。
於是本輪的順序變成：驗 → 交草稿 → 才去看 PNG，
而 publish 每 60 秒掃一次、10 秒靜置就收走 —— **看到問題時已經發布了。**

「首次使用新圖型才看圖」這條規則的隱含假設是「同一個圖型今天不會出新問題」，
而這一次出問題的**不是圖型，是資料的尺度**：同一支 scatter，
08-24 兩軸是報酬所以沒事，08-25 兩軸是水準就壞了。
**該綁的變因是「這張圖的資料形狀有沒有變」，不是「這個 kind 有沒有用過」。**

**下一輪要改 SKILL 第 6 步的完成條件**：五張 PNG 一律實看一次，而且要在第 7 步之前。
一張圖的成本是一次 Read，遠低於一次 errata。

### 四、`window.to` 比實際交草稿晚了 5 分鐘（自述 vs 量測）

當期日檔的 `window.to` 是 `2026-08-25T11:52:00+08:00`，**那是交草稿之前先填好的預估值**。
量到的是：草稿檔 mtime 11:46、回執 `at` 2026-08-25T03:46:52Z＝台北 11:46:52。
兩者差約 5 分鐘。`window.to` 是 `metrics/MEASURE.md` 列的第二可信上界（`window`），
**而它在這一期是自述不是量測** —— 先寫好一個時刻、再去做那件事，
寫出來的數字一定看起來很合理。本輪的 usage sidecar 因此用量到的 11:47，
`bounded` 會記成 `sidecar` 而不是 `window`。
**下一輪**：`window.to` 一律在草稿落地、`wc -c` 確認之後才回填。

## 2026-08-22（二）｜把「限流退避」與「必要的握手」拆開

起點是一個提問：yfinance 的資料看起來更廣，對製圖有沒有幫助。
查下去發現廣度不是抽象的 —— `data/series` 裡 19 條非美標的與指數
（三星、東京威力科創、愛德萬、`^SOX`、`^KS11`、`^NDX`、`^RUT`、`^DJI`、`^STOXX50E`……）
**全部凍在 2026-08-19**，那些是曾經畫得出來、現在畫不出來的題目。

### 量測（三輪，兩個結論、一個仍未知）

- **Yahoo 的封鎖是客戶端層，不是機器。** 同一台 Mac、同一個 IP、相隔幾秒：
  裸 urllib＋固定 UA 第一個請求 HTTP 429；yfinance（cookie＋crumb）拿到 `^GSPC`
  5 點、末日 2026-08-21。**更正留痕**：`SOURCES.md` 原本寫「Yahoo 對本機是永久封鎖」，
  依據是 08-14 首測與 08-16 複測 —— **那個結論把客戶端的性質算成了機器的性質。**
- **Stooq 兩輪都沒量到涵蓋率，而兩次原因不同。** 第一輪十條回
  `could not convert string to float: 'e.encode(c+n))'`（探針只擋空 body 與 No data，
  **第三種假失敗「回 HTML／JS」被讀成了「來源沒有這條序列」**）；
  第二輪修好判別後，十條回**同一頁 HTML、同一個 robots meta** ——
  回應與代號無關，講的是端點與客戶端的關係，不是涵蓋率。
  **真正的設計缺陷是沒有對照組**：十條都失敗時，「來源沒有」與「來源不理我們」
  在輸出上長得一模一樣。已補 `AAPL` 對照組與網頁 `<title>`／cookie 線索。
- **仍未知**：Yahoo 是針對我們，還是現在對所有無 cookie 的客戶端一律 429。
  若是後者，「規避」這個詞從頭就用錯了 —— 我們的客戶端只是舊了。
  **沒量到的部分沒有寫成已知**，登記在 `rate_limits.handshake_vs_evasion`。

### 決定與動到哪些檔

**開，但範圍極小、規則明著改。** 規則被默默違反，比規則被公開改掉糟糕得多。

| 檔 | 改了什麼 |
|---|---|
| `chart/anchors.json` `rate_limits` | 新增 `handshake_vs_evasion`（拆開兩件事，並記下未量到的那一半）、`handshake_measured`（08-22 的兩次量測）、`handshake_allowlist`（五條）、`handshake_allowlist_rule` |
| `scripts/chart/fetch.py` | 新增 `anchors()`／`handshake_allowlist()`／`yahoo_handshake()`；`_route_and_fetch` 讓允許清單排在所有路由之前。**清單外呼叫會被擋下來並說出為什麼**；回空表當失敗拋出 |
| `scripts/chart/prefetch.py` | 允許清單展開進 `CORE`（每天替那條路做體檢）；狀態檔新增 `canary`（註明它只答得出「裸客戶端通不通」）與 `handshake`（那條路壞了看得見） |
| `chart/BRIEF.md` §七 | 紅線改寫：限流那條保留，握手另立一條並指路到 anchors |
| `skills/chart/SKILL.md` 第 3 步 | 同上，外加「用了要在 note 寫明來源與取法」與狀態檔 `handshake.failed` 的處置 |
| `chart/SOURCES.md` | 更正「對本機永久封鎖」的措辭、登錄決定與三輪量測 |
| `scripts/chart/probe_sources.py` | 新增（一次性探針）：Stooq 三種假失敗的判別、`AAPL` 對照組、Twelve Data 先 `symbol_search` 再取序列 |

**允許清單只放既沒有等價序列、也沒有 ETF 代理的代號**：櫃買指數、韓綜、三星、
東京威力科創、愛德萬。`^SOX`／`^STOXX50E`／`HG=F` 有 SOXQ／FEZ／CPER，**不進清單** ——
代理不完美但它誠實、而且今天就在跑。

### 怎麼驗的

`py_compile` 全綠、`selftest` 0 失敗、當期 `chart_verify` 維持 15 PASS · 3 WARN · 0 FAIL。
`prefetch.py --list` 由 46 條變 51 條（核心 31→36），五條允許清單都在。
`yahoo_handshake()` 兩側各驗一次：`^GSPC`（不在清單）被擋並說出理由、
`005930.KS`（在清單）在無 yfinance 的沙箱大聲失敗而不是回空。
探針三種情境（找不到代號／找到但取不到／正常）與 Stooq 四種回應
（HTML、空 body、No data、正常 CSV）各驗一次。

### 怎麼倒回去

把 `anchors.rate_limits.handshake_allowlist` 清空 —— `fetch` 讀到空清單就沒有任何代號
走得進握手，`prefetch` 的 `CORE` 也不會多那五條，其餘程式碼留著不會有作用。
要連程式一起撤就刪 `yahoo_handshake()` 與 `_route_and_fetch` 裡那三行。

### 當時已知的風險

- **yfinance 每隔幾個月被 Yahoo 改壞一次**，壞掉的樣子是回空表。已當失敗拋出，
  但**那五條會同時失敗**，看起來像 Yahoo 又整個關門 —— 判讀前先看 `canary` 那一欄。
- **`^TWOII` 取得到不等於能用**：2026-08-08 實測 Yahoo 這條落後 22 天，
  握手取到之後要先看末日。
- ~~**Twelve Data 還沒量。**~~ **當晚量完了**：免費方案＝美股。
  `AAPL@NASDAQ` 拿得到（對照組成立），櫃買指數／韓綜／日經／Stoxx 50 在 `symbol_search`
  找不到，三星／東京威力科創／愛德萬回 404。**清單維持五條，沒有東西可以拿掉。**
  Stooq 連對照組都回同一頁 795 bytes 的機器人頁，**出局**。
  同一輪探針製造了三個假的 ✓（`^SOX`→SOXL 三倍槓桿 ETF、`HG=F`→HG 一家保險公司、
  `DXY`→DXYN），因為它拿代號搜尋的第一個候選就用 —— **三個都回 30 點、末日正確、
  落後 1 天，每一個訊號都說它成功了**。已改成只接受逐字相同的代號並攤開候選；
  詳見 `chart/SOURCES.md`。
- 沙箱裝不了也連不出去，**這條路只在 Mac 上活著**；執行輪次讀的是預抓快取，
  所以沙箱不受影響，但**要驗它只能在 Mac 上驗**。

## 2026-08-22（一）｜四個「每天都做得到、所以沒有人把它變成程式」的地方

08-22 那輪（15 PASS · 3 WARN · 0 FAIL，回執 exit 0 @ `55f2156`）本身沒有失敗，
維護是從它的執行報告倒推的。四件事的共同形狀是：**它每天都做得到，
所以從來沒有變成程式；而做得到的事會在某一天悄悄少做一次，且輸出長得一模一樣。**

### 動到哪些檔

| 檔 | 改了什麼 |
|---|---|
| `scripts/chart/prefetch.py` | 新增 `_write_macro_release()`：預抓完成後在**有網路的那台機器**跑 `macro_release.check()`，寫 `chart-of-the-day/data/_macro_release.json`。失敗時寫一個帶 `error` 的檔，**不是不寫** |
| `checks/chart.py` `_release_day` | 認兩種方言：舊的 list、新的 dict（整份檔）。dict 帶 `error` 且 items 空 → SKIPPED 並把錯誤說出來 |
| `chart/anchors.json` `structure.release_day` | 新增 `detection_runs_in_prefetch`，記下偵測搬家與搬家前的兩次人工重建 |
| `chart/anchors.json` `freshness` | 新增 `weekly_release_series`（`DTWEXBGS`／`DEXJPUS`）＋`weekly_warn_periods` 2／`weekly_fail_periods` 3／`weekly_release_from` 2026-08-22 |
| `checks/chart.py` `_freshness` | 週頻發布序列改以發布期數計；**識別靠 `series_spec` 的 id**，不靠序列名稱 |
| `checks/chart.py` `_track` | 週日那期比對 `payload["prev"]`，與週六同一條軌道 → FAIL |
| `chart/anchors.json` `tracks` | 新增 `weekend_distinct_enforced_from` 與說明 |
| `scripts/chart/scan_moves.py` | 新增。slot 2 的「程式化掃描」終於有程式：只讀快取、不連外，1 日與 5 日變動＋近三年分位，利差與殖利率改報絕對變動 |
| `scripts/chart/chartkit.py` | `render_static` 回傳 `footer_lines`（截斷前）與 `footer_truncated` |
| `scripts/chart/render_day.py` | 把上面兩個寫進圖；`about.rendered_at` 當場量 |
| `checks/chart.py` `_footer` | 有 `footer_lines` 就用量測，沒有才估 |
| `skills/chart/SKILL.md` | 第 1 步讀 `_macro_release.json`、第 2 步用 `scan_moves.py`、第 3 步的週頻門檻、第 9 步用 `rendered_at` 並指向 RUN-PROMPT 的用量段 |

### 量測

- **`DTWEXBGS`／`DEXJPUS` 是週頻發布**：08-21 與 08-22 兩輪的預抓都在當天成功抓到，
  末日都停在 2026-08-14（週五）。照 `daily_fail_days=5` 算，它們**週三就過硬失敗**，
  週三到週日五天不可用 —— 於是連續兩天頭條的「美元走弱」那一半被砍，
  **原因不是資料壞了，是門檻的形狀**。這是月頻那條「同一份規範自己禁止自己」的第二例。
- **`scan_moves.py` 重算 08-22 的掃描**：`GLD +5.45%／96.7`、`SOXQ −5.44%／10.4`、
  `NIKKEI225 −3.93%／6.6`、`SP500 −1.43%／16.0` 與當期封存**逐項相同**；
  唯一差異是樣本數（工具 749、當期手寫 748，因為三年切點的取法差一筆），
  `CPER` 的分位因此由 42.4 變成 42.3。**封存不改寫**，日後以工具為準。
- **頁尾行數（更正留痕）**：08-22 的執行報告與 `about.run` 寫著
  「實際折成三行、檢查估算給兩行，估算比排版引擎樂觀」。拿 `render_static` 量過之後
  **那句話是錯的**：五張圖的估算與量測都是 3／3／2／3／3，一致。
  錯的是報告作者另寫的一套估算法（把 source 與 note 合併後才除），不是這條檢查。
  已發布的 `data/2026-08-22.json` 不改寫，**errata 記在這裡**。
  改用量測仍然值得做，但理由換成正確的那一個：**估算照不到「有沒有被截斷」**。
- **PNG mtime 不能當量測**：08-22 五張 PNG 的 mtime 全被掛載層改寫成 11:50:54，
  晚於實際出圖時刻，而 08-21 的報告正是拿它當「量測」。改由 `about.rendered_at` 當場寫。

### 怎麼驗的

`py_compile` 全綠；`selftest` 0 失敗（`footer_lines` 與 `series_freshness` 的
fixture／near_miss 都補了新路徑，且**兩條路徑各留一張圖**，免得估算那條退路變成沒人驗）；
`build_series --selftest`、`scan_moves --selftest` 通過；
08-22 當期 `chart_verify` 維持 **15 PASS · 3 WARN · 0 FAIL**（改動前後相同）；
08-14／08-17／08-21 回測沒有新增 FAIL（既有的 freshness 紅字是這條檢查的形狀，
`option_matches_spec` 那筆是 08-14 封存本來就有的漂移）。
三條新規則各自用合成 payload 兩側驗過：週末同軌道 FAIL／不同條 PASS／沒有前一期 PASS；
`DTWEXBGS` 落後 8 天 PASS、45 天 FAIL、**沒有 `series_spec` 時退回日頻仍 FAIL**、
生效日之前不套用；頁尾量測 4 行 FAIL／3 行 WARN／2 行 PASS。
`render_day.py` 在 `/tmp` 的暫存 repo 對 08-22 重跑並看圖，**沒有碰封存**。

### 怎麼倒回去

四件事互相獨立，可個別回退：把 `prefetch.py` 的 `_write_macro_release()` 呼叫拿掉、
把 `freshness.weekly_release_series` 刪掉（檢查會自動退回日頻）、
把 `tracks.weekend_distinct_enforced_from` 刪掉（`_track` 讀不到就不比 prev）、
`scan_moves.py` 直接刪。`footer_lines` 拿掉後檢查自動退回估算。

### 當時已知的風險

- **`_macro_release.json` 要等到 08-23 11:00 的預抓才會第一次真的產生。**
  在那之前執行輪次讀不到它，SKILL 要求「說出來」而不是自己去問 FRED ——
  **明天那輪如果照舊用 web_fetch 重建，代表這次搬家沒有真的接上。**
- 週頻清單是**人工登錄**的：FRED 改了某條的發布頻率，這裡不會自己知道。
- 週末同軌道只在**週日那一期**判得出來，週六當下仍然沒有訊號。
- `scan_moves.py` 的預設清單是這次挑的，**它會反過來決定選題半徑** ——
  掃到什麼才會想到什麼。下次擴充預抓核心清單時要一起看。

## 2026-08-21｜靜態產出從來沒被推過：接縫漏掉的第三個維度

首次無人值守輪次發布成功（回執 exit 0、commit `11a81d5`）之後，
問了一句「網站更新了嗎」才發現：**`data/` 上去了，`charts/2026-08-21/` 沒有。**

### 病灶

`publish.py` 第 147 行硬寫 `git add "data"`。`charts/` 不在 `.gitignore`，
只是從來沒有人 stage 它。讀 `.git/index` 確認：`data/` 有 14 筆含當天，
`charts/` 被追蹤的日期停在 **2026-08-17** —— 那些是重建前推上去的。

重建前是 `com.kenny.dashpush`（每 180 秒掃全 repo add+commit+push）順手帶上去的。
08-20 重建時它退場，八個 launchd 工作裡沒有它，而「誰來推 charts/」
**沒有交接給任何人**。不是有人改壞了，是這件事從那天起就沒有主人。

諷刺的是本檔開篇第一句：「決定性的理由是 House View 的 pptx 直接吃
`charts/<date>/*.png` 的路徑 —— 換 repo 等於弄壞一個沒有人在顧的下游。」
**repo 沒換，下游還是壞了**，而且壞在同一條路徑上。

### 為什麼四層防線一條都沒響

| 訊號 | 當時說什麼 | 為什麼看不見 |
|---|---|---|
| 回執 | `exit 0 @ pushed` | push 真的成功了 —— 推的是 `data/` |
| `chart_verify` | 18 PASS · 0 FAIL | 檢查全部跑在發布**之前** |
| `chart.png_present` | 綠 | 讀的是**本機**檔案系統，五個檔確實在、200KB、不是空白圖 |
| `sentinel.data_fresh` | 綠 | 問的是 `data/` 的年齡 |

**檢查驗的是「有沒有畫出來」，沒有人驗「有沒有送出去」。**
這是本系統反覆出現的那個形狀又一次：每一個訊號都說成功。

### 修法：宣告 ＋ 對帳，兩件事分開

1. `kbcore/system.py` 加 `staged_paths(draft, repo) -> list[str]`，**必填、無預設**。
   這是同一道接縫漏掉的第三個維度 —— 前兩個是 `index_entry`（2026-08-20）
   與 `index_meta`（同日），docstring 裡的理由逐字適用於這一個。
   不給預設值是刻意的：`["data"]` 的預設會讓下一套系統安靜地繼承錯的形狀。
2. 三套系統各自宣告：chart ＝ `data` ＋ `charts/<date>`（PNG 與 SVG 都推）；
   advisory 與 podcast ＝ `data`（前者的 `raw/` 由 Actions 那一側自己 commit，
   後者的 Word 與逐字稿刻意留在所有 repo 之外）。
3. `publish.py` 步驟 4b **對帳**：commit 之後問
   `git ls-files --others --exclude-standard -- <宣告的路徑>`，
   非空就寫 `exit 14 @ static-outputs`，**不准寫 exit 0**。
   問的是「這些路徑底下還有沒有沒進版控的檔」，不是「add 有沒有回 0」——
   前者問結果，後者問我有沒有照做。`add` 失敗不拋錯、`commit` 沒東西可提交也回 0，
   所以只驗前者等於沒驗。

### 順帶修掉：`chart.series_freshness` 是一條沒有讀者的檢查

同一輪發現。它讀 `s.get("data") or s.get("points")`，
而 `build_series.py` 與 `render_day.py` 寫出來的序列欄位是 `dates`／`values` ——
13 天封存與當期產出**全部都是**。也就是說它從來沒有讀到任何一個數字，
每條序列都被 `continue` 掉，整條檢查回 `ok()`。
`BRIEF` 第六節第 3 條（序列落後超過硬失敗門檻）等於沒有守門人。

它通得過自檢，因為 **fixture 用的是 `data` 形狀** —— fixture 對得上程式、
對不上產出。所以這次連 fixture 與 near_miss 一起換成真實形狀。

### 量測

- 修好後對當期（2026-08-21）：**17 PASS · 1 WARN · 0 FAIL · 0 SKIPPED**。
  WARN 是 DGS30／兩條 BAML 落後 2 天、布蘭特落後 3 天 ——
  這四筆本來就該是 WARN，當期的 subtitle、source 與 `window.note` 都已寫出實際基準日。
- 檢查自檢（fixture／near_miss 兩側）0 失敗；`py_compile` 全數通過；
  `build_series --selftest` 通過。
- publish 端到端實測（`/tmp` 內另建 bare origin ＋ 工作 repo，**不碰真 repo、不留 index.lock**）：
  `pushed` 一次推上 10 個靜態檔 ＋ 4 個 data 檔；
  `already-published` 路徑重跑仍走 add／commit／push；
  對帳器塞一個未追蹤檔進去會列出它，乾淨狀態下輸出為空。
- 靜態產出體積：當期 1.5MB（PNG 944K ＋ SVG 568K），`charts/` 全目錄 22MB。
  照此速率一年約 550MB，**Pages 的 1GB 軟上限大約兩年內會碰到** —— 記在待辦。

### 怎麼倒回去

`staged_paths` 是新增欄位，移除它並把 `publish.py` 的 `git add -- *paths`
改回 `git add "data"`、刪掉步驟 4b 即可完全回到 08-21 之前的行為。
`checks/chart.py` 的 freshness 改動獨立，可單獨倒回（倒回去它會恢復成永遠 PASS）。

### 當時已知的風險

- **回測舊期時 freshness 一定紅**：`now` 取的是執行當下，不是那一期的日期。
  對 2026-08-14 回測會報 8–9 天落後 —— 那是這條檢查的形狀，不是舊期壞掉。
- ~~`kb-core` 自己有 remote 但八個 launchd 工作裡沒有任何一支推它~~ ——
  **同日解決，見下一節。**

### 同日續：kb-core 自己也沒有人推（第三個病灶）

前一節查 `charts/` 時順手發現：`kb-core` 有 remote，八個 launchd 工作裡
沒有任何一支推它。跟 `charts/` 同一個病 —— dashpush 退場沒有交接。

新增 `tools/push_kbcore.py` ＋ `launchd/com.kenny.kbcorepush.plist`（每 300 秒）。
**刻意不併進 `publish.py`**：

| | `kbpublish.*` | `kbcorepush` |
|---|---|---|
| 推的是 | 機器產生、發布後不可改寫的 `data/` | 人與模型正在改的原始碼 |
| 閘門 | 那一套系統的內容檢查 | `py_compile` ＋ 檢查自檢 |
| 觸發 | outbox 有草稿 | 工作區靜置 5 分鐘且有未推的東西 |
| 落後 origin | `pull --rebase` 續推 | **停下來報告，不自動 rebase** |

最後一列的理由：kb-core 是另外三套排程**執行中所依賴**的程式碼，
在它們跑的時候改寫工作區，等於讓 `import checks` 有機會讀到半成品。
單一寫入者的 repo 落後 origin 本來就代表有人在別處動過 —— 需要人看，不該自動化。

閘門三比前兩道重要：**推壞掉的 `checks/` 上去，三套系統的閘門會同時失效，
而回執照樣說成功。** 一個推不上去的 repo 只是不方便，
一個推上去的壞閘門是靜默失效。

`.push-receipt.json` 必須 gitignore ——不擋掉的話它每輪重寫會讓工作區永遠是髒的，
於是每 5 分鐘 commit 一次自己的回執，而每次 commit 又產生新的回執。
`newest_mtime()` 也把它排除，否則靜置永遠不成立。

**六條路徑在 `/tmp` 實測（另建 bare origin ＋ 工作 repo，不碰真 repo）：**

| 情境 | 退出碼 | 副作用 |
|---|---|---|
| 乾淨且未領先 origin | 13 空輪次 | 無 |
| 有改動但靜置未到 | 13 空輪次 | 不 commit |
| 靜置已過 ＋ 自檢綠 | 0 pushed | origin 前進，訊息標 `chore(auto)` |
| 檢查自檢紅（把今天修的 freshness 改回去） | 10 gate | **origin 未被動到** |
| 語法壞掉 | 10 gate | origin 未被動到 |
| origin 被別處推進 | 15 diverged | **origin 未被覆蓋、無 rebase 狀態目錄** |

第四條特別值得記：注入的回歸就是本節前半修掉的那個 bug，
而它被抓到是因為**這一輪連 fixture 一起換成了真實形狀**。
修 bug 順手把 fixture 修對，於是這個 bug 從此不可能再悄悄回來。

### 同日續：維護文件的正本收進 kb-core

`maintain` 技能的 `chart/MAIN.md` 與 `MODIFY.md` 停在重建之前 ——
路徑寫 `/Users/kenny`、叫人跑已退休的 `tools/check_day.py`、
把 `com.kenny.dashpush` 當成活的（它的殘骸在
`chart-of-the-day/tools/_to_delete/dashpush-auto-push.sh`）。

**一份把退休機制當成活的維護文件，會讓下一個人去修一個不存在的東西。**
而它自己的第一條硬規矩就是「這份維護文件不持有會變的值」——
漂掉的不是數字，是路徑與檔名。

正本改放 `kb-core/skills/maintain/chart/{MAIN,MODIFY}.md`，
跟 `skills/chart/SKILL.md` 同一個做法：**正本進版控，別處那份是副本。**
技能的子檔無法由工作階段更新（`save_skill` 只取代 `SKILL.md`，
其餘檔案原樣保留），所以整包重打 `.skill` 安裝是唯一能整份換掉的路。

**同日第二輪**：既然要重打包，把整支 `maintain`（24 檔、六套系統）
的正本一起收進 `kb-core/skills/maintain/`，並清掉另外兩套活系統的假話。

盤點結果 —— **六套裡只有三套是活的**：投顧（`advisory-daily-0730`）、
五圖（`chart-daily-1130`）、podcast（`podcast-daily-300`），
三套都已接上 kb-core 底盤。bubble／convergence／houseview
**本機沒有排程也沒有 launchd 工作**，文件停在重建之前，待重建。
`convergence/FILES.md` 甚至寫著 taskId `convergence-weekly` —— 那條不存在。

這一輪改的 8 個檔：

| 檔 | 改了什麼 |
|---|---|
| `SKILL.md` | 路由表加上 taskId 與資料 repo 兩欄；後三套標「本機無排程」；加上「系統 id ≠ 路徑」的警告與正本位置 |
| `advisory/MAIN.md` | **repo 根目錄由 `/Users/kenny/advisory-knowledge-hub` 改成 `/Users/macmini/advisory-rewrite`**；`scripts/check.py`／`metrics.py` 改成 `tools/advisory_verify.py`；taskId 更正 |
| `advisory/MODIFY.md` | 表格裡的 `AGENT_BRIEF.md`／`scripts/*`／`search.html` 全部不存在，改成 kb-core 佈局；加上「動到 `groups` 要回頭跑五圖檢查」 |
| `chart/DIAGNOSE.md` | 拿掉 `~/.dashpush/repos.txt` 與 `check_day.py`；「發布了但網站沒更新」拆成 data／charts／Pages 三種 |
| `chart/FILES.md` | 整張檔案地圖換成 kb-core 佈局；加「已失效但還留著的」一區 |
| `podcast/MAIN.md` | dashpush → `com.kenny.kbpublish.podcast`；**加上一段待查項**（brief 可能已降級，當時 repo 沒掛上無從確認） |
| `podcast/FILES.md`、`SYNC-CHECKLIST.md` | taskId `podcast-digest-daily` → `podcast-daily-300` |

**podcast 那份是刻意只做可查證的更正。** `~/podcast-knowledge-digest`
當時沒有掛進工作階段，所以「它的 `AGENT_BRIEF.md` 是不是也像五圖那份一樣
被降級了」無從確認 —— 那件事寫成待查項留在文件開頭，**沒有猜**。

`bubble`／`convergence`／`houseview` 三套的 9 個檔**一個字都沒動**，
用 `diff -rq` 確認過。

## 2026-08-20 深夜｜第四套系統上底盤：輸出契約、12 條檢查、系統註冊

沿用既有的 `chart-of-the-day` 資料 repo，不開新的。

**決定性的理由是 House View 的 pptx 直接吃 `charts/<date>/*.png` 的路徑** ——
換 repo 等於弄壞一個不在重建範圍、也沒有人在顧的下游。
第二個理由是舊規格自己記著「新建的 repo 不會自動納入推送清單」，
那個坑踩過兩次（podcast 8/02、chart 8/05），開新 repo 是把同一類設定風險再進一次。

反方最強的論點是「並行比對三天」，但新底盤給了更好的做法：
`tools/chart_verify.py` 可以對任何一天跑完整檢查而**不產生任何副作用**，
不需要靠兩個 repo 換來。

### 一、架構決定：不存 option，兩軌從同一份 spec 渲染

舊制把 ECharts 的 `option` 存進日檔，於是同一張圖有兩份實作 ——
而舊文件反覆記載**雙軌漂移是這套系統最常見的缺陷類型**。最嚴重的一次是
瀑布圖在網頁上每根從 0 往上長（ECharts 預設 `stackStrategy: samesign`），
**圖上的結論與 `takeaway` 相反，卻不丟任何例外。**

實測 2026-08-17 那期：`option` 佔全檔 **43%**、`series` 佔 32%，兩者內容重複。

**兩種錯的代價不對稱**：雙軌漂移是正確性失效；
「舊圖用新版渲染器重畫會有樣式差異」只是版本問題，在 `about` 記 `renderer_version` 就能定位。

**但規則已定、機制未建。** 渲染器要能從 spec 畫出八種圖型才談得上不存 option，
所以 anchors 加了一個**具名的旗標** `rendering.renderer_ready: false`，
`chart.no_stored_option` 讀它、回 SKIPPED 並說出原因。
不把 `stored_option` 暫時改成 true 的理由：那會讓 anchors 說「我們存 option」、跟 BRIEF 矛盾，
而且未來看不出那是過渡狀態。**「還沒做」與「做過了沒問題」必須分得出來。**

### 二、盤點時我誤判了一次，而那正是要記進契約的東西

看到 18 張非折線圖的 `series` 是空的，一度結論「它們的資料只存在 option 裡，
所以『一年後能原樣重畫』只對 47/65 張成立」。**錯的。**

資料一直都在，只是**每種圖型有自己的欄位**：scatter 用 `pts`、heatmap 用 `cats`/`rows`/`matrix`、
長條用 `cats`/`groups`、waterfall 用 `cats`/`vals`、gauge 用 `gauge`。
**我只找了 `series`。**

那張對照表先前不在任何文件裡 —— 所以「series 是空的」看起來就像資料掉了。
現在它是 `anchors.kinds`，渲染層與檢查程式都照它走，
而 `chart.kind_data_present` 逐圖型驗，13 天 65 張圖全數 PASS。

### 三、`theme` 的值域不在 chart 這邊

`theme` 必須是投顧知識庫那十五個子類別之一 —— 它們是同一份東西。
舊系統把十五個字串硬寫進 `check_day.py` 的 `THEMES`，
2026-08-20 比對發現**兩邊逐字相同 —— 但那是運氣**：沒有任何機制在維持它。

所以 `systems/chart.py` 的 `build()` 把投顧的 anchors 一起讀進來，
`chart.theme_unique` 直接讀它的 `groups`。**投顧那邊改組名，這裡會立刻變紅。**

### 四、回測逼出一條錯的規格

12 條檢查拿 13 天封存跑過。第一輪 `chart.lengths` 有 6 天 FAIL，
**全部是 `standfirst`** —— 正是那個「規格寫著 60–100、`check_day.py` 從來沒驗過」的欄位。

量了才知道規格是錯的：

| 欄位 | 散文規格 | 實測 | 處置 |
|---|---|---|---|
| `headline` | 20–30 | 20–31、中位 27、P75 29 | 帶取 **20–32**（只有一天界外） |
| `standfirst` | 60–100 | 69–126、中位 98、P75 110 | 帶取 **60–130**（**6/13 天界外**） |

「規格與實作連續一週不一致而沒有人擋，代表那條規格從一開始就不可執行。」
而這一條連被違反都沒有被看見 ——
**一個沒有讀者的數字不會被違反，只會被無視**，然後在有人拿它當真的那天集體變紅。

`about.data_path` 同理：實測只有 8/15／16／17 三天有（值都是 `prefetch`），
那是預抓系統落地前後才加的欄位，所以 `known_exceptions.data_path_from = 2026-08-15`，
更早的日檔回 SKIPPED 而不是 FAIL。

### 五、回測結果

13 天 × 12 條：

```
              chart.*（依 id 排序）
  2026-08-05  ––!··✗······
  ...
  2026-08-17  ·····✗······
```

**11 條在 13 天全數 PASS 或 SKIPPED**；唯一全紅的是 `no_stored_option`，
那是設計如此（舊制存了 option，歷史不改寫）。
`footer_lines` 兩筆 WARN 剛好落在 3 行的邊界上，是真的。

自檢也抓到我一個錯：`footer_lines` 的 `near_miss` 我設成 9 行而內容是 10 行，
於是「剛好還在合格側」的樣本也被觸發了。**`fixture` 證明檢查會叫，
`near_miss` 證明它在對的地方叫** —— 這次是後者救的。

### 六、今晚做到哪裡

| 已完成 | 檔案 |
|---|---|
| 輸出契約 | `chart/anchors.json`（24 區塊）、`chart/BRIEF.md` |
| 檢查 | `checks/chart.py`（12 條，全庫 61 條） |
| 系統註冊 | `systems/chart.py`（第四套） |
| 每日步驟 | `skills/chart/SKILL.md` |
| 無副作用的驗證入口 | `tools/chart_verify.py` |
| 資料 repo 接線 | `.kb-data-repo`、`deploy.yml` 加上線驗證、`sentinel.yml` |
| 排程 | `launchd/com.kenny.kbpublish.chart.plist`、`env.py` 登記 |

**還沒做（下一刀）**：

1. **渲染器** —— 兩軌從 spec 畫出八種圖型。這是 `renderer_ready` 翻成 true 的前提，
   也是今晚唯一沒動的大塊。
2. **取數層** —— `fetch.py`／`build_series.py`／`prefetch.py` 還在資料 repo 的 `tools/` 裡。
   **今晚刻意不動它們**：那是目前唯一能產出一天的東西，移掉等於讓管線完全不能跑。
3. ~~`scripts/chart/preamble.md`~~ —— 見下一則，那個指標本身是錯的形狀。

## 2026-08-20 深夜（續）｜雙軌決定、一個活著的 bug、以及一個我自己造的死連結

### 一、架構改判：兩軌都留，改用檢查抓漂移

稍早我把 `stored_option` 設成 false，前提是「只剩一個渲染器」。
使用者選了第三條路 —— **兩軌都留**（PNG 的排版規格不動、互動也不失去），
所以那個前提不成立，`stored_option` 改回 true，
`chart.no_stored_option` 換成 `chart.option_matches_spec`。

**這次改判要記下來的不是結論，是它推翻了什麼。**
我原本以為「兩軌從同一份 spec 渲染」就能解決漂移 —— 讀完 `chartkit.py` 才發現
那 891 行裡本來就是兩套實作（`render_static` 用 matplotlib、`echarts_option` 產 option），
**逐圖型各寫一次**。同一份 spec 只是讓它們從同一個地方開始各畫各的。

### 二、檢查的形式：不是比兩張圖，是問「option 有沒有忠實編碼 spec」

**實際發生過的漂移，錯的都在 option 那一側** —— 因為 PNG 每天有人看、網頁沒有。
所以靜態軌被當成參考實作，四條斷言全部從真實事故反推：

| 斷言 | 它當初藏住的方式 |
|---|---|
| 類別軸 `xAxis.data` 與序列長度對得上 | ECharts 按位置貼資料，錯位不報錯、整條位移 |
| waterfall 帶 `stackStrategy: "all"` | **漏掉時資料完全不變**，只有渲染行為變，每根從 0 往上長 |
| grouped／stacked 用 `barCategoryGap` 不用逐序列 `barWidth` | `barWidth` 是每一條不是一整組，兩條各 62% → 一組實佔 143% |
| `zero_line` 為真時 option 有 `markLine {yAxis: 0}` | 只有 PNG 有 |

第二條特別值得留意：**光比資料抓不到它**，必須直接斷言那個鍵。
因為 option 是存在日檔裡的，整組比對是純資料、不需要渲染，也因此能拿封存回測。

### 三、這條檢查一寫出來就抓到還活著的 bug

站上 **7 張標了 `zero_line` 的圖，只有 1 張的互動軌真的有零線** ——
而那 1 張是唯一的 timeseries。grouped_bar 4 張、scatter 1 張、waterfall 1 張全部沒有。

原因是 `_apply_zero_line` 那段程式**只寫在 timeseries 那條出口**，
而 `_echarts_new_kind` 與 scatter 早在前面就 `return` 了。
當初的測試案例剛好是 timeseries，所以**看起來修好了**——
舊規格自己記著的那句「**改一半比沒改更難發現**」就是這個。

在宣稱它是漂移之前先查過：那幾張的 option 裡沒有 markLine、沒有 markArea、
沒有 graphic、`yAxis` 也沒有任何零線設定 —— **沒有替代編碼**，零線只存在於 PNG。

修法是抽成共用函式讓三條出口都經過，讓「哪一種圖型」不再是變因。
`gauge` 與 `heatmap` 排除，條件與 `render_static()` 第 408 行逐字相同。

**驗收有三層**：

| 問題 | 答案 |
|---|---|
| 四種圖型都補上了嗎 | 1/7 → **7/7** |
| 原本對的那張有沒有被弄壞 | 沒有 |
| **有沒有順手改到別的東西** | 65 張圖重建 option，把零線 markLine 拿掉後**全部與原檔逐字相同** |

第三列才是「我只改了我以為我改的東西」的證據。歷史封存不回頭改寫，
所以站上那 6 張的互動軌維持原樣，而檢查在生產時只跑當日。

### 四、我替自己造了一個死連結

`SKILL.md` 裡寫著「取數眉角在 `scripts/chart/preamble.md`」，而那個檔案不存在。
更根本的是**那個形狀是錯的**：preamble 存在的理由是「採集 subagent 讀不到 brief」，
而 chart 是單一代理跑完五張圖 —— `subagent`／`子代理`／`派工` 在舊 brief 與
MAINTENANCE 裡**零命中**。我照抄 advisory 的骨架時沒問它適不適用。

改成 `chart/SOURCES.md`：一份**第 3 步才需要、靠指標到達**的參考檔，
不隨每次執行載入 —— 這樣 `BRIEF.md` 也留得住預算（實測 ~2,354 token，預算 4,000）。

順手寫了一段掃描，把 chart 這一套所有文件裡的相對路徑指標抓出來對存在性。
**它立刻抓到 `BRIEF.md` 裡還有第二處沒改** —— 我只修了 SKILL。
> **一個指標指向不存在的檔案，比沒有指標更糟**：它讓讀的人以為那份東西存在，
> 然後去別的地方找一個不存在的答案。

### 五、還沒做

1. **`tools/` 的去留** —— 架構定案是「兩軌都留」，所以 `chartkit.py` 不必重寫，
   問題只剩「它該住在資料 repo 還是 kb-core」。
   **這會動到每天 11:00 的關鍵路徑，建議明天那兩輪跑完再動。**
2. **`fetch.py`／`prefetch.py`** 同上。
3. 排程 plist 尚未安裝（`com.kenny.kbpublish.chart`），所以 chart 目前不會自動跑。

## 2026-08-20 收尾｜搬家的最後一哩、以及退休一個檢查腳本時差點掉的六條

### 一、`tools/` 清空了，殘骸留在 `_to_delete/`

`chart-of-the-day/tools/` 底下 16 個檔案全部移進 `tools/_to_delete/`（工具刪不了檔，
只能搬）。11 支 `.py` 逐檔比對過與 `kb-core/scripts/chart/` 的差異 ——
**全部只差在 repo 解析那一段**（舊制 `os.path.dirname(...)` 猜自己在資料 repo 底下，
新制走 `_repo.py` 明確傳入），沒有任何一支帶著沒搬過去的修正。

`dashpush-auto-push.sh`／`dashpush-repos.txt` 沒有新家 —— 推送改走
`publish.py` 的 outbox 草稿與回執，那條路會驗檢查、會留退出碼，
舊的背景推送兩者都沒有。

### 二、退休 `check_day.py` 之前，逐條比對它的每一個 `bad()`

**這一步差點被跳過。** 「它已經被 `checks/chart.py` 取代」是我自己寫在待辦清單上的
一句話，而那句話當時沒有任何證據 —— 12 條新檢查 vs 26KB 的舊腳本，
我沒有比對過就把它歸類成「superseded」。

實際比對 41 個 `bad()` 之後，**有六條在新檢查裡完全沒有對應的**：

| 補進去的檢查 | 它守的是什麼 | 沒有它會怎樣 |
|---|---|---|
| `chart.provenance` | 重製圖的 `inspired_by` 有 url、有原文日期、不在未來、七天內 | 重製的「題」變成沒有出處，而圖照樣畫得出來 |
| `chart.series_wellformed` | dates 與 values 等長、點數 ≥20、marker 只上有日期軸的圖型 | **類別軸寫了 marker 不報錯也不畫**，而 `reading` 會照著寫「已標在圖上」 |
| `chart.png_present` | 宣稱的 PNG 真的在磁碟上，且大於 20,000 位元組 | **空白圖不會拋例外** —— 檔案合法、只是上面沒有線 |
| `chart.prefetch_fresh` | 宣稱走 prefetch 時狀態檔在 30h 內，且序列不在失敗清單裡 | 用舊快取的那一輪**照樣會成功** |
| `chart.data_path_streak` | 連續走 browser 備援不超過 3 期 | 2026-08-06 起連九天「降級但成功」，沒有人把它當成故障 |
| `chart.release_day` | 發布日的當日主圖 slug 與 theme 對得上 | 這條規則一個月只觸發約三次，**漏掉不會有人發現** |

> **少掉的檢查不會報錯，只會全綠。** 一套檢查被另一套取代的時候，
> 「新的比較好」與「新的涵蓋了舊的」是兩個問題，而只有後者能讓舊的安全地死。

三條需要摸磁碟的（PNG 位元組、預抓狀態檔、近 14 期的 `data_path`）由
`systems/chart.py` 的 `build()` 取進 payload，檢查本身仍然不做 IO。
**取不到一律留 `None` 讓檢查判 SKIPPED** —— 給 0 或給空 dict 會讓
「沒量到」長得跟「量到了而且沒問題」一模一樣。

### 三、`prefetch_fresh` 的參照點：一條在回測裡永遠紅的檢查等於沒有

第一版拿 `now` 算快取年齡，於是回測 08-17 那天得到「已 59 小時未更新」——
**那是回測本身的產物，不是那天的事實**。改成用該輪的名目時刻
（日期＋`anchors.schedule.run`）當參照。

順著改出第二件事：狀態檔只有一份、會被後面的輪次覆寫，所以回測舊日期時
它常常**晚於**那一輪。那種情況答不出「當時新不新鮮」，回 SKIPPED 並說出原因 ——
判 PASS 等於拿一份根本不是那一輪用的快取替它背書。

回測驗收：08-17 全綠（17 PASS／1 SKIPPED），08-13 只剩那條已知的
`option_matches_spec`（歷史封存不回頭改寫）。檢查總數 61 → **67**，四套系統。

### 四、預抓終於有 plist 了

`kb-core/launchd/kbprefetch-chart.sh` ＋ `com.kenny.kbprefetch.chart.plist`（11:00）。
舊版住在資料 repo、假設 cwd 就是 repo；新版明寫 `CHART_REPO`，
**刻意不猜** —— 猜錯的樣子是「抓到了、寫進另一個目錄」，而那一輪看起來會是成功的。

查現況才發現這件事有多實在：`data/_prefetch_status.json` 停在
**2026-08-18T11:06，`host` 是 `MacBook-Pro.local`** —— 舊機器。
新的 Mac mini 從來沒跑過預抓，而在補上 `chart.prefetch_fresh` 之前，
**這件事不會出現在任何一條檢查裡**。

### 五、資料 repo 的四份舊文件掛了退場橫幅

`README.md`／`AGENT_BRIEF.md`／`MAINTENANCE.md` 頂上加了指向 kb-core 的對照表。
它們還沒刪，因為 `MAINTENANCE.md` 裡還有一些事故紀錄沒搬完 ——
但**照它做已經不行了**（那裡寫的 `python3 tools/check_day.py` 現在跑不動）。

### 六、還沒做

1. **chart 沒有每日執行者。** advisory 與 podcast 各有一個 Cowork 桌面排程，
   chart 還沒有 —— 也就是說 11:00 的預抓與每 60 秒的發布都就位了，
   **中間那一段沒有人跑**。
2. **chart 沒有任何看門狗。** 兩支 `kbwatch` 都不看它，發布鏈斷掉在 chart 這一套仍然是靜默的。
3. `MAINTENANCE.md` 的事故紀錄搬進 kb-core，然後那四份舊文件才能真的刪。

## 2026-08-20 深夜｜第一次真的按下預抓，它安靜了二十分鐘

裝好 `com.kenny.kbprefetch.chart` 之後手動驗證，終端機二十分鐘沒有任何輸出。
從快取目錄看得出來**一條 CSV 都沒被寫進去** —— `fetch.get()` 只在成功時寫檔，
失敗會拋例外、什麼都不留，所以「全部失敗」與「還在跑」在磁碟上長得一模一樣。

成因：**新的 Mac mini 上沒有 FRED 與 Tiingo 的金鑰。** 換機器時沒跟著走 ——
它們刻意不進版控，於是 `git clone` 拿不到、`git status` 也不會提。
沒有 key 就退到 `fredgraph.csv`，而 `SOURCES.md` 早就記著
**在這台機器上退路才是壞的那一條**（Errno 60），於是 46 條各自逾時 30 秒。

> 這是 `pmset` 那條教訓的第二個實例：**repo 裡看不到、換機器不會跟著走、
> 壞掉的樣子是「一切正常，只是沒有產出」。** 已寫進 `launchd/README.md`。

### 兩個都補進包裝腳本

**一、起飛前問金鑰。** 讀不到就 `exit 14`（ENVIRONMENT）中止。
刻意只問「讀不讀得到」而不打網路 —— key 錯的話 FRED 回 400 很快，
真正會拖死的只有「根本沒有 key」這一種。**這個問題要在兩秒內問完。**

**二、`--quiet` 改成看有沒有人在。** `[ -t 1 ]` 為真就逐條印，launchd 跑才只印摘要。

> **沉默同時符合「跑得好」與「全部失敗」。** 原本的寫法對 launchd 是對的
> （日誌不該每天多 46 行），對站在終端機前面的人卻是最壞的 ——
> 他唯一能做的判斷是「看起來像當掉了」，而那個判斷是錯的。
> 一個旗標服務誰，取決於誰在讀輸出，不是取決於誰在呼叫它。

台股那兩條（證交所、櫃買）免金鑰，所以這個病的典型樣子是
**美股與總經整片消失、台股正常** —— 記在 README 裡當辨識特徵。

### 補記：拿掉 `--quiet` 之後，它還是沉默的

金鑰補齊、預抓真的跑起來了（10 分鐘寫了 15 條快取），**而終端機依然一片空白。**

成因是同一行裡的第二個決定：輸出走 `| tee -a "$LOG"`，於是 python 的 stdout
從終端機變成管道，預設由行緩衝改成區塊緩衝，要積滿好幾 KB 才吐一次。
逐條進度確實印了，只是還在緩衝區裡。加 `PYTHONUNBUFFERED=1` 解決。

> **我加的是「讓它說話」，但同一行順手把它的嘴接到一個會囤積的管子上。**
> 修好之後的症狀與沒修一模一樣，所以第二次驗證時我差一點又去查網路。
>
> 這是本輪第三次撞到同一個形狀：**守衛／量測驗到的維度比它宣稱保護的低一層，
> 而失敗長得像正常輸出。** 前兩次是 docx 的 `written` 恆等於 `len(eps)`、
> 以及 `zero_line` 只修了 timeseries 那條出口。
> 這次的變體是：**可觀測性本身也需要被觀測。**

判斷「到底有沒有在跑」不要靠螢幕，靠磁碟：

```bash
find ~/chart-of-the-day/data/series -mmin -10 | wc -l
```

`fetch.get()` 只在成功時寫 CSV，所以這個數字同時回答了兩件事 ——
**還在跑嗎**，以及**抓到的比例對不對**。

### 補記二：我在它腳下換了地板

那一輪最後噴出 `line 54: ??launchd: command not found`，取數卻是完整的（34/46）。

成因是我自己：**在腳本正在執行的當下改了那個檔案。** bash 讀 script 是邊讀邊跑、
記著位元組位移的 —— 我在前段插了 4 行（約 200 位元組）修緩衝，
python 跑完、bash 回頭繼續讀時，舊位移已經指到別的地方，
於是它讀到某一行的中段（內容剛好含 `launchd`）並試著執行它。

> **在指令列上改一支正在跑的 shell script，等於在它腳下換地板。**
> 正確做法是改到暫存檔再 `mv` 過去 —— 原子改名讓還在跑的行程繼續用舊的 inode。
> 這跟「已發布的日檔不改寫」是同一條規則的不同面：
> **有東西正在讀它的時候，就不要原地改它。**

實質影響只有末三行沒跑到（結束時間那行日誌與退出碼）。**這次是良性的**，
但同樣的錯發生在 `publish.py` 或 `podcast_docx.py` 執行中就不是了。

### 基準對照

| | 2026-08-16（舊機） | 2026-08-20（Mac mini） |
|---|---|---|
| ok/requested | 34/46 | **34/46** |
| 失敗 | ^GSPC | ^GSPC（Yahoo 哨兵，設計如此） |
| 已知被擋、走替代品 | 11 | 11 |
| 耗時 | 8 分 53 秒 | 5 分 23 秒 |
| host | MacBook-Pro.local | Mac-mini.local |

搬機之後第一次全鏈路對上基準。**明天 11:00 的 launchd 輪次才是 `PYTHONUNBUFFERED`
與那三行末尾的真正驗收** —— 今晚這一輪跑的是修改前的版本。

## 2026-08-21｜首輪跑完，以及一支從來沒成功過的哨兵

首輪 11:30 起、13:09 交回執，`chart_verify` **18 PASS · 0 FAIL**。
`about.data_path=prefetch`，預抓 11:00:01–11:06:51、34/46，本期 14 條序列全在成功清單內。

### 一、`series_freshness` 修好之後，用真檔驗過它真的會叫

它原本讀 `data`／`points`，而產出寫的是 `dates`／`values` —— 對著 13 天封存全綠、
一個數字都沒讀到。改成先認 `dates` 之後，拿今天的真檔做三段測試：
**落後 1 天 PASS、3 天 WARN、9 天 FAIL**，門檻 `daily_warn_days=2`／`daily_fail_days=5`。

第一次測沒有分辨力（弄壞前後都 WARN），成因是**我的測試腳本錯了**：
`_freshness` 取的是日期陣列的**最大值**，我只改最後一格，最大值還是倒數第二個。
> **一個測不出差別的測試，跟一個沒有守門人的檢查，輸出長得一模一樣。**

### 二、18 條檢查全部做了突變測試

拿今天的真檔逐條把它宣稱守護的東西弄壞，**18/18 都轉紅**。
這是 selftest 抓不到的那一半：fixture 是手寫的，跟程式照同一個心智模型，
兩邊自洽也可能一起錯（`series_freshness` 正是如此）。

另做了兩種掃描：**鍵名稽核**（檢查取用的鍵 vs 真實產出的鍵）三套皆零真陽性；
**讀取追蹤**（把 `doc` 包成會記錄自己被讀了哪些鍵的 dict）抓到
`advisory.dispatch_wellformed` 一個產出欄位都沒讀 —— 那條是設定檢查，已改寫 `covers`。

### 三、哨兵：caller 漏了 `permissions`

`sentinel/heartbeat.json` 在遠端是 **404**。查 Actions API：這支從 2026-08-20 13:10
建立以來只跑過一次（今天 07:59Z），結論 `startup_failure`。
比對三份 caller 才看出來：advisory 與 podcast 都有

```yaml
    permissions:
      contents: write
      issues: write
```

**只有 chart 沒有。** 被呼叫的 workflow 在自己那份裡宣告的權限是「請求」，
實際能拿到多少由 caller 決定。已補上。

同時補了 `com.kenny.kbwatch.chart` —— 在此之前**兩支 kbwatch 一支看 advisory、
一支看 podcast，沒有人看 chart**，所以「哨兵從來沒有心跳」這件事
不會出現在任何一條檢查裡。發現它的是「為什麼這個檔不存在」。

### 四、我把哨兵當診斷工具跑，在三個 repo 裡各偽造了一次心跳

`sentinel.py` **會寫檔**（它是哨兵本體，不是驗證器）。
`chart_verify.py` 的 docstring 寫著「完全無副作用」，我把那個屬性套到了 sentinel 上。
> **在拿一支程式當診斷之前，先問它寫不寫檔** —— 而不是假設同一個目錄下的東西性質相同。

三份都已還原（`git checkout -- sentinel/`；chart 那個目錄本來就不存在，直接刪）。

### 五、記下一個檢查程式照不到的軟失敗

靜態軌的末值標籤會與右軸刻度疊印（今天圖 3 的 `415.26` vs `4.90`）。
新增 `anchors.known_limits` 收這一類：**跟 `known_exceptions` 不同**，
那個是「舊期豁免」，這個是「現在就是這樣，而且檢查程式看不到」。
**還沒修** —— 疊不疊印取決於字型與 DPI，沙箱字型跟 Mac 不同，
在沙箱裡「修好了」不構成證據。

### 六、還沒做

1. **`~/advisory-knowledge-hub` 舊 checkout 還在 Mac 上**，停在 2026-08-18。
   今天首輪的報告寫著「含一次走錯上游路徑」—— **它已經真的害人一次了。**
2. 末值標籤疊印（見第五節），要在發布機上出圖比對才能修。
3. 08-18～08-20 沒有封存檔，`index.json` 現為 14 期。不回補。
