# tests/timing/stride_sprite_blit.md

判斷者：agent
commit：e5605b880

## L3-3 1:db9ea029330e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式的位址與所在檔案；圖是 `image_header` 加寬 × 高 byte 原始像素，值為 0 的像素不寫 | ghidra 0x4E9E4-0x4E9FE fd2_blit_sprite_with_stride_setup；ghidra 0x4E9FF-0x4EA29 fd2_blit_sprite_with_stride_loop；src src/gfx/blitspr.c:1705-1732 fd2_blit_sprite_with_stride_loop；src src/gfx/blitspr.c:2861-2866 fd2_blit_sprite_with_stride_setup | 修改 | 補上兩個函式的位址 |
| 設定函式只存列距的低 16 位元，再以 EDI、ESI 傳目的與圖並呼叫繪製迴圈 | ghidra 0x4E9E8-0x4E9F7 fd2_blit_sprite_with_stride_setup | 保留 | |
| 寬高決定兩層迴圈的次數，像素是否為 0 決定寫入執行與否 | ghidra 0x4E9FF-0x4EA06, 0x4EA15, 0x4EA19-0x4EA20, 0x4EA25-0x4EA27 fd2_blit_sprite_with_stride_loop | 修改 | 只補上每個像素的 `LOOP` 位址 0x4EA20 |
| 目的位址、列距與目的原有的內容不影響路徑，列距只加到 EDI | ghidra 0x4EA0D, 0x4EA14, 0x4EA1D-0x4EA23 fd2_blit_sprite_with_stride_loop | 保留 | 沒有分支看它們，也沒有指令讀目的 |

## L5-9 4:ed969460bcc2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖取自 FDOTHER.DAT 第 2 項，由 `main` 在啟動時載入，之後沒有程式改寫這個指標 | ghidra 0x25C97-0x25CAC main；ghidra 0x53A89 data_fd2_menu_dialog_box_sprite_sheet_ptr | 修改 | 補上位址與「沒有別的程式改寫指標」這個理由（寫入只有 0x25CAC 一處） |
| 十字選單與是否確認框的選項框都從這張表取圖、以這個函式畫 | ghidra 0x17513-0x1752B fd2_open_cross_menu_with_slide；ghidra 0x1775B-0x17773 fd2_close_cross_menu_with_slide；ghidra 0x17A2E-0x17A52 fd2_repaint_cross_menu_icons；ghidra 0x198A9-0x198C1 fd2_animate_dialog_page_advance_collapse；ghidra 0x19A9C-0x19AB4, 0x19CE4-0x19CFC fd2_dialog_yes_no_prompt_loop | 修改 | 原寫「設定選單的選項框」；用這些函式的是五個十字選單，設定選單只是其中一個 |
| 表的開頭是 dword 位移，78 張都是未壓縮的原始像素，高度只有 20 與 16 兩種 | data FDOTHER.DAT[2]+0x0-0x932F；run 自寫腳本：78 張圖的 4 + 寬 × 高都剛好到下一張的起點，74 張 24 × 20、4 張 24 × 16（第 48、49、51、52 張） | 修改 | 刪掉第 51、52 張的列舉，規格沒有用到它們；補上編號從 0 起算 |
| 第 0、1、2 張各有 4 個像素為 0，是行動選單「攻擊」的三張圖，遊戲都會畫 | data FDOTHER.DAT[2]+0x138-0x6E3；ghidra 0x51ED5；ghidra 0x18DE5, 0x18E38, 0x18F22-0x18FC6 fd2_player_inline_action_menu_dispatch；ghidra 0x17A60-0x17A85 fd2_repaint_cross_menu_icons | 修改 | 補上這三張圖在遊戲中的用途；沒有武器或射程內沒有敵人時「攻擊」停用，畫第 2 張 |
| 第 48、49 張沒有 0 的像素，是是否確認框左邊的選項框，遊戲會畫 | data FDOTHER.DAT[2]+0x5BF8-0x5EFF；ghidra 0x51EED；ghidra 0x19AFB, 0x19D0A-0x19D2C fd2_dialog_yes_no_prompt_loop | 修改 | 補上這兩張圖在遊戲中的用途 |
| 第 11、47、50、77 張全部為 0，遊戲選不到 | data FDOTHER.DAT[2]；ghidra 0x51E9F, 0x51EAF, 0x51ED5, 0x51EE5, 0x51EED, 0x51EF5, 0x51F05, 0x53EF2-0x53F41；ghidra 0x172C4-0x17318 fd2_game_options_menu_loop；ghidra 0x18A72；ghidra 0x18DE5, 0x18E38, 0x18E83, 0x18EA0, 0x18EC8 fd2_player_inline_action_menu_dispatch；ghidra 0x19E71, 0x19EA4 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x1BC58 fd2_item_command_menu_dispatch；ghidra 0x178D7-0x178E6 fd2_wait_input_with_dialog_repaint；ghidra 0x198A5, 0x19A98, 0x19D0A-0x19D2C | 修改 | 原寫驅動的圖都是「遊戲真正畫的圖」。這四張是第 3、15、16、25 組的第三張；停用旗標的初值都是 0，只會寫到第 0、1、2、9、13、14 組的選項，是否確認框（第 16、17 組）只取前兩張 |
| 第 77 張是最後一張，結尾就是表的結尾 | data FDOTHER.DAT[2]+0x914C-0x932F | 保留 | |

## L11-13 2:291445e680c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列距 0x1C8 是遊戲畫這張表時用的，畫到工作區 | ghidra 0x1751E, 0x17766, 0x17A47, 0x198B4, 0x19AA7, 0x19CEF；src src/include/gfx.h:47 | 修改 | 補上哪幾張用這個列距；讀這張表的六處呼叫都傳 0x1C8 |
| 列距 0x140 在遊戲中用於城鎮設施選單的選項與對話開啟、關閉動畫的精靈，不是這張表的圖 | ghidra 0x2D75F fd2_animate_town_menu_options_spread；ghidra 0x2D8D7 fd2_wait_input_with_town_menu_blink；ghidra 0x2DA64 fd2_render_town_menu_panels；ghidra 0x16657 fd2_play_dialog_open_animation；ghidra 0x16C1A fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x15EF5-0x15EFF fd2_blit_indexed_sprite_with_alloc；src src/include/gfx.h:15 | 修改 | 原寫「目的照遊戲的兩種用法」，會讓人以為遊戲也以 0x140 畫這張表；那些圖取自另外兩張表（0x54147、0x53A81） |
| 函式不讀遊戲狀態，只用一張快照 | ghidra 0x4E9E4-0x4E9FE fd2_blit_sprite_with_stride_setup；ghidra 0x4E9FF-0x4EA29 fd2_blit_sprite_with_stride_loop | 保留 | |
| 寬為 0 時一列 2^32 個像素，高為 0 時 65536 列；這張表沒有這種圖 | ghidra 0x4EA09, 0x4EA15, 0x4EA20, 0x4EA25 fd2_blit_sprite_with_stride_loop；data FDOTHER.DAT[2] | 修改 | 原寫「不在真實資料中」；查過的是這張表，改成只說這張表 |

## L15-20 5:e877733059d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定函式的指紋取圖開頭 0x1E4 bytes：最大的圖剛好 0x1E4 bytes，最後一張不讀過表的結尾 | data FDOTHER.DAT[2]；ghidra 0x4E9FF-0x4EA18 fd2_blit_sprite_with_stride_loop；run 自寫腳本：78 張圖的位移加 0x1E4 都不超過表的大小 0x9330 | 修改 | 補上高 16 的圖是 0x184 bytes，多取的是下一張圖的開頭 |
| 目的與列距不影響路徑，不列入 | ghidra 0x4EA0D, 0x4EA1D, 0x4EA23 fd2_blit_sprite_with_stride_loop | 保留 | |
| 繪製迴圈的 ESI 就是設定函式傳入的圖起點，EDI 與全域的列距不影響路徑 | ghidra 0x4E9E8-0x4E9F7 fd2_blit_sprite_with_stride_setup；ghidra 0x4E9FF, 0x4EA0D, 0x4EA23 fd2_blit_sprite_with_stride_loop | 保留 | |

## L22-35 14:4d7a6642515a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、九個呼叫（前五個是第 0、1、2、11、47 張，畫到工作區視窗左上角、列距 0x1C8；後四個是第 48、49、50、77 張，畫到緩衝區 1、列距 0x140）與兩行 `track`，與正文相同 | repo tools/timing/spec.md；src src/include/gfx.h:15,47-49；data FDOTHER.DAT[2]+0x0-0x137；run `tools/timing/timing.py` 的 `parse_spec` 讀入成功，位移欄 0x0、0x4、0x8、0x2c、0xbc、0xc0、0xc4、0xc8、0x134 都是 4 × 圖號 | 保留 | |
