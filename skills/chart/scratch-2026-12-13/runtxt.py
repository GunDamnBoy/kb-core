RUN=[
"五張圖、theme 五個各異（金融、併購與企業／美股與財報／央行、利率與匯率／中國／信用債）。今天星期日，週末週線複查；昨天（12-12）用利率與匯率，今天挑信用與風險偏好（上週日 12-06 同一條，跨週可比）。",
"release_day：about.macro_release 原樣搬入（checked_at 2026-12-13T11:02:35+08:00、無 error），NFP、CPI、PCE 皆 fresh=false，今天不是發布日。",
"上游：advisory-rewrite/data/2026-12-13.json 開工時已存在（84 條），未等候。只讀 prep 標題清單與選定的 1、7、8、12、24、25、31、67、68 號卡全文。",
"slot 1、2、4 為當天的事（週日，最新交易日 12-11）：slot 1 卡 1（12-12 Bloomberg 銀行股熊市），圖用 XLF、SP500 至 12-11；slot 2 卡 25、8（12-09 FOMC 與其後市場反應），圖用 VIXCLS 至 12-10（FRED 末日）；slot 4 卡 31（12-12 新華社經濟工作會議側記），圖用 FXI 至 12-11。slot 3 原題卡 24（12-12 Slok 2027 展望），七天內，圖用 DTB3／DGS2／DGS10／DGS30 至 12-10，問題改為「最近一季壓力在長端加重還是在短端」。",
"data_path＝prefetch：狀態檔 2026-12-13T11:02:35+08:00（開工時 0.5 小時前，門檻 30h，有效），41/53 成功、失敗 1、跳過 10。本期序列 XLF、SP500、VIXCLS、DTB3、DGS2、DGS10、DGS30、T10YIE、FXI、BAMLH0A3HYC、BAMLH0A0HYM2、BAMLH0A1HYBB、BAMLC0A0CM 全在預抓涵蓋內，沒有走 direct 或 browser。",
"series 來源：slot 1、2、4 寫 series_spec（rebase／raw）由 build_series 實體化；slot 3 grouped_bar 與 slot 5 週線序列為手工計算，寫 provenance.series_ids 與 computed（週線取 ISO 週最後一個觀測不在 spec 文法內）。",
"新鮮度：硬失敗 0 條。VIXCLS、DGS*、DTB3 與 ICE BofA 四條末日 12-10（FRED 固定落後），subtitle／note 已寫基準日。prep 警示的 PCEPI、PCEPILFE（末日 10-01）本期未用。",
"握手與代理：本期未用握手路線；FXI、XLF 是 ETF 本身（note 已寫 FXI 是 ETF 不是指數）。取數失敗只有 ^TWOII（dead_series 已登錄、失敗形狀相符，連續 89 輪），不重寫；哨兵 ^GSPC 紅為預期值。沒有序列達 failure_streak_warn。",
"快取有但未抓 3 條：2408.TW、2344.TW（末日 11-25）、STX（末日 11-13），連續第七期列出，仍沒有人在管；本期未用。",
"kind：slot 3 grouped_bar 為非折線，非首次使用。prep 提示 range_area、stacked_bar、gauge、pct_stacked_bar 14 期未出現；本期資料形狀（期間變動比大小、單條水準、週線多條）不適合這幾種，未硬換。slot 5 用滿 4 條序列（series_cap WARN），與 12-06 期同軌同構，跨週可比，未拆圖。",
"與前期重疊：slot 4 的 FXI 低點延續 12-07 期 china-large-cap-etf-lowest-since-april-2025（當時 12-04 31.06），本期 12-10 30.90 再低一層，判讀已明寫；12-07 期 watch「FXI 12 月底是否低於 11 月底的 31.99」月底未到。slot 2 與 12-09 期 vix-under-20-never-lasted-since-october 同一條序列，本期問的是單日跳升的稀有度；12-09 期 watch「高收益 OAS 是否升破 11/25 的 3.77%」——12-10 為 3.76，尚未成立。",
"軌道接續：上期同軌 12-06 watch「12/4 CCC 是否重新擴大 20 基點以上」——12-03 13.50→12-04 13.58（+8），未成立；「下一期高收益週末值能否守在 3.50% 以下」——12-04 週 3.55、12-10 週 3.76，未成立。12-06 期以 12-03 為該週末值，12-04 其後入快取，本期週末值改以 12-04 計（CCC 13.58、高收益 3.55）。已寫入 slot 5 判讀與 provenance。",
"媒體口徑：slot 1 KBW 指數、高盛、大摩跌幅與 KBWB 今年 −7.6% 取自卡 1，XLF／SP500 自算；卡 1 的 S&P 今年 +3.2% 與自算 +3.22% 一致。slot 2 FOMC 內容取自卡 25，VIX、SP500 −2.91% 自算。slot 3 Slok 的赤字與 AI 發債占比取自卡 24，殖利率變動自算。slot 4 會議內容取自卡 31，FXI 自算。slot 5 卡 67、68 的 12-03→12-10 擴 28／4 基點與自算日值一致，圖上週變動以 12-04 週末值為基期（21／3）。",
"QA：render_day 5σ 檢查 4 筆旗標，全歸真實事件：VIX 2026-11-05（+69.66%，11-05 美股重挫）、FXI 2025-04-07（−8.37%，對等關稅衝擊）、CCC 以下與高收益週線 2025-04-04（關稅衝擊當週）。處置寫在 qa_dispositions，皆沿用前期封存的同一事件判定。",
"chart_verify（工作檔）：20 PASS · 1 WARN（chart.series_cap，slot 5 四條）· 0 FAIL · 0 SKIPPED · 0 ENV。第一次跑曾 FAIL chart.lengths（slot 1 title 33 字、slot 4／5 takeaway 71 字、headline 33 字），已改並重畫。PNG 五張都看過：slot 2 的 11/20 與 12/10 marker 標籤重疊，拿掉 12/10（線尾已標 26.23）。本期沒有首次使用的圖型。",
"下一輪：週一軌道圖為利率與匯率（12-12 週六已用於週線複查，週一照星期排）。可接續 slot 2 12/15 PPI 後 VIX 能否回到 20 以下、slot 5 FRED 12-11 資料點高收益是否升破 3.77%、slot 1 XLF 與標普跌幅差。2408.TW／2344.TW／STX 仍未進預抓。"
]
TO="2026-12-13T11:41:00+08:00"
