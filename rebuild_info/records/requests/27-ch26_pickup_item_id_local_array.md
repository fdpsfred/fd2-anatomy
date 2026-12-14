# 27：0x5274E 第 26 章寶箱道具表改成 fd2_chapter_event_handler_3a__ch26_pickup 的區域陣列初值

## 提議寫法

刪除全域 `data_fd2_chapter_event_handler_3a_pickup_item_id_table_inline`（0x5274E，`const uint8[5]`），改成 `fd2_chapter_event_handler_3a__ch26_pickup`（`src/field/chevt2.c`）中帶初值的區域陣列：

```c
uint8 item_ids[5] = {
    ITEM_WAR_GOD_HALBERD, ITEM_FIEND_AXE, ITEM_WIND_GOD_BOW, ITEM_LIGHT_STAFF, ITEM_DEMON_DRAGON_CLAW
};
```

1. 刪除 `src/include/field.h` 第 287 行的 extern 宣告，以及 `src/field/chevt2.c` 函式前的全域定義；函式標頭註解說明初值在 0x5274E、入口 0x3550E-0x35518 複製到框架。
2. Ghidra 0x5274E 的標籤是否改名由審核者決定（比照第 12、22、24 則保留作錨點）。
3. `rebuild_info/records/data/object2_00052539.md`：第 6 行附近的範圍說明（26 張全域改 25 張，區域陣列初值 18 張改 19 張）、第 40、43 行的設計說明、第 157 行的全域型別表、第 303 行的處置改成「對應」（src/ 寫法是區域陣列 item_ids 的初值）；第 412 行 ref: 列不動。

## 理由與 asm 位址（提出者）

- get_xrefs_to 0x5274E 只有本函式的 0x35512（DATA）與 0x35517（READ）。0x3550E `LEA EDI,[ESP+0x8]`、0x35512 `MOV ESI,0x5274E`、0x35517 MOVSD、0x35518 MOVSB 在第一個呼叫（0x35519）之前把 5 byte 整段複製到框架，之後 0x355B6、0x35606 只以 `[ESP+EAX+0x8]` 讀副本。這是 `src_conventions.md`「唯讀資料的 `const` 與擺放」所列「函式開頭整段複製到框架、之後只讀副本」的情形，規定寫成帶初值的區域陣列。
- read_memory 0x5274E 讀到 1d 2b 33 3d 47，對應 ITEM_WAR_GOD_HALBERD、ITEM_FIEND_AXE、ITEM_WIND_GOD_BOW、ITEM_LIGHT_STAFF、ITEM_DEMON_DRAGON_CLAW。
- worktree 以 build_fd2.py 正式建置：本函式 0x240E4-0x24226 與原版 0x354FE-0x35640 逐條指令相同（PUSH 0x44 堆疊探測、保存 EBX/ESI/EDI、SUB ESP,0x10、MOVSD+MOVSB、其餘全部一致）。
- 保留全域時，重建版的 chevt2 `_DATA` 在 0x507C2 有全域（1d2b333d47），緊接著 0x507C7 又有區域陣列的初值（同樣的 5 byte），資料區比原版多出 5 byte；刪除全域後只剩編譯器放的初值，與原版 0x5274E 單一份一致（`original_compiler.md`「記憶體模型」：WPP386 把帶初值的區域陣列的初值放在模組的 `_DATA`）。
- 與第 10、11、12、22、24 則同一種做法，不需要新增名稱。

## 相關的 key

- `rebuild_info/records/classify/fd2_chapter_event_handler_3a__ch26_pickup.tsv`：M:00035517:R（block_range）與 M:00035518:R（array_elem）的 `target` 改成「資料區 0x5274E 起的第 0～3 項／第 4 項（區域陣列 `item_ids` 的初值）」。D:0003550e:1、M:00035517:W、M:00035518:W 不變。
- `rebuild_info/records/data/object2_00052539.md` 第 6、40、43、157、303 行（審核者補：第 38 行「宣告方式」的張數）。

## 提出者

單位 fd2_chapter_event_handler_3a__ch26_pickup 的改寫者。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_chapter_event_handler_3a__ch26_pickup`（0x354FE-0x35640）的全部指令，以及 0x5274E 的引用與 0x52740 起 32 byte 的內容。

- get_xrefs_to 0x5274E：只有 0x35512（DATA）與 0x35517（READ），都在本函式。
- read_memory：0x5274E 起 5 byte 是 `1d 2b 33 3d 47`，0x52753 起是對齊空白；`src/include/common.h` 中 `ITEM_WAR_GOD_HALBERD`＝0x1D、`ITEM_FIEND_AXE`＝0x2B、`ITEM_WIND_GOD_BOW`＝0x33、`ITEM_LIGHT_STAFF`＝0x3D、`ITEM_DEMON_DRAGON_CLAW`＝0x47，與提議的初值相同。

| 位址 | 內容 |
| --- | --- |
| 0x354FE-0x3550B | 堆疊探測 `PUSH 0x44`、保存 EBX、ESI、EDI，`SUB ESP,0x10` |
| 0x3550E-0x35518 | `LEA EDI,[ESP+0x8]`、`MOV ESI,0x5274E`、MOVSD、MOVSB：5 byte 整段複製到框架 +0x8 |
| 0x35519 | 第一個呼叫（`CALL 0x4E031`），複製在它之前完成 |
| 0x355AF-0x355B6 | `MOV BL,[ESP+0x2]`（讀格屬性緩衝區的 byte）、`MOVZX EAX,BL`、`MOVZX EAX,byte ptr [ESP+EAX+0x8]`：以變數索引讀副本，加 0xB5 存到 0x53AD9 |
| 0x35603-0x35606 | 同樣以 `[ESP+EAX+0x8]` 讀副本，作為 0x1BB8C 的第 2 個參數（道具編號） |

判斷：

- 這 5 byte 只有開頭的一次整段複製，之後只以框架上的副本運作，並以變數索引讀副本，所以副本是真正的陣列；資料區的位址沒有被索引讀取。這是 `src_conventions.md`「唯讀資料的 `const` 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」（5 byte 的 MOVSD＋MOVSB 屬「更長的」一類）的情形，規定寫成帶初值的區域陣列。
- 5 項都是道具編號，用 `enum item_id` 的常數寫初值；元素型別 `uint8` 與 0x355B6、0x35606 的 `MOVZX ... byte ptr` 一致。區域陣列名 `item_ids` 由改寫者決定，審核者不反對。
- 與第 10、11、12、22、24 則同一種做法，不需要新增全域名稱。全域是重建時為放資料而造的，改寫後沒有引用，不保留。
- **Ghidra 標籤保留現名與型別**：比照第 12、22、24 則，原版的區域陣列初值在資料區確實佔有位置，標籤 `data_fd2_chapter_event_handler_3a_pickup_item_id_table_inline` 留作這 5 byte 的錨點，資料物件紀錄的處置改寫「對應」。審核者沒有改 Ghidra，快照不變；沒有識別字改名（`rename.py` 沒有執行）。
- 提出者所說的試做建置結果（指令逐條相同、`_DATA` 不再多 5 byte）是單位本身的改寫內容，審核者沒有重做；由單位自己的完整路徑關卡把關。

**通過。**

## 套用的分工

改到 code 與 data（刪除 chevt2.c 的 5 byte 全域、改變本函式的機器碼與 chevt2 模組的 `_DATA`），依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式還讀這個全域，先在主線刪除 extern 會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、資料物件紀錄與 Ghidra（與第 24 則相同）。

由單位 fd2_chapter_event_handler_3a__ch26_pickup 的改寫者在 worktree 放進同一個改寫 commit 的：

1. `src/field/chevt2.c`：帶初值的區域陣列 `item_ids[5]`（初值用上述五個 `ITEM_` 常數），刪掉全域定義與逐項複製；函式標頭註解說明初值在 0x5274E、入口 0x3550E-0x35518 整段複製到框架。
2. `src/include/field.h`：刪除第 287 行的 extern 宣告。
3. `rebuild_info/records/classify/fd2_chapter_event_handler_3a__ch26_pickup.tsv`：M:00035517:R、M:00035518:R 的 `target` 改成「資料區 0x5274E 起的第 0～3 項／第 4 項（區域陣列 `item_ids` 的初值）」，意義說明照舊。
4. `rebuild_info/records/data/object2_00052539.md`：
   - 第 6 行：26 張全域改成 25 張，區域陣列的初值 18 張改成 19 張，列舉中加上 `fd2_chapter_event_handler_3a__ch26_pickup` 的道具表（0x5274E）。
   - 第 38 行「宣告方式」：「9 張寫成全域表加一段複製」改成 8 張，「18 張寫成區域陣列初值」改成 19 張並列入本表（請求第 27 則）。
   - 第 40 行：改成「0x5274E 的撿拾道具表是 `fd2_chapter_event_handler_3a__ch26_pickup` 的區域陣列 `item_ids` 的初值（請求第 27 則）」，寫明複製與讀取的位址。
   - 第 43 行：「維持 `const uint8[5]`」改成「是本函式區域陣列 `uint8 item_ids[5]` 的初值」，「不是掉落紀錄」的判斷保留。
   - 第 157 行：從全域型別表移除。
   - 第 303 行：處置改「對應」，src/ 寫法欄寫區域陣列 `item_ids` 的初值；第 412 行 `ref:` 列不動。
5. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，與第 11、12、22、24 則相同不改；`ghidra_snapshot/` 因 Ghidra 沒有變動而不變。知識庫沒有引用這個全域名。

## 意義被推翻而受影響的函式

無。表的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列；本函式是唯一的使用者，就是提出者的單位。
