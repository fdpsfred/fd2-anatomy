# 驗證手段

重建 `src/` 的正確性靠四種互補的驗證手段：兩種在 binary 層確認重建碼與 baseline 的關係，兩種在
runtime 層：playthrough golden 是重建版自己的回歸，原版 runtime 差分以原版為正解確認遊戲行為一致。本檔是這四種
手段的 KB 級說明，最後是改動 src/ 後依改動性質要過的關卡；各段指向對應工具實跑。

## eqcheck — rename 功能等價 gate

**用途**：`src_refine` Stage 2 對 symbol 改名時，證明「只改了名字、沒改到 code / data / 邏輯」。
一般 `src/` 改動用 byte-identical gate（`hash_check.py`，重建 EXE 的 sha256 必等於 baseline）；但
symbol rename 會合法擾動 binary，byte-identical 會誤判，改用 eqcheck。

**機制**：rename 有兩個 binary 可見但行為中性的效果——(1) **fixup 重排**：wlink 依 symbol 名排序
emit LE fixup record，改名讓 Fixup Record Table 的 byte 重排（multiset 不變）；(2) **COMDEF 重定位**：
未初始化全域是 Watcom COMDEF tentative，wlink 依名排序擺放，改一個名可能讓它與鄰居位移幾個 byte，
連帶改變每個指向被移動 symbol 的 fixup site 值與對應 record 的 target 欄。兩者對載入後的映像都無影響。
只搬移或重排 header 中的 extern 宣告也會造成效果 2：同一模組內未初始化全域的擺放順序跟宣告出現的
順序有關（`equivalence/rules.md`「相鄰性不變式」）。

**判定**：eqcheck 兩級通過即算功能等價——STRICT：Fixup Record Table 以外全部 byte-identical 且該表
byte multiset 相同（只發生效果 1，無 COMDEF 移動）；RELOC（STRICT 失敗時的 fallback）：把 candidate
與 baseline 的每個 fixup site 值與整個 Fixup Record Table 抹零後比殘差，殘差相同代表差異只有重定位值
＋fixup 重排（效果 1＋2）、零 code/data/邏輯改動。任何真的改到 code/data 都落在 fixup site 之外、會
破壞殘差而 FAIL。LE 表界與 fixup site 從 EXE header 即時 parse，不硬編。

**盲點**：RELOC 比對前會把 fixup site 與 Fixup Record Table 塗白，所以「換掉某個 fixup 指向的符號」
（例如修正跨符號讀取，見 `equivalence/rules.md`「跨符號讀取不變式」）會被判成 PASS[RELOC]。eqcheck PASS
只保證沒有新增的 code/data 位元組差異，不保證每個 fixup 都指向原本的符號。

**實跑**：`tools/src_refine/_index.md`（`eqcheck.py`；baseline 為 `data/baseline_eq.json`）。

## FD2_REPLAY — gated replay 建置

**用途**：把生產遊戲碼原封不動地放進一個可決定論驅動、可在檢查點擷取狀態的測試載體，供
playthrough golden 與傷害 oracle 使用。

**機制**：`build_replay.py` 以 `build_fd2.py` 為範本、ABI 旗標完全一致，唯一差別是加 `-DFD2_REPLAY`
並把 `tests/play/` 的 guest harness（`replay.c` 輸入注入 + `capture.c` 檢查點 dump）
一起編譯連結，輸出 `FD2RP.EXE`。所有 src/ 端 hook 都包在 `#ifdef FD2_REPLAY` 內（`life/main.c`、
`input/input.c`、`anim/aniend.c`、`save/save.c`），
生產版不定義此宏、hook 全不編入。

**判定**：生產 `FD2.EXE` 與未加 harness 的建置 byte-identical（已 hash 驗證），確保 replay 建置測到的
遊戲 codegen 與出貨版完全相同。replay 建置與正式建置一樣在連結後跑組語逐條比對關卡（見「改動 src/ 後的驗證關卡」）。

**實跑**：`tools/fd2_play/_index.md`（`build_replay.py`）、guest 端與 gated hook 清單見 `tests/play/_index.md`。

## playthrough golden — 決定論 playthrough 比對

**用途**：整合回歸。用腳本驅動 `FD2RP.EXE` 跑完一段遊玩流程，在邏輯檢查點擷取畫面與狀態，對凍結的
golden 逐一比對。

**機制**：`run_play.py` 把遊戲環境 + `SCRIPT.TXT` + 起始 `FD2.SAV` staging 好後於 DOSBox-X silent 啟動，
`replay.c` 把 scancode 注入 BIOS 鍵盤環驅動既有輸入路徑，`capture.c` 在檢查點 dump framebuffer
（`FBnn`）+ DAC 調色盤（`PALnn`）+ 關鍵全域狀態（`STnn`：16 個 int32 header + 每單位 0x50 byte
runtime_char）。決定論靠虛擬時鐘（replay 下 `BIOS_TICK_*` 改成每讀遞增的計數器）與「選單/對話確認鍵
看 ASCII」等機制。

**判定**：`compare.py` framebuffer 走 Hamming distance、state 走 byte-equality，比 `tests/play/golden/`；
帶 `oracle` 區塊的 scenario（如 `combat_attack`）再跑 `expect.py`，用與遊戲同一條 LFSR + 傷害公式從
擷取的攻防 runtime_char 預算傷害並斷言 hp 減少量。golden 保證擷取 byte 穩定、oracle 保證數值符合公式，
兩者皆過才 PASS。`run_all.py` 跑整個套件。

**實跑**：`tools/fd2_play/_index.md`。

## 原版 runtime 差分 — 以原版為正解回填期望值

**用途**：補足 golden「只是回歸 oracle（重建版自己跟自己比）」的缺口——用未修改的原版 `~FD2.EXE`
執行結果當正解，證明重建版忠實複刻原版行為。

**機制**：以開環按鍵驅動原版在 DOSBox-X 內跑到同一檢查點，取 DOSBox-X 全記憶體 save-state 快照。
原版在 DOS/4GW 下被重定位，無法用 link-time vaddr 直接定址；靠 DGROUP 開頭的一段唯讀 CONST
字串簽章在快照記憶體中定位 DGROUP 的本次物理基底（per-run 導出的 runtime 值，絕不硬編），再於
基底 + 各 scalar 全域的 link-time vaddr 讀值，輸出與 `capture.c` 的 `STnn` 完全相同的 16-int32 layout。

- **堆積區塊**：save-state 的 `Memory` 元件依序是固定標頭、整塊實體記憶體（頁數 × 4096）、每頁 4 byte 的
  MemHandle、0x40000 byte 的頁 handler 索引（DOSBox-X `SerializeMemory`），所以標頭長度 = 元件長度 − 後三段
  （預設 16 MB 記憶體時為 136）；堆積指標（如 `data_fd2_battle_runtime_char_array_ptr`）的值就是實體位址，
  元件內偏移 = 指標值 + 標頭長度。依此取出的地形事件表、roster、runtime_char、事件旗標四個區塊都與所載入存檔的對應位元組完全相同，
  可作為換算正確的獨立驗證。區塊集合與長度跟 replay harness 的 `DUMPMEM` 一致，兩邊可逐 byte 比對。
- **畫面**：`Vga` 元件的最後 2 MB 是顯示記憶體（DOSBox-X 預設 vmemsize），以平面交錯存放；mode 13h 下
  像素 x 位於 byte `((x & ~3) << 2) + (x & 3)`，取 64000 個即得調色盤索引畫面。原版快照是在閒置動畫中途
  拍的（地形調色盤循環、單位待機格、游標閃爍），畫面只用來確認場景，不做逐像素判定。
- **輸入時序**：開機後約 33 秒的開場片頭依模擬時間推進；有些場景中的按鍵會跳過片頭、直達標題選單，有些場景
  （如龍與老人）中的按鍵不會被讀取，片頭結束後的按鍵才會被選單讀到。所以開環按鍵的結果取決於它在模擬時間上
  落在哪個場景。不受時機影響的讀檔序列是：連按數個 Esc（跳過片頭，標題選單不理會 Esc）→ Up（游標從 START
  繞到第 3 項）→ Enter。
- **autotype 的限制**：DOSBox-X 的 `autotype` 在獨立的主機執行緒依真實時間送鍵（`-w`、`-p`、逗號停頓都是
  主機時鐘），並且不加鎖地改寫 PIC 事件串列。送鍵越多，越可能把串列弄成環：模擬執行緒在串列走訪中無限打轉
  （autosave 停止、吃滿一個核心），或只丟失鍵盤傳送事件（之後的按鍵都送不進去），與客體程式無關。按鍵在模擬
  時間上的落點也隨模擬／真實時間比漂移（cycles=max 時模擬時間落後主機，turbo 在輕負載段超前），所以 autotype
  只適合送少數按鍵，不能長串連打，也不能搭配 turbo。autosave 的間隔同樣依主機時鐘。
- **依模擬時間送鍵**：在原版之前載入一支 DOS TSR，掛 INT 1Ch，依排程在 BIOS tick 上把鍵碼字組寫進 BIOS
  鍵盤緩衝區（0040:001A／001C）。原版只透過 BIOS 讀鍵（輪詢緩衝區指標、INT 16h AH=10h 讀取），所以等同使用者
  按鍵；送鍵在模擬執行緒內、不經 8042 與 PIC 事件。搭配固定 cycles（`cycles=fixed N`），同一排程每次執行
  逐 byte 相同，turbo 與一般速度結果也相同；turbo 下模擬時間是真實時間的 2.8 倍（`fixed 50000`）到 6 倍
  （`fixed 20000`）。送鍵 TSR 與執行器在 `tools/wgd/`（`keyinj.S`、`dosrun.py`），原版的執行腳本
  `tools/fd2_diff/run_original.py` 也用它送鍵。
- **原版與重建版的對稱差分要用邏輯按鍵流**：重建版的機器碼與原版不完全相同，固定 cycles 下有些段落（如單位
  移動動畫、讀檔）慢 1～2 tick；而三個等待迴圈依等待時間抽亂數（`fd2_wait_for_input_dialog_with_blink`、
  `fd2_wait_input_with_chapter_dialog_blink`、`fd2_text_dialog_typewriter_loop`：進入時抽 1 次，之後每 2 tick
  遞減的倒數歸零才再抽），動畫結束時 `fd2_clear_keyboard_buffer`（tail := head）也會丟掉提早到的鍵。所以
  依絕對 tick 送同一串鍵，兩邊會在讀鍵時刻差 1 tick 處分歧。送鍵 TSR 改成一次一鍵：緩衝區空了才送、被讀走
  （head 前進）才換下一鍵、被丟掉（tail 拉回）就重送，每個鍵都在其後第一個輸入等待開始的 1 tick 內被讀到。
  兩個眨眼等待每讀一個鍵就返回、下次呼叫重新倒數，所以只抽入口那一次。Yes/No 確認框
  `fd2_text_dialog_typewriter_loop` 是例外：Left／Right 只改游標、方向上下被忽略，都不會結束這次呼叫，它的
  眨眼步進以全域 tick latch 計時，會跨過這些鍵累積；確認框裡連續吞掉的鍵一多，累積的 tick 數就取決於每鍵的
  處理時間，兩邊會差一次抽數（實測：賣出確認框裡連續 6 個方向鍵，重建版多抽 1 次）。所以隨機巨集裡不結束
  確認框的鍵要限制連續個數（城鎮巨集上限 2 個，之後強制 Enter）。這樣兩邊與 cycles 數、turbo、涵蓋率儀器
  都無關，第 0 章隨機巨集的每個靜置檢查點（種子與全部 runtime_char）逐 byte 一致。代價是看不到執行速度造成的
  差異（動畫長度、與音效的相對時序），要另行驗證。
- **城鎮與新遊戲路徑的檢查點**：城鎮裡唯一不抽亂數的等待是地點選單（`fd2_chapter_transition_menu` 自己的
  輸入迴圈），商店、教會、酒店的所有等待都依時間抽亂數，所以城鎮的靜置檢查點只能設在地點選單上；地點選單
  不理會 Esc，服務內任何層按 Esc 都會退出，連按足夠的 Esc 就一定回到地點選單。往戰場的路上，出戰編成畫面
  （`fd2_wait_input_with_recruitment_repaint` 只輪詢鍵盤並每 tick 重繪）也不抽亂數，「要進入戰場嗎」與戰鬥章的
  「存檔嗎」是／否對話和章節開場的對話都會抽，所以城鎮到戰場的檢查點只有地點選單、編成畫面與戰場待命。新遊戲路徑上，標題主選單直接以
  INT 16h 等鍵、不抽亂數，可當檢查點；序章全程是會抽亂數的對話，檢查點只能設在抵達戰場之後。堆積區塊在
  這些檢查點上有幾處不是遊戲狀態：事件已觸發旗標區塊在城鎮階段尚未寫入（原版引用它指標的函式中，城鎮流程
  只執行 `main`，而 `main` 只配置；每次進入戰場都先整塊寫過才讀，依例外紀錄
  `rebuild_info/records/exceptions/town-consumed-flags.md` 在地點選單與編成畫面上不比對）；開機後第一次的標題
  主選單上，名單與事件已觸發旗標兩塊都還沒被任何流程寫過（`boot-title-heap-residue.md`）；新遊戲路徑上名單
  每筆的 +0～+4 一直是 `main` 配置時的殘值，到章末才被寫回（`new-game-roster-position-bytes.md`）。
- **戰敗後的標題主選單**：`fd2_title_attract_and_main_menu` 把 runtime_char 指標換成自己的 `malloc(0xA0)`
  （0x1FA78），之後不寫入，戰場人數與回合數、play-active 旗標也保留戰敗前的值。所以 runtime_char 區塊要以
  堆積區塊的可用長度為上限讀取（Watcom CLIB3S `__MemAllocator` 寫在區塊前 4 byte 的大小欄位，兩邊連結同一個
  程式庫物件）；這 0xA0 byte 是堆積殘值，兩邊的堆積配置不同而內容不同，依例外紀錄
  `rebuild_info/records/exceptions/title-attract-runtime-char.md` 不比對。
- **靜置窗口的長度**：檢查點要在窗口內拍到幾張相同狀態的快照才判定（判定規則見 `tools/wgd/_index.md`
  「狀態與檢查點」）。DOSBox-X 的 autosave 依牆鐘最快每秒一張、turbo 下模擬時間跑得比牆鐘快數倍，所以窗口
  要夠長：200 tick 的窗口在 `fixed 20000` turbo 下大多只拍到一張或一張都沒拍到，500 tick 通常有數張。
- **同時執行數**：完整案例集的原版在同時 4 個、沒有其他負載時，3533 個檢查點有 3530 個判定得出（另 3 個整個
  窗口狀態都在變）；同時 8 個時每個執行的牆鐘約慢 4 倍、2 個案例超過牆鐘上限，543 個檢查點一張快照都沒拍到、
  320 個判定不了，判定得出的 2670 個狀態全部與同時 4 個那一輪相同。所以原版的結果要在同時不超過 4 個、沒有
  其他重負載時產生；取樣不足時規則寧可判定不了，不會判成穩定在別的狀態。
- **兩邊快照的讀法**：重建版沒有獨立的 FAR_DATA（亂數種子在 DGROUP 內），CONST 字串排列也與原版不同，
  原版的 DGROUP 錨點不能用。整局差分對兩邊用同一種讀法：以跑的那支 EXE 的每個 LE 物件初始內容取多組
  64 byte 簽章，在 RAM 中投票定出物件位置（被改寫或含 fixup 的段落自然落選）；符號位置原版依
  `src/include/` 各 header 中全域宣告的位址註解、重建版依它自己的 wlink map。函式層級的涵蓋率由正式建置加 `-ep`、`-DFD2_PORTABLE_C`（手寫組語函式改用可攜 C 版）與 `tools/fd2_diff/make_pro_obj.py` 的 `fd2cov.obj` 量測；基本區塊層級由區塊涵蓋率版
  （`tools/wgd/blockcov.py`：正式建置不加旗標，多連結一個在 `main` 之前把每個區塊開頭換成 `INT 3` 的 .obj）量測。
  兩者的位元圖都在執行中的映像裡，任一張快照都能讀出到當時為止進入過的函式或執行過的區塊。

**判定**：原版擷取的狀態欄位對重建版 golden 逐欄比對；相符即證明該段流程的重建與原版行為一致（如
`ch01_intro` 的開場狀態 14 欄全符）。symbol vaddr 從 Ghidra `list_globals` 即時取，`capture.c` 的
header 欄位順序是契約。

**實跑**：整局差分（同一存檔與排程餵兩邊、依已讀鍵數對齊檢查點、回報第一個不一致的檢查點與欄位、快照保存
規則、戰場案例、涵蓋率與依涵蓋名單挑出最短的案例集合）見 `tools/wgd/_index.md`。比對的欄位涵蓋重建版
golden 狀態檔（`tests/play/capture.c`）的全部狀態欄位，含游標世界／畫面座標、視窗原點與 AI 三種最佳分數，
所以在狀態欄位上 golden 沒有整局差分比不到的欄位（golden 另有畫面比對與傷害公式 oracle，且跑的是自己的
場景，兩者的路徑不一定相同）；比對範圍的完整清單見 `tools/wgd/_index.md`「狀態與檢查點」。案例與涵蓋名單見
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
失敗（`build_replay.py` 相同）；Watcom 對「負的常數乘上 enum 常數」這種寫法（`-A * B`）會報 W106，寫成 `-(A * B)`
產生相同的機器碼而沒有警告。建置本身帶組語逐條比對關卡
（`tools/asm_align/`）：src/ 中寫成整個本體內嵌組語的函式，沿控制流執行的指令序列必須與原版逐條相同，編譯器造成的
版面差異必須與 `tests/asm_align/` 的判斷者紀錄完全吻合，重建版沒有堆疊探測的遊戲函式都要在名單上；不通過就是建置
失敗。`build_replay.py` 也跑同一關卡。不跑的只有程式碼本來就不是比對對象的建置：涵蓋率版（`-ep` 讓每個函式入口多一個
`CALL __PRO`）、區塊涵蓋率版（程式碼頁在執行中被寫過；它的 `_TEXT` 改由建置時與同一份 src/ 的正式建置比對，指向資料的 fixup 以所在段與段內位移比、其餘逐 byte 比）、加 `-DFD2_PORTABLE_C` 的 C 版建置與試做腳本建置的 src 複本（見 `tools/asm_align/_index.md`）。

關卡依改動性質分三級。前兩級證明改動真的只改了註解，或只改了名稱、宣告的位置與不配置儲存的宣告；不通過就表示改到了 code 或 data，要改走第三級。

| 改動性質 | 必過關卡 |
| --- | --- |
| 只改註解、排版 | `hash_check.py`：FD2.EXE 的 sha256 等於 baseline |
| 只改符號名稱、只搬移或重排 header 中的宣告，或只在 header 新增不配置儲存的宣告（typedef、struct 斷言、enum 常數、巨集、原型） | `eqcheck.py`：`PASS[STRICT]` 或 `PASS[RELOC]` |
| 改到 code 或 data（修正、改寫） | 下列 1～6 項依序全過 |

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

先列出受影響的函式：程式碼有改動的函式，以及讀寫被改動資料的函式，由改寫者依原版 asm 的引用列出。下列每一項都以
這份名單為對象。

1. **組語逐條比對**：建置本身就跑（見本節開頭），`python tools/fd2_play/build_replay.py` 也跑。要對某個建置單獨執行時：

   ```
   python tools/asm_align/asm_align.py --exe <EXE> --map <它的 wlink map>
   ```

   正式建置的 EXE 與 map 位置見 `tools/fd2_build/_index.md`。結束碼 0 才算通過；判斷者紀錄的格式見 `tests/asm_align/_index.md`。

2. **靜態 review 對照紀錄**（第 1 層）：每個受影響函式的 `rebuild_info/records/review/<函式>.md` 依改動後的 src/ 更新，
   每段的檢查項目與格式見 `records/_index.md`「review/」一節；確認 fixup 指向的符號時可用 host WDISASM 反組譯 `.obj`
   （`build_test/workflow.md`）。寫完點名，末行 `failures 0`（真實紀錄一律加這兩個選項：`--overlap` 容許詞彙設計後與
   直接位址封閉事實重疊的紀錄，`--transcribed` 要求每筆 `named_const` 都是轉錄後的 src/ 寫法）：

   ```
   python tools/rollcall/rollcall.py --overlap --transcribed
   ```

3. **既有回歸測試**：

   ```
   python tools/code_emit/build_test.py
   python tools/fd2_play/build_replay.py
   python tools/fd2_play/run_all.py
   ```

   `build_test.py` 末行 `0 failed`；`run_all.py` 每個 scenario 都 PASS。重建版自己的 playthrough golden 只證明「和自己以前
   一樣」：改動讓 golden 不符時，要等第 4、5 項的差分都通過，才以 `python tools/fd2_play/compare.py --scenario <名稱> --bless`
   重新凍結，並與造成變化的修正放在同一個 commit；差分沒通過就不凍結。

4. **第 2、3 層**：
   - 第 3 層（整局差分）：挑出能涵蓋全部受影響函式、長度總和最短的案例集合並執行，每個案例的每個檢查點兩邊都一致
     才通過（只在一邊穩定的檢查點不判定），結束碼 0。輸出的 `entered by no case` 一行列出沒有任何案例進入的函式。

     ```
     python tools/wgd/cases.py select <函式> ... --run
     ```

     只有寫了區塊涵蓋名單（`tests/wgd/blocks/`）的案例會被考慮，沒有名單的案例名稱會印出；名單由 `cases.py run --all --cov`
     寫出。完整案例集（`python tools/wgd/cases.py run --all`）只在里程碑跑。原版那一邊取共用快取中只產生一次的結果，
     只跑重建版；快取沒有或失效的案例才跑原版並存入，這時 DOSBox-X 名額上限必須不超過 4。不一致而要看原版的快照時，
     以 `--both` 重跑那個案例。保存的內容、指紋與失效規則見 `tools/wgd/_index.md`「原版結果快取」。
   - 第 2 層（函式級模擬差分）：函式層級判斷（`records/functions/<函式>.md`）的「計算類函式」為「是」的函式，即使已被
     整局差分執行過也要跑。規格是判斷者寫的 `rebuild_info/records/emulation/<函式>.md`；快照只對拍攝時的重建版有效，
     建置換了 EXE 就要重拍。

     ```
     python tools/emu/emu.py snap
     python tools/emu/emu.py run <函式> --spec rebuild_info/records/emulation/<函式>.md
     ```

   - 案例集沒有走到、也不是計算類函式的函式，只做第 1 層，不另補排程或模擬；這些函式列進「只做靜態 review」清單，
     理由寫「案例集沒有走到」，交使用者過目。

5. **時序**：
   - 手寫組語函式（`records/functions/<函式>.md` 的「手寫組語函式」為「是」）：組語版以第 1 項逐條相同，並以
     `tests/timing/` 中涵蓋它的規格逐次呼叫計數，同一指紋的指令數與字串重複次數都等於原版。C 版（加 `FD2_PORTABLE_C`
     建置）以 `tests/func_io/` 中涵蓋它的規格做輸入輸出差分。兩份實作任一份改動，兩份都要重跑。

     ```
     python tools/timing/timing.py snap
     python tools/timing/timing.py count tests/timing/<規格>.md --sides orig,rebuild
     python tools/func_io/func_io.py snap --sides orig,c --chapters <規格用到的章>
     python tools/func_io/func_io.py run tests/func_io/<規格>.md --sides orig,c
     ```

   - 時序敏感的一般 C 函式（「時序敏感」為「是」、「手寫組語函式」為「否」）：同樣以 `timing.py count --sides orig,rebuild`
     計數，規格由判斷者寫在 `tests/timing/`，指紋取哪些輸入附 asm 理由。判斷時用的證據是它所在的畫格迴圈：
     `python tools/timing/timing.py loops <函式>`。
   - 計時快照（30 章「待命」與「顯示移動範圍」）呼叫不到的函式，由判斷者以 `tools/state_snap/` 補拍狀態快照：規格寫在
     `tests/timing/snap/`（存檔、按鍵排程、檢查點、依 asm 寫的狀態檢查），計數規格以 `snapshot` 引用它；快照拍攝時與每次
     使用前都要通過規格中的狀態檢查，不通過的快照不能拿來計數。計算類函式的第 2 層起始狀態到不了時同樣補拍
     （emu 規格以 `snapshot` 引用）。戰場兩種快照實際會進入哪些函式，以 `python tools/state_snap/reach.py` 實跑得出。

     ```
     python tools/state_snap/state_snap.py take tests/timing/snap/<規格>.md
     ```

   - 第 4、5 項的 `cases.py select --run`、`emu.py run`、`timing.py count`、`func_io.py run` 都以結束碼 0 為通過；`snap` 失敗
     表示快照的狀態檢查不符、不能拿來比對，`loops` 只產生證據。計數、指紋與快照的規則見 `tools/timing/_index.md`，輸入輸出差分的比對規則見
     `tools/func_io/_index.md`，模擬差分的比對規則見 `tools/emu/_index.md`。

6. **更新 baseline**：把新 sha256 寫進 `tools/src_refine/data/baseline_hash.txt`（檔內註明這次差異的位置與原因），再重產
   `baseline_eq.json`：

   ```
   python tools/src_refine/eqcheck.py --gen <新 FD2.EXE>
   ```

### 發現差異時

1. 差分工具回報第一個不一致的檢查點與欄位後停下。
2. 判斷者追到造成差異的函式，讀原版 asm 判定；agent 可以自己判定，不必等使用者。
3. src/ 的錯：修正獨立成一個「行為修正」commit，訊息附原版 asm 位址；修完重跑同一個案例，所有檢查點都一致才算修好。
4. 不算遊戲狀態的差異：寫進附 asm 理由的例外紀錄（`rebuild_info/records/exceptions/`），隨 commit 留存。

## 各手段的分工

- `hash_check`（byte-identical）與 `eqcheck`（功能等價）在 binary 層把關：前者證明沒改到碼，後者容許
  rename 這種行為中性擾動。
- FD2_REPLAY 是讓生產碼可被決定論驅動 + 擷取的載體，本身不判對錯，但保證被測 codegen == 出貨版。
- 行為一致以原版為正解，由三層證明：第 1 層靜態 review、第 2 層函式級模擬差分、第 3 層整局差分；時序另以組語逐條
  比對與逐次呼叫計數驗收。playthrough golden 只是重建版對自己過去結果的快速回歸，只在差分通過後重新凍結。
