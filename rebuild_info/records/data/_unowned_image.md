# _unowned_image
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 overlay 空間 `.image`（`.image::00000000`～`.image::00054a19`，FD2.LE 檔案本身的 byte）上的 4 個標籤。這個空間是 Ghidra 載入器把整個 LE 檔案原樣映射進來的區塊，遊戲程式不會存取它（`items.tsv` 中 4 個項目的直接讀寫、暫存器、LEA、立即數與指標存取次數全是 0），src/ 沒有對應的全域，也沒有候選紀錄，所以本單位不新增任何型別、常數或 src/ 宣告。4 個標籤都是 LE 檔案結構的區段起點，名稱符合 `data_le_*` 的命名類別，處置一律為「外部」（LE 檔頭），維持不動。

每個標籤都讀過檔頭 byte（`.image::00000000` 起 0xC4 byte）核對它的位置：

- `data_le_header`（`.image::00000000`，`IMAGE_LE_HEADER`，0xC4 byte）：LE 檔頭。`.image::00000000` 是簽名 `4C 45`（"LE"）；檔頭 +0x40「object table offset」是 0xC4，所以檔頭佔 0x00～0xC3。
- `data_le_loader`（`.image::000000c4`，`IMAGE_LE_LOADER`，363 byte）：loader section 的開頭，即 object table（檔頭 +0x40 = 0xC4、+0x44 object 數 = 3）。項目涵蓋 0xC4～0x22E：object table、object page map（+0x48 = 0x10C）、resident name table（+0x58 = 0x228）與 entry table（+0x5C = 0x22E），到 fixup page table 之前為止。
- `data_le_fixup`（`.image::0000022f`，`IMAGE_LE_FIXUP`，58137 byte）：fixup section 的開頭，即 fixup page table（檔頭 +0x68 = 0x22F）；fixup record table 從 +0x6C = 0x34F 起。fixup section 大小（+0x30）是 0xE14B，涵蓋 0x22F～0xE379（結束位置 0xE37A 不含在內）；import module name table 與 import procedure name table（+0x70、+0x78 都是 0xE379）是其中最後的部分，import module 數（+0x74）是 0，所以兩張表都只佔 0xE379 這一個 byte（值 0）。fixup record table 的最後一筆記錄是 0xE372～0xE378 的 `07 00 5C 08 03 45 2D`（與前兩筆 `07 00 64 08 03 71 2D`、`07 00 60 08 03 5C 2D` 同樣是 7 byte 的格式），在 0xE378 結束。檔頭 +0x38 是 0xE2B6，等於 loader 部分 0x16B 加 fixup section 0xE14B，0xC4 + 0xE2B6 = 0xE37A，與上面的邊界一致。項目長度 0xE319 延伸到 0xE547，即 data pages 之前；其中 0xE37A～0xE547（0x1CE byte）用 `read_memory` 讀過全部是 0x00，不屬於檔頭描述的任何表，是 fixup section 結束到 data pages 起點之間的填充。
- `data_le_image`（`.image::0000e548`，`IMG_LE_DATA`，287954 byte）：data pages 的開頭（檔頭 +0x80「data pages offset」= 0xE548）。page 數（+0x14）是 0x47，page 大小（+0x28）0x1000，最後一頁 byte 數（+0x2C）0x4D2，所以長度 = 70 × 0x1000 + 0x4D2 = 0x464D2 = 287954，延伸到 `.image::00054a19`，即 `.image` 的最後一個 byte。`.image::0000e548` 起的 byte `CC EB FD 90 …` 與 object 1 開頭 0x10000 的 `data_crt_obj1_head_int3_trap_nop_pad` 相同，確認第 1 個 data page 就是 object 1 的第 1 頁。

## 型別、長度、邊界與依據

本單位沒有 src/ 的型別，也不改任何 Ghidra 資料項目。四個資料項目首尾相接、恰好覆蓋 `.image` 全部 0x54A1A byte（0xC4 + 0x16B + 0xE319 + 0x464D2 = 0x54A1A），邊界都由上面列出的 LE 檔頭欄位決定。

## 後續事項

無。followups.tsv 沒有分派給本單位的事項；已 commit 的其他設計紀錄的「交出的事項」都沒有點名本單位。`_unowned_object1.md` 與 `_unowned_outside.md` 刪除 `LE_PAGE_n` 時引用 `data_le_image` 作為 page 檔案位移的表達，與本單位保留這個標籤一致。

## 重大翻案

無。

## 交出的事項

1. 指向 `.image` 的引用來源（觀察到的事實，意義未驗證）：`get_xrefs_from` 顯示 `fd2_load_chapter_battle_data` 中 0x10955 的指令 `MOV [0x00053a5d],EAX` 有一筆指向 0x53A5D 的 WRITE 引用；這條指令的位移欄位 0x10956 是一筆 LE fixup 的位置，上面另有一筆指向 `.image::0000e548`（`data_le_image`）的 DATA 引用，這是 0x10956 唯一的一筆引用；0x1095E（0x1095C `PUSH dword ptr [0x00053a69]` 的位移欄位）也有一筆指向 `.image::0000e915` 的 DATA 引用。這些引用的來源都是 fixup 位置，所以第 2 階段的計畫把它們算成有 fixup 支持，沒有列進任何單位的 ghidra.tsv；但它們的目標不是 fixup 的目標。推論是 Ghidra LE 載入器為 fixup 位置建立、指向檔案 byte 的引用，不影響 FD2.EXE。交給編排者決定是否需要另開單位（→ new:_image_fixup_refs）普查並判斷去留；本單位不處置。

## 套用

src/、tests/ 不需要任何修改；FD2.EXE 不變。4 個標籤維持不動。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| .image::00000000 | data_le_header | 外部 | LE 檔頭：簽名 "LE"，object table offset（+0x40）= 0xC4 | .image::00000000, .image::00000040 |
| .image::000000c4 | data_le_loader | 外部 | LE 檔頭：loader section 起點 object table（+0x40 = 0xC4），到 fixup page table 0x22F 之前 | .image::00000040, .image::00000068, .image::000000c4 |
| .image::0000022f | data_le_fixup | 外部 | LE 檔頭：fixup section 起點 fixup page table（+0x68 = 0x22F），到 data pages 0xE548 之前 | .image::00000068, .image::00000080, .image::0000022f |
| .image::0000e548 | data_le_image | 外部 | LE 檔頭：data pages offset（+0x80 = 0xE548），71 頁、最後一頁 0x4D2 byte | .image::00000080, .image::0000e548, 00010000 |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
