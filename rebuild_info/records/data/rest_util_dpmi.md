# rest_util_dpmi
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/util/dpmi.c 四個 DPMI 包裝函式中其他單位沒有認領的 11 筆紀錄：四個 INT 31h 功能號、三個低半字遮罩 0xFFFF，以及 `fd2_dpmi_alloc_dos_memory` 經由三個輸出指標寫入與讀回的四筆記憶體存取。

**1. 新增 `enum dpmi_function`（`src/include/util.h`，Ghidra `/fd2/util`）。** 四個函式都在輸入暫存器區塊（Watcom `union REGS`）+0x0 的 eax 槽寫入立即數，再以 `int386(INT_DPMI, …)` 呼叫 INT 31h（0x361D4→0x361EF、0x36258→0x36278、0x362A0→0x362D8、0x3630D→0x36314 跳進共用尾段→0x362D8）。DPMI 以 AX 取功能號，所以這四個值是 DPMI 規格中的系統服務編號：0x0100 配置 DOS 記憶體區塊、0x0101 釋放 DOS 記憶體區塊、0x0600 鎖定線性區域、0x0601 解除鎖定線性區域。它們是封閉的服務編號集合，與 `src/include/input.h` 的 `enum bios_service_value`（INT 10h／16h 的功能值）和 `src/include/common.h` 的 `enum software_interrupt`（`INT_DPMI`）同類，比照它們具名：

```c
/* DPMI (INT 31h) function numbers, written into AX before int386(INT_DPMI, ...)
 * by the wrappers of src/util/dpmi.c. */
enum dpmi_function {
    DPMI_ALLOC_DOS_MEMORY     = 0x0100, /* allocate a DOS memory block: BX = paragraphs; returns AX = real-mode segment, DX = selector */
    DPMI_FREE_DOS_MEMORY      = 0x0101, /* free a DOS memory block: DX = selector */
    DPMI_LOCK_LINEAR_REGION   = 0x0600, /* lock a linear region: BX:CX = linear address, SI:DI = size in bytes */
    DPMI_UNLOCK_LINEAR_REGION = 0x0601  /* unlock a linear region: same registers as DPMI_LOCK_LINEAR_REGION */
};
```

**2. 三個 0xFFFF 保留字面。** 0x3620F（DPMI 0x100 回傳的 AX 取段值）、0x36221（回傳的 DX 取 selector）、0x362C2（區域長度的低 16 bit 放進 DI）都是把 32 bit 值切成 16 bit 暫存器時的半字遮罩，與同一段的 `<< 16`、`>> 16` 成對出現，不是遊戲資料的旗標或子欄位。已審核通過的 `params_util_dpmi` 對同檔的另兩個 0xFFFF（0x36263、0x362B0）保留字面，本單位沿用同一寫法，同一函式中成對的遮罩寫法一致。

**3. 四筆輸出指標存取寫成解參考。** `fd2_dpmi_alloc_dos_memory` 的框架是 `PUSH ESI` 加 `SUB ESP,0x38`，所以 [ESP+0x40]、+0x44、+0x48、+0x4C 依序是第 1～4 個參數，與 src/ 的 `paragraphs`、`out_linear`、`out_segment`、`out_selector` 一致。只在 cflag 為 0 的成功路徑寫入：
- 0x36209 `MOV [EBX],EAX`（EBX 是 0x361D0 載入的第 3 個參數，EAX 是 AX<<16）→ `*out_segment`。
- 0x3621B `MOV [EDX],EAX`（EDX 是 0x36217 載入的第 2 個參數，值是段值 ×16）→ `*out_linear`。
- 0x3622A `MOV [EDX],EAX`（EDX 是 0x36226 載入的第 4 個參數，DX 的低 16 bit）→ `*out_selector`。
- 0x36235 `MOV EAX,[EBX]` 讀回第 3 個參數剛寫的值，右移 12 求鎖定區域的起點線性位址 → `*out_segment`。
三個指標都是單一 uint32 的輸出位置，沒有其他位移的存取，不需要 struct。

`*out_segment` 存的不是段值本身，而是 real-mode far pointer（段值在高 16 bit、位移 0；0x36206 `SHL EAX,0x10`），0x36237 右移 12 才得到線性位址（段值 ×16）。src/ 函式標頭註解「real-mode segment」改成 far pointer 的說法（見「## 套用」）；參數名稱 `out_segment` 屬函式介面命名，交給逐函式改寫（見「## 交出的事項」）。

## 型別、長度、邊界與依據

- 四個功能號都以 `MOV dword ptr [ESP],imm32` 寫進 `union REGS` 的 32 bit eax 槽（0x361D4、0x36258、0x362A0、0x3630D）。src/ 寫成 `in_r.x.eax = DPMI_…;`，是對 `unsigned int` 的指派，不牽涉比較的號性；enum 常數換掉字面值後產生同一條指令。
- 0xFFFF 三處都是 32 bit `AND r32,imm32`（0x3620F、0x36221、0x362C2），結果以 dword 寫出（0x3621B 前先 `SHL EAX,4`、0x3622A、0x362C8）。src/ 以 `uint32` 運算，維持不變。
- 三個輸出指標的存取都是 dword（`MOV [r32],EAX`、`MOV EAX,[EBX]`），src/ 的 `uint32 *` 正確。
- `enum dpmi_function` 的最大值 0x0601 放得下 16 bit；Ghidra 中目前沒有名為 dpmi 的資料型別（search_data_types "dpmi" 無結果），由 ghidra_apply.py 新建。本設計沒有參數、回傳或欄位以 `/* enum dpmi_function */` 註明，不涉及 enum 大小。
- 本單位沒有全域，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄的「## 交出的事項」中沒有指名本單位、本單位候選 key 或位址 0x361D4、0x3620F、0x36221、0x36209、0x3621B、0x3622A、0x36235、0x36258、0x362A0、0x362C2、0x3630D 的項目；`params_util_dpmi` 在「## 設計」中提到 0x362C2 由本單位處理並推論本單位應同樣保留字面，本設計核對 0x362C2 `AND EDX,0xffff`（區域長度的低 16 bit，0x362C8 寫進 +0x14 edi）後同意，保留字面。

## 重大翻案

- `src/util/dpmi.c` 的 `fd2_dpmi_alloc_dos_memory` 標頭註解說第 3 個輸出是「real-mode segment」，其實寫入的是段值左移 16 的 real-mode far pointer（段值:0000），讀回後右移 12 才是線性位址。依據：00036206, 00036209, 00036235, 00036237

## 交出的事項

- 給逐函式改寫（`fd2_dpmi_alloc_dos_memory`、`fd2_dpmi_unlock_region`）：參數名稱與內容不符。`fd2_dpmi_alloc_dos_memory` 的第 3 個參數 `out_segment` 收的是 real-mode far pointer（0x36206、0x36209），可改名為表示 far pointer 的名稱；`fd2_dpmi_unlock_region` 的參數 `page_start`／`page_end` 與 `fd2_dpmi_lock_region` 一樣是線性位址而不是頁號（0x362F4-0x3630C 與 0x36287-0x362A0 同樣以最小值當 BX:CX 基底、差加 1 當長度，0x36314 跳進同一段尾段），可改成與 lock 相同的 `region_start`／`region_end`。參數改名要 src/ 與 Ghidra 兩邊一起改，不在資料物件設計的範圍。

## 套用

1. `src/include/util.h`：在 `#pragma pack(1)` 那一行（`enum pathfind_result` 的結尾 `};` 之後的第一個 `#pragma pack(1)`）之前插入下面整段，前後各留一個空行：

```c
/* DPMI (INT 31h) function numbers, written into AX before int386(INT_DPMI, ...)
 * by the wrappers of src/util/dpmi.c. */
enum dpmi_function {
    DPMI_ALLOC_DOS_MEMORY     = 0x0100, /* allocate a DOS memory block: BX = paragraphs; returns AX = real-mode segment, DX = selector */
    DPMI_FREE_DOS_MEMORY      = 0x0101, /* free a DOS memory block: DX = selector */
    DPMI_LOCK_LINEAR_REGION   = 0x0600, /* lock a linear region: BX:CX = linear address, SI:DI = size in bytes */
    DPMI_UNLOCK_LINEAR_REGION = 0x0601  /* unlock a linear region: same registers as DPMI_LOCK_LINEAR_REGION */
};
```

2. `src/util/dpmi.c`：
   - `fd2_dpmi_alloc_dos_memory` 中 `    in_r.x.eax = 0x100;` 改成 `    in_r.x.eax = DPMI_ALLOC_DOS_MEMORY;`。
   - `fd2_dpmi_free_dos_memory` 中 `    in_r.x.eax = 0x101;` 改成 `    in_r.x.eax = DPMI_FREE_DOS_MEMORY;`。
   - `fd2_dpmi_lock_region` 中 `    in_r.x.eax = 0x600;` 改成 `    in_r.x.eax = DPMI_LOCK_LINEAR_REGION;`。
   - `fd2_dpmi_unlock_region` 中 `    in_r.x.eax = 0x601;` 改成 `    in_r.x.eax = DPMI_UNLOCK_LINEAR_REGION;`。
   - 標頭註解 ` * Outputs linear address, real-mode segment, selector handle.` 改成 ` * Outputs linear address, real-mode far pointer (segment << 16, offset 0),` 與下一行 ` * selector handle.` 兩行。
   - 三個 `& 0xFFFF` 不改。
3. tests/ 沒有引用要改的名稱，不必改。FD2.EXE 應 identical（只是字面值換成同值的 enum 常數與註解）。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_SUB | 0xffff | 1 | 0xFFFF | 000362c2, 000362c8 | 區域長度拆成 SI:DI 的低半字遮罩，lock 與 unlock 共用尾段，保留字面 |
| local:fd2_dpmi_alloc_dos_memory:local_14 | 0xffff | 1 | 0xFFFF | 0003621d, 00036221, 0003622a | DPMI 0x100 回傳 DX 的 selector 低半字遮罩，保留字面 |
| local:fd2_dpmi_alloc_dos_memory:local_20 | 0xffff | 1 | 0xFFFF | 0003620b, 0003620f, 00036214 | DPMI 0x100 回傳 AX 的段值低半字遮罩，保留字面 |
| local:fd2_dpmi_alloc_dos_memory:local_3c | 0x100 | 1 | DPMI_ALLOC_DOS_MEMORY | 000361d4, 000361e8-000361ef | INT 31h 功能號：配置 DOS 記憶體區塊 |
| local:fd2_dpmi_free_dos_memory:UNNAMED | 0x101 | 1 | DPMI_FREE_DOS_MEMORY | 00036258, 00036271-00036278 | INT 31h 功能號：釋放 DOS 記憶體區塊 |
| local:fd2_dpmi_lock_region:local_38 | 0x600 | 1 | DPMI_LOCK_LINEAR_REGION | 000362a0, 000362d1-000362d8 | INT 31h 功能號：鎖定線性區域 |
| local:fd2_dpmi_unlock_region:local_38 | 0x601 | 1 | DPMI_UNLOCK_LINEAR_REGION | 0003630d, 00036314, 000362d1-000362d8 | INT 31h 功能號：解除鎖定線性區域，經共用尾段呼叫 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00036209:W | *out_segment | 第 3 個參數指向的 uint32：成功時寫入 real-mode far pointer（AX<<16） |
| M:0003621b:W | *out_linear | 第 2 個參數指向的 uint32：成功時寫入線性位址（段值 ×16） |
| M:0003622a:W | *out_selector | 第 4 個參數指向的 uint32：成功時寫入 selector（DX 低 16 bit） |
| M:00036235:R | *out_segment | 讀回剛寫的 far pointer，右移 12 求鎖定區域起點 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000361d4:1 | DPMI_ALLOC_DOS_MEMORY | INT 31h 功能號：配置 DOS 記憶體區塊 |
| M:00036209:W | *out_segment | 第 3 個參數指向的 uint32：成功時寫入 real-mode far pointer（AX<<16） |
| I:0003620f:1 | 0xFFFF | DPMI 0x100 回傳 AX 的段值低半字遮罩，保留字面 |
| M:0003621b:W | *out_linear | 第 2 個參數指向的 uint32：成功時寫入線性位址（段值 ×16） |
| I:00036221:1 | 0xFFFF | DPMI 0x100 回傳 DX 的 selector 低半字遮罩，保留字面 |
| M:0003622a:W | *out_selector | 第 4 個參數指向的 uint32：成功時寫入 selector（DX 低 16 bit） |
| M:00036235:R | *out_segment | 讀回剛寫的 far pointer，右移 12 求鎖定區域起點 |
| I:00036258:1 | DPMI_FREE_DOS_MEMORY | INT 31h 功能號：釋放 DOS 記憶體區塊 |
| I:000362a0:1 | DPMI_LOCK_LINEAR_REGION | INT 31h 功能號：鎖定線性區域 |
| I:000362c2:1 | 0xFFFF | 區域長度拆成 SI:DI 的低半字遮罩，lock 與 unlock 共用尾段，保留字面 |
| I:0003630d:1 | DPMI_UNLOCK_LINEAR_REGION | INT 31h 功能號：解除鎖定線性區域，經共用尾段呼叫 |
