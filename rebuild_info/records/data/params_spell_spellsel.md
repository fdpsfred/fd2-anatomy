# params_spell_spellsel
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的兩個必要候選都是推給 `fd2_draw_spell_selection_list`（0x1CEED）第 2 個參數（選取格索引，src/ 定義中的 `highlighted_idx`）的 −1，新增一個只有一個成員的 enum 在 `src/include/spell.h`：

```c
/* highlighted_idx of fd2_draw_spell_selection_list when no cell is drawn in the
 * selected text colour: the list compares each cell index (0, 1, ...) with it,
 * and no cell index equals -1. */
enum spell_list_highlight {
    SPELL_LIST_NO_HIGHLIGHT = -1
};
```

- 參數意義：callee 迴圈以 ESI 為格索引，從 0 起（0x1CF11 `XOR ESI,ESI`），每格前進 1（0x1CFA3 `INC ESI`），到 `fd2_build_usable_spell_list` 的回傳筆數為止（0x1CF0D 存入、0x1CFA4 `CMP ESI,[ESP+0x20]`／0x1CFA8 `JGE`）。每格先載入一般文字色 0xCD（0x1CFD7），0x1CFDC `CMP ESI,[ESP+0x3C]`（入口 +8，第 2 個參數）相等時才改成選取色 0xC9（0x1CFE6）。格索引不會是 −1，所以傳 −1 等於「沒有任何一格以選取色畫」。這是一個哨兵值，不是一般數值，具名。
- 兩個呼叫點：`fd2_open_char_status_screen` 0x17C3E `PUSH -0x1`，接著 0x17C40 推入角色索引、0x17C44 `CALL 0x1CEED`（狀態畫面的唯讀法術清單）；`fd2_spell_selection_menu_main` 0x1D086 `PUSH -0x1`，0x1D088 推入施法者索引、0x1D08F `CALL 0x1CEED`（滑入動畫前畫進合成緩衝區的靜態清單）。兩筆的第 1 階段說明同義，同一組。第三個呼叫者 `fd2_spell_select_input_loop` 傳的是游標全域 `data_fd2_ui_menu_cursor_idx`，不是立即數，不在本單位。
- 寫成 enum 的負值成員，沿用 `BGM_TRACK_STOP = -1`、`TILE_ANIM_FRAME_NOT_FORCED = -1` 的做法；enum 有負值成員時 9.5a 把它當有號 int，不必寫 0xFFFFFFFF。參數是 `uint32`，傳入時寫成 `(uint32)SPELL_LIST_NO_HIGHLIGHT`，與 `(uint32)TILE_ANIM_FRAME_NOT_FORCED` 的寫法一致；值仍是 0xFFFFFFFF，`PUSH -0x1` 不變。
- 參數本身平常存的是游標索引（0 以上），只有這一個哨兵，所以不在參數宣告加 `/* enum spell_list_highlight */`，與 `CHAPTER_EVENT_HANDLER_NONE` 的做法相同；Ghidra 的參數型別不改。

## 型別、長度、邊界與依據

- 參數 `highlighted_idx`：4 byte 堆疊參數，callee 只做一次相等比較（0x1CFDC `CMP`、0x1CFE0 `JNZ`），沒有大小比較，號性不影響指令；src/ 維持 `uint32`。
- `SPELL_LIST_NO_HIGHLIGHT` 只出現在傳參，不出現在比較，不需要 `(int)` 轉型考量；`(uint32)` 轉型後是 0xFFFFFFFF，與原本的字面值 `0xffffffff` 相同，兩處 `PUSH -0x1`（0x17C3E、0x1D086）的編碼不變。
- Ghidra 中目前沒有名稱含 highlight 的資料型別；新 enum 由 ghidra_apply.py 依 header 建在 /fd2/spell，大小 4（int），能放下 −1。

## 後續事項

無（followups.tsv 沒有項目；已 commit 紀錄的「## 交出的事項」中沒有交給 params_spell_spellsel 或本單位兩個 key 的項目）。

## 重大翻案

無

## 交出的事項

- 給 rest_spell_spellsel：`src/include/spell.h` 的原型 `void fd2_draw_spell_selection_list(uint32 char_idx, uint32 spell_idx, uint32 overlay_buffer);` 的參數名與 `src/spell/spellsel.c` 的定義（`caster_idx`、`highlighted_idx`、`render_buf`）不一致；第 2 個參數不是法術 ID 也不是法術索引，而是選取格索引（0x1CFDC 與格索引 ESI 比較），改寫該檔時把原型參數名對齊定義。本單位不改原型。依據：0001cfdc, 0001cfe0

## 套用

src/ 修改只新增一個 enum 並把兩個字面值換成值相同的常數，FD2.EXE 應逐 byte 不變。行號是 HEAD 的行號，以引號中的原文定位。

1. `src/include/spell.h`：在 `/* ---- globals ---- */` 這一行之前插入下面整段（含最後一個空行）：

```c
/* highlighted_idx of fd2_draw_spell_selection_list when no cell is drawn in the
 * selected text colour: the list compares each cell index (0, 1, ...) with it,
 * and no cell index equals -1. */
enum spell_list_highlight {
    SPELL_LIST_NO_HIGHLIGHT = -1
};

```

2. `src/ui_menu/status.c` `fd2_open_char_status_screen`：第 311 行 `        fd2_draw_spell_selection_list(char_idx, 0xffffffff,` → `        fd2_draw_spell_selection_list(char_idx, (uint32)SPELL_LIST_NO_HIGHLIGHT,`（下一行不改）。
3. `src/spell/spellsel.c` `fd2_spell_selection_menu_main`：第 365 行 `        caster_idx, 0xffffffff, (uint32)data_fd2_ui_slide_composed_target_buf_ptr);` → `        caster_idx, (uint32)SPELL_LIST_NO_HIGHLIGHT, (uint32)data_fd2_ui_slide_composed_target_buf_ptr);`。
4. 不改的地方：`src/spell/spellsel.c` 第 290 行註解 `(highlight = -1)`；函式標頭註解；`spell.h` 的原型（見「交出的事項」）。兩個 .c 檔都經 `fd2.h` 引入 `spell.h`，不需要新增 include。
5. tests/ 沒有用到這兩個字面值，不需要改。FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；使 FD2.EXE 改變時，還原並回報，不自行改寫。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_draw_spell_selection_list#1 | 0xffffffff | 2 | (uint32)SPELL_LIST_NO_HIGHLIGHT | 00017c3e, 00017c44, 0001d086, 0001d08f, 0001cf11, 0001cfd7, 0001cfdc, 0001cfe6 | 沒有選取格的哨兵：格索引從 0 起，與第 2 個參數相等才用選取色 0xC9，−1 不會相等 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00017c3e:0 | (uint32)SPELL_LIST_NO_HIGHLIGHT | 沒有選取格的哨兵：格索引從 0 起，與第 2 個參數相等才用選取色 0xC9，−1 不會相等 |
| I:0001d086:0 | (uint32)SPELL_LIST_NO_HIGHLIGHT | 沒有選取格的哨兵：格索引從 0 起，與第 2 個參數相等才用選取色 0xC9，−1 不會相等 |
