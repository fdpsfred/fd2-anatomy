# _unowned_outside
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是所有記憶體區塊以外的位址（0x4EBD9～0x4FFFF、0x556B0～0x5FFFF、0x634D2 以上）上的零散項目：1 個標籤與 10 筆沒有 fixup 支持的引用。這些位址不屬於任何 object，src/ 沒有對應的全域，也沒有候選紀錄，所以本單位不新增任何型別、常數或 src/ 宣告，只決定每個 Ghidra 項目的去留。每一項都讀過 asm 或檔頭 byte。

### 1. `LE_PAGE_66`（0x4F548）：刪除

`LE_PAGE_n` 標籤的位址是 `0xE548 + (n − 1) × 0x1000`，其中 0xE548 是 LE 檔頭 +0x80「data pages offset」欄位的值（`.image::00000080` 讀出 `48 E5 00 00`；`.image::00000000` 是 `LE` 簽名，表示 overlay 空間 `.image` 從 LE 檔頭開始）。也就是說，這個標籤把第 66 個 page 在檔案裡的位移 0x4F548 誤當成記憶體位址；0x4F548 落在 object 1（到 0x4EBD8）與 object 2（從 0x50000 起）之間的空隙，沒有任何引用指向它。第 66 個 page 的檔案內容在 `.image::0004f548`，已由 `.image` 的 `data_le_image` 表達。理由與 `_unowned_object1` 刪除其餘 `LE_PAGE_n` 相同，刪除。

### 2. 0x2755C 指向 0xA8174 的引用：刪除

0x2755C `MOV EAX,[EAX+0x540ba]` 位在 `fd2_tick_summon_anim_variant_e_16slot` 內；EAX 是 0x2753B `SHL EAX,2` 算出的槽位索引 ×4，指令讀的是 `data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array`（0x540BA）的第 i 項。這條指令的 fixup 所指的 0x540BA 引用存在，Ghidra 另外把 EAX 錯推成 0x540BA，產生 0x540BA + 0x540BA = 0xA8174 這筆不存在的位址引用。0xA8174 不在任何記憶體區塊內，刪除這筆引用；指向 0x540BA 的引用保留（不在本單位範圍）。

### 3. AIL USE16 ISR 樣板內的 9 筆堆疊引用：刪除

`AIL_internal_use16_isr_3eaa8`（0x3EAA8～0x3EAF0）是執行時才填入值的中斷樣板：0x3EABC `MOV AX,0x9999`、0x3EAC3 `MOV ESP,0x99999999` 的立即數都是佔位值，由 `AIL_internal_set_USE16_ISR_inner` 在 0x3EC9A、0x3ECA2 寫入真正的 SS 與 ESP（0x3EC40、0x3EC48 取這個樣板的位址）。Ghidra 把佔位值 0x99999999 當成 ESP 的已知值，替之後以 ESP 為基底的堆疊存取算出 0x9999998F～0x99999997 的「位址」：

- 0x3EAC8 `PUSHF`、0x3EACA `POP AX`、0x3EACC `MOV [ESP-2],AX` → 0x99999997；
- 0x3EAD1 `MOV [ESP-4],CS` → 0x99999995；
- 0x3EAD5 `MOV [ESP-6],0x9999` → 0x99999993；
- 0x3EADF `MOV [ESP-2],0x9999`（0x3EADC `SUB ESP,6` 之後）→ 0x99999991；
- 0x3EAE6 `MOV [ESP-4],0x9999` → 0x9999998F；
- 0x3EAF0 `RETF`（0x3EAED `SUB ESP,4` 之後，從堆疊讀回位移與 selector）→ 0x9999998F、0x99999991。

這些都是堆疊存取，不是對固定位址的存取，9 筆全部刪除。

## 型別、長度、邊界與依據

本單位沒有 src/ 的型別，也不改任何 Ghidra 資料項目。範圍的邊界由 Ghidra 記憶體區塊決定：`.object1` 0x10000～0x4EBD8、`.object2` 0x50000～0x556AF、`.object3` 0x60000～0x634D1。

## 後續事項

無。followups.tsv 沒有分派給本單位的事項。已 commit 的其他設計紀錄中，只有 `_unowned_object1.md`「交出的事項」第 1 項點名本單位：建議刪除 `LE_PAGE_66`（0x4F548），理由是它的位址是檔案位移。讀檔頭 `.image::00000080` 核對後同意，已在「Ghidra 標籤」表處置為刪除。

## 重大翻案

無。

## 交出的事項

無。

## 套用

src/、tests/ 不需要任何修改；FD2.EXE 不變。標籤與引用的刪除由 `tools/data_design/ghidra_apply.py` 依「Ghidra 標籤」表執行。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 0004f548 | LE_PAGE_66 | 刪除 | | .image::00000000, .image::00000080, .image::0004f548 |
| 000a8174 | ref:0002755c | 刪除引用 | | 0002753b, 0002755c |
| 99999997 | ref:0003eac8 | 刪除引用 | | 0003eac3, 0003eac8, 0003ec9a, 0003eca2 |
| 99999997 | ref:0003eaca | 刪除引用 | | 0003eac3, 0003eaca |
| 99999997 | ref:0003eacc | 刪除引用 | | 0003eac3, 0003eacc |
| 99999995 | ref:0003ead1 | 刪除引用 | | 0003eac3, 0003ead1 |
| 99999993 | ref:0003ead5 | 刪除引用 | | 0003eac3, 0003ead5 |
| 99999991 | ref:0003eadf | 刪除引用 | | 0003eac3, 0003eadc, 0003eadf |
| 9999998f | ref:0003eae6 | 刪除引用 | | 0003eac3, 0003eadc, 0003eae6 |
| 9999998f | ref:0003eaf0 | 刪除引用 | | 0003eac3, 0003eaed, 0003eaf0 |
| 99999991 | ref:0003eaf0 | 刪除引用 | | 0003eac3, 0003eaed, 0003eaf0 |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
