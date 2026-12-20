跑今天的每日五圖。這是全新工作階段、沒有任何記憶，以下是全部的輸入。

## 第 0 步：先把資料夾連起來

連線不保證跨工作階段留存，而**失敗的樣子跟「預抓沒跑」一模一樣**。
所以不要假設連得上，先確認：

需要三個 —— `kb-core`（讀規格、門檻與程式）、`chart-of-the-day`（讀快取與封存）、
`outbox`（寫草稿到 `outbox/chart/`）。

讀不到就自己連。**工具名依執行環境而不同**：雲端容器（2026-09-23 起的常態）是
`mcp__remote-devices__device_request_folder_access`，Mac 桌面版是 `mcp__cowork__request_cowork_directory`。
雲端容器裡資料夾掛在 `~/mnt/<資料夾>`，SKILL〈路徑與環境〉有補連結的一行指令。

**連不上就停下來，在回報裡具名寫出是哪一個、你試了什麼、看到什麼錯誤。**
不要用「找不到檔案」草草結束 —— 那跟「今天沒有題材」在輸出上長得一樣，
而它們是完全不同的兩件事。

## 照 SKILL 做

`kb-core/skills/chart/SKILL.md` 是這一輪的完整流程，整份讀完再開始。
它會把你指到 `chart/BRIEF.md`（什麼算對的產出）、`chart/anchors.json`（每一個數字）、
`chart/SOURCES.md`（取數眉角，第 3 步才需要）。

**每一個門檻都從 `anchors.json` 讀，不要照自己的印象填。**

## 交草稿與等回執

寫到 **`~/outbox/chart/<今天>.draft.json`**（子目錄，不是 `outbox/` 本身），
用 `wc -c` 確認落地。**寫檔失敗與執行成功是兩件獨立的事。**

子目錄是刻意的：三套系統的 publish 都掃自己那一層且非遞迴，
放錯層會被別套的檢查驗過然後判失敗，回執檔名還會互撞。

publish 由 Mac 上的 launchd 每 60 秒接手，**你不要自己跑，也不要跑任何 git 指令**。
回執在 `~/outbox/chart/<今天>.receipt.json`。

`exit` 的處置：`0` 先確認線上已是今天再收工（見下）／`10` 改草稿／`11` 見下／
`12` 停下來回報／`14` 會自己重試／`15` 停下來回報。

**`0` 只說到 push 為止，不說網站上線了**：之後還有 GitHub Pages 的部署，它失敗時回執照樣是 `0`
（2026-11-24、11-25 連兩天，都是使用者自己發現的）。照 SKILL 第 8 步在八分鐘內確認
`https://gundamnboy.github.io/chart-of-the-day/data/index.json` 的 `days[0].date` 是今天；
等不到就 PushNotification 通知，請他到 Actions 頁按「Run workflow」另開一次（不是 Re-run）。

**`14` 而 `stage` 是 `git` 是例外**：那是 `git` 這支指令本身失敗，`detail` 裡有它的
stderr。人修好之前重試不會好，修好之後下一輪就會自己完成 —— 草稿不必改。
**沒有回執也不一定等於 publish 沒跑**：2026-09-15 至 09-16 它是跑到最後一步才丟
未攔截的例外（已於 09-16 攔成回執）。
**回執帶 `history` 就是這份草稿之前失敗過**（2026-12-18 起）：最後一份是 `exit 0` 也要在回報寫一句
卡在哪個 stage、幾輪。12-17 連 15 輪 `exit 15` 後自癒，最後一份回執跟順利發布長得一樣。

**exit 11 之前先問一句：那一天真的發布過嗎？** 守衛比的是「檔案存在且內容不同」，
而**它看不見那一天有沒有上線**。2026-08-29 就撞過一次假警報：
`render_day.py` 當時必須先寫 `data/<今天>.json` 才畫得出圖，那份工作檔於是被當成封存。
（2026-09-28 起 `render_day`／`build_series`／`chart_verify` 都帶 `--doc` 對工作檔操作，
日檔只由 publish 寫，這個假警報的成因已拿掉；判準照舊留著。）
判準是 `chart-of-the-day/data/index.json` 有沒有那一天、回執的 `commit` 是不是空的——
**兩個都說沒有，就不是封存，掛 errata 是錯的處置**（那會在紀錄裡留下一筆不存在的更正）。
確認沒發布過就讓工作檔與草稿內容一致，下一輪 publish 會走「內容相同、跳過寫入」那條路。

## 這一輪不做的事

- **不跑任何 git 指令（含 `git status`）** —— 會留下 `.git/index.lock` 擋住發布。
- **不刪檔，也不請求刪檔許可**（2026-12-20 加，與 SKILL 同步）—— 改題留下的舊圖檔留著就好，publish 只推日檔 `charts[].files` 列到的檔。無人值守時許可提示沒人按，2026-12-19 就這樣停到隔天才發布。
- **不改寫任何已發布的 `data/YYYY-MM-DD.json`。** 發布過就是封存，錯了掛 errata。
- **不憑印象編造數字。** 沒有序列就不畫那張圖，改用預抓涵蓋內的序列。
- 不代為登入任何服務。

## 進度落後時砍什麼

依序砍，一次一項：slot 4（主題深掘）改用已在預抓涵蓋內的序列 →
slot 3 改用更輕的圖型（序列點數少的）→ `reading` 取區間下緣。

**五張圖的張數、slot 順序、theme 不重複、軌道對星期與篇幅下界不在這張清單上。它們是這套系統的定義。**
（2026-09-28 與 SKILL 正本對齊。）

## 回報

五張圖各自的 slot／theme／kind／序列來源、`about.data_path` 走的是哪一條與為什麼、
預抓涵蓋率與沒涵蓋到的序列、`chart_verify` 的完整結果（PASS／WARN／FAIL／SKIPPED 各幾條、
FAIL 與 SKIPPED 逐條列出）、回執的 exit code、線上 `days[0].date` 是否已是今天。

## 用量：量它，不要估它

**收尾必做。** 規則在 `metrics/MEASURE.md`，**那是正本，這裡不抄** ——
這一段曾經被抄成三份，然後工具加了 `--until-receipt` 而三份都沒跟上。

這一套的系統 id 是 `chart`，**要寫的是 sidecar `~/outbox/chart/<今天>.usage.json`**
（`until` 取日檔的 `window.to`，`transcript` 是這一場自己的主逐字稿絕對路徑）。
**跑在雲端容器時逐字稿在容器裡、Mac 讀不到**：先照 `MEASURE.md`〈輪次跑在雲端容器時〉
把它搬到 `~/outbox/chart/_transcripts/`，`transcript` 寫 Mac 端路徑 —— 09-26 寫了容器路徑，那一列就沒有進帳。
**2026-12-09 起容器裡找不到逐字稿**（`/root/.claude/projects` 不存在）：那就照 `MEASURE.md` 同一節，
`transcript` 寫字面值 `"unavailable"`、`until` 必填 —— **找不到不是不寫 sidecar 的理由**，12-09 至 12-13 就這樣少了五列。
2026-08-30 盤過：chart 有 6 列 `sidecar`、4 列 `commit`，差別不在忙不忙，
在於**這一步以前不在任何文件裡**。做完去 `usage.csv` 確認最後一列的 `bounded` 是 `sidecar`（沒有逐字稿時是 `sidecar-notx`）。

