# 對話框列帶滑動一格的逐次呼叫計數

`fd2_slide_panel_down_step(y_offset, dst_workspace, src_buffer)`（`src/anim/aniwalk.c`，原版 0x1974C）畫出畫面下方對話框列帶滑動的一格：把背景整個畫面複製到工作區，把列帶（最多 86 列，每列 310 byte）複製到工作區第 `y_offset` 列起，再把工作區複製到 VGA。

從 CH02 待命計時快照依序呼叫開啟與關閉對話框的兩個函式，由它們的畫格迴圈呼叫它：

- `fd2_dialog_open_speaker_portrait(0)`：配置三塊 64000 byte 的緩衝區（`malloc` 在快照的 heap 中照常執行），畫好對話框後滑入 6 格，`y_offset` 依序為 0xB1、0xA4、0x97、0x8A、0x7D、0x70（0x196A2-0x196C7）。
- `fd2_close_battle_dialog_with_slide_out()`：滑出 5 格，`y_offset` 依序為 0x7D、0x8A、0x97、0xA4、0xB1（0x196D6-0x196FC），再把背景複製回 VGA、釋放三塊緩衝區。

遊戲中呼叫它的九處都是這兩種迴圈之一，所以這六個值就是全部的輸入。函式的兩條路徑都走到：0x70 時列帶完整在畫面內（0x19781 的 `JL` 成立），複製 86 列；其餘各格的列數裁到畫面底端（0x19783）。

時序敏感的是整個函式：畫格之間沒有任何等待，滑動的長度由它的執行時間決定。它只呼叫 `__CHK` 與 `memmove`，都照常執行並計入。

`memmove` 依來源與目的的先後及是否重疊選路徑（0x373D2-0x373DD）。工作區是三塊緩衝區中最先配置的，在快照的 heap 中位址最低，又比 VGA 高，所以每次複製的來源都比目的高，由 0x373D6 直接跳到往前複製；其餘路徑（0x373D8-0x373FC，以及兩者相同時的 0x373D4）沒有走到。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（DATO.DAT 第 0 筆肖像資源） | 開啟時讀肖像，要做檔案 I/O；回傳載入好的資源位址 |
| `fd2_composite_battle_frame` | 無 | 關閉後重畫戰場，在滑出之後才呼叫（0x19742），不影響被追蹤的函式 |

套用的紀錄：共用結尾（0x197E0）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_slide_panel_down_step` | `y_offset` 的值 | 複製的列數只由它決定（0x19779-0x19788、0x197C9）；兩個緩衝區指標只用來算複製的位址（0x1976D、0x1979E、0x197B4、0x197D2），兩邊的 heap 位址不同，但先後順序相同，`memmove` 走同一條路徑，內容只被搬移 |

```timing
snapshots idle 2
dat fd2_game_files/DATO.DAT 0 buf1
call fd2_dialog_open_speaker_portrait 0
call fd2_close_battle_dialog_with_slide_out
stub fd2_load_dat_resource eax=buf1
stub fd2_composite_battle_frame
track fd2_slide_panel_down_step arg0:v arg1:x arg2:x
epilogue fd2_slide_panel_down_step
```
