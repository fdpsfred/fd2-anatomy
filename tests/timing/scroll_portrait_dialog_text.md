# 肖像對話文字區上捲一行的逐次呼叫計數

`fd2_scroll_portrait_dialog_text_up_one_line()`（`src/dialog/dialog.c`，原版 0x16E24）把肖像對話框的文字區往上捲一行。它在文字已經排到最下面一行時才被呼叫（0x15FEC、0x16341、0x1E568），兩種計時快照都不會呼叫到，所以從 CH02 待命快照直接呼叫三次。

函式沒有參數，路徑只由 `data_fd2_dialog_active_portrait_blit_offset` 決定（0x16E31、0x16E3D、0x16E4D），所以每次呼叫前先寫入它的值，三個值涵蓋全部路徑：

- 0x728（`DIALOG_PORTRAIT_POS_TOP`，開上方對話框時在 0x16174、0x16397 寫入）：文字區的起點是 0xA0B4F（0x16E59）。
- 0x9017（`DIALOG_PORTRAIT_POS_BOTTOM`，開下方對話框時在 0x1625E、0x16413、0x19660 寫入）：文字區的起點是 0xA951F（0x16E60）。
- 0（對白開啟的對話框關閉後在 0x164D7 寫入）：0x16E47 直接跳到結尾，不搬移。遊戲中的呼叫者不會在這個值時呼叫它：對白在 0x15FCD-0x15FE3 與 0x16322-0x16338 先檢查過，升級與轉職的訊息則先由 `fd2_dialog_open_speaker_portrait` 寫入不是 0 的位置（0x19604-0x19660）。放進規格是為了走到這條路徑。

時序敏感的是 6 趟搬移（0x16E65-0x16F04）：直接改寫畫面，趟與趟之間沒有等待，捲動的長度完全由執行時間決定。函式只呼叫 `__CHK`、`memmove` 與 `memset`，都照常執行並計入；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_scroll_portrait_dialog_text_up_one_line` | `data_fd2_dialog_active_portrait_blit_offset` 的 4 bytes | 函式唯一讀取的遊戲變數。迴圈次數與每次搬移、填入的長度都是常數（0x16EB2、0x16E96、0x16EEC；0x16E69、0x16E9B、0x16EBF、0x16EF1）。`memset` 執行的指令還取決於目的位址的對齊（0x3DD16、0x3DD4B），目的位址由文字區的起點決定，所以上方與下方對話框的指令數不同，由這個值區分。畫面內容只被搬移，不影響執行的指令 |

```timing
snapshots idle 2
set data_fd2_dialog_active_portrait_blit_offset 0x28 0x07 0x00 0x00
call fd2_scroll_portrait_dialog_text_up_one_line
set data_fd2_dialog_active_portrait_blit_offset 0x17 0x90 0x00 0x00
call fd2_scroll_portrait_dialog_text_up_one_line
set data_fd2_dialog_active_portrait_blit_offset 0x00 0x00 0x00 0x00
call fd2_scroll_portrait_dialog_text_up_one_line
track fd2_scroll_portrait_dialog_text_up_one_line mem:data_fd2_dialog_active_portrait_blit_offset+0:4
```
