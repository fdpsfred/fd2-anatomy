# 城鎮到戰場流程的差分試做

Type: prototype
Status: resolved
Blocked by: 04

## Question

城鎮選單 → 出口 → 出戰編成 → 章節開場劇情 → 戰場這段流程，能否在原版與重建版之間做差分？重建版這段已能用
`tools/fd2_play/gen_battle_saves.py` 從 `tests/saves/town/` 自動走完，並留下完整按鍵序列
（`tests/saves/battle/chNN.keys.txt`，開場劇情長的章節有近百個 Enter）。原版只能用 autotype 開環送鍵。回答：

- 同一串按鍵以 autotype 餵原版，能否走到同一個戰場第 1 回合狀態？按鍵在原版的對話、淡入淡出、清鍵盤緩衝期間被吃掉或提早送出時怎麼辦（以「整局差分試做」對 autotype 同步的結論為基礎）。
- 檢查點選在哪裡（進戰場時、出戰編成後、城鎮選單內），比對哪些狀態。
- 若開環送鍵無法穩定同步，替代做法（例如原版那側改用「重建版產生的戰場存檔」逐段接續）是否足以涵蓋這段流程用到的函式。

## Comments

- 送鍵方式已由 [整局差分試做](04-whole-game-differential-prototype.md) 定案：原版與重建版都跑未修改的 `FD2.EXE`，吃同一份客體內送鍵 TSR 排程，以邏輯按鍵流送鍵（被讀走才送下一鍵、被清掉就重送），不再用 autotype；題目中「按鍵被吃掉或提早送出」的疑慮在此做法下已不存在，本票改以它為基礎試做。

## Answer

**城鎮到戰場可以做差分。** 做法沿用整局差分：兩邊跑未修改的 `FD2.EXE`，吃同一份邏輯按鍵流排程，從 `tests/saves/town/` 的城鎮存檔讀檔出發。試做了三種路徑：第 1 章（劇情章，城鎮地圖走到出口）、第 16 章（編成前要右移到指定成員）、第 22 章（戰鬥章，先取消「存檔嗎」再進編成）。三章所有戰場檢查點的種子、runtime_char、名單、地圖事件表、地圖與城鎮純量，在原版、重建版與涵蓋率版之間都逐 byte 相同。城鎮與編成畫面檢查點上唯一的差異是尚未寫入的堆積記憶體（見第 3 點）。

### 1. 排程怎麼來

- `chNN.keys.txt` 不能直接照搬。replay 是在遊戲輪詢時把鍵放進 BIOS 緩衝區，被 `fd2_clear_keyboard_buffer` 清掉的鍵也會記進 `KEYLOG`，例如城鎮淡入後的第一個鍵（所以序列裡有三次 Left）；邏輯按鍵流會重送被清掉的鍵，同一段只需要兩次 Left。
- 排程分兩段：
  - 城鎮與編成段送精確的鍵：讀城鎮欄位是 `esc×6 down enter down×slot enter`；劇情章在城鎮地圖上 Left 兩次到「出口」再 `enter`，有指定成員時再加 `enter`（回答「要進入戰場嗎」）與 `right×k`；戰鬥章是 `esc`（取消存檔提示）。
  - 開場劇情段送 `enter×K`，K 由探測決定。
- K 必須剛好：多送的 Enter 會在戰場待命時打開單位或系統選單，停在隨時間抽亂數的對話裡，就拿不到穩定的檢查點（第 1 章探測時，送完之後種子一直在變）。
- 探測：開場段改成每 150 tick 送一個 Enter，每秒拍快照，找出第一張符合 `play_active_flag == 1` 且 runtime_char 指標非 0 的快照，它的已讀鍵數就是抵達點（判斷條件與 replay 的 `at_battlefield` 相同）。兩邊探測出的抵達點完全相同：第 1 章 38、第 16 章 64、第 22 章 68，所以只需在一邊探測。探測期間每鍵等很久，對話會多抽亂數，所以探測結果只拿來定 K，不拿來比對。
- 主選單上 `up` 會從 START 繞到讀戰場存檔，`down` 是讀城鎮欄位；`play_active_flag` 在標題畫面也是 1，不能單獨拿來判斷是否已進戰場。

### 2. 檢查點

- 只設在不抽亂數的等待上：城鎮地圖的地點選擇（讀檔後）、編成畫面、戰場待命。「要進入戰場嗎」與「存檔嗎」的是／否對話會隨時間抽亂數，靜置在那裡兩邊會有不同的抽數，不能當檢查點。
- 比對內容（`proto_t2b_state.py`）：
  - 純量：章節、回合、`play_active_flag`、結束碼、種子；讀城鎮欄位時寫入的隊伍人數、金錢、地形 HUD／速度／BGM／音效旗標；戰場隊伍人數。
  - 區塊：`extract_state.heap_blocks` 的五個堆積區塊（名單 0xA00、runtime_char、地圖事件表、事件已觸發旗標、地圖）。
- 結果：
  - 第 1 章：讀檔後、抵達戰場、戰場靜置後。
  - 第 16 章：讀檔後、編成畫面、抵達戰場、戰場靜置後。
  - 第 22 章：編成畫面、抵達戰場、戰場靜置後。
  - 戰場檢查點全部欄位相同；城鎮與編成畫面檢查點除 `CONSUMED` 外全部相同。

### 3. 堆積區塊的比對範圍（判斷者依證據決定，不交給腳本過濾）

- **地圖事件表**：`fd2_load_dat_resource` 依 FDFIELD.DAT 第 `chapter*3+1` 筆資源的長度 `malloc`（`src/rsrc/rsrc.c`），各章長度 0x3A9～0x8A3 不等，0x8A3 只是存檔格式的上限。第 1 章資源長 0x493，用 0x8A3 去比時，差異的 4 個 byte 都在 0x498 之後，已在配置範圍外（推論是下一個堆積區塊的管理資料：數值像位址，兩邊配置位置不同；堆積結構沒有實際解析）。比對長度改用該章的資源長度後就完全相同。
- **事件已觸發旗標**：`main` 開機時 `malloc(0x20)`，不初始化（原版 0x53AD5 的唯一寫入者是 `main`；區塊內容在這段流程裡第一個寫入者是 `fd2_init_battle_state_for_chapter` 的 `memset`，`src/battle/btl_init.c`；讀取者都是戰場與事件函式）。從城鎮出發時區塊裡是堆積殘值，兩邊不同（內容是位址，例如 0x0019B7CC 對 0x0019D630）；進戰場後被清成 0，兩邊相同。城鎮檢查點上的這個差異不是行為差異。
- 推論出的規則：堆積區塊只能比對已配置的長度，城鎮階段尚未寫入的區塊不能當遊戲狀態。哪些區塊在哪個檢查點算遊戲狀態，正式規格要由判斷者逐一決定，腳本只列差異。

### 4. 涵蓋率與替代做法

- 涵蓋率版（`proto_build_cov.py`）跑同三份排程，進入的遊戲函式為：第 1 章 117、第 16 章 127、第 22 章 136；直接讀同三章的戰場存檔並靜置，各只有 69。
- 只有城鎮流程才會走到的函式共 78 個，包括讀城鎮欄位（`fd2_save_slot_selector_ui`）、章節初始化（`fd2_chapter_transition_with_intro`、`fd2_load_chapter_battle_data`、`fd2_init_battle_state_for_chapter`、`fd2_init_runtime_char_for_battle`、各章 `_init`）、編成（`fd2_run_recruitment_or_branch_screen`、`fd2_pin_required_char_to_party_slot1`、`fd2_reorder_party_by_selection`）與開場對話（`fd2_text_dialog_typewriter_loop`、`fd2_wait_for_input_dialog_with_blink` 等）。只有讀戰場存檔才會走到的有 4 個（`fd2_load_save_and_init_engine` 等）。
- 所以題目提的替代做法（原版那側改用重建版產生的戰場存檔接續）會漏掉整段城鎮與開場函式，不足以涵蓋；而主做法已經可行，替代做法不需要。
- 這次的排程只從城鎮地圖直接走到出口，城鎮裡的商店、旅館、轉職、復活等選單沒有走到。

### 5. 時間成本（turbo、`fixed 20000`）

正式排程：第 1 章 39 鍵約 14 秒、第 16 章 65 鍵約 28 秒、第 22 章 69 鍵約 27 秒，各加約 9 秒靜置收尾。探測（每鍵 150 tick）：第 1 章約 1 分鐘，第 16、22 章約 3～3.5 分鐘。四個 DOSBox-X 同時跑沒有互相影響。

### 未做、移交 [三層驗證的最終規格](09-verification-spec.md)

全 30 章的排程產生（含第 0 章 NEW GAME 序章路徑）、城鎮選單巨集，以及堆積區塊在各檢查點的比對範圍，已寫進該票的題目。

### 試做工具

`tools/src_ghidra_refine/`：新增 `proto_t2b_state.py`（逐欄比對靜置檢查點）；`proto_build_cov.py read` 另把每個執行進入過的函式名單寫成 `cov_funcs.txt`。排程與輸出在 `workspace/src_ghidra_refine/t2b/` 與 `stall/t2b_*`。
