# 驗證手段

重建 `src/` 的正確性靠幾種互補的驗證手段。binary 層的 `hash_check.py` 與 `eqcheck.py` 確認重建碼與 baseline 的關係；
runtime 層的 playthrough golden 是重建版自己的回歸，原版 runtime 差分以原版為正解確認遊戲行為一致。本檔說明這些
手段的原理與限制，最後是改動 src/ 後依改動性質要過的關卡；各段指向對應工具的用法。

## eqcheck — rename 功能等價 gate

**用途**：只改符號名稱時，證明「只改了名字、沒改到 code / data / 邏輯」。只改註解的改動用 byte-identical gate
（`hash_check.py`，重建 EXE 的 sha256 必等於 baseline）；改名會合法擾動 binary，byte-identical 會誤判，所以改用 eqcheck。

**機制**：改名有兩個 binary 可見但行為中性的效果——(1) **fixup 重排**：wlink 寫出 LE fixup record 的次序會隨符號名稱
改變，Fixup Record Table 的 byte 因此重排（multiset 不變）；(2) **資料重定位**：
某個資料符號與鄰居換位或位移幾個 byte，連帶改變每個指向被移動符號的 fixup site 值與對應 record 的 target 欄。
效果 1 載入後的映像完全相同；效果 2 只改變資料放在哪裡，每個引用仍指向同一個符號。效果 2 來自編譯器把未初始化全域排進
`_BSS` 的順序：WCC386 的順序隨翻譯單元中的宣告改變，所以只搬移或重排 header 中的 extern 宣告就會發生；WPP386 依定義的
先後排列，不受宣告影響（由 `tools/compiler_id/test_compiler_id.py` 的 `bss`、`bssdecl` 兩個小型測試固定）。遊戲檔中只有
`ail/dllload.c` 以 WCC386 編譯，而它沒有未初始化的全域，所以目前沒有檔案會因搬移宣告而發生效果 2。

**判定**：eqcheck 兩級中通過任一級即算功能等價——STRICT：Fixup Record Table 以外全部 byte-identical 且該表
byte multiset 相同（只發生效果 1，沒有資料移動）；RELOC（STRICT 失敗時才用）：把 candidate
與 baseline 的每個 fixup site 值與整個 Fixup Record Table 抹零後比殘差，殘差相同代表差異只有重定位值
與 fixup 重排（效果 1 與 2）。fixup site 以外的指令或資料 byte 有任何改動，殘差就不同而 FAIL。LE 表界與
fixup site 從 EXE header 即時解析，不寫死。

**盲點**：RELOC 比對前會把 fixup site 與 Fixup Record Table 塗白，所以「換掉某個 fixup 指向的符號」
（例如修正跨符號讀取，見 [等價規則「跨符號讀取不變式」](equivalence/rules.md#跨符號讀取不變式禁越界索引)）會被判成 `PASS[RELOC]`。這個結果
只保證沒有新增的 code/data 位元組差異，不保證每個 fixup 都指向原本的符號。

**實跑**：`tools/src_refine/_index.md`（`eqcheck.py`；baseline 為 `data/baseline_eq.json`）。

## FD2_REPLAY — gated replay 建置

**用途**：把遊戲程式碼放進一個可決定論驅動、可在檢查點擷取狀態的測試載體，供 playthrough golden 與傷害 oracle 使用。

**機制**：`build_replay.py` 用與 `build_fd2.py` 相同的編譯器與編譯旗標，另加 `-DFD2_REPLAY`，並把 `tests/play/` 的
guest harness（`replay.c` 輸入注入、`capture.c` 檢查點 dump）一起編譯連結，輸出 `FD2RP.EXE`。src/ 端的差別都包在
`#ifdef FD2_REPLAY` 內，正式版不定義這個巨集，一個都不編入：

- `life/main.c`、`input/input.c`、`anim/aniend.c`、`save/save.c` 的 hook。
- `src/include/common.h` 的 `BIOS_TICK_WORD`：正式版直接讀 BIOS tick（0x46C），replay 版改成呼叫虛擬時鐘 `fd2_replay_tick`。

**與正式版的差別**：有 hook 或讀 `BIOS_TICK_WORD` 的函式，機器碼與正式版不同；其他函式的原始碼與編譯選項都相同。replay
測到的是同一份遊戲邏輯，不是出貨的那支 EXE，所以不能證明時序，也不能代替以正式建置跑的關卡。replay 建置與正式建置
一樣在連結後跑組語逐條比對關卡（見「改動 src/ 後的驗證關卡」）。

**實跑**：`tools/fd2_play/_index.md`（`build_replay.py`）、guest 端與 hook 清單見 `tests/play/harness.md`。

## playthrough golden — 決定論 playthrough 比對

**用途**：整合回歸。用腳本驅動 `FD2RP.EXE` 跑完一段遊玩流程，在邏輯檢查點擷取畫面與狀態，對凍結的
golden 逐一比對。

**機制**：`run_play.py` 把遊戲檔、`SCRIPT.TXT` 與起始 `FD2.SAV` 放好後，在 DOSBox-X silent 模式啟動，
`replay.c` 把 scancode 注入 BIOS 鍵盤環，走遊戲原有的輸入路徑，`capture.c` 在檢查點 dump framebuffer
（`FBnn`）、DAC 調色盤（`PALnn`）與關鍵全域狀態（`STnn`：16 個 int32 header 加每單位 0x50 byte 的
runtime_char）。決定論靠兩件事：虛擬時鐘（`BIOS_TICK_WORD` 改成每讀一次就加 1 的計數器），以及輪詢鍵盤時才
注入下一個鍵，等待迴圈不會依真實時間空轉。虛擬時鐘換不掉手寫組語函式組語版的讀取：色盤循環（`fd2_update_palette_cycle_anim` 經
`fd2_read_bios_midnight_tick`）在 replay 中照真實時鐘推進，所以 `PALnn` 中循環的那幾色每次執行可能不同；`PALnn` 只用來
把畫面轉成圖檔，不在比對之內（[等價規則「手寫組語函式」](equivalence/rules.md#手寫組語函式)）。

**判定**：`compare.py` 與 `tests/play/golden/` 比對：dump 的檔案清單必須相同，framebuffer 不同像素的比例必須不超過容許值（預設 0），state 必須逐 byte 相同；
帶 `oracle` 區塊的 scenario（如 `combat_attack`）再跑 `expect.py`，用與遊戲同一條亂數遞推與傷害公式從
擷取的攻防 runtime_char 預算傷害，並斷言 HP 減少量。兩者都過才 PASS。`run_all.py` 跑整個套件。

golden 只證明「與上一次凍結的重建版相同」，跑的是 replay 建置不是正式 EXE，不能當作與原版行為一致的證據。它保留下來
負責整局差分沒有比對的兩項：畫面比對與 `combat_attack` 的傷害公式 oracle；狀態比對保留，作為畫面比對有效的前提（在
狀態欄位上整局差分都有比）。什麼時候跑哪些場景、什麼時候可以重新凍結，見「改動 src/ 後的驗證關卡」。

**實跑**：`tools/fd2_play/_index.md`。

## 原版 runtime 差分 — 以原版為正解回填期望值

**用途**：補足 golden 只是重建版跟自己比的缺口——用未修改的原版 `fd2_game_files/FD2.EXE`
的執行結果當正解，檢查重建版的行為是否與原版一致。

**機制**：以開環按鍵驅動原版在 DOSBox-X 內跑到同一檢查點，取 DOSBox-X 全記憶體 save-state 快照。
原版在 DOS/4GW 下被重定位，無法用連結時的位址直接定址；靠 DGROUP 開頭的一段唯讀 CONST
字串簽章在快照記憶體中定位 DGROUP 這次執行的實體基底，再於
基底加上各全域的連結位址讀值，輸出的欄位順序與 `capture.c` 的 `STnn` header 相同（16 個 int32）。其中亂數種子在原版的
object 3（不屬於 DGROUP 的遊戲資料），這種讀法讀不到，要用下面「兩邊快照的讀法」；第 16 欄是保留欄。

- **堆積區塊**：save-state 的 `Memory` 元件依序是固定標頭、整塊實體記憶體（頁數 × 4096）、每頁 4 byte 的
  MemHandle、0x40000 byte 的頁 handler 索引（DOSBox-X `SerializeMemory`），所以標頭長度 = 元件長度 − 後三段
  （預設 16 MB 記憶體時為 136）；堆積指標（如 `data_fd2_battle_runtime_char_array_ptr`）的值就是實體位址，
  元件內偏移 = 指標值 + 標頭長度。依此取出的地形事件表、roster、runtime_char、事件旗標四個區塊都與所載入存檔的對應位元組完全相同，
  可作為換算正確的獨立驗證。區塊集合與長度跟 replay harness 的 `DUMPMEM` 一致，兩邊可逐 byte 比對。
- **畫面**：`Vga` 元件中的顯示記憶體是 2 MB（DOSBox-X 預設 vmemsize），後面還接著 0xA0000 視窗的對映、顯示記憶體大小
  與顯示卡狀態，所以要以那段對映定出結尾，不能從元件尾端往回算；以平面交錯存放，mode 13h 下
  像素 x 位於 byte `((x & ~3) << 2) + (x & 3)`，取 64000 個即得調色盤索引畫面。整局差分不比對畫面：遊戲狀態
  穩定時原版畫面仍在動（人物踏步、游標閃爍、調色盤循環）；踏步的畫格每呼叫一次 `fd2_tick_map_anim_phases`
  就前進一格，不看 tick，所以連原版加速與不加速執行時的踏步畫面都不同；重建版讀到每個按鍵的 BIOS tick 也與原版不同；
  試過的判準連原版自己跟自己比都會誤報。所以快照的畫面只用來確認場景，畫面的回歸由 playthrough golden 負責。
- **輸入時序**：開機後的開場片頭依模擬時間推進，不按鍵時全長約半分鐘。`fd2_title_attract_and_main_menu` 顯示標題圖時不看
  按鍵；接著的開場動畫播放中有按鍵就結束這段動畫；之後先清空鍵盤緩衝區，才開始捲動長圖，捲動中有按鍵就直達標題
  選單。捲動途中插入的動畫（如龍與老人）每播一格就清空一次鍵盤緩衝區，這時按的鍵會被丟掉；選單出現前也會再清空。
  所以開環按鍵的結果取決於它在模擬時間上落在哪個場景。不受時機影響的讀檔序列是：連按數個 Esc（跳過片頭，標題選單
  不理會 Esc）→ Up（游標從 START 繞到最後一項）→ Enter。
- **autotype 的限制**：DOSBox-X 的 `autotype` 在獨立的主機執行緒依真實時間送鍵，並且不加鎖地改寫 PIC 事件串列。送鍵
  越多，越可能把串列弄成環，模擬執行緒從此在串列走訪中無限打轉，或丟失鍵盤事件而使之後的按鍵都送不進去；這與客體
  程式無關。按鍵在模擬時間上的落點也隨模擬／真實時間比漂移。所以 autotype 只適合送少數按鍵，不能長串連打，也不能
  搭配 turbo。autosave 的間隔同樣依主機時鐘。
- **依模擬時間送鍵**：在原版之前載入一支 DOS TSR，掛 INT 1Ch，依排程在 BIOS tick 上把鍵碼字組寫進 BIOS
  鍵盤緩衝區（0040:001A／001C）。原版只透過 BIOS 讀鍵（輪詢緩衝區指標、INT 16h AH=10h 讀取），所以等同使用者
  按鍵；送鍵在模擬執行緒內、不經 8042 與 PIC 事件。搭配固定 cycles（`cycles=fixed N`），同一排程每次執行
  的遊戲狀態逐 byte 相同（讀鍵的 tick 則會因執行中拍 save-state 而差 1 tick，見 `tools/key_timing/measurement.md`「可重現的條件」），turbo 與一般速度結果也相同；turbo 下模擬時間是真實時間的 2.8 倍（`fixed 50000`）到 6 倍
  （`fixed 20000`）。送鍵 TSR 與執行器在 `tools/wgd/`（`keyinj.S`、`dosrun.py`），原版的執行腳本
  `tools/fd2_diff/run_original.py` 也用它送鍵。
- **原版與重建版的對稱差分要用邏輯按鍵流**：重建版的機器碼與原版不完全相同，固定 cycles 下有些鍵的處理
  時間差 1 tick；而三個等待迴圈依等待時間抽亂數（`fd2_wait_for_input_dialog_with_blink`、
  `fd2_wait_input_with_town_menu_blink`、`fd2_dialog_yes_no_prompt_loop`：進入時抽 1 次，之後倒數每 2 tick
  減 1，歸零後先閉眼，下一步睜眼時才再抽），動畫結束時 `fd2_clear_keyboard_buffer`（tail := head）也會丟掉提早到的鍵。所以
  依絕對 tick 送同一串鍵，兩邊會在讀鍵時刻差 1 tick 處分歧。送鍵 TSR 改成一次一鍵：緩衝區空了才送、被讀走
  （head 前進）才換下一鍵、被丟掉（tail 拉回）就重送，每個鍵都在其後第一個輸入等待開始的 1 tick 內被讀到。
  兩個眨眼等待每讀一個鍵就返回、下次呼叫重新倒數，所以只抽入口那一次。Yes/No 確認框
  `fd2_dialog_yes_no_prompt_loop` 是例外：Left／Right 只改游標、方向上下被忽略，都不會結束這次呼叫，它的
  眨眼步進以全域 tick latch 計時，會跨過這些鍵累積；確認框裡連續吞掉的鍵一多，累積的 tick 數就取決於每鍵的
  處理時間，兩邊會差一次抽數（實測：賣出確認框裡連續 6 個方向鍵，重建版多抽 1 次）。所以隨機巨集裡不結束
  確認框的鍵要限制連續個數（城鎮巨集上限 2 個，之後強制 Enter）。這樣兩邊與 cycles 數、turbo、涵蓋率儀器
  都無關，CH01 隨機巨集的每個靜置檢查點（種子與全部 runtime_char）逐 byte 一致。代價是狀態比對看不到執行速度
  造成的差異（動畫長度、與音效的相對時序），由計數（「改動 src/ 後的驗證關卡」第 5 項）與整局計時
  （`tools/key_timing/_index.md`）另行驗證。
- **城鎮與新遊戲路徑的檢查點**：城鎮裡唯一不抽亂數的等待是地點選單（`fd2_chapter_transition_menu` 自己的
  輸入迴圈），商店、教會、酒店的所有等待都依時間抽亂數，所以城鎮的靜置檢查點只能設在地點選單上；地點選單
  不理會 Esc，服務內任何層按 Esc 都會退出，連按足夠的 Esc 就一定回到地點選單。往戰場的路上，出戰編成畫面
  （`fd2_wait_input_with_recruitment_repaint` 只輪詢鍵盤並每 tick 重繪）也不抽亂數，「要進入戰場嗎」與沒有城鎮的章（第 23～25、28～30 章）的
  「存檔嗎」是／否對話和章節開場的對話都會抽，所以城鎮到戰場的檢查點只有地點選單、編成畫面與戰場待命。存檔欄位選單
  （`fd2_save_slot_selector_ui`）依參數決定等鍵的方式：酒店存檔與讀檔傳 1，用會抽亂數的眨眼等待；標題讀檔與沒有城鎮的
  章的存檔傳 0，直接以 INT 16h 等鍵。新遊戲路徑上，標題主選單直接以
  INT 16h 等鍵、不抽亂數，可當檢查點；序章全程是會抽亂數的對話，檢查點只能設在抵達戰場之後。堆積區塊在
  這些檢查點上有幾處不是遊戲狀態：事件已觸發旗標區塊在城鎮階段沒有用到（原版引用它指標的函式中，城鎮流程
  只執行 `main`，而 `main` 只配置；每次進入戰場都先整塊寫過才讀，依例外紀錄
  `rebuild_info/records/exceptions/town-consumed-flags.md` 在地點選單與編成畫面上不比對）；開機後第一次的標題
  主選單上，名單與事件已觸發旗標兩塊都還沒被任何流程寫過（`boot-title-heap-residue.md`）；新遊戲路徑上名單
  每筆的 +0～+4 一直是 `main` 配置時的殘值，到章末才被寫回（`new-game-roster-position-bytes.md`）。
- **戰敗後的標題主選單**：`fd2_title_attract_and_main_menu` 把 runtime_char 指標換成自己的 `malloc(0xA0)`
  （0x1FA78），之後不寫入；戰場人數與回合數保留戰敗前的值，play-active 旗標由 `main` 在戰敗畫面前後清成 0 再設回 1。所以 runtime_char 區塊要以
  堆積區塊的可用長度為上限讀取（Watcom CLIB3S `__MemAllocator` 寫在區塊前 4 byte 的大小欄位，兩邊連結同一個
  程式庫物件）；這 0xA0 byte 是堆積殘值，其中的空閒串列指標在兩支執行檔中不同，依例外紀錄
  `rebuild_info/records/exceptions/title-attract-runtime-char.md` 不比對。
- **靜置窗口的長度**：檢查點要在窗口內拍到至少兩張相同狀態、跨過窗口中點的快照才判定（判定規則見
  `tools/wgd/output.md`「狀態與檢查點」）。DOSBox-X 的 autosave 依牆鐘最快每秒一張、turbo 下模擬時間跑得比牆鐘快數倍，所以窗口
  要夠長：200 tick 的窗口在 `fixed 20000` turbo 下大多只拍到一張或一張都沒拍到，500 tick 通常有數張。
- **同時執行數**：完整案例集的原版在同時 4 個、沒有其他負載時，3533 個檢查點有 3530 個判定得出（另 3 個整個
  窗口狀態都在變）；同時 8 個時每個執行的牆鐘約慢 4 倍、2 個案例超過牆鐘上限，543 個檢查點一張快照都沒拍到、
  320 個判定不了，判定得出的 2670 個狀態全部與同時 4 個那一輪相同。所以原版的結果要在同時不超過 4 個、沒有
  其他重負載時產生；取樣不足時規則寧可判定不了，不會判成穩定在別的狀態。
- **兩邊快照的讀法**：重建版沒有 object 3（亂數種子在 DGROUP 內），CONST 字串排列也與原版不同，
  原版的 DGROUP 錨點不能用。整局差分對兩邊用同一種讀法：以跑的那支 EXE 的每個 LE 物件初始內容取多組
  64 byte 簽章，在 RAM 中投票定出物件位置（被改寫或含 fixup 的段落自然落選）；符號位置原版依
  `src/include/` 各 header 中全域宣告的位址註解、重建版依它自己的 wlink map。整局差分的涵蓋在基本區塊層級，由區塊
  涵蓋率版量測（做法、與正式建置的差異見 `tools/wgd/blockcov.md`「區塊涵蓋率」）；golden 的涵蓋只到函式層級，由
  replay 建置的涵蓋率版量測（`tools/fd2_play/usage.md`「golden 函式名單」）。兩者的位元圖都在執行中的映像裡。
- **沒有音效卡**：`tools/wgd/dosrun.py` 以 `-silent` 執行 DOSBox-X，這個模式沒有音效卡，兩邊的音樂與音效
  驅動程式都裝不起來（`data_fd2_audio_bgm_driver_available_flag`、`data_fd2_audio_sfx_driver_available_flag` 都是 0）。
  所以整局差分不執行音樂與音效的載入與播放，堆積裡也沒有音樂緩衝區，區塊的排列與有音效卡時不同。

**判定**：以原版為正解。整局差分在兩邊都穩定的檢查點逐欄比對全部狀態欄位與堆積區塊，相符即證明該段流程的
重建與原版行為一致；不算遊戲狀態的差異只能由附 asm 理由的例外紀錄排除。`tools/fd2_diff/extract_state.py` 輸出的
狀態以 `capture.c` 的 header 欄位順序為契約，每個全域的位址、寬度與號性取自 `src/include/` 的宣告。

**實跑**：整局差分（同一存檔與排程餵兩邊、依已讀鍵數對齊檢查點、回報第一個不一致的檢查點與欄位、快照保存
規則、戰場案例、涵蓋率與依涵蓋名單挑出最短的案例集合）見 `tools/wgd/_index.md`。比對的欄位涵蓋重建版
golden 狀態檔（`tests/play/capture.c`）的全部狀態欄位，含游標世界／畫面座標、視窗原點與 AI 三種最佳分數，
所以在狀態欄位上 golden 沒有整局差分比不到的欄位（golden 另有畫面比對與傷害公式 oracle，且跑的是自己的
場景，兩者的路徑不一定相同）；比對範圍的完整清單見 `tools/wgd/output.md`「狀態與檢查點」。案例與涵蓋名單見
`tests/wgd/_index.md`；`tools/fd2_diff/`（`run_original.py` 以送鍵 TSR 驅動原版並保留全部快照、
`extract_state.py` 讀狀態全域與堆積區塊、`verify_battle_saves.py` 對 30 章戰場起點存檔做原版／重建版雙邊
載入比對，結果見 `tests/saves/_index.md`）。

**函式級模擬差分**（第 2 層）：同一個函式從兩邊各自的戰場起點快照出發，以同一份符號化輸入在 Ghidra
模擬器中大量執行，比對回傳值、遊戲資料的寫入與 live-in 一致性。兩邊的快照不互相翻譯：載入同一份存檔後
戰鬥狀態兩邊相同，但堆積與重定位後的位址不同，所以每邊用自己的快照、以名稱解析位址，輸入是否相同由每次
執行的 live-in 一致性檢查。哪些位置是堆積擁有者與指標欄位、哪些暫存全域可以不比，都由判斷者決定，不憑數值
猜。做法、規格寫法與比對規則見 `tools/emu/_index.md`。

## 改動 src/ 後的驗證關卡

每次改動 `src/` 都先用 `python tools/fd2_build/build_fd2.py` 建置，再依改動性質過關。編譯或連結出現任何警告就是建置
失敗（`build_replay.py` 相同）；map 中有公開符號是 C++ 的名稱也是建置失敗（漏了 `extern "C"` 內的 header 宣告，見
`src_conventions.md`「C++ 編譯器接受的寫法」）；map 的程式碼物件中由 src/ 編譯的模組有不是函式的符號也是建置失敗（定義了不是陣列的
`const` 全域，見 `src_conventions.md`「唯讀資料的 `const` 與擺放」）；Watcom 對「負的常數乘上 enum 常數」這種寫法（`-A * B`）會報 W106，寫成 `-(A * B)`
產生相同的機器碼而沒有警告。建置本身帶組語逐條比對關卡
（`tools/asm_align/`）：src/ 中寫成整個本體內嵌組語的函式，沿控制流執行的指令序列必須與原版逐條相同，編譯器造成的
版面差異必須與 `tests/asm_align/` 的判斷者紀錄完全吻合，重建版沒有堆疊探測的遊戲函式都要在名單上；不通過就是建置
失敗。`build_replay.py` 也跑同一關卡。只有下列建置不跑（理由見 `tools/asm_align/_index.md`「不跑關卡的建置」）：

- 涵蓋率版：編譯的是可攜 C 版（`-DFD2_PORTABLE_C`），而且 `-ep` 讓函式入口多一個 `CALL __PRO`。
- 區塊涵蓋率版：程式碼在執行中會被改寫；它的 `_TEXT` 改由 `tools/wgd/blockcov.py` 在建置時與參考建置（同一份 src/ 以同樣的旗標另外建置，不插樁，也不跑關卡）比對，指向資料的 fixup 以所在段與段內位移比、其餘逐 byte 比。
- 加 `-DFD2_PORTABLE_C` 的可攜 C 版。
- 從主線 commit 重建的建置（`tools/shared_cache/`）：那個 commit 進主線時已經通過。
- 試做腳本建置的 src 複本，以及只供工具或測試取用、不當成重建版驗收的建置。

關卡依改動性質分三級。前兩級證明改動真的只改了註解，或只改了名稱、宣告的位置與不配置儲存的宣告；不通過就表示改到了 code 或 data，要改走第三級。

| 改動性質 | 必過關卡 |
| --- | --- |
| 只改註解、排版 | `hash_check.py`：FD2.EXE 的 sha256 等於 baseline |
| 只改符號名稱、只搬移或重排 header 中的宣告，或只在 header 新增不配置儲存的宣告（typedef、struct 斷言、enum 常數、巨集、原型） | `eqcheck.py`：`PASS[STRICT]` 或 `PASS[RELOC]` |
| 改到 code 或 data（改寫、行為修正） | 依機器碼比對走快速通道或完整路徑（見「改到 code 或 data」） |

### 只改註解、排版

```
python tools/src_refine/hash_check.py
```

印出 `PASS byte-identical-to-baseline`、結束碼 0：建置出的 `FD2.EXE` 與 `tools/src_refine/data/baseline_hash.txt` 第一行的
sha256 相同。

### 只改符號名稱、搬移或重排宣告、新增不配置儲存的宣告

```
python tools/src_refine/eqcheck.py
```

印出 `PASS[STRICT]` 或 `PASS[RELOC]`、結束碼 0（兩級的意思見上面「eqcheck」）。改名若同時換掉了某個 fixup 指向的符號，
RELOC 看不出來（見「盲點」），這種改動屬於改到 code 或 data。

### 改到 code 或 data

改寫與行為修正都在處理單位自己的 git worktree 進行：關卡在 worktree 中跑完、送件後，由合併佇列一次一個併回主線，再由
Ghidra 對齊佇列把 src/ 的決定寫進 Ghidra；一個單位兩條佇列都通過才算完成。派工、worktree 與兩條佇列的機制見
`tools/rewrite_run/_index.md`，這裡只寫什麼情況跑什麼、以什麼為通過。機器碼比對的對象是 worktree 所接的主線 commit 的
建置（改寫前的重建版），不是原版；與原版一致由靜態 review 與以原版為正解的差分負責。

#### 1. 受影響的函式與走哪條路徑

建置（含組語逐條比對）後，以機器碼比對比較這次的建置與所接的主線 commit 的建置（後者取自共用快取，沒有時自動建置）：

```
python tools/fd2_build/build_fd2.py
python tools/code_compare/code_compare.py compare base workspace/fd2_build/exe
```

比對結果寫在 `workspace/code_compare/compare/compare.json`，下文稱 `<compare.json>`。受影響的函式＝機器碼不同或只有這次
建置有的函式，加上引用內容不同的資料區段的函式（比對規則見 `tools/code_compare/output.md`「比對規則」）。後面每一項都以這份名單為對象。

- **快速通道**：機器碼、資料與 LE 標頭全部相同（印出 `ALL SAME`、結束碼 0），而且這個 commit 不是行為修正。只跑建置
  （含組語逐條比對）、機器碼比對與第 2 項第 2 點的點名和兩個紀錄檢查；單位改寫的函式是計算類時另跑第 2 項第 4 點（見該點
  「第 2 層不分路徑」），是手寫組語或時序敏感時另跑第 2 項第 5 點（見下一點）。合併後照常過 Ghidra 對齊佇列（第 4b 項）。改寫前
  已通過的執行期證據沿用，不重跑。這只證明「這次改寫沒有改變編譯結果」，不證明與原版一致；與原版一致由當初的證據與
  改寫流程的找差異步驟（`tools/rewrite_run/rewrite.wf.js` 的改寫者提示）負責。
- **時序關卡不分路徑**：單位中的手寫組語函式與時序敏感函式（`records/functions/<函式>.md`）沒有「當初的證據」可以沿用，
  因為計數等於原版這件事在改寫前沒有驗過。所以即使走快速通道，第 2 項第 5 點也要跑：`tests/timing/` 要有追蹤它的計數
  規格（沒有就由判斷者寫），而且這次的建置對原版的計數通過。原版沒有呼叫者、或試過仍到不了的函式列進「只做靜態 review」
  清單。送件時工具會檢查：單位改寫的函式（靜態 review 對照紀錄有改動的）中，手寫組語或時序敏感而既沒有計數規格追蹤、
  也不在這次送件的「只做靜態 review」清單上的，拒絕收件。單位改寫的函式在 src/ 有英文檢查的待處理段落時同樣拒絕
  （Ghidra 那一邊由第 4b 項的 `finish` 檢查）。單位改寫的函式的原型與定義型別不同（含 `/* enum X */`），或把 enum 標在
  與 src/ 別處不同的寬度上時也拒絕（`ghidra_align.py --src-only`；規則見 `src_conventions.md`「列舉、旗標與常數」；同一個檢查也拒絕帶型別前綴的名稱）：
  這種宣告在 Ghidra 對齊不了。單位改寫的函式沒有自己的標頭（以函式名稱開頭的註解；幾個函式共用一段註解時每個都沒有）
  或標頭不只一份時同樣拒絕：plate 就是那一份標頭。只是連帶受影響、屬於別的單位的函式不在此列：已有計數規格的
  照第 2 項第 5 點重跑，還沒改寫的由它自己的單位負責。
- **完整路徑**：機器碼有任何不同（結束碼 1），或這個 commit 是行為修正。一律跑第 2 項全部；判斷者不能憑閱讀差異（例如
  只是暫存器配置或指令順序不同）認定無害而跳過。比對無法判斷（結束碼 2）時修好輸入再比，不能當成相同。
- 改寫風格不因快速通道受限，可讀性優先。

關卡都通過、全部 commit 之後送件。行為修正加 `--behavior-fix`；「只做靜態 review」的函式每個給一次 `--static-only`，理由
`case` 是案例集沒有走到、`nocaller` 是原版沒有呼叫者；第 2 層留給函式自己的單位的計算類函式每個給一次
`--layer2-pending`（第 2 項第 4 點「待補第 2 層」）：

```
python tools/rewrite_run/merge_queue.py submit --unit <U> [--behavior-fix] [--static-only <函式>=case|nocaller]...
                                               [--layer2-pending <函式>=<要換成替身的 callee>]...
```

#### 2. 完整路徑的關卡

在自己的 worktree 依序全過：

1. **組語逐條比對**：建置本身就跑（見本節開頭）。要對某個建置單獨執行時：

   ```
   python tools/asm_align/asm_align.py --exe <EXE> --map <它的 wlink map>
   ```

   正式建置的 EXE 與 map 是 `workspace/fd2_build/exe/out/FD2.EXE` 與 `fd2.map`。結束碼 0 才算通過；判斷者紀錄的格式見
   `tests/asm_align/_index.md`。

   以 C 寫的函式改動後，另外查條件跳躍的號性。先建置，再執行：

   ```
   python tools/compiler_id/signedness.py <改到的函式> ...
   ```

   它列出與原版只差在有號或無號條件跳躍的地方，運算元大於等於 0x80000000 時兩邊的行為不同，所以列出的每一處都要依原版的
   asm 判斷並修正。結束碼不表示有沒有差異，要看輸出：沒有差異時不列出任何函式，只印總數。

2. **第 1 層（靜態 review）**：每個受影響函式的 `rebuild_info/records/review/<函式>.md` 依改動後的 src/ 更新，每段的檢查項目
   與格式見 `records/_index.md`「review/<函式>.md：靜態 review 對照紀錄」；確認 fixup 指向的符號時可反組譯 `.obj`
   （`build_test/workflow.md`）。寫完點名，末行 `failures 0`（`--complete` 要求每個遊戲函式都有三種紀錄，沒有 src/ 定義的共用尾段也要有；`--overlap` 容許詞彙設計後與直接位址封閉事實重疊的紀錄，
   `--transcribed` 要求每筆 `named_const` 都是轉錄後的 src/ 寫法）。快速通道也要點名通過。點名讀的是執行中的 Ghidra，
   而 Ghidra 只有一份：主線經詞彙補充請求改了名、這個 worktree 還沒接上時，點名會依改名紀錄把收集到的名稱換回這個
   checkout 的寫法再比對（`tools/rewrite_run/problems.md`「改名紀錄」），不必為了點名先接上主線。

   ```
   python tools/rollcall/rollcall.py --complete classify,functions,review --overlap --transcribed
   ```

   改寫改了常數或欄位在 src/ 的寫法時，逐筆歸類紀錄的 `target` 與認領它的資料物件紀錄的 `## 紀錄對應` 要改成同一個
   寫法；把一筆紀錄的類別改成詞彙類別（`named_const`、`struct_field` 等）時，在所屬的資料物件紀錄的 `## 紀錄對應` 加一列
   認領它（下面的 `transcribe.py --settled` 會檢查）；同一份資料物件紀錄的內文（「## 設計」「## 型別、長度、邊界與依據」等節）陳述這個函式在那個位址的舊寫法或其
   理由的每一處（以位址與常數名稱在紀錄中搜尋）也改成現在成立的結論，「## 套用」「## 交出的事項」「## 後續事項」是
   當時的交辦事項，不改；內文這一項沒有工具檢查，由改寫者逐處讀過。紀錄文字中反引號內的識別字必須是 src/ 或 Ghidra
   現有的名稱（`records/_index.md`）。改寫改了函式的參數或回傳
   型別（寬度、有無號、指標型別、enum 註解）時，資料物件紀錄中陳述它的型別或引用它原型的每一處（以函式名稱與被改的
   參數名稱在 `rebuild_info/records/data/` 搜尋）要改成與 src/ 一致的結論並附 asm 位址；這一項沒有工具檢查，由改寫者
   逐處讀過。下面兩個檢查結束碼 0 才算
   通過，快速通道也要跑；第一個讀的是 HEAD 的紀錄，所以在紀錄 commit 之後執行。

   ```
   python tools/data_design/transcribe.py --complete --settled
   python tools/data_design/renames.py
   ```

3. **第 3 層（整局差分）**：

   ```
   python tools/wgd/cases.py select --changes <compare.json> --run
   ```

   - 挑案例只看「案例有沒有進入這個函式」（`tests/wgd/blocks/` 的區塊涵蓋名單，不看指紋），挑出進入全部受影響函式、
     長度總和最短的案例集合。重建版那一邊跑這次 src/ 的區塊涵蓋率版，原版取共用快取；每個判定的檢查點都一致才通過
     （只在一邊穩定的檢查點不判定），結束碼 0。`<compare.json>` 的新建置必須就是這次 src/ 的建置（以 EXE 的 sha256
     檢查），比對之後又改了 src/ 就要重新建置與比對。
   - 執行到了牆鐘時限而中止（`timeout`）時結束碼也是 1，沒走到的檢查點是 `missing`。這只表示沒有跑完，看不出行為是否
     不同，關卡也還沒有通過：先在沒有其他負載時單獨重跑那個案例（`tools/wgd/cases.md`「run」）。
   - 工具逐函式回報改變的區塊有沒有被執行到（`all`、`partial`、`not entered`，也寫在
     `workspace/wgd/changed_blocks.json`），看的是這次執行的位元圖，不是名單。有改變的區塊沒有被任何選中的案例執行到，
     該函式列進「只做靜態 review」清單，理由寫「案例集沒有走到」（送件的 `<函式>=case`）；原版沒有呼叫者的函式只做
     第 1 層，理由寫「原版沒有呼叫者」（`<函式>=nocaller`），兩種理由分開標示。不另補排程或模擬。
   - 行為修正的 commit 除了最短集合，對每個被修正的函式另跑進入它的案例中最短的 12 個（不到 12 個就全部）；進入它的
     全部案例由下一個里程碑的完整案例集負責（第 5 項），只在其餘案例才顯現的錯誤在那裡被抓到，再依「發現差異時」
     追到造成它的單位：

     ```
     python tools/wgd/cases.py select --changes <compare.json> --fixed <被修正的函式> ... --run
     ```

   - 不一致而要看原版的快照時，以 `python tools/wgd/cases.py run <案例> --both` 重跑那個案例（原版也跑，保留快照）。
     原版結果快取的內容、指紋與失效規則見 `tools/wgd/cases.md`「原版結果快取」。
   - 沒有區塊涵蓋名單的案例不會被挑選，名稱會印出；名單只由合併佇列與里程碑寫入（第 4、5 項）。

4. **第 2 層（函式級模擬差分）**：函式層級判斷（`records/functions/<函式>.md`）的「計算類函式」為「是」的受影響函式，即使
   已被整局差分執行過也要跑。規格是判斷者寫的 `rebuild_info/records/emulation/<函式>.md`。重建版快照每個函式在自己的
   worktree、用這次的建置重拍，只拍規格用到的章，不在函式之間共用；原版快照與原版輸出取共用快取。

   受影響的計算類函式不論屬於哪個單位都要跑，包括只是連帶受影響（callee 的原型或資料區位移改變）、自己的單位還沒
   改寫的函式：這一層證明的是這次建置中它的行為仍與原版相同。它還沒有 `records/emulation/<函式>.md` 時，由這個單位的
   判斷者依 asm 寫出來，與這次的改動一起 commit；`tests/emu/` 的規格是 `tools/emu/` 的驗收輸入，不當成關卡的規格，
   可以拿來當起點，輸入範圍仍要依 asm 核對。那個函式自己的單位改寫時沿用已有的規格，依改寫後的 src/ 與 asm 核對輸入
   範圍，不足就補。

   **待補第 2 層**：上一段有一種例外。連帶受影響、屬於別的單位、還沒有規格的計算類函式是過場類時，這個單位不替它寫
   規格、也不跑它的第 2 層，以第 1 層加第 3 層送件，送件時以 `--layer2-pending <函式>=<callee>` 登記。過場類的判準是
   模擬它要靠替身（`tools/emu/spec.md`「替身」）：受測函式會呼叫到讀檔、配置大到要向 DOS 擴充堆積的記憶體、
   等 BIOS tick、寫 VGA 埠或播音效的 callee，不換成替身就跑不到返回；`<callee>` 寫其中一個要換成替身的 callee，判斷者讀 asm 確認它在受測函式的呼叫
   位址，記在這個單位為該函式更新的靜態 review 對照紀錄。不需要替身就跑得動的計算類函式不適用，照上一段當下寫規格。
   登記的函式由合併佇列寫進 `rebuild_info/records/emulation/layer2_pending.tsv`（`func stub unit`）；規格由函式自己的
   單位改寫時寫出並跑過第 2 層（單位自己的函式不能登記），主線有了它的 `records/emulation/<函式>.md` 之後，合併佇列
   在下一次合併把它從清單移除。改寫流程結案時清單必須是空的（`problems.py check`）。

   送件工具在機器碼比對之後檢查：受影響的計算類函式每一個都要有 `records/emulation/<函式>.md`、或以 `--layer2-pending`
   登記、或以 `--static-only <函式>=nocaller` 列出（原版到不了，沒有可比的執行），否則拒絕收件；登記了而這次建置
   沒有影響到的函式也拒絕。

   **第 2 層不分路徑**：單位改寫的計算類函式（靜態 review 對照紀錄有改動的）即使機器碼比對全部相同、走快速通道，也要
   有 `records/emulation/<函式>.md` 並以這次的建置跑過第 2 層：它與原版一致這件事在改寫前沒有以第 2 層驗過，沒有
   「當初的證據」可以沿用，「待補第 2 層」清單上的函式也是在這時補上。送件工具在建置之前檢查，條件同上一段。

   以有號值接收的參數（asm 對它做有號除法、算術右移或有號比較），呼叫者可能傳入負值時，規格的 `arg` 要同時列出正值與
   負值（負值寫成 uint32，例如 `arg 0-1023,0xFFFFFC01-0xFFFFFFFF`）；只有靜態 review 不能代替這一層。

   ```
   python tools/emu/emu.py snap --chapters <規格用到的章>
   python tools/emu/emu.py run <函式> --spec rebuild_info/records/emulation/<函式>.md
   ```

5. **時序**（手寫組語函式與時序敏感函式），快照規則同第 4 項：
   - 手寫組語函式（`records/functions/<函式>.md` 的「手寫組語函式」為「是」）：組語版以第 1 點逐條相同，並以
     `tests/timing/` 中涵蓋它的規格逐次呼叫計數，同一指紋的指令數與字串重複次數都等於原版；C 版（加 `-DFD2_PORTABLE_C`
     的建置）以 `tests/func_io/` 中涵蓋它的規格做輸入輸出差分。兩份實作任一份改動，兩份都要重跑。

     ```
     python tools/timing/timing.py snap --chapters <規格用到的章>
     python tools/timing/timing.py count tests/timing/<規格>.md --sides orig,rebuild
     python tools/func_io/func_io.py snap --sides orig,c --chapters <規格用到的章>
     python tools/func_io/func_io.py run tests/func_io/<規格>.md --sides orig,c
     ```

   - 時序敏感的一般 C 函式（「時序敏感」為「是」、「手寫組語函式」為「否」）：同樣以 `timing.py count --sides orig,rebuild`
     計數，規格由判斷者寫在 `tests/timing/`，指紋取哪些輸入附 asm 理由。判斷時用的證據是它所在的畫格迴圈：
     `python tools/timing/timing.py loops <函式>`。
   - 計時快照（30 章「待命」與「顯示移動範圍」）呼叫不到的函式，由判斷者以 `tools/state_snap/` 補拍狀態快照：規格寫在
     `tests/timing/snap/`（存檔、按鍵排程、檢查點、依 asm 寫的狀態檢查），計數規格以 `snapshot` 引用它；快照拍攝時與每次
     使用前都要通過規格中的狀態檢查，不通過的快照不能拿來計數。計算類函式的第 2 層起始狀態到不了時同樣補拍（emu 規格以
     `snapshot` 引用）。戰場兩種快照實際會進入哪些函式，以 `python tools/state_snap/reach.py` 實跑得出。

     ```
     python tools/state_snap/state_snap.py take tests/timing/snap/<規格>.md
     ```

   - 容許的計數差別只有下面三種，都要有判斷者的紀錄，工具核對後只排除紀錄上的那一條指令。第一種是與別的函式共用的結尾：原版以一條 `JMP` 進入另一個函式本體內的結尾（或不帶 `RET` 接上下一個
     函式），重建版無法這樣合併，每次呼叫差這一條 `JMP`。判斷者讀 asm 確認後在
     `tests/timing/shared_epilogue.tsv` 記一列，規格以 `epilogue <函式>` 套用；工具核對這條指令、把它排除在計數之外，
     其餘仍須完全相等（`tools/timing/exceptions.md`「與別的函式共用的結尾」）。第二種是暫存器配置造成的一條 `MOV`：同一句 C 在兩邊
     編成多一條或少一條暫存器搬移、行為相同，而判斷者依寫法對照表試過仍找不到自然的寫法重現原版時，在
     `tests/timing/register_move.tsv` 記一列（兩邊的指令與試過的寫法），規格以 `allocation <函式>` 套用
     （`tools/timing/exceptions.md`「多一條暫存器搬移」）。第三種是組語版的尾段合併：同一原始檔裡兩個組語版的結尾相同，
     編譯器把其中一個換成跳進另一個本體的 `JMP`，每次呼叫多這一條。紀錄就是第 1 點的關卡已核對的
     `tests/asm_align/flow_exceptions.tsv` 的 `tailmerge` 列，不另外記；規格以 `tailmerge <函式>` 套用
     （`tools/timing/exceptions.md`「組語版的尾段合併」）。除了這三種紀錄，其他差別都要改寫到相等。
   - 計數比的是被追蹤函式每次呼叫的總數，包含它呼叫的函式執行的指令；被呼叫的函式不一定是時序敏感函式，也不一定與原版
     逐條相同。所以通過的計數保證的是「這個指紋的總數等於原版」，不保證其中每個被呼叫的函式各自等於原版：兩個被呼叫的
     函式一個多一條、一個少一條時總數仍然相等。其中一個之後被改寫成與原版相同，另一個的差別就會顯現成計數不符。計數不符
     追到別的單位的函式（已合併或還沒改寫）時，由這個單位在自己的分支把那個函式改到指令數與原版相等：另開一個 commit，
     同時更新那個函式的靜態 review 對照紀錄，它因此也是這個單位的受影響函式，照第 2 項走。寫不到相等時照上一點的紀錄
     處理。
   - `timing.py count` 與 `func_io.py run` 的重建版各邊用的是 `snap` 放進快照目錄的建置（EXE 與 map），所以規格只用補拍
     快照、沒有章的時候也要先執行一次 `snap`，章任給一個（例如 `--chapters 1`）。
   - **整局計時**：同一個整局差分案例以固定 7800 cycles 在原版與重建版各跑一次，逐鍵比較遊戲的處理時間，列出不同的鍵。
     它不是每次改動都要過的關卡，也沒有數字門檻，用來確認計數沒有涵蓋的一般 C 函式合起來造成多少時序差異；不同的鍵
     由判斷者歸因到讀走它的等待迴圈，以及它之前指令數與原版不同的函式。那些函式要不在畫格迴圈裡，要不就是它的差別已有
     判斷：判為時序敏感的有上面三種容許紀錄之一，判為不敏感的在 `records/functions/<函式>.md` 寫明理由。一個鍵不同本身
     不代表它的處理變慢（鍵與 tick 邊界的先後只要差一條指令就會翻轉）。指令見 `tools/key_timing/_index.md`，
     輸出、判讀時要注意的事與可重現的條件見 `tools/key_timing/measurement.md`。

     ```
     python tools/key_timing/key_timing.py diff <案例> ...
     ```

   - 第 4、5 點的 `emu.py run`、`timing.py count`、`func_io.py run` 都以結束碼 0 為通過；`snap` 失敗表示快照的狀態檢查不符、
     不能拿來比對，`loops` 與 `reach.py` 只產生證據。計數、指紋與快照的規則由 `tools/timing/_index.md` 指引，輸入輸出差分的
     比對規則見 `tools/func_io/compare.md`，模擬差分的比對規則見 `tools/emu/compare.md`。

6. **自我回歸**：
   - golden 只跑進入受影響函式的場景（依 golden 函式名單挑選，見 `tools/fd2_play/usage.md`「golden 函式名單」）；一個
     場景都沒進入就不跑，也不建置 replay 版。跑的每個場景 golden 與傷害公式 oracle 都過才算通過；結果寫進這個 worktree
     的結果目錄，由合併佇列寫進名單。改動只碰 `FD2_REPLAY` 區段或 `tests/play/` 的 harness 時，正式建置的比對看不到，
     改跑全部場景（不給 `--changes`）。

     ```
     python tools/fd2_play/run_all.py --changes <compare.json> --cov
     ```

   - 單元測試整個跑或整個不跑。受影響函式與「受測函式及它們讀的表」有交集，或這個 checkout 相對於所接的主線 commit
     改了 `src/include/` 或 `tests/` 的測試建置輸入（header 的改動可能讓測試原始碼編譯不過，機器碼看不出來）時跑。
     印出 `RUN` 或 `SKIP`；結束碼 0 是通過或不必跑。

     ```
     python tools/code_emit/unit_scope.py check <compare.json> --run
     ```

   - 期望值與原版 asm 衝突時，以原版為準修改測試。
   - **golden 的定位**：見「playthrough golden」的「判定」。改寫的 commit 中 golden 不符就是失敗，修正程式，不重新凍結。
   - **重新凍結**：只有行為修正的 commit。判斷者把新畫面轉成圖片，與原版同一情境的畫面逐張對照，確認正確才重新凍結，
     與修正放在同一個 commit，對照結果寫進該 commit 的驗證紀錄交使用者過目；找不到原版同一情境的畫面可對照時不凍結，
     交使用者決定。

     ```
     python tools/fd2_play/fb2png.py --scenario <場景>
     python tools/fd2_play/compare.py --scenario <場景> --bless
     ```

7. **baseline**：worktree 不改 baseline。合併佇列合併時把 `tools/src_refine/data/baseline_hash.txt` 與 `baseline_eq.json`
   改成合併後的建置（第 4 項），所以 worktree 中的 `hash_check.py`、`eqcheck.py` 比的就是它所接的主線 commit 的建置。

#### 3. 合併前（合併佇列，一次通過一個）

```
python tools/rewrite_run/merge_queue.py merge --unit <U>
```

- 主線在送件後沒有前進就直接合併。前進了就把分支接上主線最新的 commit（rebase），只重跑建置（含組語逐條比對）與機器碼
  比對，並以機器碼比對求出主線在這段期間改了哪些函式（比較送件時所接的主線建置與最新的主線建置）。
- 與本單位的受影響函式沒有交集，而且兩邊沒有動到同一個資料區段、header 或資料物件紀錄，就不重跑執行期測試，直接合併
  （`outcome merged`）。
- 有交集時回報 `rerun`；接上後的受影響函式多出先前沒有的函式時回報 `full_path`（同時有交集會一併列出）。兩者都把已接上
  主線的分支交回改寫者：改寫者在自己的 worktree 重跑第 2 項的 3～6 點，多出的函式走完整路徑，再加 `--gates-rerun` 送件
  （其餘選項照第 1 項）。

  ```
  python tools/rewrite_run/merge_queue.py submit --unit <U> --gates-rerun
  ```

- `conflict`（rebase 有衝突而取消，分支維持 rebase 之前的樣子）與 `build`（接上後建置或比對失敗）也交回改寫者，處理後再送件。

#### 4. 合併後（合併佇列內，完成後才放下一個）

`merge_queue.py merge` 回報 `merged` 時已做完：快轉主線；worktree 跑出的區塊涵蓋結果寫進 `tests/wgd/blocks/`，跑過 golden
的結果寫進 `tests/play/functions/`，「只做靜態 review」的函式與理由寫進 `rebuild_info/records/review/static_only.tsv`；建置
與 baseline 不同時把 baseline 改成合併後的建置；以 `Rewrite-Unit: <U>` trailer commit；主線建置存進共用快取，舊的依規則
清掉。worktree 自己不 commit 名單與 baseline。沒有資格寫名單的執行（含失敗）不留結果，主線原有的名單保留。合併佇列到這裡
就放下一個，不等 Ghidra。

#### 4b. Ghidra 對齊佇列（與合併佇列分開，一次一個單位，依合併順序）

在主工作目錄、單位合併之後，Ghidra 開著 FD2.LE：

```
python tools/rewrite_run/ghidra_sync.py apply --unit <U> --members <成員,...>
python tools/rewrite_run/ghidra_sync.py finish --unit <U> --members <成員,...> --n <n> --total <N> --summary <一行摘要>
python tools/rewrite_run/merge_queue.py worktree remove --unit <U>
```

- `apply` 依 src/ 寫入簽章（回傳型別、參數的數量、名稱與型別）、呼叫慣例與 plate。印出的 `LEFT` 成員與歸給改寫者的差異，
  以及區域變數名稱、漏建的 register 參數、flow override 的去留，由改寫者處理。之後依 CLAUDE.md 檢查 error bookmark 與
  `rebuild_info/equivalence/watcom_abi.md` 的呼叫慣例。
- 成員的簽章改變會連帶改變呼叫者的反編譯結果：`apply` 記下改動前沒有任何對齊差異的呼叫者，`finish` 對它們再比一次，
  有差異就由對齊的改寫者一併處理。
- `apply` 列成 `GLOBAL` 的是這次合併改了宣告、Ghidra 還沒跟上的型別或全域，由改寫者手動改，還有剩時 `finish` 會拒絕；列成
  `REQUEST` 的是請求紀錄留給這次對齊做的步驟。各種輸出的處理見 [佇列說明「apply」](../tools/rewrite_run/queues.md#apply)。
- `apply` 列成 `REMINDER` 的是成員的殘留提醒（誤建的參考、未知的清除量等）：沒有工具檢查，改寫者逐則查 Ghidra 的現況並處理。
- 合併時連帶改到標頭或簽章、而單位已經對齊的函式，由 `apply` 列成 `CARRIED` 一併寫入；`finish` 時還有這種函式就拒絕，再執行一次
  `apply`。
- `finish` 先要求 `ghidra_align.py --only` 與英文檢查（`english_check.py --only`）都零差異，再匯出快照並檢查其中有沒有
  error bookmark；都通過才存檔，把快照放進 `ghidra_snapshot/` 並 commit（`Ghidra-Unit: <U>` trailer）。一個單位做完才換
  下一個。
- 對齊不改 src/、tests/ 或其他會進建置的檔：合併佇列同時在主工作目錄建置，src/ 的改動一律經改寫者的 worktree 與
  合併佇列。src/ 本身要改才對得齊時，那是送件該擋下的缺口：依第 6 項回報並失敗，不在主工作目錄改。
- 一個單位要兩條佇列都通過才算完成。

#### 5. 里程碑

開始派工前、每合併滿 100 個單位、全部單位完成時各跑一次（單位見 `tools/rewrite_run/_index.md`）。workflow 到這裡停止派工，
等進行中的單位送件、兩條佇列清空後，由一個 agent 在主線 checkout 依序執行：

```
python tools/wgd/cases.py run --all --cov
python tools/wgd/cases.py merge-lists
python tools/rewrite_run/static_only.py check
python tools/wgd/cases.py run --all
python tools/fd2_play/run_all.py --cov --build
python tools/fd2_play/golden_cov.py merge
python tools/code_emit/build_test.py
```

- 區塊涵蓋名單整份重新產生：區塊涵蓋率版跑全部案例（原版取共用快取，沒有或已失效的由工具產生並存入），每個一致的案例
  的結果以 `merge-lists` 寫進 `tests/wgd/blocks/`，commit。有案例不一致或失敗時結束碼 1，依「發現差異時」處理。
- 名單重新產生後以 `static_only.py check` 核對「只做靜態 review」清單，結束碼 0 才算對齊；列出的函式怎麼處理見
  `tools/rewrite_run/queues.md`「「只做靜態 review」清單的核對」。
- 完整案例集用正式建置（不是區塊涵蓋率版）只跑重建版，原版取共用快取，結束碼 0 才通過：區塊涵蓋率版的 `_BSS` 位移或
  一兩個 tick 的時間差才會顯現的錯誤，只有這裡抓得到。
- golden 與單元測試整套跑：`run_all.py` 每個場景都 PASS，`build_test.py` 印出的 JSON 中 `gate_pass` 為 true、`tests_failed` 為 0。golden 函式名單整份重新產生：
  `run_all.py --cov` 跑完全部場景後以 `golden_cov.py merge` 寫入，commit `tests/play/functions/`。
- 不通過就依「發現差異時」處理，通過才繼續派工。

#### 6. 流程問題與重看

改寫流程進行中發現流程、工具、工作包、關卡文件或先前紀錄的問題時（指令與格式見 `tools/rewrite_run/problems.md`「problems.py」）：

- 發現的 agent 以 `problems.py report` 記下並在回傳中說明；問題擋住工作時回報失敗，不繞過、不改做較少的事。workflow
  在有 agent 回報可能影響其他單位的問題、或有單位被放棄時停止派工，進行中與已送件的單位照常做完。
- 知識庫（`chapters/`、`resource_info/`、`program_info/`、`assets/` 與產生它們的工具）中過時或與 asm 不符的說法不算
  流程問題，不因此停下。發現的 agent 以 `problems.py report --scope kb` 記下，編排者在每次執行結束時以
  `problems.py kb` 彙整成待修正清單。句子說的正是 agent 這次處理的函式、而且已有 asm 依據時，可以在它自己的
  commit 中改正。
- 處理的人確認問題成立後記進問題帳本（`add`），從根本修正、補測試、commit，再記下修正的 commit（`fix`）。
- 以 `problems.py affected --fix <commit>` 列出每個已合併單位當時所接的主線 commit 與走的路徑，判斷者依問題的內容逐一
  決定哪些單位可能受影響（不能以「在修正之前合併」整批套用，也不能整批排除），以 `revisit` 要求重看。
- 被要求重看的單位回到未完成，重跑 `plan.py` 後由 workflow 派工：改寫者依工作包列出的問題重看，要改就照第 1～4b 項
  重新走一次；確認不需要改動時記下依據（`verified`）。
- 改寫流程結案時 `python tools/rewrite_run/problems.py check` 結束碼 0：帳本沒有未修正的問題，沒有單位還待重看，「待補第 2 層」清單（第 2 項第 4 點）也是空的。

#### 7. 共用的限制

- 所有 worktree 合起來同時最多 4 個 DOSBox-X，建置也算在內（`tools/dosbox_slots/`；目前的上限與占用：
  `python tools/dosbox_slots/dosbox_slots.py status`）。
- Ghidra 只有一份，而且一次只跑一支腳本。送腳本的工具（建置的組語逐條比對、機器碼比對、點名、模擬差分、計數、
  輸入輸出差分、Ghidra 對齊比對、英文檢查）都先在 `tools/ghidra_slot/` 排隊再送出：別的 worktree 的長時間模擬只會讓
  這些步驟等待，不會讓它們逾時失敗。例外是前一個工具逾時或被中止：它的腳本還在 Ghidra 中執行，下一個工具等它的時間會算進
  自己的逾時（`tools/ghidra_slot/usage.md`「規則」）。目前有沒有人占用：`python tools/ghidra_slot/ghidra_slot.py status`。
- 原版結果在共用快取中缺少或過期時，由工具自動重新產生；產生時同時不超過 4 個（名額上限大於 4 時工具拒絕產生）、沒有其他
  重負載（工具查不出，由執行的人負責）。

### 改到 AIL 程式庫或連結的排列

重建 `libs/ailv3/ailv3.lib`、改動 wlink 的指示檔（`build_fd2.py` 的 `gen_lnk`）、增減目的檔，或改變了程式庫模組取用的次序時，除了上面的關卡
另跑：

```
python tools/ail_extract/verify_lib.py
python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map
```

兩個都要結束碼 0。前者以程式庫本身對照原版，後者以連結後的執行檔對照原版：每個函式、資料與參照，以及程式庫的每一個
`VMM_lock_range`、`VMM_lock`、`VMM_unlock_range`、`VMM_unlock` 呼叫的範圍（起點、終點、長度、範圍內依序的每個函式與資料、對齊填充）。
下列任一項都會以結束碼 1 結束：

- 上述的比對有任何差異。
- 有既不在程式庫的比對之列、也不屬於 `DLLLOAD.C` 與遊戲的呼叫。
- 整支執行檔對這四個函式的引用數與原版不同。

先讓這兩個歸零，再跑整局差分等長的測試。中間檔怎麼產生見 `tools/ail_extract/_index.md`，鎖定的內容見
[AIL 清單「鎖定的記憶體」](ail/inventory.md#鎖定的記憶體)。改到程式庫時另跑 `run_test.py` 與 `sound_run.py`（同資料夾）：整局差分沒有音效卡，走不到音效的初始化與中斷。

### 不經合併佇列的改動

直接在主線 checkout 改 src/、不屬於改寫單位的工作照樣過第 1、2 項（`base` 是 HEAD 的建置），不送件、不合併，也不寫
區塊涵蓋名單與 golden 函式名單（案例與場景進入哪些函式不因忠於原版的改動而變，名單由里程碑整份更新；唯一的例外函式見 `tools/wgd/cases.md`「區塊涵蓋名單」的「過期的記錄」）。FD2.EXE 改變時，
過關後自己更新 baseline，與改動放在同一個 commit：把新 sha256 寫進 `tools/src_refine/data/baseline_hash.txt` 第一行（檔內
註明這次差異的位置與原因），再重產 `baseline_eq.json`：

```
python tools/src_refine/eqcheck.py --gen workspace/fd2_build/exe/out/FD2.EXE
```

直接改到已經對齊的函式（`python tools/rewrite_run/ghidra_sync.py done` 列出的單位的成員）的標頭註解、簽章或參數名稱時，Ghidra
要跟著改：對這些函式執行 `ghidra_sync.py apply --unit <單位> --members <成員,...>`，確認 `ghidra_align.py --only` 零差異後
存檔 FD2.LE、以 `tools/ghidra_snapshot/` 匯出快照，與 src/ 的改動放在同一個 commit。

### 發現差異時

1. 差分工具回報第一個不一致的檢查點與欄位後停下。
2. 判斷者追到造成差異的函式，讀原版 asm 判定；agent 可以自己判定，不必等使用者。
3. src/ 的錯：修正獨立成一個「行為修正」commit（送件加 `--behavior-fix`），訊息附原版 asm 位址。行為修正一律走完整路徑，
   整局差分依第 2 項第 3 點加跑進入被修正函式的案例，所有檢查點都一致才能送件，進入它的全部案例在下一個里程碑都一致才算修好；golden 依第 2 項第 6 點對照原版
   畫面後才重新凍結。
4. 不算遊戲狀態的差異：寫進附 asm 理由的例外紀錄（`rebuild_info/records/exceptions/`），隨 commit 留存。

## 各手段的分工

- `hash_check`（byte-identical）與 `eqcheck`（功能等價）在 binary 層把關：前者證明沒改到碼，後者容許
  rename 這種行為中性擾動。
- `tools/code_compare/` 的機器碼比對只比重建版自己的兩次建置，決定一次改動走快速通道或完整路徑、受影響的函式有哪些，
  不證明與原版一致。
- FD2_REPLAY 是讓遊戲程式碼可被決定論驅動與擷取的載體，本身不判對錯；有 hook 或讀 tick 的函式機器碼與正式版不同。
- 行為一致以原版為正解，由三層證明：第 1 層靜態 review、第 2 層函式級模擬差分、第 3 層整局差分；時序另以組語逐條
  比對與逐次呼叫計數驗收，並以整局計時逐鍵列出剩下的差異。
- playthrough golden 只證明與上一次凍結的重建版相同，負責整局差分不比對的畫面與 `combat_attack` 的傷害公式 oracle；
  只在行為修正對照原版畫面後重新凍結。
