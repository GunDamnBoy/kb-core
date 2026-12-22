# 同步比對清單（子代理任務）

第 2 步用。逐區比對，每區給結論（相符／不一致／不適用）；不一致處指出**行號與原文**。產出就是這份不一致清單本身，不附改進建議。

## 先確認權威落在哪裡

**「brief」這個詞在拆檔之後指兩份不同的檔，比對前先分清楚：**

| 要查什麼 | 現在的權威 |
|---|---|
| 什麼算對的產出、當期失敗判準 | `kb-core/podcast/BRIEF.md` |
| **每一個數字**（篇幅層級、每集件數、受控詞表、去重、品質門檻） | `kb-core/podcast/anchors.json` |
| 每天怎麼跑（流程與分支） | `kb-core/scripts/podcast/DIGEST-PROMPT.md`（**正本**） |
| 撰寫 subagent 的規則 | `kb-core/scripts/podcast/preamble.md` |
| **節目清單與 A/B 分類、官方稿入口** | `AGENT_BRIEF.md` **第 1 節** |
| podfetch 管線讀法、基礎設施備忘、變更紀錄 | `AGENT_BRIEF.md` 第 2／6／8 節 |
| 發布前檢查 | `kb-core/checks/podcast.py`＋`systems/podcast.py`＋`tools/podcast_verify.py` |

**`AGENT_BRIEF.md` 開頭掛著 2026-08-21 的失效橫幅，只剩第 1／2／6／8 節權威**，其餘一律以 kb-core 為準。**但「已降級」不等於「可以放著爛」** —— 08-23 就在第 6 節（權威區）抓到兩處硬錯：一支已退場的推送者、一份少了兩個資料夾的連線清單。**權威區的錯誤比降級區嚴重，優先查它。**

對照檔還有：雲端排程「Podcast daily 0300」的 prompt（用 `mcp__claude-code-remote__list_triggers` 翻頁找到、讀 `derived_state.prompt`；`list_scheduled_tasks` 看不到它，排程執行時也不再出現 `uploads/SKILL.md`，2026-10-17 訂正）、`data/observations.json`（2026-12-18 起凍結，只核它沒有再變動）、`README.md`。

## 正本 ↔ 副本（**有兩組，不是一組**）

本節有兩組：`DIGEST-PROMPT` ↔ 排程 `SKILL.md`，以及
**`kb-core/skills/maintain/` 正本 ↔ 已安裝的技能副本**。
第二組有機械檢查（`healthcheck.check_skill_copy()`，WARN 級），第一組沒有。
**改了 kb-core 那份正本之後，`check_skill_copy` 會一直報不一致，直到整個 `maintain`
目錄重新打包成 `.skill` 並由使用者安裝覆蓋**（`save_skill` 只換得掉 `SKILL.md`、動不到附屬檔）。
所以動技能正本的那一場，**收工前要交付 `.skill` 檔，否則下一場會看到一個不知從何而來的 WARN**。

### 第一組：`DIGEST-PROMPT.md` ↔ 排程 `SKILL.md`

**2026-10-17 起這一組改成：排程 prompt 是指標式（約 20 行），只核三件事**——它指的路徑 `kb-core/scripts/podcast/DIGEST-PROMPT.md` 還在、
它寫的「讀到最後一行」那句與正本末行一致、它那三條破壞性禁令沒有和正本衝突。**若發現有人把整份副本貼回去了**，才照下面的舊規矩逐字比對。

**這是唯一一處整份複製，也是最會出事的一處。**

- `diff` 正本與副本，**逐字相同才算同步**（2026-10-17 起正本沒有 front matter；副本檔尾少一個換行符不算差異）。
  **不要用行數當判準**（副本檔尾可能沒有換行符，`wc -l` 會誤報成「看起來不同步」）。
- **不要接受文件裡任何「目前同步」的宣稱當證據** —— 08-22 `FILES.md` 寫了「實測只差 front matter」，而那是 06:41 量的，正本 11:59 又改了，副本整整少了一節（第 199–217 行的用量指示），**沒有人回頭改那句話**。實害：兩輪都照舊版填了自述值，`eff_tokens_k` 因此有 4913／235／276 三個相差 20 倍的值。
- 副本缺一整節時，**症狀是「執行者照舊版做事」而不是報錯**。所以要比對的是內容，不是「有沒有人說過同步」。
- **漂移可以是雙向的，不要只查「副本少了什麼」**（2026-08-30 新增）。那天正本 292 行、副本 308 行，
  **兩邊各缺一塊**：正本有一段 08-23 之後的訂正副本沒有，副本有一整段「不要抄自述值」的警告正本沒有，
  而且**同一節的結論相反**（正本「搆得到了」／副本「搆不到」）。**行數對不上時先算偏移**：
  在數個分散錨點確認偏移恆為 +5，分歧就會被夾出來。
- **正本自己也可能打架。** 同一次還抓到正本的節標題（「這一輪量不到，所以不要填」）
  與六行之下的內文（「搆得到了，這一段的結論已經過期」）直接相反 ——
  **在正本上打補丁而不改標題，會讓副本的維護者不知道該同步哪一句。**
- **哪一份是對的要去查，不要預設正本贏。** 08-30 那次是查了 `kb-core/metrics/usage.csv`
  有沒有 podcast 的列、沙箱裡有沒有 `.claude/projects` 之後才確認正本是對的
  —— **兩份相反時，兩份都可能是舊的。**

## 規格四份之間

**拆檔之後的失效形態是「只改其中一份」，所以四份要一起看。**

- **執行時刻**：`anchors.schedule`（wake 00:55／podfetch 01:00／digest 03:00／`official_transcripts` 應為 `null`）↔ `AGENT_BRIEF` 第 0 節時序表 ↔ 實查 `list_triggers` 的 `cron_expression`（實際觸發看 `last_fired_at`／`last_run.fired_at`，約晚 10 分鐘）
- **節目數量與 showKey**：`shows.json` ↔ `README` 的「N 檔」與追蹤清單 ↔ `AGENT_BRIEF` 第 1 節的 A 類表。**README 內部也要自我核對**（08-23 抓到它的 A 類清單含已除役的 Lex Fridman，與同檔追蹤清單矛盾）
- **退援四層**：順序、FT 是第 1 層特例不是獨立層、FT 失效退回第 2 層不跳 YouTube，**以及「>120 分鐘的 A 類直接用 podfetch 稿」** —— 這一條要在 `anchors.fallback_order`、`AGENT_BRIEF` 第 1／2 節、**`DIGEST-PROMPT` 第 1 之二步**都在（08-23 補上流程正本那一處；在此之前每天唯一講「A 類怎麼辦」的那段文字裡沒有它）
- **去重**：`anchors.dedup`（`title` ＋ `durationMs` 兩者都同才合併、`require_both`、`keep_by`、`⚠︎` 佔位不算已收錄）↔ `DIGEST-PROMPT` 第 2 步 ↔ `checks/podcast.py` 的 `_no_dupes`（應從 anchors 讀，不寫死）
- **內容規格**：`anchors.length_tiers` ＋ `_length_tiers_rules` ＋ `per_episode` ↔ `BRIEF` 第四／五節 ↔ `preamble` 第一節 ↔ `checks` 的 `chars_in_tier`。**`topics` 詞表要逐字逐序比對**（最容易錯）
- **日期檔的欄位形狀**：`BRIEF` 第二節的清單 ↔ `data/<date>.json` 實檔 ↔ `systems/podcast.py` 實際讀的欄位。**這一區 08-23 抓到三處**：`quotes[]` 寫成 `speaker` 而實檔是 `by`、`trackId` 與 `minutes` 兩個必要欄位不在清單裡。**`trackId` 缺席的後果是金句閘門判 SKIPPED —— 安靜地開著。**
- **三種品質旗標**：`anchors.quality.note_dimensions` 的分工（`warnings` 決定 status／後兩者不影響）↔ `preamble` 第五、九節 ↔ **`DIGEST-PROMPT`**（組檔者要產出 `quality{}` 四個子欄位。**2026-09-13 起 `DIGEST-PROMPT` 第 4 步已明列四個子欄位**——在那之前它只靠一句「形狀照 `BRIEF.md` 第二節」轉指，這一條記了兩週才修。比對時確認那一段還在，**規則的執行者不是規則的讀者**）
- **帳本退場的殘留**（2026-12-18 新增，取代原「觀察點記分板四邊」與「無法驗證退路四邊」兩區）：驗證機制已退場。查 `BRIEF`／`anchors`／`DIGEST-PROMPT`／`preamble`／`dispatch-common`／`checks/podcast.py`／`systems/podcast.py`／`healthcheck.py`／`index.html`／`README.md`／`AGENT_BRIEF.md` 有沒有哪一處**仍叫執行者寫帳本、寫 `postscript`、或把帳本當發布條件**；也查最近的日檔有沒有又長出 `postscript`。`data/observations.json` 應停在 2026-12-18 不再變動。
- **外包給子代理的指示是否自足**（判準見 `FILES.md`「子代理的視野」）。`preamble` 自稱「這裡就是全部的規則」，**核對它是不是真的**。**2026-09-17 抓到它在一個維度上不成立**：它從頭到尾沒有規定 JSON 交件的載體，而全檔唯一跟檔案有關的祈使句是第一節的「骨架**不要**寫成檔案」（方向相反）。那天八個 subagent 有三個只把 JSON 寫在回覆正文、整批重派。**「規則齊不齊」要連交付方式一起看，不是只看內容規則。**
- **循環重複五鍵的四邊**（2026-09-17 新增，隨 `cycle_repeats()` 一起來）：`anchors.quality.cycle_min_*`（五個鍵）↔ `kbcore/transcript.py` 的 `cycle_repeats()` docstring ↔ `tools/podcast_dupmap.py` 實際讀哪幾個 ↔ `preamble` 第九節與 `DIGEST-PROMPT` 第 1 步的敘述。**這一區一出生就打架**：新增當天 anchors 與 docstring 寫「36 份（19.9%）／profg 15.7%／iltb 3.5%」，而 `preamble`／`DIGEST-PROMPT`／`MAINTENANCE` 三份寫的是正確的「35 份（19.3%）／4.29%／2.89%」——**五份文件兩份錯三份對，而錯的那一份是 anchors，也就是「每一個數字唯一的家」**。比對時**一定要自己重跑一次**，不要文件對文件。**還要核對「覆蓋率」有沒有標定義**（`covered` 只算副本、不含第一份原文，含不含直接決定 iltb 過不過門檻）。
- **2026-09-28 新增的三組鍵與讀者**：（一）`anchors.quality.chunk_truncation_*` ↔ `tools/podcast_dupmap.py` 的 `chunk_truncations()` ↔ `DIGEST-PROMPT` 第 1 步的敘述；（二）~~`observations_low_episode_day` ↔ `_ledger` ↔ 第 4 步 `postscript`~~（2026-12-18 隨帳本退場不適用）；（三）episode 的 `sourceLayer` 欄位 ↔ `BRIEF` 第二節欄位清單 ↔ `DIGEST-PROMPT` 第 4 步 ↔ `checks` 的 `_chars_in_tier` ↔ `anchors._length_tiers_rules.official_transcript_overrun_field`。**三組都要讀程式確認它真的讀這個鍵**，不要文件對文件。
- **執行環境兩種**（2026-09-28 新增）：`DIGEST-PROMPT` 第 0 步的環境表 ↔ 第 1 步「在看得到掛載點的那個 shell 跑」↔ `AGENT_BRIEF` 第 2、6 節的連線說明。排程在雲端工作階段跑時，雲端 `Bash` 沒有 `/sessions/*/mnt`，**照舊版字面做會在第 1 步回 No such file、長得跟「今天沒有逐字稿」一樣**。
- **回執 `stage` 值的三邊**（2026-09-17 新增）：`tools/publish.py` 產出哪些 `stage` ↔ `DIGEST-PROMPT` 第 7 步教執行者怎麼判 ↔ `AGENT_BRIEF` 第 5 節。**`publish.py` 是五套共用的**，改它要先 `grep -rn "staged_paths=" systems/*.py` 數形狀，並確認全庫沒有程式在讀 `stage`（09-17 實查：`usage_gaps.py` 與 `schedule_gaps.py` 都只讀 `exit`）。
- **`staged_paths` 三邊**（2026-09-03 新增，隨 `healthcheck.check_worktree()` 一起來）：`systems/podcast.py` 的 `staged_paths` ↔ `healthcheck.py` 的 `check_worktree()` 排除哪些路徑 ↔ `MODIFY.md` 驗證第 6 項。**這三邊只要有一邊改了，另外兩邊會安靜地失準**：排除多了，髒檔就漏報；排除少了，publish 自己會 add 的檔被報成髒檔、每天假警報。**別套系統的形狀不要抄過來**——2026-09-03 實跑 `grep -rn "staged_paths" systems/*.py` 數到六套三種形狀：常數（podcast／tracer）、常數含**檔案**（投顧 `["data", "index.html"]`）、**條件式**（chart／research 視 `charts/<date>` 存在才加，convergence 刻意寫成函式拒絕預設值）。**`MODIFY.md` 教的那行 `grep "staged_paths="` 六行全看得到**（2026-09-13 實跑訂正：本條原寫「只看得到六行裡的三行」，**那是錯的**——`staged_paths=staged_paths` 本身就含有子字串 `staged_paths=`）。真正的限制是**那一行看不出形狀**：其中三支印出來只有 `staged_paths=staged_paths`，要再跳到函式定義才知道它是條件式，而 08-24 出事的正是條件式那一類。**「看不到」與「看得到但看不出形狀」是兩件事**，寫成前者會讓人去找一個不存在的替代指令。（同一句錯誤宣稱在 `healthcheck.py` 也有一份，09-13 同批訂正——**它在兩個地方各活了一份，而修的時候差點只修被指到的那一處**。）
- **第四層佔位的三個讀者**（2026-09-29 新增）：`anchors.dedup.placeholder_not_collected`（⚠︎）↔ `checks/podcast.py` 的 `_counts`（佔位不准有金句）與 `_chars_in_tier`（佔位且低於下界不套段數）↔ `anchors.fallback_order` 第 4 層 note。**三者都要從 anchors 讀符號、不寫死**，且兩條檢查對「什麼算佔位」要用同一個判法（`source.lstrip().startswith(mark)`）。另核 `podfetch.py` 探測的三個常數（5xx 重試等 10／20 秒、事後重測等 120 秒）與 `MAINTENANCE.md` 第 4C 節第 4 條末段一致——它們在程式裡、不在 anchors，所以沒有機械比對。
- **派工共通檔三邊**（2026-10-03 新增）：`scripts/podcast/dispatch-common.md` 的交件 JSON 形狀 ↔ `preamble.md`（第一節產出欄位、第十節交件載體）↔ `DIGEST-PROMPT` 第 3、4 步（派工單要帶什麼、組檔讀哪些欄位）↔ `BRIEF` 第二節欄位清單。**`dispatch-common.md` 不該長出規則**——它只放交件格式與無人值守硬規則；看到它寫了撰寫規則就是漂移。另核 `sourceLayer` 的定義在四處是否一致（整數 1–4、退援層級、與篇幅級距無關），以及「第 N 層」在派工相關文字裡是否只指退援層級。
- **`data/` 底下的寫入者與排除規則三邊**（2026-11-11 新增）：`podcast-knowledge-digest/data/.gitignore`（排除 `*.tmp`／`*.bak`／`*.orig`）↔ `tools/publish.py` 的 `git add -- data`、`atomic_write()` 的 `.tmp` 與 `ls-files --others --exclude-standard` 對帳 ↔ `DIGEST-PROMPT`「這一輪不做的事」與第 5 步（2026-12-18 起日報不寫 `data/` 任何檔）。**核對 `.gitignore` 已進 origin**（11-11 本機 commit `3cf63c5`，靠下一輪 publish 的 rebase＋push 帶上去；之後對它的修改才由 publish 順手提交），以及 `deploy.yml` 的 `verify_site_index` 沒有因 `data/` 有非 JSON 檔而失敗。同場另補的三句規格也一起核：壓縮比單位（第 3 步）、`published` 取 UTC 日期與 `episodes[]` 照 `show_priority`（第 4 步）——**拿最近一期日檔實測**，不要文件對文件。
- **FAILED 不收／滑出視窗**（2026-11-25 那場帶進來，2026-12-12 補進本檔）：`DIGEST-PROMPT` 第 1 之一步 ↔ `anchors.window.source` 與 `schedule.structural_tradeoff` ↔ `anchors.fallback_order` 第 1、4 層 note ↔ `AGENT_BRIEF` 第 0 節時段取捨與第 1 節「會掉集數的情況」 ↔ `README` 第 9 行。各處都要說「前一晚晚到的下一版收得到；漏跑過久、反覆 FAILED、當天沒出現在查詢結果裡的會掉」，**視窗上限都是 168 小時**（2026-12-22 由 72 改）。
- **漏集對帳**（2026-12-22 新增）：`podfetch.py` 的 `discover(audit=…)` 與 manifest 的 `missed`／`lookupFailed` ↔ `config.json` 的 `missed_audit_days`（要小於 `seen` 保留天數）↔ `tools/podcast_verify.py` 印的三種字樣 ↔ `DIGEST-PROMPT` 第 1 之一之二步。
- **排程輪次不抓官方稿的節目**（2026-12-18 那場帶進來，12-22 補進本檔）：`DIGEST-PROMPT` 第 1 之二步清單 ↔ `anchors.fallback_order` 第 1 層 note ↔ `AGENT_BRIEF` 第 1 節表格與表頭 ↔ `BRIEF` 第三節 ↔ `README`「全文來源」。
- **Pages 部署查核**（2026-11-26 那場帶進來，2026-12-12 補進本檔）：`DIGEST-PROMPT` 第 7 之一步（讀 `.git/refs/heads/main` 取雜湊、查 Actions API、帶 cache-buster 讀線上 `days[0]`）↔「回報」必答項的部署結果 ↔ `healthcheck.py` 的「線上狀態」那條。核對它沒有叫執行者跑 git 或用瀏覽器。
- **排程輪次不走瀏覽器**（2026-12-12 新增）：`DIGEST-PROMPT` 第 1 之二步 ↔ `dispatch-common.md` 無人值守硬規則 ↔ `AGENT_BRIEF` 第 1 節 Unhedged 列與第 2 節 FT 特例、YouTube 層 ↔ `anchors.fallback_order` 第 3 層 ↔ 排程指標 prompt 的禁令 3（指標只寫「內建瀏覽器」，以 DIGEST 為準）。Claude in Chrome 也算瀏覽器——它讀頁會跳出要人按的權限提示。
- **退回原因三種**（2026-10-03 新增）：`DIGEST-PROMPT` 第 1 之二步的三種退回原因表 ↔ `BRIEF` 第三節 ↔ `AGENT_BRIEF` 第 1 節各 A 類列的敘述 ↔ 最近一週日檔 A 類集數的 `source` 實際寫法。

## 每一份的內部自我一致性

- 同一數值在不同段落是否打架
- **標題或敘述宣告的數量 vs 實際條目數**（08-23 抓到 `checks/podcast.py` 檔頭寫「這十條」而 podfetch suite 實為 11 條）
- **「現在只有 X，還沒有 Y」這類階段性敘述是否還成立**（同上檔頭有一整節寫「為什麼現在只有取數層，沒有日報層」，而同一個檔案第 572 行以下就是日報層 —— **判斷是對的、兌現了，但沒有人回頭刪那一節**）
- **「由某某負責／由哨兵處理」這類宣稱，去確認某某真的在跑**（08-23 抓到 `BRIEF` 第八節「判定到期由哨兵開 issue」，而 `sentinel/report.md` 印的是 ⏭️ 未執行，且帳本形狀與它不相容）
- **自我指涉的數字有沒有標時點**（例如 `checks` 裡的「N 條裡 M 條」）
- 跨檔引用有沒有斷鏈，**章節號也要核**（08-23 抓到 `AGENT_BRIEF` 開頭指的「第 3 步／第 5.5 步／第 6 步」三處內容全部不存在，`anchors.fetch_limits.subagent_threshold_kb` 全庫零讀者，**該鍵 09-02 已除役**）。**除役之後記得回頭改記載它的那幾處** —— 09-02 除役時三處全部漏改，等於把一個舊斷鏈換成三個新的過期記載

## 這份清單自己

**比對前先確認本檔沒有落後**——用來查漂移的東西自己漂了是最難發現的一種，因為沒有人拿它去查它自己。
以下任一條成立，就先補本檔再比對：

1. 本檔 mtime 比 `MAINTENANCE.md` 第 12 節 `### 逐場登記` 速查表最新一列的日期舊（速查表是索引，每一場都必須有一列）。
   讀那一場，確認它有沒有新增「需要比對的東西」——光比 mtime 只知道它舊了，不知道舊掉的是哪一塊。
2. 本場動了 `healthcheck.py` 的 `main()` 檢查串列、`checks/podcast.py` 的檢查清單、或任何 `systems/*.py`——
   這三處是新增比對關係的來源，當場就問「這新增了哪一組需要比對的東西」。登記簿收工才寫，
   而複驗跑在收工之前，所以第 1 條抓不到本場自己漏的。
3. 速查表最新一列比今天舊超過 7 天——先分清楚是真的沒有場次，還是有人只寫了第 12 節上方的
   `### YYYY-MM-DD` 區塊而沒進速查表；後者的話，補上那幾列，並把那幾場的比對關係補進本檔。
