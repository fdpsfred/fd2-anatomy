# tests/timing/animate_warp_portal_open_at.md

判斷者：agent
commit：a63c87353

## L3-3 1:a0dfe1868e5e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個參數的名稱、檔案、位址 | ghidra 0x22470 fd2_animate_warp_portal_open_at；src src/spell/spellcin.c:667-668 fd2_animate_warp_portal_open_at | 保留 | |
| 11 個畫格，每格畫完後等 1 個 BIOS tick，格長是繪製時間向上取整到 tick 邊界 | ghidra 0x2252E-0x2253C fd2_animate_warp_portal_open_at；ghidra 0x17AB7-0x17ADD fd2_wait_n_bios_ticks | 修改 | 原寫「取整」；等待從呼叫當時的 tick 算起、等到下一次前進，是向上取整 |
| 每格依序還原工作區、畫精靈、重畫單位、拷到畫面 | ghidra 0x22498-0x224A7, 0x224EE-0x224FD, 0x22502-0x22526 fd2_animate_warp_portal_open_at | 保留 | |
| 精靈是第 0x72～0x7C 項 | ghidra 0x22489-0x22496 fd2_animate_warp_portal_open_at；data FDOTHER.DAT[6]+0x1ce-0x1f9；run 解 FDOTHER.DAT 第 6 筆的位移表，這 11 項都是有效的精靈（寬 12～24、高 21～23） | 修改 | 新增：補明畫的是哪些精靈 |
| 除了等待與重畫單位都照常執行並計入 | repo tests/timing/animate_warp_portal_open_at.md；repo tools/timing/spec.md | 修改 | 原寫「除了重畫單位都照常執行」，漏說等待也不執行 |

## L5-5 1:4a5ef92182c6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照直接呼叫兩次，圖塊是視窗中欄 6、列 4 與左上角的格子 | repo tools/timing/spec.md；ghidra 0x224AF-0x224CB fd2_animate_warp_portal_open_at；run `parse_spec` 解析規格：idle 2、2 個 call，圖塊是視窗原點加（6, 4）與視窗原點 | 修改 | 原寫「視窗內的兩格」，補明是哪兩格 |
| 精靈表由 `main` 在啟動時載入，快照中已經有 | ghidra 0x25D19-0x25D2E main；src src/life/main.c:113-116 main | 修改 | 補上載入的函式與位址 |
| 每次呼叫把 11 個精靈各畫一次，本函式沒有走不到的路徑 | ghidra 0x22482-0x22546 fd2_animate_warp_portal_open_at | 修改 | 新增：規格要寫明路徑的涵蓋情形 |

## L7-7 1:26433d6e49c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照是內容全 0 的測試緩衝區 0；函式只把它整塊複製進工作區，精靈解碼與拷貝都不看目的地原有的內容 | ghidra 0x22498-0x224A7 fd2_animate_warp_portal_open_at；ghidra 0x4E85B-0x4E892 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E916-0x4E92B；ghidra 0x373C4-0x37415 memmove；ghidra 0x11ECE-0x11EE7 fd2_blit_rectangle；repo tools/timing/spec.md | 修改 | 補上位址 |
| `memmove` 走來源較高的路徑；來源較低時每次還原多三條，規格沒有走到 | ghidra 0x373D2-0x373FE memmove；ghidra 0x2227E-0x2228D, 0x222C8-0x222D1 fd2_animate_warp_teleport_char；repo tools/timing/spec.md | 修改 | 新增：`memmove` 依兩塊緩衝區的位址先後選路徑，沒有走到的路徑要寫明 |

## L9-12 4:5a554ed51601

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等 BIOS tick 前進，模擬器中 tick 不會動 | ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 | |
| 每格重畫存活的單位，工作量隨動畫相位改變 | ghidra 0x224FD fd2_animate_warp_portal_open_at；ghidra 0x127B9-0x127DE fd2_composite_all_chars_overlay；ghidra 0x127F1-0x12810, 0x128E7-0x12935 fd2_paint_char_sprite_at_world_pos | 修改 | 原寫「全部單位」；死亡的單位會跳過（0x127CC） |
| 計數由自己的規格負責；沒有回傳值，之後的路徑不看它畫的像素 | repo tests/timing/composite_all_chars_overlay.md；ghidra 0x224FD-0x22530 fd2_animate_warp_portal_open_at；ghidra 0x11ECE-0x11EE7 fd2_blit_rectangle | 修改 | 加上連結，並補上略過它不影響路徑的理由 |

## L14-16 3:a2746467258d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是第幾個驅動呼叫；唯一的條件跳躍是固定 11 次的迴圈，精靈只由格數決定 | ghidra 0x22489-0x22496, 0x22538-0x2253C fd2_animate_warp_portal_open_at；repo tools/timing/spec.md | 修改 | 補上精靈也不隨參數改變；精靈的內容決定解碼的路徑 |
| 圖塊座標只決定寫入位址；快照是 `memmove` 的來源，兩邊都是緩衝區 0 | ghidra 0x22498-0x224E9 fd2_animate_warp_portal_open_at；ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md | 修改 | 原寫快照不影響路徑；它的位址會影響 `memmove` 的路徑，因此改寫成兩邊位址相同、不必列入 |

## L18-25 8:b701c1e74ef7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命、兩次呼叫的三個參數、marker、stub、指紋，與正文相同；函式有自己的 `RET`，不需要 epilogue | repo tools/timing/spec.md；ghidra 0x22542-0x22546 fd2_animate_warp_portal_open_at；run `parse_spec` 解析成功，1 張快照、2 個驅動呼叫、1 個 marker、1 個 stub、4 個指紋項 | 保留 | |
