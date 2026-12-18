# 透明原始像素精靈的設定與繪製迴圈的逐次呼叫計數

`fd2_blit_sprite_with_stride_setup` 與 `fd2_blit_sprite_with_stride_loop`（`src/gfx/blitspr.c`）把一張 `image_header` 加寬 × 高 byte 原始像素的圖畫到目的緩衝區，值為 0 的像素不寫。設定函式只把列距的低 16 位元存進 `data_fd2_graphics_glyph_blit_state.pitch`（0x4E9F1），再以 EDI、ESI 傳目的與圖呼叫繪製迴圈（0x4E9F7）。執行的指令只取決於圖：標頭的寬高決定兩層迴圈的次數（0x4E9FF-0x4EA06、0x4EA15、0x4EA25），每個像素是否為 0 決定 0x4EA1D 的寫入執行與否（0x4EA19-0x4EA1B）；目的位址、列距與目的原有的內容都不影響路徑（列距只在 0x4EA23 加到 EDI）。

輸入是對話框精靈表（FDOTHER.DAT 第 2 項，`data_fd2_menu_dialog_box_sprite_sheet_ptr`，遊戲啟動時由 `main` 載入，所以任何一張快照都有）中遊戲真正畫的圖：是否確認框與設定選單的選項框都從這張表取圖、以這個函式畫（`src/dialog/dialog.c`、`src/ui_menu/menucfg.c`）。表開頭是每張圖相對表起點的 dword 位移，78 張圖都是未壓縮的原始像素：寬 24、高 20 的圖有一般的（4 個像素為 0）與全部為 0 的兩種，第 48、49、51、52 張是寬 24、高 16、沒有 0 的像素。驅動取第 0、1、2 張（一般）、第 11、47、50 張（全部為 0）、第 48、49 張（高 16）與最後一張第 77 張（全部為 0，結尾就是表的結尾），涵蓋寫入與跳過兩條路徑與兩種高度。目的照遊戲的兩種用法：工作區（列距 `WORK_AREA_PITCH` = 0x1C8）與 320 寬的緩衝區（列距 `SCREEN_PITCH` = 0x140）。函式不讀遊戲狀態，只用 CH02 待命一張快照。

寬或高為 0 的圖（2^32 個像素一列、65536 列）不在真實資料中，不放進規格。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_sprite_with_stride_setup` | 圖資料開頭 0x1E4 bytes 的雜湊 | 最大的圖是 4 + 24 × 20 = 0x1E4 bytes，全部涵蓋；最後一張圖正好結束在表的結尾（0x914C + 0x1E4 = 0x9330），雜湊不讀過表的結尾。目的與列距不影響路徑 |
| `fd2_blit_sprite_with_stride_loop` | 入口的 ESI 所指的 0x1E4 bytes | ESI 就是設定函式傳入的圖起點（0x4E9EB），理由同上；入口的 EDI（目的）不列入，它不影響路徑，列距來自全域、只加到 EDI |

```timing
snapshots idle 2
call fd2_blit_sprite_with_stride_setup *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr] 0x1C8
call fd2_blit_sprite_with_stride_setup *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0x4] 0x1C8
call fd2_blit_sprite_with_stride_setup *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0x8] 0x1C8
call fd2_blit_sprite_with_stride_setup *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0x2c] 0x1C8
call fd2_blit_sprite_with_stride_setup *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0xbc] 0x1C8
call fd2_blit_sprite_with_stride_setup buf1 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0xc0] 0x140
call fd2_blit_sprite_with_stride_setup buf1 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0xc4] 0x140
call fd2_blit_sprite_with_stride_setup buf1 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0xc8] 0x140
call fd2_blit_sprite_with_stride_setup buf1 *data_fd2_menu_dialog_box_sprite_sheet_ptr+[*data_fd2_menu_dialog_box_sprite_sheet_ptr+0x134] 0x140
track fd2_blit_sprite_with_stride_setup arg0:x arg1:h0x1E4 arg2:x
track fd2_blit_sprite_with_stride_loop reg:ESI:h0x1E4
```
