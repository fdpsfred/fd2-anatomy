# 不透明原始像素精靈的逐次呼叫計數

`fd2_blit_sprite_raw_with_header`（`src/gfx/blitspr.c`，0x4E9BB）把一張 `image_header` 加寬 × 高 byte 原始像素的圖逐列複製到目的區，值為 0 的像素也照寫。執行的指令與字串重複次數只取決於圖的標頭：高度（0x4E9CD 讀出）是列迴圈的次數（0x4E9D4-0x4E9DF），寬度（0x4E9C8 讀出）是每列 `REP MOVSB`（0x4E9D8）的重複次數。像素的值不影響路徑，因為 `REP MOVSB` 原樣搬移；目的位址與列距也不影響，列距只在 0x4E9DB 加到 EDI。

驅動的圖取自介面精靈表（FDOTHER.DAT 第 5 項，`data_fd2_ui_anim_sprite_sheet_ptr`）。這張表由 `main` 在啟動時載入（0x25CE5-0x25CFA），之後沒有程式改寫指標，所以任何一張快照都有。這個函式唯一的呼叫者 `fd2_blit_sheet_sprite_at_offset` 從表 +6 起的 dword 位移表取圖（0x16867-0x1686F），編號從 0 起算。驅動取的十張都是遊戲以這個函式畫的圖：

| 編號 | 寬 × 高 | 圖 |
| --- | --- | --- |
| 1 | 3 × 3 | 對話框框線的左上角 |
| 5 | 16 × 3 | 對話框上緣的第一格 |
| 0xA | 3 × 16 | 對話框左緣的中間格 |
| 0xD | 16 × 16 | 對話框的底 |
| 0x12 | 14 × 10 | 等待按鍵的提示箭頭 |
| 0x17 | 1 × 5 | HP 條的左端 |
| 0x35 | 29 × 24 | 狀態面板的陣營旗（非敵方） |
| 0x37 | 24 × 20 | 狀態圖示（中毒） |
| 0x3B | 24 × 20 | 武器的道具框 |
| 0x40 | 21 × 8 | 攻擊力數值前的標籤 |

遊戲還以這個函式畫兩種寬高不在驅動中的圖：法術清單的 MP 標籤（介面精靈表第 0x5C 張，20 × 8，0x1CF72），與價格前的金幣（選單畫面圖集 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` 第 0xF 張，6 × 8，0x2DEAF、0x30B4A）。它們走同一條路徑，只有重複次數不同。遊戲畫的圖沒有寬或高為 0 的；依 asm，寬為 0 時每列不複製，高為 0 時會畫 65536 列。

前五個呼叫畫到工作區的戰場視窗左上角，列距是工作區的 `WORK_AREA_PITCH`（0x1C8）；後五個畫到測試緩衝區，列距是 320 寬畫面的 `SCREEN_PITCH`（0x140）。遊戲兩種列距都用，但畫到工作區的只有 HP／MP 條的段（戰鬥面板 0x1E69F、0x1E6BC、0x1E710 與狀態面板 0x18C14），其他圖都用 0x140；列距不影響路徑，所以驅動不照各張圖在遊戲中的列距搭配。函式不讀遊戲狀態，只用 CH02 待命一張快照。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_sprite_raw_with_header` | 圖起點 4 bytes（標頭）的雜湊 | 路徑只取決於 0x4E9C8、0x4E9CD 兩個 `LODSW` 讀出的寬與高；像素由 `REP MOVSB` 原樣搬移，不影響指令與重複次數。目的（第 1 個參數）與列距（第 3 個參數）只決定寫到哪裡（0x4E9BF、0x4E9DB），不列入 |

```timing
snapshots idle 2
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xa] 0x1C8
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x1a] 0x1C8
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x2e] 0x1C8
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x3a] 0x1C8
call fd2_blit_sprite_raw_with_header *data_fd2_graphics_work_area_ptr+0x8088 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x4e] 0x1C8
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x62] 0x140
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xda] 0x140
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xe2] 0x140
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0xf2] 0x140
call fd2_blit_sprite_raw_with_header buf1 *data_fd2_ui_anim_sprite_sheet_ptr+[*data_fd2_ui_anim_sprite_sheet_ptr+0x106] 0x140
track fd2_blit_sprite_raw_with_header arg0:x arg1:h4 arg2:x
```
