# 透明原始像素精靈的設定與繪製迴圈的逐次呼叫計數

`fd2_blit_sprite_with_stride_setup`（0x4E9E4）與 `fd2_blit_sprite_with_stride_loop`（0x4E9FF，都在 `src/gfx/blitspr.c`）把一張 `image_header` 加寬 × 高 byte 原始像素的圖畫到目的緩衝區，值為 0 的像素不寫。設定函式只把列距的低 16 位元存進 `data_fd2_graphics_glyph_blit_state.pitch`（0x4E9F1），再以 EDI、ESI 傳目的與圖，呼叫繪製迴圈（0x4E9F7）。執行的指令只取決於圖：標頭的寬高決定兩層迴圈的次數（0x4E9FF-0x4EA06、0x4EA15、0x4EA20、0x4EA25），每個像素是否為 0 決定 0x4EA1D 的寫入執行與否（0x4EA19-0x4EA1B）。目的位址、列距與目的原有的內容都不影響路徑（列距只在 0x4EA23 加到 EDI）。

圖取自對話框精靈表（`data_fd2_menu_dialog_box_sprite_sheet_ptr`，內容是 FDOTHER.DAT 第 2 項）。`main` 在遊戲啟動時載入它（0x25C97-0x25CAC），之後沒有別的程式改寫這個指標，所以任何一張快照都有。十字選單與是否確認框的選項框都從這張表取圖、以這個函式畫（`src/ui_menu/menucfg.c`、`src/dialog/dialog.c`）。表的開頭是每張圖相對表起點的 dword 位移，共 78 張（編號從 0 起算），都是未壓縮的原始像素。驅動依圖的內容選，涵蓋寫入與跳過兩條路徑與表中的兩種高度：

- 第 0、1、2 張寬 24、高 20，各有 4 個像素為 0，同時走寫入與跳過。它們是行動選單「攻擊」選項的三張圖，遊戲都會畫。
- 第 48、49 張寬 24、高 16，沒有 0 的像素，每個像素都寫入。它們是是否確認框左邊的選項框，遊戲會畫。
- 第 11、47、50、77 張寬 24、高 20，全部為 0，每個像素都跳過。它們是各組三張圖中的第三張（停用時的圖），所屬的選項不會停用，或是沒有停用狀態的是否確認框，所以遊戲選不到；放進來是為了單獨走跳過路徑。第 77 張是最後一張，結尾就是表的結尾。

目的用遊戲會傳給這個函式的兩種列距。第 0、1、2、11、47 張畫到工作區，列距 `WORK_AREA_PITCH`（0x1C8），遊戲畫這張表時都用它。第 48、49、50、77 張畫到測試緩衝區，列距 `SCREEN_PITCH`（0x140），遊戲以它畫的是城鎮設施選單的選項與對話開啟、關閉動畫的精靈，不是這張表的圖；列距不影響路徑，所以不影響計數。函式不讀遊戲狀態，只用 CH02 待命一張快照。

寬或高為 0 的圖會畫 2^32 個像素一列或 65536 列。這張表沒有這種圖，不放進規格。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_sprite_with_stride_setup` | 圖資料開頭 0x1E4 bytes 的雜湊 | 最大的圖是 4 + 24 × 20 = 0x1E4 bytes，全部涵蓋（高 16 的圖是 0x184 bytes，多取的是下一張圖的開頭）；最後一張圖正好結束在表的結尾（0x914C + 0x1E4 = 0x9330），雜湊不讀過表的結尾。目的與列距不影響路徑 |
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
