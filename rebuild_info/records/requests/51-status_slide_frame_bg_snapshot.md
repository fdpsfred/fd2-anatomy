# 51：fd2_render_status_screen_slide_frame 的第 4 個參數改成 `uint32 bg_snapshot`

## 提議寫法

1. `src/include/anim.h` 第 622 行改成 `void fd2_render_status_screen_slide_frame(uint32 frame_idx, uint32 workspace, uint32 src_buffer, uint32 bg_snapshot);`（現在是 `int snapshot_b`）。
2. `src/anim/aniwalk.c` 的定義、標頭（步驟 1 與 Args）與本函式的 review 紀錄，由提出的單位在 worktree 一併改。
3. 8 個呼叫點的 `(int)data_fd2_ui_slide_bg_snapshot_buf_ptr` 改成 `(uint32)`：`src/ui_menu/status.c` 4 處、`src/spell/spellsel.c` 2 處、`src/ui_menu/promote.c` 2 處。
4. 備案：型別維持 int，只改參數名。

## 理由與 asm 位址（提出者）

- 0x1841D-0x18427：第 4 個堆疊參數（入口 ESP+0x10）只在 0x18422 讀一次，推入當 memmove（0x373C4）的來源，長度 0xFA00，目的是 workspace。它是 320x200 背景快照的位址，每個畫格開頭用來還原工作緩衝區。
- 8 個呼叫點最先推入的都是 `[0x53C5F]`，即 `data_fd2_ui_slide_bg_snapshot_buf_ptr` 的值：0x17CF2、0x17EAA、0x1B96E、0x1C0DD、0x1D09E、0x1D0E1、0x319DB、0x31B42。
- `snapshot_b` 的 `_b` 沒有意義：函式只有一份快照。`bg_snapshot` 與它傳入的全域名稱一致。
- 函式對這個值沒有有號運算或比較，另外兩個緩衝區位址參數（workspace、src_buffer）都是 uint32，int 沒有 asm 依據。
- 預期不產生指令差異（同為 32 位元、原樣推入），由單位的關卡確認。

## 相關的 key

S:00018422:R（fd2_render_status_screen_slide_frame）

## 提出者

單位 fd2_render_status_screen_slide_frame 的改寫者（第 64 張），HEAD a09ba983bf3533e31c3e3e2b3ba36c64d4482240。

## 狀態

通過（第 1～3 項，備案不採用）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動都由提出的單位在它的 worktree 做，主線不先改（理由見「套用的分工」）。沒有遊戲函式改名（`rename.py` 沒有執行）。沒有意義被推翻：這個參數在標頭、classify 與 functions 紀錄中一直是背景快照的位址，沒有要重看的單位。

## 審核結果

審核者獨立讀了 0x18409-0x184BF 的全部指令、8 個呼叫點的推入順序與 0x53C5F 的交叉參考：

- 參數位置：0x18413、0x18414 兩個 PUSH 加 0x1841D 的 PUSH 0xFA00 之後，0x18422 `PUSH dword ptr [ESP+0x1C]` 讀的是入口 ESP+0x10，也就是第 4 個參數。接著 0x18426 推入 ESI（第 2 個參數）、0x18427 呼叫 memmove，所以它是複製的來源，長度 0xFA00。函式其餘部分只再讀第 3 個參數（`[ESP+0x14]`：0x18434、0x1844B、0x18464、0x18480、0x18494），不再讀第 4 個。
- 交叉參考：呼叫點共 8 處（0x17D05、0x17EBD、0x1B981、0x1C0F0、0x1D0B1、0x1D0F4、0x319EE、0x31B55），推入順序都是 `[0x53C5F]`、`[0x53C63]`、`[0x53C5B]`、EBX，與提出者列的位址相符。
- 值的去向：只傳給 memmove，不存進任何欄位或全域。

判斷：

- 名稱 `bg_snapshot`：通過。只有一份快照，`_b` 沒有對應的東西；新名與來源全域 `data_fd2_ui_slide_bg_snapshot_buf_ptr` 同一個說法。
- 型別 `uint32`：通過。值是位址，沒有任何有號運算或比較，與同函式的 workspace、src_buffer 一致。
- 搜尋 src/、tests/ 的原始碼與 `rebuild_info/`，舊名只有原型、定義與定義中的 memmove 三處；`(int)` 轉型只有上述 8 處；tests/ 沒有呼叫這個函式的程式。
- 指令是否不變，審核者沒有試建，由單位的關卡確認。

**通過。**

## 套用的分工

只改 header 時，原型與 `aniwalk.c` 的 `int` 定義不一致，主線無法單獨成立。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra。

由單位的改寫者在 worktree 放進改寫的 commit 的：

1. `src/include/anim.h` 第 622 行的原型。
2. `src/anim/aniwalk.c`：定義的參數型別與名稱、memmove 的引數、標頭的步驟 1 與 Args。
3. 8 個呼叫點的轉型 `(int)` 改成 `(uint32)`，這幾行的其他內容不動：`src/ui_menu/status.c` 第 229、347、572、969 行，`src/spell/spellsel.c` 第 374、386 行，`src/ui_menu/promote.c` 第 701、767 行。
4. 本函式的 review 紀錄。classify 與 functions 紀錄以中性寫法描述這個參數，不必因這則請求改動。
5. 照常建置並走關卡；呼叫者所在的三個檔若出現指令差異，就不符合這則請求的前提，要回報。

由這個單位合併後的 Ghidra 對齊做的：

6. 0x18409 的簽章改成 `uint bg_snapshot`。plate 依 src/ 改寫，舊 plate 仍寫著舊函式名與 `snapshot_b`，而且把中間面板的最後位置寫成 0xDE；畫格 5 時是 5 × 0x10 + 0x5E = 0xAE（0x18499-0x184A2）。

不改的：`tools/src_refine/data/src_info.json` 中的 `snapshot_b` 是先前階段的產出紀錄。

審核者在這次的 commit 順手改正 `program_info/anim.md` 說這個函式的一句：中央面板隨畫格遞增往下滑（0x18499-0x184A2），不是上滑。
