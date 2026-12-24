# rest_anim_aniend
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 34 筆必要候選都在 `src/anim/aniend.c` 的四個函式裡，分成下列幾類。

1. **`fd2_title_attract_and_main_menu`（0x1F894）的標題捲動面板：新增 `enum attract_scroll`（anim.h）與 `FDOTHER_ATTRACT_SCROLL_SEGMENTS`（rsrc.h）。**
   - 0x1F9FC-0x1FA12 `malloc(0x396C0)` 後清零，存進 EDI。0x1FA1A-0x1FA55 是迴圈：ESI 從 0 起，0x1FA1E `LEA EAX,[ESI+0x45]` 推入當 `fd2_load_dat_resource` 第 3 個參數（FDOTHER.DAT 資源編號，0x1FA26 推入 0x51A4D 的檔名），0x1FA3F `IMUL EBX,ESI,0x93` 推入當 `fd2_rle_blit_sprite` 第 3 個參數（目的列號），目的是 EDI、列距 0x140（0x1FA39-0x1FA3E）；0x1FA52 `CMP ESI,0x5`／0x1FA55 `JL`。所以面板由 FDOTHER.DAT 0x45～0x49 五張圖一張接一張往下排，每張相隔 0x93 列，面板共 5 × 0x93 = 735 列（0x396C0 / 0x140 = 735，與配置大小相符）。
   - 資源編號起點 0x45 加進 `enum fdother_resource`：`FDOTHER_ATTRACT_SCROLL_SEGMENTS = 0x45`（param_fd2_load_dat_resource 已審核的交出事項建議成為該 enum 的成員）。段數 5 與段距 0x93 是同一個面板的版面，訂成 `ATTRACT_SCROLL_SEGMENT_COUNT = 5`、`ATTRACT_SCROLL_SEGMENT_ROWS = 0x93`。每張圖實際的高度要讀 FDOTHER.DAT 才知道，asm 只說明相隔 0x93 列，所以名稱與註解都說「相隔的列數」。
   - 0x1FA85 `MOV ESI,0x217`，0x1FA8C `DEC ESI`、0x1FA8D-0x1FA8F `TEST ESI,ESI`／`JL` 小於 0 時結束；每圈 0x1FAA4-0x1FABB 把面板 `ESI × 0x140` 起的 200 列搬到畫面。0x217 = 535 = 735 − 200，是面板最下面一屏的列號；0x1FAC3 `CMP ESI,0x217`／`JNZ` 只在第一圈淡入。兩處同一個量，訂成 `ATTRACT_SCROLL_START_ROW = ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS - SCREEN_HEIGHT`（值 0x217）。
   - 換色維持列數：0x1F8BB `MOV dword ptr [ESP+0x4C],0xC` 設初值；目前列號等於觸發表下一項時 0x1FBC1 把它歸 0 並換上 `FDOTHER_ATTRACT_FLASH_PALETTE`（0x1FBD9-0x1FBFC）；0x1FC08 `CMP dword ptr [ESP+0x4C],0xB`／`JNZ` 等於 0xB 時重新載入 `FDOTHER_ATTRACT_SCROLL_PALETTE` 套用（0x1FC0F-0x1FC32）；0x1FC3C 每圈加 1（PUSH 之後的 [ESP+0x50] 即原來的 +0x4C）。所以觸發後第 11 列換回原色盤，0xB 訂成 `ATTRACT_FLASH_HOLD_ROWS`。初值 0xC 只要大於 0xB、一路遞增就不會在觸發前等於 0xB，是「沒有換色在進行」的初值，寫成 `ATTRACT_FLASH_HOLD_ROWS + 1`。觸發表 0x5204E 的第一項是 0x208（read_memory），起點 0x217 後 15 列就觸發；各項間隔都小於 256 列，src/ 把這個計數宣告成 `uint8` 也不會在觸發前繞回 0xB（宣告寬度已由 object2_0005202c 交給逐函式改寫）。
   - 插入過場畫面的六個列號 0x19（0x1FADD）、0x14A（0x1FB36）、0xD2（0x1FB59）、0x6E（0x1FB7F）、0x1C2（0x1FB94）、0xA（0x1FBA4）保留字面：每個只在一個分支用一次，是這段腳本的時機，分支內容（ANI 動畫、色盤、圖像）都已具名，`enum ani_animation` 的註解也以這些列號引用它們；另訂六個只用一次的名稱不會更清楚。同一段腳本的等待毫秒數（0x5A、0x32、0xF）也是字面。
2. **調色盤數值：沿用 rest_gfx_palette（已審核）的常數。** 0x1FC66 `MOV ESI,0x28` 起每步減 1，0x1FC8E-0x1FC90 `TEST`／`JGE`，ESI 以第 3 個參數傳給 `fd2_interpolate_palette_range_toward_color`（0x1FC73、0x1FC7B）；0x1FD52 起 ESI 從 0 加到 0x1FD77 `CMP ESI,0x28`／0x1FD7A `JLE`（有號）。兩處都是混合程度的全量，寫 `PALETTE_BLEND_FULL`，0x1FD77 的比較寫 `(int)PALETTE_BLEND_FULL`。`fd2_play_game_ending_cinematic` 0x2BE11、0x2BED2 `MOV EBX,0x3F` 是 `fd2_set_vga_palette_range_with_add` 第 3 個參數（0x2BE18、0x2BEA0 推入）的亮度量起點，每步減到 −1（0x2BE32-0x2BE35、0x2BEBA-0x2BEBD），寫 `VGA_DAC_COMPONENT_MAX`。
3. **存檔 +0x30C5 與 0xFF（`fd2_title_attract_and_main_menu` 0x1FDD8-0x1FE07）。**
   - 0x1FDD8 `LEA EDI,[ESI+0x30C3]`、0x1FDFC `MOVZX EAX,byte ptr [EDI+0x2]` 讀存檔緩衝區 +0x30C3 起的狀態區 +0x02（章號）。這個狀態區在整個程式只有三處以 0x30C3 定位（以 byte 樣式 `c3 30 00 00` 搜尋，命中 0x100A3、0x1A056、0x1FDDA）：`fd2_field_menu_status_save_load_quit_dispatch` 0x1A054-0x1A0DD 寫入 18 byte 的各欄（回合數、戰場角色數、章號、視窗與游標座標、名冊人數、金錢、四個設定），`fd2_load_save_and_init_engine` 0x100A1 起讀回。它是一個多欄位的區塊，應由持有全部讀寫的單位設計成一個 struct；本單位只有章號一筆讀取，退回 rest_life_main（它持有 0x100A1 起的全部 17 筆讀取，`fd2_load_save_and_init_engine` 定義在 `src/life/main.c`），見「交出的事項」。
   - 0x1FE00 `CMP EAX,0xff`／0x1FE05 `JZ`：章號不等於 0xFF 時選項數改成 3（0x1FE07）。狀態區的寫入者只有上述一處，寫的是目前章號（0x1A06B-0x1A071，取自 0x53C03），章號不會是 0xFF；0xFF 只會來自 `fd2_save_current_state_to_slot` 在沒有 FD2.SAV 時把整個緩衝區填成 `SAVE_SLOT_EMPTY`（param_memset 已審核：0x30073-0x3007E）後只寫一個 slot 就存檔的情形，該函式不寫 +0x30C3 的狀態區（同一個 byte 樣式搜尋沒有它）。所以 0xFF 是同一個「未寫入的章號 byte」標記，寫 `SAVE_SLOT_EMPTY`。`save.h` 中 `SAVE_SLOT_EMPTY` 的註解已寫明沒有 FD2.SAV 時整個存檔緩衝區都填它，不必改；使用處加一句註解說明這裡是狀態區的章號。
4. **`fd2_play_game_ending_cinematic`（0x2BCE5）。**
   - 片尾名單：0x2C251 EBX 從 0 起，0x2C313 `CMP EBX,0x14`／0x2C316 `JGE`（有號）。每圈以 EBX 索引三張堆疊上的表（0x2C268 [ESP+EBX+0x28]、0x2C26F [ESP+EBX+0x14]、0x2C29C [ESP+EBX]），三張表由 0x2BD16-0x2BD42 從 0x525DC、0x525F0、0x52604 各複製 5 個 dword，在 src/ 是 `fd2_play_game_ending_cinematic` 的區域陣列 `top_form`、`bottom_form`、`duel_terrain`（`uint8[20]`，請求第 36 則）的初值。0x14 是片尾名單的項數，等於三個陣列的長度與 `FDOTHER_ENDING_CREDITS_SPRITES` 的格數（0x2C2E2 以 EBX 當格號），寫成 `ENDING_CREDIT_ROLL_ENTRY_COUNT`（`enum ending_credit_roll`，請求第 37 則），三個陣列也以它宣告長度；迴圈變數 `i` 是 `int`，與 enum 常數比大小即是有號的 JGE，不必加 `(int)`。
   - 0x2C31E `MOVZX ECX,byte ptr [ESP+EBX+0x28]`、0x2C323 `CMP ECX,0x4C`／0x2C326 `JGE 0x2C258`：上方表（攻擊方）的形態編號小於 0x4C 時 0x2C332 把 `runtime_char[0].team` 寫 2（`TEAM_PLAYER`），否則 0x2C25E 寫 0（`TEAM_ENEMY`）；0x2C26F-0x2C28B 對下方表與 `runtime_char[1].team`（+0x56）做一樣的事。0x4C 是角色編號空間的分界，加進 consts_char_id（已審核）的 `enum char_id_range`：`UNIT_ENEMY_ID_BASE = 0x4C`。對照表中 0x4C 是 `UNIT_SOLDIER`（士兵），consts_char_id 的紀錄已記下「0x44–0x4A 七個單位只以友軍出場，0x4B 名稱頁空白，0x4C 起才是敵軍」；「0x4C 起是敵軍單位」這個名稱的意義依對照表，asm 只有這裡的分隊比較。與 `UNIT_ALLY_END`（0x4B，回復給經驗的界限）值不同、用途不同，分開成兩個成員。比較是 MOVZX 後的有號 `JGE`，src/ 寫成 `(int)UNIT_ENEMY_ID_BASE`。
   - 0x2BF79、0x2BFB4 `LEA ECX,[ESI+0xA0]`：ESI 是 0x1F400 的合成區（0x2BD44-0x2BD4E），列距 0x280（0x2BF74、0x2BFAF 推入）。0x2BF79 是把合成區這一點起的 320 × 200 搬到畫面（`fd2_blit_rectangle` 第 3 個參數，src/ 第 606 行），0x2BFB4 是把標題畫面貼到同一點（第 1 個參數，第 593 行）。依 base_composite_area（已審核）的交出事項，0xA0 是合成區第 0 列第 160 欄，寫 `PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0)`；「640 寬合成區的中央 320 欄」是那份紀錄的推論，算術上 0xA0 = (COMPOSITE_AREA_PITCH − SCREEN_WIDTH) / 2 = SCREEN_WIDTH / 2。
5. **`fd2_play_final_chapter_30_ending`（0x2C405）的文字位置：寫成 `PIXEL_ADDR`。** 0x2C449-0x2C461 配置並清零 0x36B00 byte 的工作區（ESI、EBX），0x2C474 推入列距 0x140，0x2C479 `ADD EBX,0x12C30` 推入當 `fd2_display_dialog_scene` 第 3 個參數（起始輸出位址）。之後 0x2C551 換成 0x1F400 的工作區（ESI），每個畫格以列距 0x140 合成（0x2C844、0x2C86D、0x2C89A、0x2C8C3、0x2C906 推入 0x140），五段文字的輸出位址是 0x2C849 `ESI+0x16E9`、0x2C872 `ESI+0x171B`、0x2C89F `ESI+0x2FE9`、0x2C8C8 `ESI+0x301B`、0x2C90B `ESI+0x7D08`。列距 0x140 下（欄小於 320）拆法唯一：0x12C30 = 240 × 320 + 48、0x16E9 = 18 × 320 + 105、0x171B = 18 × 320 + 155、0x2FE9 = 38 × 320 + 105、0x301B = 38 × 320 + 155、0x7D08 = 100 × 320 + 8。依 src_conventions「畫面位址」寫成 `PIXEL_ADDR(0, SCREEN_PITCH, x, y)` 加在工作區上，與同函式第 783 行已有的 `PIXEL_ADDR(0, SCREEN_PITCH, 8, 10)` 同一種寫法。0x12C30 的第 240 列在第一屏（0～199 列）之下，文字從畫面下方捲上來（0x2C4D6-0x2C4F1 每格把工作區 `i × 0x140` 起的一屏搬到畫面）。
   - 0x2C99C 呼叫 `fd2_advance_rng_state`（0x4E893）後 0x2C9A1 `AND AL,0x1F`、0x2C9A3 `ADD AL,0x28` 存進眨眼倒數（0x2C9A5）。0x1F 取出 0～31 的亂數範圍，與基本值 0x28（第 1 階段歸為 `plain_value`）一起組成「40～71 個畫格」的間隔，只用一次；保留字面 0x1F。
6. **`fd2_play_chapter_21_hidden_stage_unlock_cinematic`（0x24336）的精靈索引：保留字面。** 0x2439A ESI = 1，第一段迴圈每張後呼叫調色盤循環 0x4DFCC（0x243E4），0x243F9 `CMP ESI,0x45`／`JL`；離開後 0x24445 直接 `JMP 0x2449A` 延續 ESI，第二段沒有調色盤循環，0x2449A `CMP ESI,0x65`／`JL`。0x45 與 0x65 是 FDOTHER.DAT 0x22 這張精靈表中的分段與結束索引，只在這個函式各用一次；同檔 `fd2_play_game_ending_cinematic` 的精靈索引範圍 0xC～0x6C（I:0002bed9:1、I:0002bf01:1，0x2BED9、0x2BF01）第 1 階段已歸為 `plain_value`、保留字面，本單位依同樣理由保留字面。0x65 是否等於精靈表的張數要讀資料檔才知道，asm 只說明畫到索引 0x64 為止。

## 型別、長度、邊界與依據

- 新增的常數都是 enum 常數，沒有任何儲存位置宣告成這些 enum：`attract_scroll`（anim.h，新 enum，成員最大值 0x217，Ghidra 端由 ghidra_apply.py 以放得下的最小大小 2 byte 建在 `/fd2/anim`）；`FDOTHER_ATTRACT_SCROLL_SEGMENTS`（加進既有的 `fdother_resource`）、`UNIT_ENEMY_ID_BASE`（加進既有的 `char_id_range`）：src/ 中沒有以 `/* enum fdother_resource */` 或 `/* enum char_id_range */` 註明的儲存，ghidra_apply.py 沿用 Ghidra 現有大小，新值 0x45、0x4C 在 1 byte 內放得下。
- `ATTRACT_SCROLL_START_ROW` 的運算式只含整數與 enum 常數（`SCREEN_HEIGHT` 在 gfx.h，anim.h 第 5 行已 include gfx.h），值 5 × 0x93 − 0xC8 = 0x217。
- 有號比較在 src/ 的寫法：0x1FA52 `JL`（`i < (int)ATTRACT_SCROLL_SEGMENT_COUNT`）、0x1FD7A `JLE`（`i <= (int)PALETTE_BLEND_FULL`）、0x2C277／0x2C326 `JGE`（`< (int)UNIT_ENEMY_ID_BASE`）、0x2C316 `JGE`（`i < ENDING_CREDIT_ROLL_ENTRY_COUNT`，與有號數 `i` 比較，不必加 `(int)`）；enum 常數的 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。相等比較（0x1FAC3、0x1FC08、0x1FE00）、指派（0x1F8BB、0x1FA85、0x1FC66、0x2BE11、0x2BED2）、加法與乘法（0x1FA1E、0x1FA3F、PIXEL_ADDR 的位移）的號性不影響指令。
- 0x1FD77 的迴圈條件寫成 `i <= (int)PALETTE_BLEND_FULL`，對應 0x1FD77 `CMP ESI,0x28`／0x1FD7A `JLE`，比較的立即數就是 `PALETTE_BLEND_FULL`（0x28）。
- 換成名稱後每個立即數的值都不變：0x45、0x5、0x93、0x217、0xB、0xC、0x28、0x3F、0x14、0x4C、0xFF、0xA0、0x12C30、0x16E9、0x171B、0x2FE9、0x301B、0x7D08，FD2.EXE 應逐 byte 不變。
- 本單位沒有全域，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有內容。已 commit 的其他設計紀錄中點名本單位或本單位位址的各項：

1. `rebuild_info/records/data/rest_gfx_palette.md`「交出的事項」（I:0001fc66:1、I:0001fd77:1，0x1FC66、0x1FD77；0x2BE11、0x2BED2）：成立。讀過 0x1FC66-0x1FC90、0x1FD52-0x1FD7A、0x2BE11-0x2BE35、0x2BE9C-0x2BED7，寫 `PALETTE_BLEND_FULL`（0x1FD77 加 `(int)`）與 `VGA_DAC_COMPONENT_MAX`。
2. `rebuild_info/records/data/param_malloc.md`「交出的事項」（0x1FA52 的段數 5、0x1FA3F 的段距 0x93）：成立。本單位訂了 `ATTRACT_SCROLL_SEGMENT_COUNT`、`ATTRACT_SCROLL_SEGMENT_ROWS`，param_malloc 的 `5 * 0x93 * SCREEN_PITCH`（0x1F9FC）與 param_memset 同一運算式（0x1FA0B，param_malloc 交給它的那一則）一併換成名稱，以 `--also param_malloc,param_memset` 改這兩份紀錄（見「套用」）。
3. `rebuild_info/records/data/param_memset.md`「交出的事項」（0x1FDFC-0x1FE00 讀存檔 +0x30C5 與 0xFF 比較，是否同一個標記）：成立。+0x30C5 是 +0x30C3 狀態區的章號，不在 slot 紀錄內；狀態區只有 0x1A054-0x1A0DD 寫入目前章號，0xFF 只會來自 0x30073-0x3007E 的整塊填入，所以是同一個「未寫入」標記，寫 `SAVE_SLOT_EMPTY`（設計第 3 項）。
4. `rebuild_info/records/data/param_fd2_load_dat_resource.md`「交出的事項」（`iVar4 + 0x45`，0x1FA1E）：成立，加成 `enum fdother_resource` 的成員 `FDOTHER_ATTRACT_SCROLL_SEGMENTS`。同一則說 `fd2_play_final_chapter_30_ending` 標頭把 TAI.DAT[3] 稱為 backdrop sprite（0x2C584），交給逐函式改寫，不是資料物件的事；HEAD 的標頭第 744 行仍是「chapter-30 ending backdrop sprite」，本單位不動標頭。
5. `rebuild_info/records/data/base_composite_area.md`「交出的事項」（0x2BF79、0x2BFB4 的 0xA0）：成立。讀過 0x2BF6A-0x2BFBB，列距 0x280、第 0 列第 160 欄，寫 `PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0)`。
6. `rebuild_info/records/data/object2_0005202c.md`「交出的事項」（0x1F8BB、0x1FBC1、0x1FC08、0x1FC3C 的區域變數名稱與 `music_step` 的寬度）：屬於逐函式改寫，本單位不改變數名與宣告；本單位只換 0x1F8BB 的 0xC 與 0x1FC08 的 0xB（設計第 1 項），名稱不含「music」，與那份紀錄的意義（換色後經過的列數）一致。
7. `rebuild_info/records/data/consts_figani_resource.md`（持有 fd2_blit_indexed_sprite 呼叫者紀錄的單位，0x2935B）：本單位的候選沒有直接讀精靈表檔頭或資料塊的指令，沒有要做的事；該紀錄第 3 小節對 `src/anim/aniend.c` 第 835、839 行的替換在 HEAD 已完成。
8. `rebuild_info/records/data/param_fd2_display_dialog_scene_7.md`（0x2C479、0x2C90B）與 `params_anim_anispell.md`、`params_rsrc_rsrc.md`、`params_anim_anicine.md`（0x243F9、0x1FADD、0x1FB36、0x1FB59、0x1FB7F、0x1FB94、0x1FBA4）：只引用這些位址說明它們自己的參數，沒有交給本單位的事項；本單位對這些位址的決定見設計第 1、5、6 項，與它們的說明一致。

## 重大翻案

- `src/anim/aniend.c` `fd2_title_attract_and_main_menu` 的標頭說第 3 個選單選項在 FD2.SAV 是「已完成的遊戲」（finished save、continue an already-completed game）時才出現；asm 的條件其實是存檔 +0x30C3 起狀態區的章號不是 0xFF（0x1FDD8、0x1FDFC-0x1FE07），而這個狀態區只由場上選單 `fd2_field_menu_status_save_load_quit_dispatch` 寫入目前的章號與戰場狀態（0x1A054-0x1A0DD）、由 `fd2_load_save_and_init_engine` 讀回（0x100A1），沒有任何「通關」的判斷。

## 交出的事項

- 給 rest_life_main：本單位退回 D:0001fdd8:1（0x1FDD8 的位移 0x30C3）與 M:0001fdfc:R（0x1FDFC 讀狀態區 +0x02 章號）。存檔 +0x30C3 起是 18 byte 的狀態區（+0x00 回合數、+0x01 戰場角色數、+0x02 章號、+0x03/+0x04 視窗原點、+0x05～+0x08 游標座標、+0x09 名冊人數、+0x0A uint32 金錢、+0x0E～+0x11 四個設定，依 0x1A05A-0x1A0DD 的寫入與 0x103DC-0x10446 的讀取），以 0x30C3 定位的程式碼只有 0x100A1（`fd2_load_save_and_init_engine`）、0x1A054（`fd2_field_menu_status_save_load_quit_dispatch`，rest_ui_menu_menufld 的候選）與 0x1FDD8 三處。建議由 rest_life_main 在 `save.h` 設計這個 struct 與位移常數，rest_ui_menu_menufld 沿用；`src/anim/aniend.c` 第 270 行的 `save_buf[0x30C5]` 改成那個 struct 的章號欄位（同一行的 `0xFF` 由本單位換成 `SAVE_SLOT_EMPTY`，只換 `!= 0xFF` 這一段，兩個替換不重疊）。依據：0001fdd8, 0001fdfc, 0001a054-0001a0dd, 000100a1, 000103dc-00010446。
- 給逐函式改寫（`fd2_title_attract_and_main_menu`，`src/anim/aniend.c` 第 26-28、39-40 行的標頭與 Ghidra 0x1F894 的 plate）：第 3 個選項出現的條件改寫成「存檔狀態區（場上選單寫入的那一份）的章號不是 `SAVE_SLOT_EMPTY`」，刪掉 finished save／already-completed game 的說法（見「重大翻案」）；選項 2 的意義（讀回場上選單存的狀態）由改寫者讀 fd2_main_menu_dispatcher（0x25EBB）的分派核對後寫。同一標頭第 35 行的「row 0x217..0」可改用 `ATTRACT_SCROLL_START_ROW`。依據：0001fdd8, 0001fdfc-0001fe07, 0001a054-0001a071, 000100a1, 00025ec8。

## 套用

src/ 修改（只加常數、換字面值與加一行註解，FD2.EXE 應逐 byte 不變）。行號以 HEAD 為準，每一項都以寫出的原文定位；原文找不到（或不只一處）就停下回報 blocked。

1. `src/include/anim.h`：在 `/* ---- globals ---- */` 這一行之前插入下面一段（前後各留一個空行）：

```c
/* Title attract scroll panel of fd2_title_attract_and_main_menu: the
 * ATTRACT_SCROLL_SEGMENT_COUNT FDOTHER.DAT images from
 * FDOTHER_ATTRACT_SCROLL_SEGMENTS on are drawn ATTRACT_SCROLL_SEGMENT_ROWS
 * rows apart into one SCREEN_PITCH-wide panel. The view starts at
 * ATTRACT_SCROLL_START_ROW, the bottom screenful of the panel, and moves one
 * row per frame up to row 0. After a row of
 * data_fd2_animation_title_attract_flash_trigger_rows the flash palette stays
 * until ATTRACT_FLASH_HOLD_ROWS rows have passed. */
enum attract_scroll {
    ATTRACT_SCROLL_SEGMENT_COUNT = 5,
    ATTRACT_SCROLL_SEGMENT_ROWS  = 0x93, /* 147 rows from one image to the next */
    ATTRACT_SCROLL_START_ROW     = ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS - SCREEN_HEIGHT, /* 0x217 */
    ATTRACT_FLASH_HOLD_ROWS      = 0xB
};
```

2. `src/include/rsrc.h`（`enum fdother_resource`）：在
   `    FDOTHER_SPEED_MODE_HIT_SFX_BANK       = 0x40, /* data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr */`
   這一行之後插入一行：
   `    FDOTHER_ATTRACT_SCROLL_SEGMENTS       = 0x45, /* first of the ATTRACT_SCROLL_SEGMENT_COUNT images (0x45..0x49) stacked into the title attract scroll panel */`
3. `src/include/common.h`（`enum char_id_range`）：把
   `    UNIT_ALLY_END = 0x4B    /* healing a target whose form_id is below this awards EXP */`
   這一行換成下面兩行：
   `    UNIT_ALLY_END = 0x4B,   /* healing a target whose form_id is below this awards EXP */`
   `    UNIT_ENEMY_ID_BASE = 0x4C /* UNIT_SOLDIER, first enemy unit id: the ending credit roll puts a form_id below this on TEAM_PLAYER, from it on TEAM_ENEMY */`
4. `src/anim/aniend.c`，`fd2_title_attract_and_main_menu`：
   - 第 80 行 `    music_step = 0xC;` 改成 `    music_step = ATTRACT_FLASH_HOLD_ROWS + 1;   /* no flash in progress */`。
   - 第 119 行 `    panel_buf = (uint8 *)malloc(5 * 0x93 * SCREEN_PITCH);` 改成 `    panel_buf = (uint8 *)malloc(ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH);`。
   - 第 120 行 `    memset(panel_buf, 0, 5 * 0x93 * SCREEN_PITCH);` 改成 `    memset(panel_buf, 0, ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH);`。
   - 第 121 行 `    for (iVar4 = 0; iVar4 < 5; iVar4++) {` 改成 `    for (iVar4 = 0; iVar4 < (int)ATTRACT_SCROLL_SEGMENT_COUNT; iVar4++) {`。
   - 第 124 行 `            (uint32)scroll_segment_buf, iVar4 + 0x45);` 改成 `            (uint32)scroll_segment_buf, iVar4 + FDOTHER_ATTRACT_SCROLL_SEGMENTS);`。
   - 第 125 行 `        fd2_rle_blit_sprite((uint32)scroll_segment_buf, 0, iVar4 * 0x93,` 改成 `        fd2_rle_blit_sprite((uint32)scroll_segment_buf, 0, iVar4 * ATTRACT_SCROLL_SEGMENT_ROWS,`。
   - 第 135 行 `    for (iVar4 = 0x217; iVar4 >= 0; iVar4--) {` 改成 `    for (iVar4 = ATTRACT_SCROLL_START_ROW; iVar4 >= 0; iVar4--) {`。
   - 第 139 行 `        if (iVar4 == 0x217) {` 改成 `        if (iVar4 == ATTRACT_SCROLL_START_ROW) {`。
   - 第 214 行 `        if (music_step == 0xB) {` 改成 `        if (music_step == ATTRACT_FLASH_HOLD_ROWS) {`。
   - 第 231 行 `    for (uVar5 = 0x28; uVar5 >= 0; uVar5--) {` 改成 `    for (uVar5 = PALETTE_BLEND_FULL; uVar5 >= 0; uVar5--) {`。
   - 第 252 行 `    for (uVar5 = 0; uVar5 < 0x29; uVar5++) {` 改成 `    for (uVar5 = 0; uVar5 <= (int)PALETTE_BLEND_FULL; uVar5++) {`。
   - 第 270 行 `            if (save_buf[0x30C5] != 0xFF) {`：只把其中的 `!= 0xFF` 換成 `!= SAVE_SLOT_EMPTY`（`save_buf[0x30C5]` 留給 rest_life_main，見「交出的事項」；若該單位已先套用、這一行的左半已改寫，照樣只換 `!= 0xFF`）。並在這一行之前插入一行註解，縮排與該行相同：`            /* chapter byte of the field-menu state block; SAVE_SLOT_EMPTY when never written */`。
   - 其餘字面值（第 143、155、168、181、193、198 行的插入列號，各處的等待毫秒數）不動。
5. `src/anim/aniend.c`，`fd2_play_game_ending_cinematic`：
   - 第 541 行 `    for (v = 0x3F; (int)v >= 0; v--) {` 改成 `    for (v = VGA_DAC_COMPONENT_MAX; (int)v >= 0; v--) {`。
   - 第 564 行 `        for (v = 0x3F; (int)v >= 0; v--) {` 改成 `        for (v = VGA_DAC_COMPONENT_MAX; (int)v >= 0; v--) {`。
   - 第 593 行 `        fd2_blit_rectangle((uint32)workspace + 0xA0, COMPOSITE_AREA_PITCH, (uint32)vga_backup,` 改成 `        fd2_blit_rectangle((uint32)workspace + PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0), COMPOSITE_AREA_PITCH, (uint32)vga_backup,`。
   - 第 606 行 `        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace + 0xA0,` 改成 `        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace + PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0),`。
   - 第 668 行 `    for (v = 0; (int)v < 0x14; v++) {` 改成 `    for (i = 0; i < ENDING_CREDIT_ROLL_ENTRY_COUNT; i++) {`。
   - 第 671 行 `        if (top_tbl[v] < 0x4C) {` 改成 `        if (top_tbl[v] < (int)UNIT_ENEMY_ID_BASE) {`。
   - 第 678 行 `        if (bottom_tbl[v] < 0x4C) {` 改成 `        if (bottom_tbl[v] < (int)UNIT_ENEMY_ID_BASE) {`。
   - 標頭第 469 行 ` *     from the top/bottom tables (team = 2 if id < 0x4C else 0) and the` 改成 ` *     from the top/bottom tables (TEAM_PLAYER if id < UNIT_ENEMY_ID_BASE, else TEAM_ENEMY) and the`。
6. `src/anim/aniend.c`，`fd2_play_final_chapter_30_ending`（每一項只換寫出的那一段，同一行的其他文字不動）：
   - 第 788 行的 `(uint32)workspace + 0x12C30` 換成 `(uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 48, 240)`。
   - 第 911 行的 `(uint32)workspace + 0x16E9` 換成 `(uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 105, 18)`。
   - 第 915 行的 `(uint32)workspace + 0x171B` 換成 `(uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 155, 18)`。
   - 第 918 行的 `(uint32)workspace + 0x2FE9` 換成 `(uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 105, 38)`。
   - 第 922 行的 `(uint32)workspace + 0x301B` 換成 `(uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 155, 38)`。
   - 第 930 行的 `(uint32)workspace + 0x7D08` 換成 `(uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 8, 100)`。
   - 第 892 行的 `& 0x1F` 不動。
7. `src/anim/aniend.c`，`fd2_play_chapter_21_hidden_stage_unlock_cinematic` 第 412、429 行的 0x45、0x65 不動。
8. 其他已 commit 紀錄（套用者以 `unit.py check`／`commit` 加 `--also param_malloc,param_memset`）：
   - `rebuild_info/records/data/param_malloc.md`「## 決定」中 `| param:malloc#0 | 0x396c0 | 1 | 5 * 0x93 * SCREEN_PITCH |` 那一列的 src/ 寫法換成 `ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH`（該列其他格不動），再執行 `python tools/data_design/unit.py expand --unit param_malloc` 重新展開它的「## 紀錄對應」。
   - `rebuild_info/records/data/param_memset.md`「## 決定」中 `| param:memset#2 | 0x396c0 | 1 | 5 * 0x93 * SCREEN_PITCH |` 那一列同樣換成 `ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH`，再執行 `python tools/data_design/unit.py expand --unit param_memset`。
   - 兩份紀錄其他段落（設計、套用中的舊寫法敘述）不改。
9. tests/ 沒有引用這些字面值或新名稱（以 `grep -rnw "0x93\|0x217\|attract_scroll\|ATTRACT_SCROLL_SEGMENT_COUNT\|ATTRACT_SCROLL_SEGMENT_ROWS\|ATTRACT_SCROLL_START_ROW\|ATTRACT_FLASH_HOLD_ROWS\|UNIT_ENEMY_ID_BASE\|FDOTHER_ATTRACT_SCROLL_SEGMENTS" tests` 確認應無結果），不用改。套用前以 `grep -rnw "attract_scroll\|ATTRACT_SCROLL_SEGMENT_COUNT\|ATTRACT_SCROLL_SEGMENT_ROWS\|ATTRACT_SCROLL_START_ROW\|ATTRACT_FLASH_HOLD_ROWS\|UNIT_ENEMY_ID_BASE\|FDOTHER_ATTRACT_SCROLL_SEGMENTS" src tests` 確認新名稱沒有撞名（應無結果）。兩條都用 `-w` 只比對完整的識別字，既有的 `FDOTHER_ATTRACT_SCROLL_PALETTE`、`FDOTHER_ATTRACT_FLASH_PALETTE` 不會命中；這兩條指令要在第 1～8 項的修改之前執行（套用後 src/ 會出現新名稱本身）。
10. 四個檔都只 include `fd2.h`，由它帶入 anim.h、rsrc.h、save.h、gfx.h 與 common.h，不需新增 include。

### 手動

- 無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_play_game_ending_cinematic:uVar5 | 0x3f | 2 | VGA_DAC_COMPONENT_MAX | 0002be11, 0002be18-0002be35, 0002bea0-0002bebd, 0002bed2 | 亮度量起點，每步減到 −1；沿用 rest_gfx_palette |
| local:fd2_title_attract_and_main_menu:iVar4 | 0x217 | 2 | ATTRACT_SCROLL_START_ROW | 0001fa85-0001fa8f, 0001faa4-0001fabb, 0001fac3-0001facb | 面板 735 列中最下面一屏的列號，捲動起點；第一圈淡入 |
| local:fd2_title_attract_and_main_menu:uVar5 | 0x28 | 2 | PALETTE_BLEND_FULL | 0001fc66-0001fc90, 0001fd52-0001fd7a | 混合程度的全量；0x1FD77 的有號比較另見個別決定 |
| local:fd2_play_chapter_21_hidden_stage_unlock_cinematic:uVar1 | 0x45 | 1 | 0x45 | 0002439a, 000243e4, 000243f9-000243fc, 00024445 | FDOTHER.DAT 0x22 精靈表的分段索引，只用一次；同檔的精靈索引範圍都是字面，保留字面 |
| local:fd2_play_chapter_21_hidden_stage_unlock_cinematic:uVar1 | 0x65 | 1 | 0x65 | 00024445, 0002449a-0002449d | 同一精靈表的結束索引（畫到 0x64），保留字面 |
| local:fd2_play_game_ending_cinematic:uVar5 | 0x14 | 1 | ENDING_CREDIT_ROLL_ENTRY_COUNT | 0002bd16-0002bd42, 0002c251, 0002c268, 0002c313-0002c316 | 等於三張每場表的長度，有號 JGE |
| local:fd2_title_attract_and_main_menu:iVar4 | 0x5 | 1 | (int)ATTRACT_SCROLL_SEGMENT_COUNT | 0001fa1a, 0001fa1e, 0001fa52-0001fa55 | 捲動面板的段數，有號 JL |
| local:fd2_title_attract_and_main_menu:iVar4 | 0xa | 1 | 0xA | 0001fba4-0001fbaf | 插入過場圖像的捲動列號，只用一次，保留字面 |
| local:fd2_title_attract_and_main_menu:iVar4 | 0x19 | 1 | 0x19 | 0001fadd-0001fae8 | 插入 ANI 動畫的捲動列號，只用一次，保留字面 |
| local:fd2_title_attract_and_main_menu:iVar4 | 0x6e | 1 | 0x6E | 0001fb7f-0001fb8f | 插入 ANI 動畫的捲動列號，只用一次，保留字面 |
| local:fd2_title_attract_and_main_menu:iVar4 | 0x93 | 1 | ATTRACT_SCROLL_SEGMENT_ROWS | 0001fa39-0001fa49, 0001f9fc | 每段圖像相隔的列數，第 i 段畫在第 i × 0x93 列 |
| local:fd2_title_attract_and_main_menu:iVar4 | 0xd2 | 1 | 0xD2 | 0001fb59-0001fb7a | 插入 ANI 動畫的捲動列號，只用一次，保留字面 |
| local:fd2_title_attract_and_main_menu:iVar4 | 0x14a | 1 | 0x14A | 0001fb36-0001fb57 | 插入 ANI 動畫的捲動列號，只用一次，保留字面 |
| local:fd2_title_attract_and_main_menu:iVar4 | 0x1c2 | 1 | 0x1C2 | 0001fb94-0001fbaf | 插入過場圖像的捲動列號，只用一次，保留字面 |
| local:fd2_title_attract_and_main_menu:music_step | 0xb | 1 | ATTRACT_FLASH_HOLD_ROWS | 0001fbc1, 0001fc08-0001fc32, 0001fc3c | 換上閃光色盤後經過 11 列換回捲動色盤 |
| local:fd2_title_attract_and_main_menu:music_step | 0xc | 1 | ATTRACT_FLASH_HOLD_ROWS + 1 | 0001f8bb, 0001fc08, 0001fc3c | 沒有換色在進行的初值：大於結束值、只會遞增 |
| m:b:ptr:stack+? | 0x4c | 1 | (int)UNIT_ENEMY_ID_BASE | 0002c26f-0002c28b | 下方表的形態編號小於它時防守方設 TEAM_PLAYER，否則 TEAM_ENEMY；有號 JGE |
| m:b:ret:malloc+0x0[] | 0xff | 1 | SAVE_SLOT_EMPTY | 0001fdd8, 0001fdfc-0001fe07, 0001a06b-0001a071, 00030073-0003007e | 存檔狀態區的章號沒被寫過（整塊填入 SAVE_SLOT_EMPTY）時只有兩個選項 |
| m:stack[] | 0x4c | 1 | (int)UNIT_ENEMY_ID_BASE | 0002c31e-0002c332, 0002c25e | 上方表的形態編號小於它時攻擊方設 TEAM_PLAYER，否則 TEAM_ENEMY；有號 JGE |
| ret:fd2_check_keyboard_buffer_nonempty\|ret:fd2_load_dat_resource | 0x1f | 1 | 0x1F | 0002c99c-0002c9a5 | 亂數取 0～31 的範圍，與字面的基本值 0x28 組成眨眼間隔，保留字面 |
| ret:malloc | 0x12c30 | 1 | PIXEL_ADDR(0, SCREEN_PITCH, 48, 240) | 0002c449-0002c461, 0002c474-0002c488, 0002c4d6-0002c4f1 | 0x36B00 工作區中結局文字的起點：第 240 列第 48 欄 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:0001fa1e:1 | FDOTHER_ATTRACT_SCROLL_SEGMENTS | 段索引加 0x45 是 FDOTHER.DAT 資源編號，0x45～0x49 五張捲動面板圖 |
| D:0001fdd8:1 | - | → rest_life_main 存檔 +0x30C3 起 18 byte 的狀態區（fd2_load_save_and_init_engine 0x100A1 讀、fd2_field_menu_status_save_load_quit_dispatch 0x1A054 寫）應整體設計成一個 struct，本單位只有一筆讀取 |
| M:0001fdfc:R | - | → rest_life_main 狀態區 +0x02 章號的讀取，與 0x10143 讀同一個欄位，隨該 struct 設計 |
| I:0001fd77:1 | (int)PALETTE_BLEND_FULL | 0x1FD77 CMP ESI,0x28／JLE 有號比較，src/ 改寫成 uVar5 <= (int)PALETTE_BLEND_FULL |
| D:0002bf79:1 | PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0) | 合成區第 0 列第 160 欄，搬到畫面的 320 × 200 範圍左上角（fd2_blit_rectangle 第 3 個參數） |
| D:0002bfb4:1 | PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0) | 同一點，把標題畫面貼到合成區（fd2_blit_rectangle 第 1 個參數） |
| D:0002c849:1 | PIXEL_ADDR(0, SCREEN_PITCH, 105, 18) | 標題文字（ENDING_TEXT_NAME_LABEL）的位置：第 18 列第 105 欄 |
| D:0002c872:1 | PIXEL_ADDR(0, SCREEN_PITCH, 155, 18) | 角色名稱的位置：第 18 列第 155 欄 |
| D:0002c89f:1 | PIXEL_ADDR(0, SCREEN_PITCH, 105, 38) | 第二行標題文字（ENDING_TEXT_JOB_LABEL）的位置：第 38 列第 105 欄 |
| D:0002c8c8:1 | PIXEL_ADDR(0, SCREEN_PITCH, 155, 38) | 職業名稱的位置：第 38 列第 155 欄 |
| D:0002c90b:1 | PIXEL_ADDR(0, SCREEN_PITCH, 8, 100) | 角色後日談段落的位置：第 100 列第 8 欄 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001f8bb:1 | ATTRACT_FLASH_HOLD_ROWS + 1 | 沒有換色在進行的初值：大於結束值、只會遞增 |
| D:0001fa1e:1 | FDOTHER_ATTRACT_SCROLL_SEGMENTS | 段索引加 0x45 是 FDOTHER.DAT 資源編號，0x45～0x49 五張捲動面板圖 |
| I:0001fa3f:2 | ATTRACT_SCROLL_SEGMENT_ROWS | 每段圖像相隔的列數，第 i 段畫在第 i × 0x93 列 |
| I:0001fa52:1 | (int)ATTRACT_SCROLL_SEGMENT_COUNT | 捲動面板的段數，有號 JL |
| I:0001fa85:1 | ATTRACT_SCROLL_START_ROW | 面板 735 列中最下面一屏的列號，捲動起點；第一圈淡入 |
| I:0001fac3:1 | ATTRACT_SCROLL_START_ROW | 面板 735 列中最下面一屏的列號，捲動起點；第一圈淡入 |
| I:0001fadd:1 | 0x19 | 插入 ANI 動畫的捲動列號，只用一次，保留字面 |
| I:0001fb36:1 | 0x14A | 插入 ANI 動畫的捲動列號，只用一次，保留字面 |
| I:0001fb59:1 | 0xD2 | 插入 ANI 動畫的捲動列號，只用一次，保留字面 |
| I:0001fb7f:1 | 0x6E | 插入 ANI 動畫的捲動列號，只用一次，保留字面 |
| I:0001fb94:1 | 0x1C2 | 插入過場圖像的捲動列號，只用一次，保留字面 |
| I:0001fba4:1 | 0xA | 插入過場圖像的捲動列號，只用一次，保留字面 |
| I:0001fc08:1 | ATTRACT_FLASH_HOLD_ROWS | 換上閃光色盤後經過 11 列換回捲動色盤 |
| I:0001fc66:1 | PALETTE_BLEND_FULL | 混合程度的全量；0x1FD77 的有號比較另見個別決定 |
| I:0001fd77:1 | (int)PALETTE_BLEND_FULL | 0x1FD77 CMP ESI,0x28／JLE 有號比較，src/ 改寫成 uVar5 <= (int)PALETTE_BLEND_FULL |
| D:0001fdd8:1 | - | → rest_life_main 存檔 +0x30C3 起 18 byte 的狀態區（fd2_load_save_and_init_engine 0x100A1 讀、fd2_field_menu_status_save_load_quit_dispatch 0x1A054 寫）應整體設計成一個 struct，本單位只有一筆讀取 |
| M:0001fdfc:R | - | → rest_life_main 狀態區 +0x02 章號的讀取，與 0x10143 讀同一個欄位，隨該 struct 設計 |
| I:0001fe00:1 | SAVE_SLOT_EMPTY | 存檔狀態區的章號沒被寫過（整塊填入 SAVE_SLOT_EMPTY）時只有兩個選項 |
| I:000243f9:1 | 0x45 | FDOTHER.DAT 0x22 精靈表的分段索引，只用一次；同檔的精靈索引範圍都是字面，保留字面 |
| I:0002449a:1 | 0x65 | 同一精靈表的結束索引（畫到 0x64），保留字面 |
| I:0002be11:1 | VGA_DAC_COMPONENT_MAX | 亮度量起點，每步減到 −1；沿用 rest_gfx_palette |
| I:0002bed2:1 | VGA_DAC_COMPONENT_MAX | 亮度量起點，每步減到 −1；沿用 rest_gfx_palette |
| D:0002bf79:1 | PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0) | 合成區第 0 列第 160 欄，搬到畫面的 320 × 200 範圍左上角（fd2_blit_rectangle 第 3 個參數） |
| D:0002bfb4:1 | PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0) | 同一點，把標題畫面貼到合成區（fd2_blit_rectangle 第 1 個參數） |
| I:0002c274:1 | (int)UNIT_ENEMY_ID_BASE | 下方表的形態編號小於它時防守方設 TEAM_PLAYER，否則 TEAM_ENEMY；有號 JGE |
| I:0002c313:1 | ENDING_CREDIT_ROLL_ENTRY_COUNT | 片尾名單的項數，等於三個區域陣列的長度，有號 JGE |
| I:0002c323:1 | (int)UNIT_ENEMY_ID_BASE | 上方表的形態編號小於它時攻擊方設 TEAM_PLAYER，否則 TEAM_ENEMY；有號 JGE |
| I:0002c479:1 | PIXEL_ADDR(0, SCREEN_PITCH, 48, 240) | 0x36B00 工作區中結局文字的起點：第 240 列第 48 欄 |
| D:0002c849:1 | PIXEL_ADDR(0, SCREEN_PITCH, 105, 18) | 標題文字（ENDING_TEXT_NAME_LABEL）的位置：第 18 列第 105 欄 |
| D:0002c872:1 | PIXEL_ADDR(0, SCREEN_PITCH, 155, 18) | 角色名稱的位置：第 18 列第 155 欄 |
| D:0002c89f:1 | PIXEL_ADDR(0, SCREEN_PITCH, 105, 38) | 第二行標題文字（ENDING_TEXT_JOB_LABEL）的位置：第 38 列第 105 欄 |
| D:0002c8c8:1 | PIXEL_ADDR(0, SCREEN_PITCH, 155, 38) | 職業名稱的位置：第 38 列第 155 欄 |
| D:0002c90b:1 | PIXEL_ADDR(0, SCREEN_PITCH, 8, 100) | 角色後日談段落的位置：第 100 列第 8 欄 |
| I:0002c9a1:1 | 0x1F | 亂數取 0～31 的範圍，與字面的基本值 0x28 組成眨眼間隔，保留字面 |
