# 交付、線上驗證與「網站沒更新」排查

本工作階段對 repo 只讀不寫，所以發布一律走這裡。權威流程是 `MAINTENANCE.md` §3。

## 交付：資料走 outbox，程式與文件走 patch

- **只改 `data.json`**（例如替每週覆核補做一輪）：產出 `data-YYYY-MM-DD.json` 與 `index-YYYY-MM-DD.html`（內嵌快照 `history` 裁 60 筆），放進 `/mnt/user-data/outputs/`，**一次** `device_commit_files` 寫進 **Mac 的** `/Users/macmini/outbox/bubble/`（`index` 在前），`device_bash` 比對 md5，再等回執 `<日期>.receipt.json` 的 `exit`（0 才算上線）。細節與 glob 規則見 brief §8.3。**同一天已經發布過一次的日期再投一次，行為沒驗證過——先問使用者。**
- **動到程式或文件**：commit 到 /tmp 的 clone（身分 `GunDamnBoy` / `haonung.chiang@gmail.com`）→ `git format-patch -1 --stdout` → 先在乾淨 clone 上 `git am` 驗一次 → `SendUserFile`，並 `device_commit_files` 一份到 `/Users/macmini/outbox/patches/`（`auto_publish.py` 不認 patch，放那裡只是方便使用者拿）。使用者在 `~/Projects/ai-bubble-monitor` 跑 `git pull --rebase && git am <patch> && git push`。**patch 不要含 `data.json`**——它每天被 Actions 改寫，`git am` 幾乎必定衝突。
- 推送程式碼會觸發一輪 Actions（`push` 事件，`data.json` 與 `backtest/**` 除外），所以不必另外按 Run workflow；約 1–2 分鐘後 `git ls-remote` 看得到 `data: auto update` 的新 commit。

全程不嘗試 push、不索取或使用 token。`bubble-publish`（抓 `~/Downloads`）只剩手動覆寫用途。

## 線上驗證（等使用者說推完了再做）

**用 `WebFetch`，不用 `curl`。** 本容器的 Bash 連不到 `gundamnboy.github.io`（回 http=000，不是逾時也不是 404，是連線直接被擋），curl 會拿到空字串、接在後面的 `python3 -c` 丟 JSONDecodeError，而流程往下走看起來像沒事。等 60–90 秒再抓：

```
WebFetch url: https://gundamnboy.github.io/ai-bubble-monitor/data.json
prompt: Report verbatim the value of meta.built, the top-level composite number, and quadrant.regime. Output only those three values.
```

比對 `meta.built` 與 `composite` 是不是剛推的那一版。**只看網頁上的日期不夠**——Pages 沒重建時日期也會是舊的，而那正是最需要抓到的情況。

**拿到舊值時**：這個 URL 有 15 分鐘快取，唯一經實測有效的 cache-buster 是**換檔名**——抓這次推送裡改過的另一個檔案（`README.md`、`MAINTENANCE.md`…），它若是新版，站台就已經好了、`data.json` 只是快取。乾淨 URL 是耗材，一個檔名只能用一次；全部用完還不確定就等 15 分鐘，或直接看 repo 的 commit。（`?t=` 與多打斜線都無效：快取鍵忽略 query string、路徑會被正規化。）

## 「網站沒更新」的排查順序

先定位斷在哪一層，再決定要不要動程式：

1. `data.json` 在 repo 裡也是舊的 → Actions 沒跑或整批失敗，去看 Actions log。
2. repo 裡是新的、網站是舊的 → **Pages 沒重建**，先確認 workflow 最後的 `POST /pages/builds` 步驟還在且沒失敗。
3. 兩邊都新、只有瀏覽器是舊的 → 快取。**硬重新整理（Cmd/Ctrl+Shift+R）**；`?v=時間戳` 一般也有效，但未經實測、當成試試看而不是保證。WebFetch／Pages 邊緣那層快取對 query string 確定無效，改用上一節的換檔名。

## 閘門在你動手前就可能是紅的：引擎端的來源失敗

`auto_publish.py` 以 `gate.py` 與 `healthcheck.py` 當閘門，任一不過就 `park` 並 `return 5`。
`healthcheck.py` 對白名單（`KNOWN_FAIL`）外的失敗來源**依 `meta.lastAutoRun.failrun` 分級**（v2.3.2）：
連續 1 次 WARN、連續 ≥2 次 FAIL。`meta.lastAutoRun` 是引擎寫的、覆核不能動，
所以連續失敗的紅燈會一直留到某一次引擎執行成功為止，中間任何覆核交上去都會被 park。
**沒有草稿時 `auto_publish.py` 不跑閘門**，所以這盞紅燈在交件之前不會有徵兆。
每週覆核遇到時走 brief §8.4 末段的「引擎端 FAIL」分支：不投遞、推播請使用者處理。

處置：
- **不要把會壞的來源加進 `KNOWN_FAIL`**——那會弱化「新失敗來源要被看見」這條設計（§6.26）。
- **也不要為了讓閘門變綠而改 `meta.lastAutoRun`／`failrun`。**
- 連續失敗 1–2 次：請使用者按一次 Run workflow（或等下一次 cron），通常就好。
- **連續失敗 ≥3 次**：重跑多半修不好，是來源本身的事——查 Actions 日誌（要使用者貼）、修抓取或做降級。
  2026-11-30 的 `multpl CAPE`（`failrun` 5）就是這樣，最後的處置是 v2.3.3 的價格推估（`MAINTENANCE.md` §6.27）。
- 引擎恢復後，每週覆核要**從新的 clone 重做收尾**再投遞——舊草稿帶著舊的 `lastAutoRun`，閘門照樣會擋（2026-11-09 實測）。

**交付前先跑一次 `healthcheck.py`，FAIL 不是 0 就不要交。**
