# 肖像對話文字區上捲一行的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `fd2_scroll_portrait_dialog_text_up_one_line()`（`src/dialog/dialog.c`）三次。函式沒有參數，路徑只由 `data_fd2_dialog_active_portrait_blit_offset` 決定（0x16E31、0x16E3D、0x16E4D），所以每次呼叫前先寫入它的值，三個值涵蓋全部路徑：

- 0x728（`DIALOG_PORTRAIT_POS_TOP`，0x16174 寫入的值）：上方對話框，起點 0xA0B4F（0x16E59）。
- 0x9017（`DIALOG_PORTRAIT_POS_BOTTOM`，0x1625E 寫入的值）：下方對話框，起點 0xA951F（0x16E60）。
- 0（0x164D7 在對話框關閉後寫入的值）：0x16E47 直接跳到結尾，不搬移。

時序敏感的是 6 趟搬移（0x16E65-0x16F04）：直接改寫畫面，趟與趟之間沒有等待，捲動的長度完全由執行時間決定。函式只呼叫 `memmove` 與 `memset`，都照常執行並計入；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_scroll_portrait_dialog_text_up_one_line` | `data_fd2_dialog_active_portrait_blit_offset` 的 4 bytes | 函式唯一讀取的遊戲狀態；迴圈次數與每次搬移、填入的長度都是常數（0x16E69、0x16E96、0x16E9B、0x16EB2、0x16EBF、0x16EEC、0x16EF1），畫面內容只被搬移，不影響執行的指令 |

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

結果（CH02 待命快照）：兩邊各 3 次呼叫、3 種共同指紋，計數全部相等。
