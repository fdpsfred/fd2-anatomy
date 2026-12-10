# 2：新增洪水填充的 7 byte 框架 struct floodfill_step_frame

## 提議寫法

在 `src/include/util.h` 的 `#pragma pack(1)` 區段內、緊接 `pathfind_step_frame` 的斷言之後，新增洪水填充的 7 byte 框架：

```c
/* One recursion level of fd2_flood_fill_movement_range_recursive, pushed on
 * data_fd2_battle_pathfind_step_stack (7 bytes per level). Only the level
 * that pushed a frame reads it back. */
typedef struct {
    uint8  x;               /* +0  tile x of this level */
    uint8  y;               /* +1  tile y of this level */
    uint8  remaining_steps; /* +2  steps left on this tile */
    uint8 *tile_mark_ptr;   /* +3  address of this tile's battle_tile.range_mark */
} floodfill_step_frame;

ASSERT_OFFSET(floodfill_step_frame, x,               0);
ASSERT_OFFSET(floodfill_step_frame, y,               1);
ASSERT_OFFSET(floodfill_step_frame, remaining_steps, 2);
ASSERT_OFFSET(floodfill_step_frame, tile_mark_ptr,   3);
ASSERT_SIZE(floodfill_step_frame, 7);
```

- 欄位名稱比照同一張表上的 `pathfind_step_frame`（x、y、remaining_steps、tile_mark_ptr）。
- `pathfind_step_frame` 前面的註解改成指名 `floodfill_step_frame`；`data_fd2_battle_pathfind_step_stack` 維持 `uint8[256]`（兩種框架版面重疊）。
- Ghidra 在 `/fd2/util` 建同名 struct（7 byte，欄位同上）。
- 資料物件紀錄 `object3_00060000.md`「7 byte 的框架不另訂 struct」與 `rest_util_pathfnd.md` 設計第 7 類、「個別決定」與「紀錄對應」中 I:0004e0e5:1、I:0004e160:1 的「保留字面 7」，改成 `sizeof(floodfill_step_frame)`。

## 理由與 asm 位址（提出者）

- 原版 `fd2_flood_fill_movement_range_recursive` 每層把框架寫進 EDI 所指的 `data_fd2_battle_pathfind_step_stack`：0x4E0DC `MOV [EDI],DX`（+0 是 x、+1 是 y）、0x4E0DF `MOV [EDI+2],CL`（剩餘步數）、0x4E0E2 `MOV [EDI+3],EBX`（本格 `range_mark` 的位址）、0x4E0E5 `ADD EDI,7`；0x4E101-0x4E107、0x4E120-0x4E126、0x4E142-0x4E148 以 [EDI-4]、[EDI-5]、[EDI-7] 讀回，0x4E160 `SUB DI,7` 彈出，0x4E164-0x4E16A 再讀一次。最外層的 EDI 由 `fd2_init_movement_range_floodfill` 在 0x4E0CC 設為緩衝區起點。
- 當初不訂 struct 的前提是「src/ 以 C 原生遞迴取代，不在這張表上寫框架」。這個前提已不成立：這三個函式是手寫組語（共用 ESI、EBP、EBX、DX、CL、EDI 與進位旗標），提出者的單位依 ADR 0001 改成組語版加可攜 C 版。組語版照原版寫框架；可攜 C 版要通過 `tools/func_io` 的輸入輸出差分，該工具比對案例寫過的每一個遊戲資料 byte，所以 C 版也必須把同樣的框架寫進 `data_fd2_battle_pathfind_step_stack`。
- 沒有 struct 時可攜 C 版只能以位移寫（`frame[0]`、`frame[1]`、`frame[2]`、`*(uint8 **)(frame + 3)`、`frame += 7`），位移與大小都是沒有名稱的字面值；有了 struct 才能寫成欄位存取與 `frame += 1`，原型的第一個參數也才能宣告成 `floodfill_step_frame *`。
- 這個 struct 只影響加 `FD2_PORTABLE_C` 的建置；預設建置的 FD2.EXE 不變。

## 相關的 key

- `fd2_flood_fill_movement_range_recursive`：M:0004e0dc:W、M:0004e0df:W、M:0004e0e2:W（框架的三個欄位寫入）；M:0004e101:R、M:0004e104:R、M:0004e107:R、M:0004e120:R、M:0004e123:R、M:0004e126:R、M:0004e142:R、M:0004e145:R、M:0004e148:R、M:0004e164:R、M:0004e167:R、M:0004e16a:R（讀回）；I:0004e0e5:1、I:0004e160:1（框架大小 7）。
- `fd2_init_movement_range_floodfill`：0x4E0CC `LEA EDI,[0x60079]`（框架游標的起點）。
- 資料物件紀錄：`rebuild_info/records/data/object3_00060000.md`、`rebuild_info/records/data/rest_util_pathfnd.md`。

## 提出者

單位 fd2_init_movement_range_floodfill 的改寫者（第 63 張）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。沒有改名，沒有意義被推翻的函式。

## 審核結果

審核者獨立讀了 fd2_init_movement_range_floodfill（0x4E040-0x4E0DB）、fd2_flood_fill_movement_range_recursive（0x4E0DC-0x4E16D）與 fd2_flood_fill_neighbor_step（0x4E16E-0x4E1A5）的全部指令，以及 0x60079 的全部引用。

框架的版面：

| 位移 | 寫入 | 讀回 | 內容 |
| --- | --- | --- | --- |
| +0、+1 | 0x4E0DC `MOV word ptr [EDI],DX` | 0x4E107、0x4E126、0x4E148 `MOV DX,[EDI-7]`；0x4E164 `MOV DX,[EDI]` | DL 是 x（0x4E0E8 `INC DL` 後與 0x60068 地圖寬比較、0x4E10F `DEC DL`），DH 是 y（0x4E12A `INC DH` 後與 0x60069 地圖高比較、0x4E150 `DEC DH`）；進入時 DL、DH 取自 0x6006E、0x6006F（0x4E0BA、0x4E0C0） |
| +2 | 0x4E0DF `MOV byte ptr [EDI+2],CL` | 0x4E104、0x4E123、0x4E145 `MOV CL,[EDI-5]`；0x4E167 `MOV CL,[EDI+2]` | 本格的剩餘步數：進入時 CL 取自 0x60070（0x4E0C6），fd2_flood_fill_neighbor_step 以 0x4E188 `SUB CL,[ESI+EAX]` 扣掉鄰格的消耗、0x4E1A0 `MOV [EBX],CL` 寫進鄰格 |
| +3 | 0x4E0E2 `MOV dword ptr [EDI+3],EBX` | 0x4E101、0x4E120、0x4E142 `MOV EBX,[EDI-4]`；0x4E16A `MOV EBX,[EDI+3]` | 本格標記 byte 的位址：進入時 EBX =「格序 × 4 + 7 + tile map 起點」（0x4E0AE、0x4E0B1、0x4E0B4），7 是 `offsetof(battle_tile_map, tiles)` 4 加 `offsetof(battle_tile, range_mark)` 3；0x4E0D2 與 0x4E1A0 經它寫入步數，0x4E18D 經它讀舊標記，0x4E170 `[EBX-3]` 是同一格的 `tile_word`、0x4E193 `[EBX-1]` 是 `flags` |

- 大小 7：0x4E0E5 `ADD EDI,7` 推入，0x4E160 `SUB DI,7` 彈出；[EDI-7]、[EDI-5]、[EDI-4] 正是推入後本層框架的 +0、+2、+3，三個欄位合計 1 + 1 + 1 + 4 = 7，中間沒有空隙，`#pragma pack(1)` 下的 struct 與它逐 byte 相同。
- 框架只由推入它的那一層讀回：每一層在四個方向之間以 [EDI-7] 等重讀自己的框架（子層返回時 EDI 已由 0x4E160 還原），0x4E164-0x4E16A 讀的也是剛彈出的同一個框架；0x60079 的其他引用（0x4E252、0x4E3DA、0x4E42B）都屬於方向路徑搜尋，它在 0x4E252 重新把 EDI 設成緩衝區起點、寫自己的 8 byte 框架，不讀洪水填充留下的內容。提議的註解「Only the level that pushed a frame reads it back」成立。
- 欄位名稱：四個欄位的內容與 `pathfind_step_frame` 的同名欄位相同（0x4E27E、0x4E281、0x4E285 的 x、y、剩餘步數與標記位址），只少了方向碼，沿用同名是一致的寫法。`tile_mark_ptr` 的型別 `uint8 *` 與 `pathfind_step_frame.tile_mark_ptr` 相同：它指向一格的 `range_mark` byte，不是 tile map 的起點。
- `data_fd2_battle_pathfind_step_stack` 維持 `uint8[256]`：同一塊記憶體依呼叫的函式分別放 7 byte 與 8 byte 的框架，兩種版面重疊。
- 兩筆立即數（I:0004e0e5:1、I:0004e160:1）的值就是這個 struct 的大小，寫成 `sizeof(floodfill_step_frame)`，與 8 byte 框架的四筆（`sizeof(pathfind_step_frame)`）做法相同。框架欄位的 15 筆記憶體存取維持 `array_elem`（游標決定位置），與 8 byte 框架在 fd2_pathfind_recursive_with_direction 的紀錄相同，不改類別。

採用的寫法與提議相同，沒有修改。

套用：

- `src/include/util.h` 新增 struct 與斷言，`pathfind_step_frame` 的註解改成指名 `floodfill_step_frame`。建置通過，`hash_check.py` 與 `eqcheck.py`（`PASS[STRICT]`）都顯示 FD2.EXE 與 baseline 逐 byte 相同。
- `object3_00060000.md` 寫入 struct 的欄位表並改掉「不另訂 struct」「src/ 的洪水填充不在上面寫框架」兩處；`rest_util_pathfnd.md` 設計第 7 類、「個別決定」與「紀錄對應」的兩筆改成 `sizeof(floodfill_step_frame)`；`classify/fd2_flood_fill_movement_range_recursive.tsv` 兩筆的 `target` 依 `tools/data_design/transcribe.py` 的轉錄結果改寫。
- Ghidra：`tools/data_design/ghidra_apply.py` 在 `/fd2/util` 建立 `floodfill_step_frame`（7 byte，`uchar x`、`uchar y`、`uchar remaining_steps`、`uchar * tile_mark_ptr`）；沒有 error bookmark，沒有函式簽章變動。
- 點名（`rollcall.py --overlap --transcribed`）與三份資料物件紀錄的 `unit.py check` 都是 failures 0。

留給提出者的單位（它的改寫讓這些說法不再成立，隨該單位的 src/ 一起改）：

- `classify/fd2_flood_fill_movement_range_recursive.tsv` 中 I:0004e0e5:1、I:0004e160:1 的 `note` 仍寫「src/ 沒有對應寫法，原生遞迴取代了這個框架」。
- `rebuild_info/records/exceptions/pathfind-step-stack-scratch.md` 與 `program_info/pathfind.md` 仍寫重建版的洪水填充不寫這張表。
- 可攜 C 版改用欄位寫法：`frame->x`、`frame->y`、`frame->remaining_steps`、`frame->tile_mark_ptr`、`frame + 1`，原型的第一個參數宣告成 `floodfill_step_frame *`，fd2_init_movement_range_floodfill 傳入 `(floodfill_step_frame *)data_fd2_battle_pathfind_step_stack`。

審核中另外修正的紀錄：`rest_battle_btl_aisc.md` 對 I:00015795:1 認領的寫法還是 `RANGE_CODE_STRAIGHT_BASE`，而 src/ 與 `classify/fd2_ai_score_item_use.tsv` 已是 `RANGE_CODE_STRAIGHT_BASE - 1`（原版 0x15795 `CMP EBP,0xf`／0x15798 `JLE`，src/ 寫成 `(int)aim_range > RANGE_CODE_STRAIGHT_BASE - 1`）；兩者不一致時 `transcribe.py --write` 會把 classify 的寫法改回去。資料物件紀錄的「個別決定」與「紀錄對應」已改成與 src/ 相同。
