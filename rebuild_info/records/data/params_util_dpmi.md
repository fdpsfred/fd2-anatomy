# params_util_dpmi
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位有 2 筆必要候選，都是 DPMI 呼叫前把 32 bit 值切成 16 bit 暫存器時用的低半字遮罩 0xFFFF：

- `fd2_dpmi_free_dos_memory`（0x36255）：0x3625F `MOV EAX,[ESP+0x44]` 讀第 3 個參數 selector，0x36263 `AND EAX,0xffff` 取低 16 bit，0x36268 寫進輸入暫存器區塊 +0xC（edx），再以 INT 31h 功能 0x101（0x36258 寫入 eax）釋放 DOS 記憶體。DPMI 0x101 只讀 DX 中的 selector。
- `fd2_dpmi_lock_region`（0x36284）：EAX 是兩個參數中較小的一端（0x3628F-0x36297），0x362A7-0x362AC 把它右移 16 放進 +0x4（ebx），0x362B0 `AND EAX,0xffff` 取低 16 bit，0x362B5 寫進 +0x8（ecx），組成 DPMI 0x600 要的 BX:CX 線性位址。`fd2_dpmi_unlock_region`（0x362F1）寫完功能號 0x601 後在 0x36314 `JMP 0x362a7` 跳進同一段尾段，所以這條指令同時服務 lock 與 unlock 兩條路徑。

**決定：兩筆都保留字面值 0xFFFF，不新增常數。**
- 這是把 32 bit 值拆成「高 16 bit:低 16 bit」暫存器對的通用半字遮罩，與同一段尾段中的 `>> 16`（0x362A9、0x362BB，第 1 階段分類為 plain_value）成對出現；它不是遊戲資料的旗標或子欄位，也不屬於任何封閉的具名集合。src_conventions.md「旗標」一條講的是旗標欄位的遮罩，不適用於這種暫存器拆分。
- 同一函式的另一個 0xFFFF（0x362C2，區域長度的低 16 bit 放進 DI）由 rest_util_dpmi 單位處理；本設計保留字面，與它的寫法沒有衝突（推論：該單位應同樣保留字面，以免同一函式中成對的遮罩寫法不一致；這不是本單位能決定的事，不另交出）。
- src/util/dpmi.c 的 `fd2_dpmi_alloc_dos_memory` 與 `fd2_dpmi_unlock_region` 也有同樣寫法的 `& 0xFFFF`；本設計不改字面，所以不影響它們。

## 型別、長度、邊界與依據

- 兩條 AND 都是 32 bit 運算（0x36263、0x362B0 的 `AND EAX,imm32`），結果以 dword 寫進 `union REGS` 的 32 bit 暫存器欄位（0x36268、0x362B5）。src/ 現有的 `selector & 0xFFFF`、`base & 0xFFFF` 以 `uint32` 運算，維持不變。
- 沒有範圍檢查；遮罩本身就是截斷。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄的「## 交出的事項」中沒有指名本單位、本單位候選 key（I:00036263:1、I:000362b0:1）或位址 0x36263、0x362B0 的項目。

## 重大翻案

無

## 交出的事項

無

## 套用

本設計不改 src/：src/util/dpmi.c 中 `fd2_dpmi_free_dos_memory` 的 `selector & 0xFFFF` 與 `fd2_dpmi_lock_region` 的 `base & 0xFFFF` 維持字面值 0xFFFF，不新增 header 宣告。FD2.EXE 不變。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_dpmi_free_dos_memory#2 | 0xffff | 1 | 0xFFFF | 0003625f, 00036263, 00036268 | selector 的低 16 bit 半字遮罩（DPMI 0x101 只讀 DX），保留字面 |
| param:fd2_dpmi_lock_region#0\|param:fd2_dpmi_lock_region#1 | 0xffff | 1 | 0xFFFF | 000362a7-000362b5, 00036314 | 基底線性位址拆成 BX:CX 的低半字遮罩，lock 與 unlock 共用尾段，保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00036263:1 | 0xFFFF | selector 的低 16 bit 半字遮罩（DPMI 0x101 只讀 DX），保留字面 |
| I:000362b0:1 | 0xFFFF | 基底線性位址拆成 BX:CX 的低半字遮罩，lock 與 unlock 共用尾段，保留字面 |
