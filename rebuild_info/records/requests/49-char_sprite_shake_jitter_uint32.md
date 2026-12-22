# 49：`data_fd2_graphics_char_sprite_shake_jitter_bit`（0x53A04）的型別改成 `uint32`

## 提議寫法

1. `src/include/gfx.h` 第 650 行改成 `extern uint32 data_fd2_graphics_char_sprite_shake_jitter_bit;`，名稱不變。
2. 連帶的改動，由提出的單位在 worktree 做：
   - `src/gfx/rndscene.c` 的定義改成 `uint32`，定義上方註解中「the three bytes after this uint8 are its always-zero high bytes」改成 4 byte 整數的說法。
   - `rebuild_info/records/data/object2_000539a0.md` 的設計第 6 項、型別一節、「全域型別」表與「紀錄對應」的 M:000128ef:R 改成現在成立的結論。
   - 刪除例外 `rebuild_info/records/exceptions/data_object2_000539a0.md`，時機由審核者指定。
3. Ghidra 對齊時 0x53A04 的資料項目由 1 byte 改成 4 byte，plate 改成 uint32 的說法。

## 理由與 asm 位址（提出者）

- 0x128EF `ADD EBX,dword ptr [0x53A04]` 以 4 byte 讀取；0x12801 `XOR byte ptr [0x53A04],0x1` 是編譯器對整數 `^= 1` 的縮寫。同類的 0x53A40 在 0x11F0F 是 byte XOR、在 0x121E6 是 dword 讀取，src/ 宣告成 `uint32`。
- 0x53A04 只有 0x12801（讀寫）與 0x128EF（讀）兩筆參考，都在本函式；0x53A05 沒有參考；下一個全域在 0x53A08，改成 4 byte 正好填滿。src/ 與 tests/ 沒有別的使用者。
- 本函式是時序敏感函式，逐次呼叫計數必須等於原版。`uint8` 時 0x128EF 對應 `MOVZX EDX,byte`／`ADD EBX,EDX` 兩條，畫麻痺角色時每次呼叫多一條（提出者實測整個函式 127 條，`uint32` 時 126 條）；扣掉原版以 0x12978 `JMP 0x10B46` 共用的結尾後，`uint32` 與原版等量。
- 值只有 0 或 1，高 3 byte 恆為 0，行為不變。
- 試建的機器碼比對：資料區段只有尾端填充不同；受影響的函式是本函式與同檔的 fd2_composite_battle_tile_map、fd2_mark_opposing_unit_tiles、fd2_redraw_terrain_tiles_under_chars（型別改動與本單位改寫合計的結果）。

## 相關的 key

- M:000128ef:R、I:00012801:1（`rebuild_info/records/classify/fd2_paint_char_sprite_at_world_pos.tsv`）
- 資料物件紀錄 `object2_000539a0.md`「交出的事項」第 1 項

## 提出者

單位 fd2_paint_char_sprite_at_world_pos 的改寫者（第 64 張），worktree 分支 rewrite/fd2_paint_char_sprite_at_world_pos，HEAD bba07d6d3。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header、src/ 與紀錄的改動都由提出的單位在它的 worktree 做，主線不先改（理由見「套用的分工」）。沒有遊戲函式改名（`rename.py` 沒有執行）。沒有意義被推翻：它仍是每次 tick 改變時在 0 與 1 之間交替的抖動位移，原版是 4 byte 整數這件事資料物件紀錄原本就寫著，只有 src/ 的宣告寬度改變。

## 審核結果

審核者獨立讀了 asm 與交叉參考：

- fd2_paint_char_sprite_at_world_pos 全函式（0x127E0-0x12978）：0x127F9 以 tick 與 `[0x53A08]` 比較，不同時 0x12801 `XOR byte ptr [0x53A04],0x1`；0x128E7-0x128ED 測試 `runtime_char` +0x26，非 0 時 0x128EF `ADD EBX,dword ptr [0x53A04]`，把整個 dword 直接加進目的位移，前後沒有零擴展。
- 交叉參考：0x53A04 只有 0x12801（讀寫）與 0x128EF（讀）；0x53A05、0x53A06、0x53A07 都沒有參考；0x53A08 是另一個全域（0x127F9 讀、0x12810 寫）。
- 0x53A04 位於 `_cstart_` 清零的區域，唯一的寫入只動最低 bit，所以 dword 讀到的值只有 0 或 1，正負號不影響結果。
- 0x53A40 `data_fd2_graphics_bg_anim_flip_flag` 是同一種寫法：0x11F0F `XOR byte ptr [0x53A40],0x1`，0x121E6 `ADD EBX,dword ptr [0x53A40]`、0x12258 `MOV EAX,[0x53A40]`；src/ 宣告成 `uint32`，寫成 `^= 1`。byte XOR 因此不能當作 1 byte 變數的證據。

判斷：

- 1 byte 的變數不能直接當 dword 加數；0x128EF 證明原版的宣告是 4 byte 整數。選 `uint32` 而不是 `int32`，因為沒有任何有號運算，也與 0x53A40 一致。
- 搜尋 src/ 與 tests/ 的原始碼，使用者只有 `rndscene.c` 的定義與本函式的兩處，沒有取位址或 `sizeof`。
- 指令條數與試建的比對是提出者的量測，審核者沒有重做，由單位的關卡確認。

**通過。**

## 套用的分工

只改 header 會與 `rndscene.c` 的 `uint8` 定義衝突而建置失敗，而且改動會改變程式碼、要走完整關卡。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra。

由單位的改寫者在 worktree 放進改寫的 commit 的：

1. `src/include/gfx.h` 第 650 行改成 `extern uint32`。
2. `src/gfx/rndscene.c` 的定義改成 `uint32`；上方註解改成：它是 4 byte 整數，0x12801 的 byte XOR 是 `^= 1` 的編譯結果，0x128EF 以 dword 讀取。不再提 uint8。
3. `rebuild_info/records/data/object2_000539a0.md`，改成現在成立的結論：
   - 「設計」第 6 項；其中 Ghidra 的部分寫成資料項目是 4 byte、沒有例外。
   - 「型別、長度、邊界與依據」中 0x53A04 的一行。
   - 「全域型別」表 00053a04 的型別改成 `uint32`。
   - 「個別決定」與「紀錄對應」兩張表的 M:000128ef:R 說明都要改（請求只提到後者；後者由前者展開，兩處要相同）。
   - 「交出的事項」第 1 項改寫成現況（src/ 已宣告成 `uint32`），不要整項刪除：各項沒有寫出編號，別處以「第 6 項」這種順序引用，刪掉一項會錯位。
   - 「套用」一節中寫著 uint8 或例外的部分：資料定義缺陷的說明、src/ 註解的替換文字、「例外紀錄」一段、0x53A04 的 plate 文字。
4. `rebuild_info/records/classify/fd2_paint_char_sprite_at_world_pos.tsv` 的 M:000128ef:R：`note` 中「涵蓋 Ghidra 的 1 byte 標籤與其後 data_align_53a05 的 3 byte」改成讀取整個 4 byte 全域；`target` 不變。I:00012801:1 不必改。
5. 改完照常建置並走完整路徑的關卡，更新 baseline。

由這個單位合併後的 Ghidra 對齊做、放進同一個 commit 的：

6. 清除 0x53A05 的 `byte[3]` 資料項目，把 0x53A04 定義成與 src/ 的 `uint32` 對應的 4 byte 型別（`ghidra_sync.py apply` 會列成 `GLOBAL`），標籤不變。
7. 0x53A04 的 plate 改成 uint32 的說法。0x53A08 的 plate 中「the 1-byte 0/1 jitter value」改成 4 byte 整數，「sleep shake-jitter」改成 paralysis（條件是 0x128E7 的 `status_turns[STATUS_PARALYSIS]`）。
8. 刪除 `rebuild_info/records/exceptions/data_object2_000539a0.md`。**時機是第 6 項完成之後、同一個 commit**：資料點名的檢查 7 對「有缺陷而沒有例外」與「有例外而缺陷已不存在」都判失敗，所以改寫的 commit 不能先刪，對齊之後也不能留著。
9. 以 `python tools/ghidra_align/ghidra_align.py` 確認沒有這個全域的列，並以 `python tools/data_rollcall/data_rollcall.py --complete` 確認沒有與 0x53A04 或這份例外有關的失敗，再存檔並匯出快照。

不改的：`tools/src_refine/data/`、`tools/data_emit/data/` 下的 json 與 `.scratch/` 的舊清單是先前階段的產出紀錄；`ghidra_snapshot/` 隨 Ghidra。
