# tests/timing/slide_panel_down_step.md

判斷者：agent
commit：a3747fce9

## L3-3 1:1444fdbeefb5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；畫一格的三個步驟；86 列、每列 310 byte | ghidra 0x1974C-0x197E4 fd2_slide_panel_down_step；src src/anim/aniwalk.c:857-880 fd2_slide_panel_down_step | 修改 | 原文只寫由兩個函式呼叫它，補上它做什麼與原版位址 |

## L5-8 3:67dbaf749d94

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 配置三塊 64000 byte 的緩衝區，`malloc` 照常執行 | ghidra 0x1957A-0x195AB fd2_dialog_open_speaker_portrait；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：配置成功並跑完 | 保留 | |
| 滑入 6 格，`y_offset` 由 0xB1 遞減到 0x70 | ghidra 0x196A2-0x196C7 fd2_dialog_open_speaker_portrait；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：依序 0xB1、0xA4、0x97、0x8A、0x7D、0x70 | 修改 | 位址原本只寫算 `y_offset` 的兩條指令，改成整個迴圈 |
| 滑出 5 格，`y_offset` 由 0x7D 遞增到 0xB1 | ghidra 0x196D6-0x196FC fd2_close_battle_dialog_with_slide_out；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：依序 0x7D、0x8A、0x97、0xA4、0xB1 | 修改 | 原寫「0x7D～0xB1」，改成列出五個值；位址改成整個迴圈 |
| 之後把背景複製回 VGA、釋放三塊緩衝區 | ghidra 0x196FE-0x1973D fd2_close_battle_dialog_with_slide_out | 修改 | 原文漏了把背景複製回 VGA |

## L10-10 1:cfc45cf11f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 九個呼叫處都是這兩種迴圈之一，六個值是全部的輸入 | ghidra 0x196A2-0x196C7, 0x196D6-0x196FC, 0x2D326-0x2D34C, 0x2E172-0x2E197, 0x2E76E-0x2E793, 0x2E995-0x2E9BA, 0x30617-0x3063C, 0x30CF0-0x30D15, 0x312AE-0x312D3；run Ghidra 的函式參照查詢（0x1974C）：恰好這九處呼叫 | 修改 | 補上依據：九個呼叫處都看過 |
| 0x70 時 `JL` 成立、複製 86 列；其餘各格裁到畫面底端，兩條路徑都走到 | ghidra 0x1975D, 0x19779-0x19788 fd2_slide_panel_down_step；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫並記錄執行過的位址：本函式每條指令都有執行，兩個條件跳躍的兩側都有走到 | 修改 | 補上列數 |

## L12-12 1:9a52399d5c7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格之間沒有等待，滑動長度由這個函式的執行時間決定 | ghidra 0x196A9-0x196C7 fd2_dialog_open_speaker_portrait；ghidra 0x196DD-0x196FC fd2_close_battle_dialog_with_slide_out | 保留 | |
| 只呼叫 `__CHK` 與 `memmove` | ghidra 0x19751, 0x19771, 0x197C0, 0x197DB fd2_slide_panel_down_step | 修改 | 原寫「只呼叫 `memmove`」，漏了 `__CHK` |

## L14-14 1:7bb24c40c51b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `memmove` 依先後與重疊選路徑；規格中來源都比目的高，其餘路徑沒有走到 | ghidra 0x373D2-0x37411 memmove；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：工作區、背景、畫好的畫面在原版是 0x279018、0x29E788、0x2AE18C，重建版是 0x271018、0x296788、0x2A618C，`memmove` 沒有執行到的只有 0x373D8-0x373FC，0x373D4 的 `JZ` 從未成立 | 修改 | 新增：規格沒有走到的路徑要寫明 |
| 工作區是最先配置的一塊 | ghidra 0x1957A-0x195AB fd2_dialog_open_speaker_portrait；src src/rsrc/rsrc.c:555-601 fd2_dialog_open_speaker_portrait | 修改 | 新增 |

## L16-19 4:943f8cec367c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_load_dat_resource` 做檔案 I/O、回傳載入好的資源位址；肖像 0 就是 DATO.DAT 第 0 筆 | ghidra 0x111BA-0x112A4 fd2_load_dat_resource；ghidra 0x1966A-0x1967E fd2_dialog_open_speaker_portrait；data DATO.DAT[0] | 保留 | |
| `fd2_composite_battle_frame` 在滑出之後才呼叫 | ghidra 0x19740-0x19742 fd2_close_battle_dialog_with_slide_out；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：呼叫它時 11 次滑動都已結束 | 修改 | 補上呼叫的位址 |

## L21-21 1:4d91d33c4dae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用結尾 0x197E0 | ghidra 0x197E0 fd2_slide_panel_down_step；ghidra 0x16F04 fd2_scroll_portrait_dialog_text_up_one_line；repo tests/timing/shared_epilogue.tsv；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：每次呼叫原版都恰好多一條指令，字串重複相同 | 保留 | |

## L23-25 3:8c463ea69434

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列數只由 `y_offset` 決定 | ghidra 0x19779-0x19788, 0x197C9 fd2_slide_panel_down_step | 保留 | |
| 兩個指標只用來算複製的位址，兩邊位址不同但先後相同，`memmove` 走同一條路徑 | ghidra 0x1976D, 0x1979E, 0x197B4, 0x197D2 fd2_slide_panel_down_step；ghidra 0x373D2-0x373DD memmove；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫：兩邊每次複製都是來源較高、沒有重疊 | 修改 | 原寫「內容只被搬移」就不影響計數；`memmove` 會依位址的先後選路徑，補上先後相同這個條件，並加上 0x1976D |

## L27-36 10:4ff473f7dd34

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：快照、DATO.DAT 第 0 筆、兩個驅動呼叫、兩個替身、追蹤與共用結尾都與正文相同 | repo tools/timing/spec.md；data DATO.DAT[0]；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的兩個驅動呼叫（以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析）：11 次滑動 | 保留 | |
