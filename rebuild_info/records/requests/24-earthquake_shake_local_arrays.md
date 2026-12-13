# 24：0x52096 地震抖動參數表改成 fd2_cast_earthquake_spell_with_screen_shake 的三個區域陣列初值

## 提議寫法

刪除全域 `data_fd2_animation_earthquake_screen_shake_params_table`（0x52096，`const int32[9]`），改成 `fd2_cast_earthquake_spell_with_screen_shake`（`src/spell/spellcin.c`）中三個帶初值的區域陣列，依原版的複製順序宣告：

```c
int32 src_x_offsets[EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT] = { 0x80, 0, -0x80 };
int32 src_y_offsets[EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT] = { 0x80, 0, 0x80 };
int32 src_steps[EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT] = { 0x83, 0x80, 0x7D };
```

1. 刪除 `src/include/spell.h` 的 extern 宣告，以及 `src/table/anitab.c` 的定義與它前面的註解區塊。
2. `spell.h` 中 `enum earthquake_shake_anim` 的說明註解改成指向這三個區域陣列（例如「the three 3-entry local arrays of fd2_cast_earthquake_spell_with_screen_shake」）。
3. Ghidra 0x52096 的標籤是否改名由審核者決定。
4. `rebuild_info/records/data/object2_0005202c.md` 的設計第 5 項、全域型別表、紀錄對應，以及「交出的事項」第 1 條（原主張拆成三個 `const int32[3]` 全域）改成本結論。

區域陣列的名稱由改寫者決定，上面只是試做時用的名稱。

## 理由與 asm 位址（提出者）

- 0x2155D、0x21569、0x21575 分三次載入 ESI = 0x52096、0x520A2、0x520AE，各接 MOVSD×3，複製到框架上三個陣列。第一次複製後 ESI 已等於 0x520A2，原版仍重新載入，可見原始碼是三個物件。
- worktree 試做：以 WPP386 正式建置旗標建置，三個帶初值的區域陣列產生的指令與原版 0x21559-0x2157C 逐條相同，不需要任何全域。
- `original_compiler.md`「記憶體模型」：WPP386 把帶初值的區域陣列的初值放在模組的 `_DATA`。0x5208A 是 `fd2_open_tactical_overview_zoom` 的資料，0x52096 緊接其後；本函式是 spellcin.c 的第一個函式（0x21548）。
- 拆成三個 const 全域要新增三個名稱與不自然的複製寫法；區域初值不新增名稱就能重現原版的指令。
- 只有本函式讀取（0x2155D-0x2157C），沒有寫入。

## 相關的 key

- `rebuild_info/records/classify/fd2_cast_earthquake_spell_with_screen_shake.tsv`：M:00021562:R、M:00021563:R、M:00021564:R、M:0002156e:R、M:0002156f:R、M:00021570:R、M:0002157a:R、M:0002157b:R、M:0002157c:R 的 `target`。D:00021559:1、D:00021565:1、D:00021571:1 不變。
- `rebuild_info/records/data/object2_0005202c.md` 第 19、45、54、94、147 行（審核者補）。

## 提出者

單位 fd2_cast_earthquake_spell_with_screen_shake 的改寫者。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_cast_earthquake_spell_with_screen_shake`（0x21548-0x2185E）的全部指令，以及 0x52096 的引用與 0x5208A 起 64 byte 的內容。

- get_xrefs_to 0x52096：只有 0x2155D（DATA）與 0x21562（READ），都在本函式。0x5208A 的引用只在 `fd2_open_tactical_overview_zoom`（0x20022、0x20027），0x520BA 的引用只在 `fd2_chapter_03_end`（0x23105、0x2310A）。
- read_memory：0x52096 起 36 byte 是 `0x80, 0, 0xFFFFFF80, 0x80, 0, 0x80, 0x83, 0x80, 0x7D`，與提議的三組初值相同。

| 位址 | 內容 |
| --- | --- |
| 0x21548-0x21556 | 堆疊探測 `PUSH 0x6C`、保存 EBX、ESI、EDI、EBP，`SUB ESP,0x40` |
| 0x21559-0x21564 | `LEA EDI,[ESP+0x1C]`、`MOV ESI,0x52096`、MOVSD×3 |
| 0x21565-0x21570 | `LEA EDI,[ESP+0x28]`、`MOV ESI,0x520A2`、MOVSD×3（此時 ESI 已是 0x520A2，仍重新載入） |
| 0x21571-0x2157C | `LEA EDI,[ESP+0x10]`、`MOV ESI,0x520AE`、MOVSD×3 |
| 0x2157D | 第一個不屬於複製的指令；三次複製都在第一個呼叫（0x21586）之前 |
| 0x2167E | 推入一個參數後 `PUSH [ESP+ESI*4+0x14]`，即框架 +0x10 的陣列第 i 項：0x1F558（`fd2_blit_scaled_tile_map_view`）的第 3 個參數 |
| 0x216A4 | 推入兩個參數後 `ADD EAX,[ESP+ESI*4+0x30]`，即框架 +0x28 的陣列第 i 項：加到第 2 個參數 |
| 0x216CB | 推入三個參數後 `ADD EAX,[ESP+ESI*4+0x28]`，即框架 +0x1C 的陣列第 i 項：加到第 1 個參數 |

判斷：

- 三組資料各自只有開頭的一次整段複製，之後只以框架上的副本運作，並以變數索引 ESI 讀取副本，所以副本是真正的陣列；資料區的位址沒有被索引讀取。這是 `src_conventions.md`「唯讀資料的 `const` 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」的情形，規定寫成帶初值的區域陣列。
- 三次複製各自重新載入 ESI，而第二、三次載入的值正好等於前一次複製結束時的 ESI；若原始碼是一個 9 項的物件，編譯器會一次整段複製或沿用 ESI。所以原始碼是三個 3 項的物件，與設計第 5 項的觀察一致；區域陣列的宣告順序就是複製順序（x 位移、y 位移、步長），初值依 `original_compiler.md` 第 220 行（WPP386 把帶初值的區域陣列的初值放在 `_DATA`）依宣告順序相接。
- 三組的意義與提議的名稱相符：框架 +0x1C（0x52096 的副本）加到第 1 個參數（來源中心 x），+0x28（0x520A2）加到第 2 個參數（來源中心 y），+0x10（0x520AE）是第 3 個參數（來源步長）。陣列長度 `EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT`（`spell.h`，值 3）與迴圈上限 0x2166C `CMP ESI,0x3` 一致。第 2 項 −0x80 表示元素有號，`int32` 照舊。
- 這與第 10、11、12、22 則是同一種做法，比 object2_0005202c「交出的事項」第 1 條主張的三個 `const int32[3]` 全域更貼近規則，也不需要新增全域名稱。全域是重建時為放資料而造的，改寫後沒有引用，不保留。
- **Ghidra 標籤保留現名與型別**：比照第 12、22 則，原版的區域陣列初值在資料區確實佔有位置，標籤 `data_fd2_animation_earthquake_screen_shake_params_table` 留作這 36 byte 的錨點，資料物件紀錄的處置改寫「對應」。plate 已寫明這是三組各 3 項、分三次複製到堆疊，與本結論沒有牴觸。審核者沒有改 Ghidra，快照不變；沒有識別字改名（`rename.py` 沒有執行）。
- 提出者所說的試做建置結果（指令逐條相同）是單位本身的改寫內容，審核者沒有重做；由單位自己的完整路徑關卡把關。

**通過。**

## 套用的分工

改到 code 與 data（刪除 anitab.c 的 36 byte 全域、改變本函式的機器碼與 spellcin 模組的 `_DATA`），依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式還讀這個全域，先在主線刪除 extern 會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、資料物件紀錄與 Ghidra。

由單位 fd2_cast_earthquake_spell_with_screen_shake 的改寫者在 worktree 放進同一個改寫 commit 的：

1. `src/spell/spellcin.c`：三個帶初值的區域陣列（依 x 位移、y 位移、步長的順序宣告），刪掉 `shake_params` 與對全域的引用；檔頭與函式標頭註解中「Shake params live in data_fd2_animation_earthquake_screen_shake_params_table (int[9] @ 0x52096) …」改成說明三個區域陣列的初值在 0x52096、0x520A2、0x520AE。
2. `src/include/spell.h`：刪除 extern 宣告；`enum earthquake_shake_anim` 的說明註解改成指向本函式的三個區域陣列。
3. `src/table/anitab.c`：刪除定義與前面的區塊註解，原位置留一段簡短註解，說明這 36 byte 是 `fd2_cast_earthquake_spell_with_screen_shake` 三個區域陣列的初值（與第 22 則同一種做法）。
4. `rebuild_info/records/classify/fd2_cast_earthquake_spell_with_screen_shake.tsv`：M:00021562:R～M:0002157c:R 九筆的 `target` 改成「資料區 0x52096／0x520A2／0x520AE 起的第 n 項（區域陣列 `<名稱>` 第 n 項的初值）」，意義說明照舊；note 中「表起點」「表 +0xC」之類說法改成各組自己的起點。
5. `rebuild_info/records/data/object2_0005202c.md`：
   - 開頭的範圍說明：25 個 src/ 的全域改成 24 個，區域陣列的初值由三張改成四張（加上本函式的三個區域陣列，佔 0x52096～0x520B9）。
   - 設計第 5 項：改成「地震表是本函式三個帶初值的區域陣列的初值（請求第 24 則）」，三組的意義照舊；刪去「維持一個 `int32[9]`」與「超出本階段範圍」的說法。
   - 第 45 行：改成與 `hop_rows` 等相同的寫法（「`fd2_cast_earthquake_spell_with_screen_shake` 的三個區域陣列 … 的初值（0x52096，3 × `int32[3]`，src/ 沒有對應的全域）」）。
   - 第 54 行：從全域型別表移除。
   - 第 94 行（交出的事項第 1 條）：刪除，或改寫成已由請求第 24 則處理。
   - 第 147 行：處置改「對應」，src/ 寫法欄寫三個區域陣列的初值；第 211～219 行 `ref:` 列不動。
   - 本紀錄的「## 紀錄對應」沒有本函式的 key，不用改。
6. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`rebuild_info/records/data/rest_spell_spellcin.md` 第 106 行是當時套用 `spell.h` 的紀錄原文；`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，與第 11、12、22 則相同不改。知識庫沒有引用這個全域名。

## 意義被推翻而受影響的函式

無。三組參數的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列；本函式是唯一的使用者，就是提出者的單位。
