# wgd — 整局差分

原版 `FD2.EXE` 與重建版吃同一個存檔與同一份按鍵排程，在排程的靜置檢查點比對遊戲狀態，是第 3 層驗證（整局差分）的骨幹。兩邊都跑未修改的執行檔、固定 cycles、DOSBox-X 一律 silent；按鍵由客體內的送鍵 TSR 以邏輯按鍵流送進 BIOS 鍵盤緩衝區，不用 DOSBox-X 的 autotype。做法的原理（為什麼要邏輯按鍵流、autotype 的競爭與真實時間計時、哪些等待會抽亂數）見 `rebuild_info/verification.md`「原版 runtime 差分」。

| 檔案 | 內容 |
| --- | --- |
| `keyinj.S` | 客體內送鍵 TSR（16 位元 .COM）：安裝時把 BIOS tick 歸零、掛 INT 1Ch；一次只管一個鍵，緩衝區空了才送、被遊戲讀走才換下一鍵、被 `fd2_clear_keyboard_buffer` 丟掉就在下一個 tick 重送；已讀鍵數、TSR 的段與緩衝區紀錄筆數寫在 BDA 0040:00F0／F2／F4，看到最後一次讀鍵的那個 tick（32 位元）寫在 0040:00F6，緩衝區每次變化與每次送鍵記在程式尾端的紀錄（最多 6000 筆） |
| `keyinj.py` | 排程文字的解析與檢查點、以 LLVM `clang`／`ld.lld` 組譯 `keyinj.S` 並接上排程產生 `KEYINJ.COM`、把緩衝區紀錄解成每次送鍵的去向（讀走或丟掉）與時刻 |
| `snapshot.py` | 讀 DOSBox-X 快照：客體 RAM、BDA、mode 13h 畫面（另附不依賴外部套件的灰階 PNG 寫出）；從跑的那支 EXE 解析 LE 物件，以物件初始內容的 64 byte 簽章投票定位每個物件在 RAM 的位置；符號位置原版取自 `src/include/` 各 header 中全域宣告的位址註解、重建版取自它的 wlink map（map 的群組大小必須等於 EXE 的物件大小）；讀出比對用的狀態 |
| `dosrun.py` | 準備遊戲目錄（`fd2_game_files/` 的真實檔案、指定的 FD2.EXE 與 FD2.SAV、`KEYINJ.COM`）、寫 DOSBox-X 設定、執行並逐張複製 autosave 快照；全部鍵讀完且 BIOS tick 再過 `tail`（預設 500）後停止，DOSBox-X 自己結束或超過牆鐘時間也停止；DOSBox-X 經由 `tools/dosbox_slots/` 的名額啟動（工具名 `wgd`），牆鐘時間從取得名額後起算 |
| `decode.py` | 跑一邊到寫出結果為止：經 `dosrun.py` 執行、逐張快照解碼、判定每個檢查點（`judge`），寫出 `run.json` 與 `checkpoints.json`。原版保存結果的指紋只取這支與它用到的 `snapshot.py`、`keyinj.py`、`dosrun.py`，所以獨立於 `wgd.py` 的比對、例外紀錄與涵蓋寫入 |
| `wgd.py` | 命令列：`run` 跑一邊並解碼、`compare` 比對兩次執行、`diff` 同時跑原版與重建版再比對；比對時套用例外紀錄的「整局差分」表 |
| `origcache.py` | 原版結果快取：每個案例原版那一邊的 `checkpoints.json` 與 `run.json` 只產生一次，存在 `tools/shared_cache/` 的共用快取（見「原版結果快取」） |
| `macro.py` | 戰場隨機選單巨集：固定種子、不看狀態，產生排程文字（見「戰場案例」） |
| `endturn.py` | 「只按結束回合」排程：`write` 依 `tests/wgd/end_turn.tsv` 寫出 `tests/wgd/end_turn/chNN.sched`；`probe` 以原版跑一次並列出每個檢查點的回合、play-active、章節、結束碼與種子，供決定該章的角落與回合數 |
| `town.py` | 城鎮到戰場排程（CH02～CH30）：`info` 列出各章的城鎮存檔欄位、劇情章或戰鬥章與出戰編成的成員排列，`probe` 以原版跑一次並報告抵達戰場時的已讀鍵數與開場的 Enter 數 K，`write` 依 `tests/wgd/town.tsv` 寫出 `tests/wgd/town/chNN.sched`（見「城鎮到戰場案例」） |
| `townmenu.py` | 城鎮選單巨集（23 個劇情章）：`list` 列出各章的城鎮存檔欄位與神秘商店熱鍵，`write` 寫出 `tests/wgd/town_menu/chNN.sched`（見「城鎮選單巨集案例」） |
| `deadsave.py` | 陣亡衍生存檔：從 `tests/saves/town/` 的真實存檔，在執行時產生指定欄位中指定隊員陣亡的存檔；案例表以 `存檔#dead=欄位:隊員,…` 指名（見「城鎮選單巨集案例」） |
| `newgame.py` | CH01 新遊戲排程：`probe` 以原版或重建版跑一次並報告抵達戰場時的已讀鍵數與序章的 Enter 數 K，`write --enters K` 寫出 `tests/wgd/ch01_new_game.sched`（見「CH01 新遊戲案例」） |
| `blockcov.py` | 區塊涵蓋率版（見「區塊涵蓋率」）：`build` 建置正式建置（參考建置）與區塊涵蓋率版並做建置時的檢查，輸出 `workspace/wgd/blockcov/ref/out/` 與 `workspace/wgd/blockcov/cov/out/`（`FD2.EXE`、`fd2.map`、`blockcov.json`）；`read RUN_DIR` 從一次 `wgd.py run` 的 `snap/last.sav` 讀出執行過的區塊並檢查載入的位置，寫出 `blocks.json`；`verify CASE...` 建置後把案例跑在區塊涵蓋率版上（原版取原版結果快取），讀位元圖、與原版比對、與 `tests/wgd/blocks/` 中該案例的區塊涵蓋名單比對（進入的函式與案例長度；不寫名單），結果寫到 `workspace/wgd/blockcov/verify.json`；`timing CASE` 先重新建置，再依序輪流跑參考建置與區塊涵蓋率版，量牆鐘時間；`read` 讀的是上一次 `build` 的 `blockcov.json`，沒有時報錯 |
| `cases.py` | 案例集：`list`、`run`（原版對重建版；`--cov` 時重建版那一邊改跑區塊涵蓋率版並把每個案例的涵蓋結果寫到這個 checkout 的結果目錄，`--changes` 再回報改變的區塊有沒有被執行到）、`select`（依區塊涵蓋名單挑出進入全部指定函式、總長度最短的案例集合，`--changes` 加入比對結果的受影響函式，`--fixed` 另加進入被修正函式的最短 12 個案例，`--run` 接著以區塊涵蓋率版執行）、`merge-lists`（合併佇列把一個結果目錄寫進 `tests/wgd/blocks/`）、`rename 舊名 新名`（把名單中的函式改名） |
| `settle_check.py` | 穩定判定的真實執行檢查：`run-original` 以新的 tag 只跑案例的原版（可指定同時幾個），`report` 以 `run.json` 的逐張快照紀錄把兩個 tag 的每個檢查點用現行規則與舊規則（只看結尾連續相同至少兩張）各判一次並列出差異，`same-state` 檢查一個 tag 判成穩定的檢查點與參考 tag 的穩定狀態相同，`extract` 把一個檢查點的快照序列存成測試資料；輸出寫到 `workspace/wgd/settle_check/` |
| `field_survey.py` | 指定欄位（預設戰場畫面的 9 個純量 `VIEW`）在完整案例集上兩邊不同的統計：讀每個案例 `cases.py run` 留下的兩邊 `checkpoints.json`，不在第一個不一致處停下，逐個兩邊都穩定的檢查點比對；以「欄位 × 案例種類 × 指定的狀態欄位值」分組，列出判定數、不同數、已被例外紀錄涵蓋的數、章節分布與前幾個實例（章節不當分組軸：30 章會讓組數暴增），其他欄位的不一致與某一邊 `missing`／`undecoded` 的檢查點另列；只統計、不判定，輸出寫到 `workspace/wgd/field_survey/` |
| `testdata/settle/` | 穩定判定的測試資料：真實執行中幾個檢查點的快照序列（`settle_check.py extract`），每份的 `note` 寫明出處與做法；資料不含 `VIEW` 的 9 個純量，測試以資料帶有的欄位當狀態 |
| `test_wgd.py`、`test_cases.py`、`test_town.py`、`test_newgame.py`、`test_townmenu.py`、`test_field_survey.py`、`test_origcache.py`、`test_blockcov.py` | 測試（見下） |

`tools/fd2_diff/run_original.py` 也用 `dosrun.py` 與送鍵 TSR 跑原版，但保留全部快照與畫面，供 `verify_battle_saves.py` 讀取。

## 排程

排程是文字檔，`#` 到行尾是註解：

| 寫法 | 意思 |
| --- | --- |
| `gap=N` | 每個鍵預設的延遲（BIOS tick），必填，要寫在第一個鍵之前 |
| `rest=N` | 延遲至少 N tick 的鍵前面是一個檢查點，必填 |
| `+N` | 只有下一個鍵改用延遲 N |
| `enter`、`esc`、`space`、`up`、`down`、`left`、`right`、`g`、`j`、`y`、`n` | 一個鍵；`名稱*K` 重複 K 次（`+N` 只套用在第一個） |
| `sc_XX` | 掃描碼 XX（十六進位）、ASCII 0，供功能鍵組合 |

延遲從前一鍵被讀走的那個 tick 起算（那個 tick 算第 1 個，0 與 1 相同）；第一個鍵從 TSR 安裝起算。檢查點以已讀鍵數 k 表示：前 k 個鍵已讀走、第 k 個鍵（從 0 起算）的延遲至少 `rest`，加上排程結束 k = 鍵數。檢查點只能設在不抽亂數的等待上（戰場等待指令、城鎮地點選單、標題主選單），這由寫排程的人負責。

長期留存的排程放在 `tests/wgd/`。

## 戰場案例

每章從 `tests/saves/battle/chNN.sav` 出發三個案例，案例表是 `tests/wgd/cases.tsv`：

- **只按結束回合**（`endturn.py`）：讀檔後每回合在第一次等待指令時靜置 500 tick（檢查點），把游標推到地圖的一個角落（往上或下按「高 − 1」次、往左或右按「寬 − 1」次：游標在地圖邊緣停住，所以從哪裡出發都會到角落；寬、高取自 FDFIELD.DAT 第「chapter_id × 3」筆資源的 byte 0 與 byte 2），`Enter` 在沒有單位的格子上開系統選單，`Down`、`Enter` 選結束回合，`Enter` 確認，再以 60 個 `G` 推進敵方回合的對話。哪個角落、跑幾回合由判斷者依 `probe` 的結果寫進 `tests/wgd/end_turn.tsv`（角落上站著單位時 `Enter` 會開那個單位的選單）。
- **兩個隨機選單巨集**（`macro.py`，種子 1 與 2，各約 2000 鍵）：讀檔後重複下面的行動，每個行動前靜置 500 tick（檢查點），直到鍵數達到 2000；最後再靜置一次送一個 `G`。巨集不看遊戲狀態，所有章共用同一份排程（`tests/wgd/battle_macro_1.sched`、`battle_macro_2.sched`），由 `macro.py --seed N --keys 2000` 產生。

```
行動 := esc enter 方向×0..4 enter 角 enter [上下×0..2 enter] 方向×0..2 enter g×40 esc esc
角   := up（攻擊，權重 5）| left（魔法，2）| right（道具，1）| down（第 4 項，2）
```

依 src/ 的戰場輸入規則：待命時 `Esc` 把游標移到下一個未行動的我方單位（`fd2_game_main_loop`），所以不必知道單位位置；所有我方單位都行動後回合自動結束；`G` 在待命時無作用、在對話中翻頁；四角選單（`fd2_settings_menu_input_step`）上／左／右／下對應項目 0～3。巨集可能把鍵送進預期外的選單或在戰敗後送到標題，兩邊收到的鍵相同，對差分無害。

## 城鎮到戰場案例

CH02～CH30 各一個案例 `chNN_town`，從 `tests/saves/town/` 中持有該章的城鎮存檔欄位出發（欄位取自每個欄位自己的章節 byte），排程由 `town.py write` 依 `tests/wgd/town.tsv` 產生。路徑依 src/ 的章節轉場（`fd2_chapter_transition_menu`、`fd2_chapter_transition_with_intro`、`fd2_run_recruitment_or_branch_screen`）：

```
+60 esc*6 +36 down +18 enter +18 down*S enter       讀城鎮欄位 S
劇情章：+500 left +18 left +18 enter +18 enter      地點選單（檢查點）→ 出口 →「要進入戰場嗎」是
戰鬥章：+18 esc                                     取消「存檔嗎」
有出戰編成時：+500 right*J                           編成畫面（檢查點），游標右移 J 格
enter*K                                             勾選成員、翻過章節開場
+500 g                                              戰場第一次等待指令（檢查點）
```

- 劇情章或戰鬥章取自原版的 `data_fd2_chapter_per_chapter_category_table`。J 為 0 時，編成畫面的靜置放在第一個 Enter 前。
- 只有地點選單、編成畫面、戰場待命三種等待不抽亂數，所以只有它們有靜置；「要進入戰場嗎」、「存檔嗎」與開場對話都依時間抽亂數。
- 是否出現編成畫面、J、K 由判斷者寫進 `town.tsv`，依據與各章的值見 `tests/wgd/_index.md`「城鎮到戰場」。
- K 必須剛好：多送的 Enter 會在戰場待命時打開選單，停在依時間抽亂數的對話裡。`probe` 用同樣的前段，之後每 150 tick 送一個 Enter（遠長於任何對話的打字時間），找出第一張「已讀鍵數超過前段、play-active 旗標為 1、runtime_char 指標指向已配置區塊」的快照（判斷條件同 replay harness 的 `at_battlefield`，`tests/play/replay.c`），它的已讀鍵數減去前段鍵數就是 K。標題畫面上 play-active 也是 1，所以只看前段之後的快照。探測期間每鍵等很久，對話會多抽亂數，探測結果只用來定 K，不拿來比對；K 只在原版探測一次；同一份排程在重建版上是否也剛好抵達，由整局差分本身檢查：戰場檢查點兩邊都要穩定在戰場待命（play-active 1、回合 1）且逐欄一致。
- 城鎮地點選單與編成畫面上的事件已觸發旗標區塊是堆積殘值，依例外紀錄 `rebuild_info/records/exceptions/town-consumed-flags.md` 不比對。

## CH01 新遊戲案例

案例 `ch01_new_game` 從開機走標題 START 的新遊戲路徑到 CH01 戰場，排程是 `tests/wgd/ch01_new_game.sched`，由 `newgame.py write` 產生。路徑依 `fd2_main_menu_dispatcher` 的新遊戲分支：

```
+60 esc*6          跳過片頭（標題主選單不理會 Esc）
+500 enter         標題主選單（檢查點），游標起始就在 START
+18 enter*K        翻過序章（第 1 章的 init 與它的對話）
+500 g             戰場第一次等待指令（檢查點）
```

- 標題主選單直接以 INT 16h 等鍵、不抽亂數，可以靜置；序章的對話依時間抽亂數，START 到戰場之間沒有檢查點。檢查點因此是標題主選單、抵達戰場與戰場靜置後三個。
- 新遊戲路徑不讀 `FD2.SAV`，案例仍帶固定的 `tests/saves/battle/ch01.sav`，讓標題畫面每次看到同一個檔案。
- K 由 `probe` 決定：前段之後每 150 tick 送一個 Enter，找出第一張已讀鍵數超過前段、play-active 為 1、runtime_char 指標指向已配置區塊的快照（同 `town.py` 的抵達點判斷）。標題上 play-active 是 1、序章中是 0，序章途中戰場陣列也已配置，所以兩個條件缺一不可。K 的值與探測結果見 `tests/wgd/_index.md`「CH01 新遊戲」。
- 堆積殘值依兩份例外紀錄不比對：開機後的標題主選單上名單與事件已觸發旗標整塊（`rebuild_info/records/exceptions/boot-title-heap-residue.md`），以及這個案例全部檢查點上名單每筆的 +0～+4（`new-game-roster-position-bytes.md`）。

## 城鎮選單巨集案例

23 個劇情章（CH02～CH22、CH26、CH27；戰鬥章沒有城鎮）各一個案例 `chNN_town_menu`，從持有該章的城鎮存檔欄位出發，排程由 `townmenu.py write` 產生（種子 1）。巨集不看遊戲狀態，只模擬自己送出的鍵，依 src/ 的輸入規則：

- 地點選單（`fd2_chapter_transition_menu`）：Left 讓游標 +1、Right 讓游標 −1，在 0～4 之間循環。0 酒店、1 武器店、2 出口、3 道具店、4 教會。游標等於該章章節開場資料（`data_fd2_chapter_intro_metadata_table`）+1 時，讀到 +2 的掃描碼就把游標設為 5，也就是神秘商店。按 Enter 進入地點；Esc 被忽略；從地點回來時游標保留原值。熱鍵的判斷排在方向鍵之後、Enter 之前，所以熱鍵掃描碼若等於 Esc 或 Enter，模型就不成立，`townmenu.py` 拒絕這種章節（23 章的熱鍵都在 0x54～0x70）。
- 地點內的四格選單（`fd2_chapter_intro_menu_input_loop`）：每次進入地點都從 0 開始，Left／Right 循環移動，Enter 確定，Esc 離開地點。商店是買、賣、裝備、贈送；教會是狀態、贈送、復活、轉職；酒店是狀態、存檔、讀檔、出發。

```
讀城鎮欄位 S：   +60 esc*6 +36 down +18 enter +18 down*S enter
每個動作：       +500 left*n [sc_熱鍵] enter right*j enter 隨機鍵*30 esc*8
結尾：           +500 esc
```

- 一個動作：在地點選單上靜置 500 tick（檢查點），只用 Left 把游標走到目標地點（游標在 5 時先按一次 Left 繞回 0），神秘商店再按熱鍵；Enter 進入，Right×j 選服務，Enter；送 30 個隨機鍵；Esc×8 退回地點選單。
- 「地點 × 服務」共 18 種（酒店只取狀態與存檔，23 章都有神秘商店），每種走一次，順序由種子打亂；隨機鍵也由種子決定。每份排程 793～808 鍵、20 個檢查點。
- 為什麼不會離開城鎮：永遠不會在出口按 Enter；隨機鍵不含 Esc，而只有 Esc 能離開四格選單，所以隨機鍵到不了地點選單；商店與教會的四個服務都安全，隨機鍵用上下左右加 Enter；酒店的隨機鍵只有上下與 Enter，服務提早返回時四格游標仍停在狀態或存檔，不會選到讀檔或出發。
- 為什麼 Esc×8 一定退回地點選單：每一層選擇迴圈按 Esc 都取消，確認框收到 Esc 回傳 −1，訊息收到任何鍵都關閉；多出來的 Esc 落在地點選單，被忽略。
- 檢查點只在地點選單：城鎮裡只有它的等待不抽亂數。確認框 `fd2_dialog_yes_no_prompt_loop` 的眨眼步進會跨過它吞掉的方向鍵累積 tick，所以隨機鍵中不是 Enter 的鍵最多連續 2 個，第 3 個強制送 Enter（理由見 `rebuild_info/verification.md`「原版 runtime 差分」）。
- 地點選單上 runtime_char 指標為 0，事件已觸發旗標區塊依例外紀錄 `rebuild_info/records/exceptions/town-consumed-flags.md` 不比對。排程在讀檔之前沒有檢查點。
- CH07 的案例改用陣亡衍生存檔，讓復活選單有對象：案例表的存檔欄寫 `tests/saves/town/ch06-09.sav#dead=1:3,8`，`cases.py` 在執行前由 `deadsave.py` 把衍生存檔寫到 `workspace/wgd/ch07_town_menu/derived.sav`，repo 不另存一份。衍生的寫法和遊戲把戰場陣亡帶進城鎮的方式相同（`fd2_save_runtime_char_to_template` 只保留旗標 +0x05 的陣亡位元、陣亡者的 HP 維持 0）：指定隊員的旗標設為陣亡、HP 設為 0，再重算檢查碼。遊戲不會把主角的陣亡寫進名單，所以指定主角會被拒絕。CH07 的隊員也有轉職候選人（等級 20 以上的基本職業），同一個案例因此也走到轉職。

## 區塊涵蓋率

區塊涵蓋率版（`blockcov.py`）記錄一次執行跑過哪些基本區塊。它是正式建置的同一份 src/、同一套編譯旗標（不加 `-ep`），連結時在 src 物件之後多加一個產生的 `fd2bb.obj`；src/ 不改。`fd2bb.obj` 經 CRT 的 `XI` 初始化表在 `main` 之前執行：以 DPMI 0202h／0203h 掛上例外 3 的處理常式，把每個遊戲函式（`fd2_*`、`main`）每個基本區塊的第一個 byte 換成 `INT 3`（0xCC），原 byte 存進備份區。區塊第一次執行時，處理常式設它的位元、寫回原 byte、把 EIP 退 1，從區塊開頭繼續執行；不是起點的 `INT 3`（同一起點第二次、範圍外、起點之間、別的程式碼選擇子）交給原本的處理常式。每個區塊最多觸發一次。位元圖在執行中的映像裡，所以整局差分的任何一張快照都有到當時為止的結果。

**區塊起點**從參考建置（同一份 src/ 的正式建置，`workspace/wgd/blockcov/ref/out/`）的 EXE 與 map 求出，是參考建置自己的位址。每個遊戲函式從入口以 `tools/code_compare/` 的走訪（`Build.walk_from`：跟進不是別的入口的分支與呼叫目標，`RET`、間接 `JMP` 等結束路徑）走訪，走到的指令所引用的跳躍表的每個目標也走訪。起點是入口、跳躍表目標、跟進的分支或呼叫目標、條件分支的下一條、呼叫（含間接呼叫）的下一條；走訪沒走到的位址不算（程式碼物件結尾的呼叫之後）。範圍內其餘的 fixup 目標不當起點，只允許兩種：`fd2_pathfind_to_destination` 的範圍包住 CLIB `stk` 模組一段沒有名稱、只由 `XI` 表引用的初始化常式；以及程式碼段中由指令在原地讀寫的資料（C 編譯器以 flat 記憶體模型編譯時放在模組第一個函式之前的區域陣列初值，它落在連結順序在前的遊戲函式的範圍內）。建置時檢查：走到的指令中沒有 `INT 3`（`CC`、`CD 03`）、沒有無法解碼的指令；每個起點都是所有走訪中的指令邊界；範圍內沒走到的 fixup 目標（`check_unreached`），指向它的 fixup 必須全部位於 CRT 的初始化／結束表（`XIB`～`XIE`、`YIB`～`YIE`），或全部是某條被走訪指令（`LEA` 除外）的記憶體運算元位移，否則建置失敗。後一種的理由：程式碼只能經由順序落入、跳躍或呼叫（走訪已涵蓋）進入，或經由一個位址值進入；位址值必然是另一種 fixup（立即數、`LEA`、資料中的指標、跳躍表的表項），在原地讀寫的運算元位移不產生位址值。「被走訪」指 fixup 所在函式自己的區塊走訪走得到那條指令；引用者不是遊戲函式時（`DLL_size`、`DLL_load`），為了這項檢查另外走訪它所在的函式。這項檢查用本工具自己的走訪判定，不採用 `tools/code_compare/` 對程式碼物件中資料的判定結果。

**`fd2bb.obj`** 只有一個程式碼段 `COVT`（class CODE，排在 `_TEXT` 之後），依序是初始化常式、處理常式、變數（DS 選擇子、最低起點的位址、原處理常式、狀態）、起點表（相對最低起點的位移）、起點位元圖、命中位元圖與備份區（後兩者沒有 LEDATA，載入時是 0，初始化常式再清一次命中位元圖）。最低起點必須是位址最低的遊戲函式入口（現在是 `main`），它的位址以外部 fixup 取得。初始化常式在 DPMI 失敗時不埋點，狀態變數記下結果（1 = 已埋點，2 = 0202h 失敗，3 = 0203h 失敗）。`XI` 登記一筆（near、優先序 0x40；建置時檢查其餘每一筆的優先序都比它低）。這一筆沒有自己的符號：放在 `XI` 開頭的名稱會改變 CRT 指向 `XIB` 的 fixup 的符號寫法。限制：
- 例外 3 要用 DPMI 0203h 的例外處理常式：保護模式中斷向量（0205h）收不到 `INT 3`。處理常式進入時的堆疊是 DPMI 0.9 的例外框架（返回位址、錯誤碼之後才是 EIP、CS、EFLAGS），以 `RETF` 返回。
- `.obj` 必須依 `XIB`、`XI`、`XIE` 的順序宣告這三段：它在程式庫的 `cstart` 之前被看到，wlink 依第一次出現的順序排段，只宣告 `XI` 會讓 `XIB`／`XIE` 排到它後面，CRT 就掃不到任何初始化常式。
- 不能用 MODEND 起始位址當進入點（wlink 9.5a Error 2030，multiple starting addresses），替換 CRT 的 `cstart` 等於改 vendor 程式碼，所以 `XI` 多出的 6 byte 是唯一無法避免的資料版面差異。
- 位元圖與備份區不能放進 `DGROUP`：放進去時資料物件在執行時被 DOS/4GW 放到程式碼物件上方，`AIL_internal_register_mix_globals` 呼叫 `VMM_lock_range` 時因此多走一條分支。

**建置**（`blockcov.py build`）先建參考建置、求起點、產生 `fd2bb.obj`，再建區塊涵蓋率版，兩者都經 `build_fd2.build()`、附 map、不跑組語逐條比對關卡（區塊涵蓋率版的程式碼頁在執行中被寫過；它的 `_TEXT` 改為和參考建置比，參考建置與正式建置是同一份 src/、同一套旗標）。下列任一項不成立就是建置失敗：
- map 中 `XIB`、`XI`、`XIE` 相連且依此順序，`XI` 是整數筆，恰有一筆指向 `fd2bb_start`，它是 near、優先序 0x40，其餘每一筆的優先序都比它低。
- `BEGTEXT` 與 `_TEXT` 在兩邊的位置與大小相同，每個不是 fixup 的 byte 相同，fixup 的位置相同；指向程式碼的 fixup 目標相同；指向資料的 fixup 以 map 的段寫成「所在段＋段內位移」與「結束於此的段的結尾」，任一種寫法相同即可（CRT 指向 `XI` 結尾的指標在兩邊都是 `YI` 的開頭；指向 `_BSS` 結尾的指標在參考建置中也是 `STACK` 的開頭，區塊涵蓋率版的 `STACK` 對齊後多移了 0x10）。段內位移改變的只有指向 `XI` 之後（`YI`、`_BSS` 與它們的結尾）的 fixup；建置時印出各段的個數。
- 在區塊涵蓋率版上重求的起點與參考建置相同，`COVT` 排在 `_TEXT` 之後，各部分的符號在預期的位移。

`blockcov.json` 記下兩支 EXE 的 sha256、`COVT` 的位置與版面、每個遊戲函式的入口與依走訪順序的起點，以及每個遊戲函式在參考建置中的指紋（`tools/code_compare/` 的 `fingerprint`，與它比對結果 `fingerprints` 的值相同），讀取時以它為準。

**讀取**（`blockcov.py read RUN_DIR`，`RUN_DIR` 是 `wgd.py run` 的一邊）讀 `snap/last.sav`（最後一張讀得出的快照；`wgd.py compare` 會刪掉它，所以要在比對前讀），確認 `<tag>_exe/FD2.EXE` 就是 `blockcov.json` 描述的那支、參考建置仍是當時那支，然後檢查：狀態是已埋點；快照中的起點位元圖與建置的相同（`COVT` 定位正確）；每個命中的位元都是起點，否則報錯。執行時檢查載入的位置與參考建置相同（見下「載入的位置」），不同就報錯。參考建置的位置不寫死，由參考建置實際跑一次短案例（CH01 戰場起點存檔、讀檔、按一次 `Esc`）取得，存在共用快取（namespace `wgd_blockcov_bases`，指紋是參考建置的 EXE、遊戲檔、存檔、排程、送鍵程式與工具鏈、DOSBox-X 執行檔，以及 `blockcov.py`、`dosrun.py`、`keyinj.py`、`snapshot.py`、`decode.py` 的程式內容）。輸出 `RUN_DIR/blocks.json`：快照、已讀鍵數、BIOS tick、物件實體位址與參考建置的物件實體位址、命中的起點、入口區塊被執行過的函式與其中只執行了部分區塊的函式。

**載入的位置**：DOS/4GW 把 LE 標頭之後的各張表整場留在記憶體中，程式碼物件從這份複本結尾之後的第一個分頁開始，資料物件在兩者下方。所以程式碼物件的實體位址等於「表的起點加表的長度」進位到分頁，表的長度跨過分頁邊界時就移動一個分頁，與程式碼的內容無關。區塊涵蓋率版的表一定比正式建置長（實測多 0x129 byte：`COVT` 的分頁在兩張分頁表各多一項，加上它的 fixup），正式建置的表結尾落在分頁最後這段距離之內時，區塊涵蓋率版的程式碼物件就高一個分頁（例：兩支建置的表都從 0x1B6F08 排起，fixup 紀錄表的結尾分別是 0x1C3FFA 與 0x1C4123，程式碼物件在 0x1C4000 與 0x1C5000；資料物件都在 0x199000）。讀取時檢查的是這個機制本身，不是位址相等：

- 快照中找得到這支 EXE 的 fixup 紀錄表（各張表的最後一張；長度取 fixup 分頁表的最後一項，它在 fixup section 中之後的 import 表不算，複本之後的那個 byte 不是檔案的內容）的複本，而且只有一份；
- 程式碼物件正好在這份複本結尾之後的第一個分頁（參考建置量測時也檢查）；複本正好結束在分頁邊界的情形沒有實測過，遇到時拒絕；
- 表的起點（fixup 紀錄表的位址減去它在 LE 標頭中的位移）與參考建置相同；
- 程式碼物件以外的每個物件，實體位址與參考建置相同。

任一項不成立就報錯；位元圖放進 `DGROUP` 時資料物件被放到程式碼物件上方（`AIL_internal_register_mix_globals` 因而多走一條分支），會被第二、四項擋下。

**與正式建置的差異**：`_TEXT` 除了指向資料的 fixup 之外逐 byte 相同；`XI` 多 6 byte，使 `YI`、`_BSS` 與 `STACK` 後移；LE 的表比正式建置長（多出 `COVT` 的分頁與 fixup），執行時程式碼物件因此可能高一個分頁（見上「載入的位置」）；中斷點觸發可能讓遊戲時間略長（`ch20_end_turn` 讀完全部鍵時多 1 tick：18,203 對正式建置的 18,202）。

**成本**（`timing`，`ch20_end_turn`，一次只跑一個、輪流兩輪）：正式建置 111.7／111.7 秒，區塊涵蓋率版 134.8／135.8 秒，慢 21～22%。建置是兩次正式建置的時間加上求起點約 1 秒；每個案例的位元圖約 20 KB。

**真實案例**（`verify`，原版取原版結果快取）：`ch01_macro_1` 判定的 39 個檢查點、`ch02_town_menu` 的 20 個、`ch01_new_game` 的 3 個都與原版一致；三個案例「入口區塊被執行過的函式」與 `-ep` 涵蓋率版（每個函式入口呼叫 `__PRO` 記一個位元）的函式層級名單逐一相同（250、124、115 個函式，其中只執行了部分區塊的 94、52、39 個；執行的區塊 4,167、2,035、1,499 個）。

**改變的區塊有沒有被執行到**（`blockcov.changed_blocks`、`changed_report`，由 `cases.py run --cov --changes` 使用）：輸入是 `tools/code_compare/` 的比對結果 `compare.json`，它的新建置必須就是這次的參考建置：比對結果記下的新建置 EXE 的 sha256 要等於 `blockcov.json` 的參考建置，不同或沒有記就報錯（只比指紋不夠：指紋不含位址，CRT 或對齊填充的長度改變時遊戲函式的指紋都不變，位址卻全部移動）。比對結果中改變的指令本來就是新建置自己的位址，參考建置與區塊涵蓋率版的 `_TEXT` 位址相同，所以直接對到區塊與位元，不需換算。
- 指令所屬的區塊（`block_members`）：區塊從起點開始，沿位址順序往下，到下一個起點、結束路徑或跳躍的指令、或走訪沒走到的位址為止；函式走訪到的每條指令恰好屬於一個區塊。
- 受影響的函式分三種：機器碼不同的函式取 `changed_instructions` 每條指令所在的區塊，刪除（`delete`）另取比對工具走訪順序中前一條指令所在的區塊（被刪的指令夾在兩者之間；比對工具的走訪另從範圍內的 fixup 目標出發，只有它走到的指令不屬於任何區塊，另列為「不在區塊涵蓋的走訪內」）；新增的函式取全部區塊；機器碼相同、引用了不同資料區段的函式取引用那些區段的指令所在的區塊（以比對工具的兩種目標寫法判斷，找不到時取全部區塊）。不是遊戲函式的（CRT、vendor）沒有區塊涵蓋，另列。
- 沒有區塊可代表的改變也列進靜態 review，各有理由：只有改寫前的建置有的函式與資料區段、不同或新增卻沒有被上面任何函式引用的資料區段（只被資料引用）、LE 標頭的差異。
- 執行情況一律看這次差分實際跑出的位元圖，不看名單：每個函式回報 `all`（改變的區塊全部執行到）、`partial`（列出沒執行到的區塊）或 `not entered`（沒有任何案例執行到它的入口區塊），每個改變的區塊列出起點、在函式走訪中的序號與執行到它的案例。沒有執行到的改變區塊列進「只做靜態 review」的候選，理由寫「案例集沒有走到」；其餘候選的理由見上兩項。結果寫到 `workspace/wgd/changed_blocks.json`，並逐函式印出。位元圖讀得出來的案例都算進去，不論比對是否一致（執行過的區塊確實執行過）；執行失敗的案例另列。

## 案例集與挑選

```
python tools/wgd/cases.py list
python tools/wgd/cases.py run [案例 ...] [--all] [--cov [--changes compare.json]] [--jobs 4] [--both]
python tools/wgd/cases.py select 函式 ... [--file 名單.txt] [--changes compare.json] [--fixed 函式 ...] [--run] [--both]
```

- `run` 先以 `build_fd2.py --map` 從目前的 src/ 建置正式建置，每個案例跑重建版並與原版比對；完整案例集以這個方式只跑重建版那一邊，作為里程碑的最後判定。`--cov` 時重建版那一邊改成目前 src/ 的區塊涵蓋率版（`blockcov.py build`，正式建置就是它的參考建置），每個案例跑一次並與原版比對，執行完立刻從 `last.sav` 讀出位元圖（`blocks.json`，在比對刪掉快照之前）；`--changes compare.json` 再依這次的位元圖回報改變的區塊（見「區塊涵蓋率」），寫到 `workspace/wgd/changed_blocks.json`，比對結果的新建置不是這次的參考建置時，開跑前就報錯。原版那一邊預設取原版結果快取，快取沒有或已失效時跑一次原版並存入（見「原版結果快取」）；`--both` 改成原版也重新跑、不讀也不寫快取，供診斷（要原版的快照）與驗證快取本身。結果的每一行記下原版取自快取（`cached`）、這次產生並存入（`produced`）或兩邊都跑（`run`）。`--jobs` 是同時執行的 DOSBox-X 數，所有 worktree 合起來仍受 `tools/dosbox_slots/` 的上限限制。每個案例的快照只留各次比對要保留的聯集。結果印成一行一案例，並寫到 `workspace/wgd/cases_summary.json`；某一次執行出錯時只把那個案例記為失敗（附錯誤訊息），其他案例照常完成；有案例不一致或失敗時 exit code 是 1。
- **涵蓋結果**：`--cov` 不寫 `tests/` 底下的名單，只把每個案例的結果寫到這個 checkout 的結果目錄 `workspace/wgd/block_results/`。原版讀完全部鍵、區塊涵蓋率版也讀完全部鍵且每個檢查點都與原版一致的案例，結果是它的區塊涵蓋名單 `<案例>.txt`（格式同下面的名單）；其餘（含執行失敗）不留結果，主線原有的名單照樣有效：案例進入哪些函式不因改寫而變，區塊細節由指紋判斷是否過期。同一個案例之後的結果取代之前的，其他案例的結果累積保留。
- **寫入名單（`merge-lists`）**：區塊涵蓋名單 `tests/wgd/blocks/` 只由合併佇列寫入，worktree 自己不 commit 名單。合併佇列在主線的 checkout 執行 `python tools/wgd/cases.py merge-lists <worktree>/workspace/wgd/block_results`（不給目錄時是這個 checkout 自己的結果目錄）：每個 `.txt` 取代該案例的名單，結果目錄以外的案例一個都不動，所以兩個 worktree 先後寫入不會蓋掉對方的案例；同一個案例由後合併的那一份為準。寫入前先檢查全部結果，任一項不成立就整批拒絕、什麼都不寫：檔名是案例表中的案例、都是 `.txt`、名單讀得出（`read_block_list`），且名單的排程摘要與鍵數等於該案例目前的排程。寫入後刪除已合併的結果，再合併一次不會重寫。之後由合併佇列 commit。
- **改名（`rename`）**：名單以函式名稱為鍵，而只改名的改動機器碼相同、不會跑案例去改寫名單，所以改名時以 `python tools/wgd/cases.py rename 舊名 新名` 改寫每份有該函式的名單，指紋與區塊序號照舊（指紋與目前建置不同時照過期記錄處理）；名單已同時有兩個名稱時整批拒絕。
- 區塊涵蓋名單 `tests/wgd/blocks/<案例>.txt` 的格式：開頭三行註解是說明、排程摘要與鍵數（`# schedule 摘要 keys N`）、案例長度（`# ticks` 原版的 `done_tick`）；之後每個入口區塊被執行過的遊戲函式一行，依名稱排序：`函式名稱 指紋 序號`。指紋是產生它的參考建置中該函式的 `code_compare` 指紋（64 個十六進位字）；序號是執行過的區塊在 `blockcov.json` 該函式起點清單（走訪順序）中的位置，以逗號分隔、連續的寫成 `a-b`，一定含入口的 0；與別的函式共用的區塊（走訪跟進的共用尾段）也記。讀取時（`read_block_list`）格式不符就報錯。
- 過期的記錄：函式的指紋與現在建置的不同時，它的序號可能指到別的區塊，所以不採用該函式的區塊細節（`block_details` 回傳 `None`）；「這個案例有沒有進入這個函式」照樣採用：第 3 階段每次改寫都要求與原版行為一致，哪些案例進入哪些函式不會因改寫而變。例外是 `fd2_portrait_blink_animation_step`：對話逐字輸出時，每畫一個字形就檢查鍵盤緩衝區，這一頁到目前為止都沒有看到鍵才呼叫它（`fd2_display_dialog_scene`）。推論（依程式碼，沒有另做實驗）：下一個鍵在前一鍵被讀走後的 1 tick 內送到，字形畫在送鍵之前或之後取決於機器碼的執行時間，所以同一個案例進不進入它會隨建置而變；實際觀察到的是換編譯器前後有 25 個案例在這個函式上不同，其他函式在全部案例都相同，每個判定的檢查點仍與原版一致。它只推進兩個肖像動畫計數、畫肖像、播放音效並等待 1 tick，整局差分比對的欄位它都不寫。改變的區塊有沒有被執行到，一律看這次執行的位元圖，不看名單，所以名單在這個函式上不準時，結果是它被回報為沒執行到、列進靜態 review，不會漏驗。
- **挑案例（`select`）**：讀 `tests/wgd/blocks/` 中每個案例進入的函式，不看指紋（指紋過期的函式照樣參與），以 `scipy.optimize.milp` 解加權集合覆蓋，挑出能涵蓋全部指定函式、長度總和最小的案例集合；沒有任何案例進入的函式另外列出（整局差分走不到它們）；沒有名單的案例不列入並印出名稱。函式可以在命令列或 `--file` 給，`--changes compare.json` 另把 `code_compare` 比對結果中的受影響遊戲函式（機器碼不同、只有新建置有、引用內容不同資料區段的）加進來；CRT 與 vendor 函式沒有區塊涵蓋，不當挑選對象，由改變區塊的回報列為靜態 review。`--fixed 函式...`（行為修正所修正的函式）把這些函式也加進挑選對象，並且對其中每一個，另把進入它的案例中最短的 12 個（`FIXED_CASES`；依 tick 數，相同時依名稱）加進挑出的集合，進入它的案例不到 12 個就全部加入；進入它的全部案例由下一個里程碑的 `run --all` 跑。`--run` 接著以 `run --cov` 的方式跑挑出的案例（重建版跑區塊涵蓋率版、原版取快取、涵蓋結果寫進結果目錄），有 `--changes` 時再回報每個受影響函式的改變區塊有沒有被執行到：`all`、`partial`（列出沒執行到的區塊）或 `not entered`，沒執行到的區塊列為「只做靜態 review」候選；沒有任何案例被挑出時照樣建置並回報（全部 `not entered`）。exit code：有案例與原版不一致或執行失敗時 1。

## 原版結果快取

原版那一邊的穩定狀態由輸入決定；兩次執行之間會變的只有檢查點判定不判定得出來，起因是快照取樣，判定規則（`decode.judge`）已排除稀疏取樣下的假穩定。所以每個案例的原版只跑一次，結果存在 `tools/shared_cache/` 的共用快取（所有 worktree 共用、不進 git），namespace `wgd_original`、key 是案例名稱。

- **保存的內容**：比對只讀兩邊的 `checkpoints.json`（每個檢查點的狀態與穩定狀態）與 `run.json`（結束方式；`cases.py` 另讀全部鍵讀完的 tick 與鍵數），保存的就是這兩個檔。快照不保存。
- **取用**：`origcache.original` 以這次的輸入算指紋查快取，有就把兩個檔複製進清空的 `workspace/wgd/<案例>/orig/`，並寫一個 `cached.json` 標明出處；之後的比對與一般執行完全相同。
- **指紋**（`origcache.inputs`）：原版 FD2.EXE；執行時複製進遊戲目錄的遊戲檔（每個檔的 sha256，不含執行時會被換掉的 FD2.EXE、FD2.SAV 與遊戲自己寫的暫存檔）；存檔的內容（衍生存檔是衍生後的內容）；排程的按鍵流與 `rest=`（決定 `KEYINJ.COM` 與檢查點，排程的註解不算）；送鍵 TSR 的 `keyinj.S`（CRLF 視同 LF：worktree 的 checkout 依 `core.autocrlf` 可能是 CRLF，換行不同不算改動，否則新 worktree 永遠查不到主線產生的結果）、`keyinj.py` 與組譯它的 LLVM `clang`、`ld.lld` 的 `--version` 輸出；`dosrun.py`（DOSBox-X 設定、`tail` 等執行規則）與 DOSBox-X 執行檔的 sha256（`dosbox_slots.executable_digest`）；cycles 與 turbo；解碼與穩定判定的 `decode.py`、`snapshot.py`（Python 程式都取「執行的部分」，`origcache.code_part`：去掉註解與 docstring，再去掉原版這一邊用不到的頂層定義 `NOT_RUN`，也就是 `snapshot.py` 中讀重建版 map 的 `layout_rebuild`、`MAP_SYM`、`MAP_GROUP` 與畫面的 `screen`、`write_png`、`VRAM_SIZE`，以及 `keyinj.py` 解緩衝區紀錄的 `deliveries`；列出的名稱不存在時報錯）；以及解碼實際用到的 src/ 衍生輸入，也就是 `snapshot.layout_original` 解出的每個符號的物件、位移、寬度、號性，與 roster 及事件已觸發旗標的 `malloc` 長度，不是 src/ 檔案本身：src/ 的改動只要不改變解出的這些值，保存的結果就仍有效。例外紀錄只在比對時套用，不列入；`wgd.py`、`blockcov.py`、`cases.py` 與 `origcache.py` 也不列入，改比對或涵蓋寫入的程式不會讓原版結果失效。
- **缺少或過期**：查不到（任何一項輸入改變，指紋就不同）時，該案例的原版重新跑一次並存入，再照常比對。舊指紋底下的結果由 `shared_cache.py prune` 在 30 天沒被取用後刪除。
- **產生時的條件**：同時不超過 4 個 DOSBox-X、沒有其他重負載。同時 8 個時每個執行慢 3.9 倍、快照變稀疏，有案例超過牆鐘上限。同時數由 `tools/dosbox_slots/` 的名額管：產生原版結果時名額上限大於 4 就拒絕（錯誤訊息附上改回 4 的指令），這裡不另做一套。「沒有其他重負載」工具查不出來，由執行的人負責。
- **不存入的結果**：只存讀完全部鍵（`done`）的執行。超過牆鐘上限（`timeout`）取決於機器負載，DOSBox-X 自己結束（`exited`）分不出是遊戲結束還是當掉，兩者這次比對照用、不存入。執行結束後再算一次指紋，與執行前不同（例如解碼時重讀的 src/ 在執行中被改）也不存入。
- **不一致時**：比對的回報照常列出第一個不一致的檢查點與所有不同的欄位；不一致的一邊若取自快取，另印一行說明它沒有快照，並給出重跑原版那個案例的指令 `python tools/wgd/cases.py run <案例> --both`。比對結果 `compare_*.json` 的 `cached` 列出取自快取的一邊。

## 執行

```
python tools/wgd/wgd.py diff --case ch01_end_turn --sav tests/saves/battle/ch01.sav \
    --sched tests/wgd/end_turn/ch01.sched [--exe 重建版 FD2.EXE --map 它的 wlink map]
python tools/wgd/wgd.py run --case C --tag T --sav S --sched F [--exe E --map M]   # 一邊；不給 --exe 是原版
python tools/wgd/wgd.py compare --case C --a T1 --b T2 [--keep-snapshots]
```

- `diff` 不給 `--exe`／`--map` 時先以 `python tools/fd2_build/build_fd2.py --map` 從目前的 src/ 建置重建版；開跑時把 EXE 與 map 複製到案例目錄（`<tag>_exe/`），執行中重新建置不會換掉它。
- 預設 `--cycles "fixed 20000"` 加 turbo；cycles 必須是 `fixed`。`--no-turbo` 以一般速度執行，`--timeout` 改牆鐘上限（預設 300 秒加每鍵 0.5 秒，從取得 DOSBox-X 名額後起算，排隊時間不算）。
- `compare` 的 exit code：每個檢查點都一致是 0，否則 1。

## 輸出

每次執行寫到 `workspace/wgd/<case>/<tag>/`（`diff` 的兩邊是 `orig` 與 `rebuild`），開跑時清空：

| 檔案 | 內容 |
| --- | --- |
| `run.json` | 設定、結束方式（`done`、`exited`、`timeout`）、全部鍵讀完時的 BIOS tick（`done_tick`，取自 TSR 記下的最後一次讀鍵 tick，與快照何時拍到無關）、每張快照的已讀鍵數、BIOS tick、純量與每個區塊的摘要 |
| `checkpoints.json` | 排程的摘要，每個檢查點的狀態（`settled`、`unsettled`；`unsampled`：走過了但沒有拍到，之後的快照已讀了更多鍵；`undecoded`：到達了但沒有一張快照讀得出狀態；`missing`：沒有到達）、所屬快照、拍在送鍵那一 tick 之後而不算的張數（`late_snaps`）、靜置窗口的起點與送鍵 tick（`window`，排程結束是 `null`）、穩定段的張數與 tick 範圍、穩定狀態的全部欄位 |
| `cached.json` | 只有取自原版結果快取的原版那一邊：快取的 namespace、key 與項目位置；這一邊只有 `checkpoints.json`、`run.json` 與它，沒有快照 |
| `keylog.bin` | 最後一張可讀快照中的緩衝區紀錄（`keyinj.deliveries` 解碼） |
| `snap/kNNNNN.sav` | 代表檢查點 k 的快照 |
| `snap/last.sav` | 這次執行最後一張讀得出的快照 |

比對結果寫到 `workspace/wgd/<case>/compare_<a>_<b>.json`，其中 `excepted` 列出每個檢查點套用了哪些例外紀錄。

## 狀態與檢查點

每張快照讀出的狀態：

- 純量：亂數種子、章節、結束碼、回合、play-active 旗標，讀城鎮存檔欄位時寫入的選單隊伍人數、金錢、地形 HUD／速度／BGM／音效旗標，戰場人數，以及戰場畫面的 9 個（`VIEW`）：游標世界座標 x／y、游標畫面座標 x／y、視窗原點 x／y、AI 的物理／魔法／道具最佳分數（replay harness 狀態檔 `tests/play/capture.c` 有、其他欄位沒有涵蓋的部分）。寬度與號性依 `src/include/` 的宣告（`int8`／`int16`／`int32` 以二補數讀）。
- 衍生欄位 `RUNCHAR_ALLOC`：runtime_char 指標指向的堆積區塊的可用長度，依 Watcom CLIB3S `__MemAllocator`（0x3D270）寫在區塊前 4 byte 的大小欄位（請求長度加 7 後取 4 的倍數、至少 12，含這 4 byte，使用中時位元 0 為 1）；指標為 0 時是 0。與純量一起比對。為什麼需要它見 `rebuild_info/verification.md`「戰敗後的標題主選單」。
- 堆積區塊（經指標全域，只取已配置的長度）：全部 runtime_char（戰場人數 × 0x50，但不超過 `RUNCHAR_ALLOC`：標題 attract 把指標換成自己的 `malloc(0xA0)` 時不改戰場人數）、隊伍 roster 與事件已觸發旗標（長度取自 `src/` 中配置它們的那一個 `malloc`）、地圖事件表（FDFIELD.DAT 第「chapter_id × 3 + 1」筆資源的長度）、地圖格資料（4 byte 標頭的寬 × 高 × 4 + 4）。指標為 0 的區塊是空的。

快照依模擬時間（BIOS tick）排序後依已讀鍵數分組：autosave 槽檔被複製出來的順序不一定是存檔的順序，同一個槽的內容也可能被複製兩次（完整案例集的原版同時 8 個 DOSBox-X 時 143 個執行中有 97 個順序亂掉、92 個有重複；同時 4 個時原版與重建版 286 個執行中只有 1 個順序亂掉），`run.json` 的 `out_of_order` 記下有幾張是在更晚時刻的快照之後才複製到的。同一模擬時刻的快照（BIOS tick 相同）只算一張。檢查點 k 的靜置窗口從第 k − 1 個鍵被讀走的那個 tick（組內快照中 TSR 記下的最後一次讀鍵 tick 的最大值：TSR 先加已讀鍵數、下一條指令才寫讀鍵 tick，拍在兩者之間的快照帶著上一次的值；k = 0 時是 TSR 安裝的 tick 0）開始，到第 k 個鍵送進緩衝區的 tick（讀鍵 tick 加延遲減 1，第一個鍵是 tick「延遲」，延遲 0 與 1 相同）為止；排程結束的檢查點沒有下一個鍵，窗口長度取執行的 `tail`（500 tick，`dosrun.run` 至少跑這麼久才停）。判定規則（`decode.judge`，兩邊相同）：

- 拍在送鍵那一 tick 與之後的快照不算：遊戲可能在 TSR 記下這個鍵被讀走之前就已經對它反應，狀態先變了。
- 其餘快照中結尾連續相同的狀態是穩定狀態，要至少兩張、而且跨過窗口的中點（第一張在前半、最後一張在後半），才算 `settled`。快照稀疏時窗口裡可能只拍到剛開始、狀態還在變的幾張（例如戰場還在載入），剛好相同也不能當成穩定；快照很密時，一個每幾十 tick 就變一次的狀態也可能在窗口後段剛好拍到兩張相同，同樣不能當成穩定。
- 代表快照是穩定段的最後一張；不算的快照張數與窗口的起訖 tick 也記進 `checkpoints.json`。

比對只判定兩邊都 `settled` 的檢查點，其他的列為「不判定」（例如敵方回合跨過靜置窗口、窗口短到只拍到一張或一張都沒拍到），只在一邊穩定的另計筆數；某一邊 `missing` 或 `undecoded` 的檢查點算不一致。靜置窗口要夠長才拍得到兩張（理由見 `rebuild_info/verification.md`「靜置窗口的長度」），戰場案例用 500 tick。比對先印出兩次執行各自的結束方式。比對依檢查點順序進行，遇到第一個不一致就列出該檢查點所有不同的欄位後停止：純量列兩邊的值，區塊列兩邊長度、不同的 byte 數與第一個不同的位移（runtime_char 另列第幾個單位的哪個位移）。

哪些區塊或純量在哪個檢查點不算遊戲狀態，由判斷者依 asm 決定並寫進例外紀錄（`rebuild_info/records/exceptions/`）。紀錄的「整局差分」表每列是一個欄位（區塊、純量或衍生欄位，或區塊中每筆固定位置的一段 byte）與一組條件（純量或衍生欄位等於某值，或案例名稱，格式見 `rebuild_info/records/_index.md`）；兩邊的狀態都符合條件的檢查點不比對該欄位或那段 byte，條件只有一邊符合時那個條件欄位本身就不同，照樣算不一致。

## 快照保存

執行結束、解碼完成後，只留每個檢查點的代表快照，其餘立即刪除，DOSBox-X 的 autosave 槽與遊戲目錄的複本（`game/`）也刪除。`compare` 之後每邊只留最後一個一致的檢查點與第一個不一致的檢查點兩張，第一個不一致的檢查點在某邊沒有快照（`missing`、`undecoded`）時，該邊改留 `last.sav`；全部一致就全部刪除（`--keep-snapshots` 保留）。檢查點的狀態已存在 `checkpoints.json`，刪掉快照不影響之後再比對。

## 測試

```
python tools/wgd/test_wgd.py
```

需要 DOSBox-X、Watcom（經 `build_fd2.py`）與 LLVM。每次先以 `build_fd2.py --map` 建置重建版，再把 CH01 戰場起點存檔在原版與重建版各跑一次短案例（讀檔後兩次 `Esc`，三個檢查點），並以 `run_original.py` 跑同一份排程，全部寫進清空的 `workspace/wgd/test/`。約 1 分鐘。

- 穩定判定：靜置窗口的起點、送鍵 tick 與中點（第一個鍵、中間的鍵、排程結束，延遲 0 與 1 相同）；`testdata/settle/` 的四份真實快照序列：拍在送鍵那一 tick 的快照讓舊規則判成沒穩定、新規則排除它後穩定在前一張的狀態（`late.json`）；窗口前段兩張戰場還在載入的相同快照、之後沒有快照時，舊規則判成穩定在與同時 4 個那一輪不同的狀態、新規則判定不了（`sparse.json`）；每幾十 tick 就變的狀態在窗口後段剛好拍到兩張相同時判定不了（`close.json`）；整個窗口一直在變的判定不了（`changing.json`）；不是依模擬時間排序、或同一 tick 出現兩次的序列被拒；一張快照帶著上一次的讀鍵 tick 時判定不變。
- 排程文法、錯誤寫法、驗收排程的檢查點（以鍵數另行算出）；`KEYINJ.COM` 以 capstone 反組譯確認排程正好接在 `sched` 標籤、紀錄容量與組語一致、過長排程被拒。
- LE 物件與 `tools/fd2_play/expect.py` 的獨立解析器一致（原版 EXE、FD2.LE、重建版）；原版的符號位址與寬度和 `ghidra_snapshot/data.txt` 一致（Ghidra 沒有具名資料項目的兩個指標除外）；header 中每一行帶位址註解的純量或指標全域宣告都讀得出，`;` 與位址註解之間夾著其他註解（如 `/* enum chapter_id */`）也一樣；兩邊版面中每個比對欄位的號性等於測試自己從 header 讀出的宣告，有號欄位以二補數讀、無號欄位不是；重建版 map 中一個字串符號的位移正好落在 EXE 裡那個字串；不屬於這支 EXE 的 map 被拒；`malloc` 長度的讀法。
- 兩邊讀檔後的狀態對照存檔本身（以 `gen_scenario.py` 解密、依 `resource_info/save_format.md` 的位移）：runtime_char、roster、事件已觸發旗標、地圖事件表逐 byte 相同，地圖事件表長度等於測試自己解析的 FDFIELD.DAT 資源長度，地圖格標頭與長度對得上，章節 0、回合 1、play-active 1、種子 0x5885；原版另與 `extract_state.py` 以 CONST 字串定位 DGROUP 的讀法逐欄相同。
- 緩衝區紀錄：每個鍵都讀走一次，每次送鍵的 tick 都恰好等於排程延遲推出的值（被丟掉的鍵在同一 tick 重送）；TSR 記下的最後一次讀鍵 tick 等於紀錄中最後一個鍵被讀走的 tick，也就是 `done_tick`。
- `settle_check.py` 依 `run.json` 重新分組的快照等於解碼時每個檢查點的快照；解碼的快照缺少現行欄位（以其他欄位組解碼的舊 `run.json`）時拒絕。
- 執行後只剩三張代表快照與 `last.sav`；`run_original.py` 每張快照都有畫面 PNG，以測試自己的 PNG 解碼（檢查 CRC、zlib）還原後與快照畫面逐 byte 相同。
- 比對：在真實輸出的複本上注入純量差異、區塊差異（含多個檢查點時只報第一個）、長度差異、某邊未穩定、某邊未到達、某邊讀不出、不同排程，檢查回報內容、exit code 與快照的保留與刪除。

```
python tools/wgd/test_town.py
```

同樣需要 DOSBox-X、Watcom 與 LLVM。每次先以 `build_fd2.py --map` 建置重建版，在清空的 `workspace/wgd/test_town/` 以原版探測 CH02，並把 CH02（劇情章、沒有編成畫面）、CH17（劇情章、編成畫面要右移）、CH23（戰鬥章）的城鎮到戰場案例在原版與重建版各跑一次。約 3 分鐘。

- 排程：四種路徑（劇情章有無編成畫面、有無右移，戰鬥章有無右移）的每個鍵等於測試裡依路徑手寫的鍵序列，檢查點正好是地點選單、編成畫面與戰場待命；沒有編成畫面時不能右移（排程、探測排程與 `probe --right` 都拒絕）、K 至少 1、章號超出範圍被拒；探測排程的 Enter 都隔 150 tick，檢查點只有前段的靜置與結尾。
- 表：涵蓋 CH02～CH30 各一列，每章的欄位在存檔中確實持有該章（測試自己解密存檔讀章節 byte），J 不超出編成畫面的成員數，戰鬥章都有編成畫面；錯誤的列被拒；`tests/wgd/town/` 的排程等於產生器的輸出；案例表有 29 個 `chNN_town`，存檔與排程正確。
- 抵達點：前段之內、讀不出、重複的快照不算，play-active 為 0 或 runtime_char 指標為 0 的不算。
- 實跑：探測報告的 CH02 抵達點等於表中的 K 加前段鍵數；三章的兩邊都讀完全部按鍵、執行後沒有留下遊戲目錄；每個檢查點都判定且一致；地點選單的檢查點 runtime_char 指標為 0、編成畫面的指向 0xA00 的 roster，兩者的事件已觸發旗標區塊依例外紀錄不比對；戰場檢查點的 play-active 為 1、回合 1、章節正確、戰場人數等於戰場起點存檔的人數、runtime_char 長度等於人數 × 0x50，且不套用例外。

```
python tools/wgd/test_cases.py [-k Macro|EndTurn|HeapAndExceptions|Unsampled|Selection|BlockLists|CaseTable]
```

另需 scipy。`HeapAndExceptions` 與 `Unsampled` 需要 DOSBox-X、Watcom 與 LLVM：第一個用到的類別先以 `build_fd2.py --map` 建置正式建置，再把 CH01 戰場起點存檔在原版與重建版各跑一次短案例（讀檔後兩次 `Esc`），寫進 `workspace/wgd/test_cases/`（每次開始時清空）。約 2 分鐘；其餘類別不跑 DOSBox-X，幾秒。

- 巨集：每一行都符合行動文法、鍵數剛好在第一次達到 2000 時停止、檢查點等於每個行動的第一個鍵加上結尾兩個（以每行自己的鍵數另行算出）；同種子相同、不同種子不同；`tests/wgd/` 的兩份巨集等於產生器的輸出。
- 只按結束回合：30 章的地圖寬高等於測試自己解析的 FDFIELD.DAT，且資源長度等於「寬 × 高 × 4 + 4」；排程逐鍵等於從地圖大小推出的序列、檢查點正確；`tests/wgd/end_turn/` 的 30 份排程等於 `end_turn.tsv` 的產生結果。
- 堆積區塊：讀出的可用長度等於 src/ 中 `malloc` 的長度（戰場陣列 0x1E00、roster 0xA00、事件已觸發旗標 0x20），沒有使用中位元的大小欄位被拒；把大小欄位改成 0xA0 時 runtime_char 只讀 0xA0 byte。
- 例外紀錄：讀得出現有的紀錄、合法與不合法的表格列；兩邊都符合條件才不比對該區塊並列出紀錄名稱，只有一邊符合時回報 `RUNCHAR_ALLOC` 不同。
- 檢查點狀態：拿掉某個檢查點的快照重新解碼時，之後還有讀了更多鍵的快照就是 `unsampled`，沒有就是 `missing`；把短案例的快照以最新的先複製、再把一張重複複製一次的順序解碼，每個檢查點的穩定狀態、張數與 tick 範圍都和真實執行相同，重複的那張只算一次，`out_of_order` 正確，`last.sav` 是最晚的時刻。
- 挑選：60 組隨機的小案例集與目標，結果的長度總和等於暴力搜尋的最小值，且涵蓋全部可涵蓋的目標、正確列出沒有案例進入的目標；函式的指紋與現在的不同（區塊細節不採用）時，進入它的案例照樣被挑出；`--fixed` 對被修正的函式加入進入它的最短 12 個案例（指紋過期的也算；不到 12 個就全部），在主線名單上等於測試自己逐檔讀名單與 tick 數得出的案例，與全部對象的最短集合合併。
- 區塊涵蓋名單：序號的連續段寫法來回相同，不合法或不是標準寫法（未排序、重疊或相鄰的段、`a-a`、結尾多一個 `-`）被拒；寫出的檔案逐行等於預期（只列入口區塊執行過的函式，共用尾段的區塊也記），讀回的長度、鍵數、進入的函式與序號相同；指紋與現在的不同時該函式的區塊細節不採用、仍算進入；入口區塊沒執行卻列為進入的被拒；缺少或寫壞長度行與排程行、序號不含 0、指紋長度不對、函式重複、欄位數不對的檔案被拒。
- 涵蓋結果與寫入名單：兩個 worktree 的結果目錄先後合併，各自只寫自己跑過的案例、不動對方的，沒有結果的案例保留原有的名單，合併後結果被刪除、再合併什麼都不寫；同一案例之後的結果取代之前的；結果中有不在案例表的案例、排程不同、鍵數不同、讀不出的名單或其他副檔名的檔案時整批拒絕，名單目錄沒有被建立、結果目錄不變。
- 案例表：30 章各三個案例、存檔與排程都存在且排程合法；每份區塊涵蓋名單都屬於某個案例、函式都是遊戲函式，記錄的排程摘要與鍵數等於案例目前的排程。

```
python tools/wgd/test_newgame.py
```

同樣需要 DOSBox-X、Watcom 與 LLVM。每次先以 `build_fd2.py --map` 建置重建版，在清空的 `workspace/wgd/test_newgame/` 以原版與重建版各探測一次新遊戲路徑，並把 `ch01_new_game` 在兩邊各跑一次。約 4 分鐘。

- 排程：每個鍵與延遲等於測試裡依路徑手寫的序列，檢查點正好是標題主選單、抵達戰場與結尾；K 至少 1、`--exe` 與 `--map` 要一起給；探測排程的 Enter 都隔 150 tick，檢查點只有標題主選單與結尾；`tests/wgd/ch01_new_game.sched` 等於產生器的輸出，案例表的存檔與排程正確。
- 例外紀錄的格式：區塊中每筆一段 byte 的寫法、純量與衍生欄位整個不比對的寫法、負值條件與 `CASE` 條件讀得出，範圍顛倒、超出每筆長度、區塊名稱不存在、對純量寫 byte 範圍、寫法不對、空的 `CASE` 與舊的表頭「區塊」被拒；不比對的純量只在兩邊都符合條件時略過，其他純量照樣比對；`CASE` 只在案例名稱相同時成立，其他條件要兩邊都符合；部分不比對時，範圍內的差異被忽略、範圍外（含最後一筆不完整的尾端）照樣回報，長度不同照樣回報。
- 實跑：兩邊探測報告的抵達點都等於前段鍵數加排程的 K；兩邊都讀完全部按鍵、執行後沒有留下遊戲目錄；每個檢查點都判定且一致。標題主選單是 runtime_char 可用長度 0xA0、回合 0、選單隊伍人數 0，套用兩份新紀錄與標題 attract 的紀錄；兩個戰場檢查點的 play-active 1、章節 0、回合 1，戰場人數與選單隊伍人數等於 CH01 戰場起點存檔（測試自己解密），只套用名單 +0～+4 的紀錄。兩邊的名單在戰場上只有隊員每筆的 +0～+4 可能不同，而且每邊這段從標題到戰場都沒變。

```
python tools/wgd/test_field_survey.py
```

`field_survey.py` 只讀 `checkpoints.json`，測試在清空的 `workspace/wgd/test_field_survey/` 自己寫三個案例的兩邊檢查點，不需要 DOSBox-X：不在第一個不同處停下、只有一邊穩定的檢查點不算、分組與章節分布和實例正確；未統計的欄位不同、某邊讀不出或沒有到達、只在一邊出現的檢查點另列；缺少執行結果的案例列出；例外紀錄涵蓋的不同計為已涵蓋，表格只列有不同的組；案例表的每個案例都歸得進四種案例種類，每種都有案例。

```
python tools/wgd/test_origcache.py -k Unit      # 不需要 DOSBox-X
python tools/wgd/test_origcache.py              # 另跑真實案例，需要 DOSBox-X、Watcom 與 LLVM
```

單元測試在清空的 `workspace/wgd/test_origcache/` 複製每一項輸入（原版 EXE、遊戲檔、src/、`decode.py` 等程式、存檔與排程），結果存在暫存的快取目錄（`FD2_CACHE`）。約半分鐘。

- 指紋：複本算出的指紋等於真實檔案的指紋，而複本裡沒有 `wgd.py`、`blockcov.py`、`cases.py`、`origcache.py`，所以它們不被讀取；輸入項目正好是「原版結果快取」列的那些。逐項在複本上改一項，保存的結果就查不到，改回來又查得到：原版 EXE、一個遊戲檔、多一個遊戲檔、存檔、多一個鍵、`rest=`、`keyinj.S`、`keyinj.py`／`dosrun.py`／`decode.py`／`snapshot.py` 各多一行敘述、`snapshot.py` 的 `layout_original` 本體多一行、LLVM 版本字串、DOSBox-X 執行檔摘要、cycles、turbo、一個解碼用純量在 header 中的位址註解、roster 的 `malloc` 長度。遊戲目錄裡的 FD2.EXE 與 FD2.SAV、`keyinj.S` 改成 CRLF 或 LF 換行、排程的註解、四個 Python 檔的註解與模組 docstring、`NOT_RUN` 每個定義的本體或值、header 中多一段註解、src/ 中一個函式本體多一行，結果仍有效；`NOT_RUN` 列了不存在的名稱時報錯。案例表中的衍生存檔寫到兩個地方指紋相同，與它的來源存檔不同。
- 取用：把保存的兩個檔複製進清空的執行目錄並寫 `cached.json`，原有的快照被清掉。
- 產生（執行本身換成假的）：名額上限 5 時拒絕、沒有執行也沒有建立目錄；上限 4 時執行並存入；`timeout` 與 `exited` 不存入；執行後的指紋與執行前不同時不存入，沒有另給重算方式時以案例的真實輸入重算。

名額上限大於 4 時實跑那一組直接失敗，不略過。

實跑把 `ch01_end_turn`（戰場）與 `ch02_town`（城鎮）對同一支重建版跑三輪，原版結果存在真實快取中測試自己的 namespace `wgd_original_test`（DOSBox-X 名額也在真實快取裡，所以不換快取位置），開始與結束時清空：快取沒有（原版執行並存入）、取自快取、兩邊都跑。約 6 分鐘。

- 三輪的原版分別是 `produced`、`cached`、`run`，重建版每輪都一致；取自快取的那一輪原版目錄只有兩個檔與 `cached.json`，內容等於產生那一輪寫出的。
- 三輪的比對結果（`compare_orig_rebuild.json`，除了 `cached` 一欄）完全相同，案例長度相同；取自快取與重新跑的原版兩邊都穩定的檢查點狀態相同。
- 在取自快取那一輪的複本中把重建版第一個穩定檢查點的種子改掉：回報列出該檢查點與種子欄位，加上「沒有快照」的說明與 `cases.py run ch01_end_turn --both`；拿掉 `cached.json` 再比對時沒有這段說明，其餘回報逐行相同。

```
python tools/wgd/test_townmenu.py
```

同樣需要 DOSBox-X、Watcom 與 LLVM。每次先以 `build_fd2.py --map` 建置重建版，在清空的 `workspace/wgd/test_townmenu/` 把 `ch02_town_menu`（一般城鎮存檔）與 `ch07_town_menu`（陣亡衍生存檔）在原版與重建版各跑一次。約 3 分鐘。

- 排程：23 份排程逐鍵經測試裡依 src/ 寫的地點選單與四格選單模型重播：讀檔前段正確，地點選單上只有 Left 與在正確游標上的熱鍵，從不在出口按 Enter，四格選單只有 Right，「地點 × 服務」18 種各一次，每個服務 30 個隨機鍵且字母表依地點而定、非 Enter 的鍵最多連續 2 個，以 Esc×8 結尾；每個動作的第一鍵延遲 500、其餘 1，檢查點是動作數加 2。熱鍵等於 `src/table/chtab3.c` 中表格初始值的 +1、+2，各章的欄位等於測試自己解密存檔讀出的章節 byte。新遊戲章、戰鬥章、熱鍵是 Esc／Enter 掃描碼或游標超出 0～4 的章被拒；同種子相同、不同種子不同；`tests/wgd/town_menu/` 的排程等於產生器的輸出；案例表有 23 個 `chNN_town_menu`，只有 CH07 是衍生存檔。故意破壞的排程（熱鍵不在它的游標上、多一個 Left、Esc 只有 7 個、四格選單裡按 Left、結尾多一個鍵）重播會失敗。
- 衍生存檔：指名寫法的解析與錯誤寫法；從真實存檔衍生後，除了指定隊員的旗標、HP 與檢查碼，其餘每個 byte 不變，且檢查碼正確；主角、超出人數的隊員、超出範圍的欄位被拒；案例的衍生存檔寫進指定的工作目錄，一般案例直接用原檔；命令列輸出相同。
- 實跑：兩邊都讀完全部按鍵、執行後沒有留下遊戲目錄；每個檢查點都判定且一致，都在地點選單（runtime_char 可用長度 0、play-active 0、章節正確），只套用 `town-consumed-flags.md`。CH02 的金錢有變動。CH07：第一個檢查點的名單等於衍生存檔的欄位；最後一個檢查點上兩位陣亡者的陣亡位元已清除、HP 等於最大值，至少一位原本等級 20 以上的隊員等級變成 1（轉職），金錢有變動。

```
python tools/wgd/test_blockcov.py [-k UnitHandler|UnitStarts|BuildChecks|UnitChanged|Live]
```

需要 DOSBox-X、Watcom 與 LLVM，另需 Python 套件 `keystone-engine`（`blockcov.py` 組譯 `fd2bb.obj` 的程式碼）與 `unicorn`。每次以 `blockcov.build()` 重新建置參考建置與區塊涵蓋率版；`Live` 另把短案例（CH01 戰場起點存檔、讀檔、按一次 `Esc`）跑在區塊涵蓋率版上，寫進清空的 `workspace/wgd/test_blockcov/`。

- 初始化常式與處理常式：組譯出的機器碼依連結後的位址填好欄位，放在 Unicorn 模擬器中、參考建置真實的程式碼物件上執行（平坦的 GDT，int 31h 由測試回應，處理常式在 DPMI 例外框架上進入，CS 是交給 0203h 的選擇子、DS 是別的選擇子）。初始化後恰好每個起點變成 0xCC、其他 byte 不變，備份區是原 byte，狀態是已埋點，交給 0203h 的是處理常式；0203h 失敗時一個 byte 都不改、狀態是 3。處理常式在起點上設位元、寫回原 byte、把框架的 EIP 退回起點並以 `RETF` 回到 DPMI；同一起點第二次、起點之間、範圍前後、別的程式碼選擇子都原封交給原處理常式，不寫任何 byte；最低與最高的起點也正確。
- 起點：每個函式走到的指令都在 `code_compare` 自己的走訪中，`code_compare` 多走的只有那個未走到目標開始的路徑；從映像直接讀跳躍表（目標本身是 fixup 位置的連續 dword），每個表項都是起點；入口、條件分支與呼叫的下一條、跟進的分支與呼叫目標都是起點，每個遊戲函式都有起點。在走到的指令上寫 0xCC 會被拒；未走到的目標多一個不在初始化表的引用會被拒。
- flat 模組的資料（`FlatModule`）：讀 `tools/code_compare/test_code_compare.py` 的變體建置（HEAD 的 src/、`ail/dllload.c` 加 `-mf`，存在共用快取）。模組第一個函式之前的兩個初值落在遊戲函式的範圍內、各由一個不是遊戲函式的函式引用，檢查通過；其中沒有區塊起點，前一個遊戲函式的起點（相對入口）與參考建置的相同。對第一個值多加一個引用：立即數、`LEA` 的位移、資料物件中的指標，每一種都被拒；改成遊戲函式某張跳躍表的表項時它被走訪到、成為區塊起點；多一條遊戲函式中在原地讀變數的指令改成讀它，仍通過。把引用者所在函式的第一個 byte 改成 `RET`（讀取的指令不再走得到）被拒。
- `.obj`：從連結後的 EXE 讀回起點表、起點位元圖、基準位址的 fixup 與每個 `COVT` 欄位的 fixup，都與規劃相同。
- 建置檢查：`_TEXT` 改一個非 fixup byte、改一個指向程式碼的 fixup、把一個指向 `_BSS` 的 fixup 移 4 byte、拿掉一個 fixup、map 中 `_TEXT` 的大小不同，都被拒；`XI` 的項目改成 far、優先序改低、別的項目優先序改成 0x40、拿掉它的 fixup、map 中 `XIE` 排到 `XI` 前面，都被拒；指向 `_BSS` 結尾的位址兩種寫法都有。
- 改變的區塊：每個遊戲函式走到的每條指令都恰好屬於一個區塊，且每個區塊符合基本區塊的定義（指令依位址相連、只有第一條是起點、只有最後一條可以結束路徑、跳躍、分支或呼叫）；`blockcov.json` 的指紋等於 `code_compare` 比對參考建置自己時給的指紋。以參考建置的真實函式造出比對結果：區塊中段的指令與另一個區塊的起點對到各自的區塊，刪除對到報告的指令與走訪順序中前一條（在另一個區塊）兩個區塊，新增的函式取全部區塊，引用某個資料區段的函式取引用它的指令所在的區塊，只有比對工具走到的 CRT 常式列為不在走訪內，vendor 函式列為不是遊戲函式，改寫前才有的函式與資料、沒有任何列出的函式引用的資料區段、標頭差異依序列進靜態 review；新建置的 sha256 不同或沒有記、列出參考建置沒有的函式的比對結果被拒。回報的三種狀態、每個區塊的序號與執行到它的案例、「只做靜態 review」候選的三種理由與順序正確。
- 實跑：讀完全部按鍵，`blocks.json` 與讀到的相同，入口區塊被執行過的函式含 `main` 與 `fd2_game_main_loop`，每個命中都是起點，載入的位置通過檢查（資料物件與表的起點等於參考建置的，兩支建置的程式碼物件各在自己的表結尾後的第一個分頁，快照中的複本與測試自己從 EXE 取出的 fixup 紀錄表逐 byte 相同）；快照中每個還沒執行的起點仍是 0xCC、執行過的已是原 byte；在快照的複本上多設一個不是起點的位元、把狀態改成 3、改壞起點位元圖、改動資料物件位址、多一個物件、表的起點不同、程式碼物件不在表結尾後的第一個分頁（高一頁、低一頁、在資料物件下方）、複本被改掉一個 byte（含最後一個 byte），都被拒；複本之後的那個 byte 是什麼都不影響；程式碼物件高一個分頁而表的結尾也在那裡時通過；`<tag>_exe` 換成別的 EXE 被拒；把主迴圈的每個區塊都當成改變的區塊回報，狀態是 `partial`，回報執行到的區塊在快照中已是原 byte、沒執行到的仍是 0xCC，靜態 review 候選正好是沒執行到的那些；`cases.run_cases` 以 `--cov` 的方式跑同一個短案例（原版也跑，不經快取）：與原版一致、結果目錄只有這個案例的名單、`tests/wgd/blocks/` 不變，名單進入的函式、鍵數與主迴圈的指紋和序號等於這次的 `blocks.json`，改變區塊的回報中這個案例執行到的正好是位元圖中主迴圈的區塊；`--cov` 與指定的 `rebuild` 一起給被拒。
