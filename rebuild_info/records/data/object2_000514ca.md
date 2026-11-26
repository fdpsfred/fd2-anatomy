# object2_000514ca
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是資料區 .object2 的 0x514CA～0x51EE4，分成兩段：

- 0x514CA～0x51A0B：外部函式庫的唯讀資料，沒有任何遊戲資料。0x514CA～0x516CB 是 Miles AIL（`libs/ailv3/ailv3.lib`）的錯誤訊息與 XMIDI 識別字字串，0x516CC～0x51A0B 是 Watcom C 執行期函式庫的字串、時間表與浮點常數（唯一掛著 `data_ail_` 名稱的 0x51840 字元分類表也只被 AIL 函式引用）。這一段不設計任何 src/ 的宣告，標籤的處置都是 `外部`。
- 0x51A0C～0x51EE4：遊戲的 36 個全域（見「全域型別」）。設計分七部分。

外部那一段歸屬的依據是資料證據（`access.tsv`）中每一筆引用的來源函式：來源全部是 `AIL_` 開頭的函式或 CRT 函式（`mktime`、`_matherr`、`_Scale10V` 等），沒有任何 `fd2_` 函式。其中 AIL 的 13 處字串複製序列與 CRT 的時間表、10 的次方表的讀取指令逐處讀過 asm（見第 7 部分）；其餘 CRT 字串只依引用事實（來源函式與位址）歸屬，沒有逐條讀指令。

### 1. 游標疊圖模式（`src/include/battle.h`）

0x51A83 的全域現名 `data_fd2_battle_anim_phase`，改名 `data_fd2_battle_cursor_overlay_mode`，並新增 `enum cursor_overlay_mode`。它不是動畫相位：全部讀者都把它當成「游標格要畫哪一種疊圖」的選擇值。

- fd2_paint_cursor_overlay_pattern 依序與 1～6 做相等比較（0x122E6、0x122FC、0x12309、0x12385、0x124B8、0x126D0），都不相等就什麼都不做（0x126D7 JNZ 到 0x126F6 RET）。
- 四個游標移動函式在游標只在視窗內移動時與 0 比較，等於 0 就不重繪（0x11B87、0x11BE6、0x11C45、0x11C98）。
- fd2_pan_cursor_to_tile_animated 每走一格後，值是 0 或 6 就不等 BIOS tick（0x12D1F、0x12D28、0x12D58、0x12D61）。
- fd2_wait_for_action_target_input 把它讀成掃描距離：0x115DC 讀出、0x115E5-0x115EA 大於 1 時減 1。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| CURSOR_OVERLAY_NONE | 0 | 不畫疊圖；游標移動後不立即重繪、平移時不等 tick（0x11B87-0x11B8E、0x12D1F-0x12D26） |
| CURSOR_OVERLAY_CURSOR_ONLY | 1 | 只在游標格畫游標精靈 0（0x122E6-0x122EF）；平常的游標 |
| CURSOR_OVERLAY_AREA_0 | 2 | 效果範圍 0：只在游標格畫精靈 1（0x122FC-0x12305）；也是「範圍值 + 2」換算的基底 |
| CURSOR_OVERLAY_AREA_1 | 3 | 效果範圍 1：半徑 1 的菱形，5 格（0x12309-0x12384） |
| CURSOR_OVERLAY_AREA_2 | 4 | 效果範圍 2：半徑 2 的菱形，13 格（0x12385-0x124B3） |
| CURSOR_OVERLAY_AREA_3 | 5 | 效果範圍 3：半徑 3 的菱形（共 25 格，畫 21 格；距離 1 的 4 個同軸格不畫精靈）。0x124C5-0x126CB 呼叫 0x126F7 共 21 次：中心（精靈 1）、距離 3 的 12 格（0x124DB-0x1260C）、距離 2 的 8 格（0x1260F-0x126CB：4 格同軸、4 格對角）；模式 4 則 13 格全畫（0x12392-0x124B3） |
| CURSOR_OVERLAY_CLEAR_MARK | 6 | 不畫精靈，把游標格在 tile map 中那一格的 +3 byte 清成 0（0x126D0-0x126F1：`[tile map + (y × 地圖寬 + x) × 4 + 7] = 0`）；平移時也不等 tick（0x12D28） |

- 「範圍值 + 2」：四個寫入點把道具或法術的效果範圍欄加 2 後寫入（道具 0x15139-0x15140、0x1BD0D-0x1BD14；法術 0x153AA-0x153B1、0x1D181-0x1D188），src/ 寫成 `area + CURSOR_OVERLAY_AREA_0`。fd2_spell_selection_menu_main 在 0x1D366-0x1D36B 把值減 2 還原成範圍值（同一個基底），再把模式改回 1（0x1D36E）。
- 值域不只 0～6：寫入前沒有任何檢查，所以實際寫入的是「範圍值 + 2」的任何結果。依 `item_effect`、`spell_effect` 兩份紀錄交來的表內容，道具的範圍值有 4（光束炮，寫入 6，與 CURSOR_OVERLAY_CLEAR_MARK 同值），法術的範圍值有 5、7、9（寫入 7、9、11）。7、9、11 在 fd2_paint_cursor_overlay_pattern 沒有對應的分支（什麼都不畫），在 fd2_pan_cursor_to_tile_animated 不是 0 也不是 6（每格等 1 tick）。enum 只為 asm 有比較或直接寫入的 0～6 取名，其餘值在 enum 的註解說明；「光束炮的範圍值 4 加 2 正好等於 6」是不是原作者的設計無從由 asm 得知（推論：是巧合或刻意都說得通）。
- 型別維持 `uint32`，註明 `/* enum cursor_overlay_mode */`。全域本身的存取全部是 dword 的寫入與相等比較（資料證據 16 筆讀、151 筆寫），沒有大小比較；唯一的有號比較（0x115E5 `CMP EAX,1`／0x115E8 JLE）比的是讀出後存進區域變數的複本（0x115E1 存到框架、0x115EA 對框架遞減），號性屬於那個區域變數，不改全域的型別。
- 模式 6 清掉的 +3 byte：依 `object3_00060000` 的紀錄，這個 byte 是路徑搜尋與洪水填充寫在 tile map 每格的殘餘步數標記（基底 + 格序 × 4 + 7）。src/ 與 Ghidra 把模式 6 說成「clear cursor flag」是錯的（見「後續事項」42）。

### 2. 視窗的寬與高（`src/include/ui_menu.h`）

0x51A87、0x51A8B 現名 `data_fd2_battle_view_window_max_x`、`data_fd2_battle_view_window_max_y`（值 13、8），改名 `data_fd2_battle_view_window_width_tiles`、`data_fd2_battle_view_window_height_tiles`（與 `data_fd2_battle_map_width_tiles`、`data_fd2_battle_map_height_tiles` 同一種寫法）。它們是戰場視窗的寬與高（格數），不是最大座標：

- 可見判斷是「原點 ≤ x 且 原點 + 寬 > x」（0x12705-0x12724：`x < 原點` 跳出、`原點 + [0x51A87] ≤ x` 跳出；y 同理 0x1272A-0x12745），所以視窗內合法的 x 位移是 0～12。
- 捲動的邊界判斷是「地圖寬 − [0x51A87] == 視窗原點」（0x13363-0x13374；y 是 0x12EF9-0x12F0A），也就是原點的最大值等於地圖寬減視窗寬。
- 取視窗中心時乘半格的定點長度：`[0x51A87] × 0x600`（0x2007B-0x20088、0x216B9-0x216C6；y 是 0x200A1-0x200AE、0x21692-0x2169F）。

型別維持 `const uint32`：沒有任何寫入（資料證據各 39 筆讀、0 筆寫）。有號的條件跳躍（0x12724 JLE、0x1CC6E JG）比的是「原點 + 寬」與座標的和，src/ 現有的轉型已經表達，寬度本身是非負的格數，不改號性。

### 3. 地形修正表（`src/include/battle.h`）

0x51A12、0x51A2A 現名 `data_fd2_battle_tile_attr_mv_modifier_table`、`data_fd2_battle_tile_attr_def_modifier_table`，改名 `data_fd2_battle_tile_attr_ap_modifier_table`、`data_fd2_battle_tile_attr_dp_modifier_table`（與 `runtime_char` 的 `ap`、`dp` 欄位同一組用詞）。第一張表修正的是攻擊力，與移動力無關：fd2_execute_attack_damage_calculation 在 0x1ED08-0x1ED0C 把攻擊方 `runtime_char` +0x48（`ap`）放進框架、0x1ED10-0x1ED14 把防守方 +0x4A（`dp`）放進框架；0x1EDA7-0x1EDBF 以攻擊方所在格的地形類別讀 0x51A12 的項，乘攻擊力後有號除以 100 加回攻擊力；0x1EDEC-0x1EE04 以防守方所在格讀 0x51A2A 的項，同樣修正防禦力。fd2_ai_score_physical_attack（0x143F1-0x1442C）是同一個算式。

兩張表都維持 `const int32[6]`（以 ×4 讀 dword、`SAR EDX,0x1F` 後 IDIV，有號；沒有寫入；長度由下一個全域的起點決定，索引沒有範圍檢查）。

### 4. 章節事件處理表與待處理事件（`src/include/field.h`）

0x51B91 現名 `data_fd2_battle_ai_post_action_consequence_table`、0x51A8F 現名 `data_fd2_battle_ai_post_action_consequence_idx`，改名 `data_fd2_chapter_event_handler_table`、`data_fd2_chapter_pending_event_handler_idx`。表的 90 項就是 fd2_chapter_event_handler_00～59（十六進位）這組章節事件處理函式，與 AI 無關，使用者也不只是行動之後的處理：

- 回合事件直接以事件紀錄的 byte 索引呼叫（0x1A854-0x1A85A）、踩格事件以撿取參數索引（0x19511）、掉落紀錄以紀錄值索引（0x1AC1A）。
- 0x51A8F 是「這次行動走到的格事件要呼叫哪一個處理函式」：fd2_check_tile_event_post_action 讀出該格的事件編號（0x13A6B-0x13A72，0 表示沒有），取事件紀錄的 +0x33 byte（處理函式索引）與 +0x34 byte（指定的角色索引）（0x13A74-0x13A83），索引不是 0xFF 且角色相符才寫入（0x13A87-0x13A95）。我方（0x1198A-0x119A6、0x17104-0x1712D、0x188BD）、NPC（0x1D853-0x1D890）與敵方（0x1D8F8-0x1D95C、0x1D9B0-0x1D9EC）的行動迴圈都是行動前設成 0xFF、行動後不等於 0xFF 就以它索引表呼叫。
- 新增 `enum chapter_event_handler_idx`：`CHAPTER_EVENT_HANDLER_NONE = 0xFF`（沒有待處理的事件）。全域平常存的是 0～0x59 的索引，不加 `/* enum */` 註解；型別維持 `uint32`（dword 的寫入與相等比較，讀出後直接當 ×4 的索引）。
- 這個全域的 `extern` 由 `battle.h` 移到 `field.h`，與它索引的表放在一起（表的函式都在 src/field/）。
- 其餘三張章節表（`data_fd2_chapter_post_action_handler_table`、`data_fd2_chapter_init_handler_table`、`data_fd2_chapter_end_handler_table`，各 30 項，以章節編號索引）與 `data_fd2_battle_spell_handler_table`（28 項，以法術編號索引）名稱與型別都不變。

### 5. 法術閃光色表（`src/include/anim.h`）

0x51AAD `data_fd2_animation_spell_palette_flash_table` 由 `const uint8[108]` 改成新 struct `spell_palette_flash_table`（108 byte）。它是三個各 36 byte、意義不同的平面，兩個讀者都以法術編號當索引、依序讀三個平面寫到 VGA DAC 資料埠 0x3C9（0x1D700、0x1D715、0x1D72A；0x2B855、0x2B86A、0x2B87F）：

| 位移 | 大小 | 欄位 | 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0x00 | 36 | `r[36]` | uint8[36] | 各法術閃光色的 R 分量（0x1D700 `MOVZX EAX,[EBX+0x51AAD]`） |
| +0x24 | 36 | `g[36]` | uint8[36] | G 分量（0x1D715 `[EBX+0x51AD1]`） |
| +0x48 | 36 | `b[36]` | uint8[36] | B 分量（0x1D72A `[EBX+0x51AF5]`） |

陣列長度寫字面值 36：法術數的常數 `SPELL_COUNT` 目前是 `table.h` 的 `#define`，`anim.h` 不 include `table.h`；等法術數改成 enum 常數後再換（見「交出的事項」）。src/ 的 `[spell_id + 0x24]`、`[spell_id + 0x48]` 改成 `.g[spell_id]`、`.b[spell_id]`，位址算式不變。

### 6. 其餘全域與常數

- 0x51A0C `data_fd2_ui_terrain_hud_panel_offset`（`uint32`）：地形資訊面板的 x 位移。fd2_render_terrain_info_hud_panel 在游標畫面座標 y > 5 且 x < 3 時寫 0xF2（0x1AD2A-0x1AD3C）、y > 5 且 x > 9 時寫 1（0x1AD48-0x1AD5A），其他情況沿用上次的值，再加到面板左上角的位址（0x1AD64-0x1AD6C）。新增 `enum terrain_hud_panel_x`：`TERRAIN_HUD_PANEL_X_LEFT = 1`、`TERRAIN_HUD_PANEL_X_RIGHT = 0xF2`（`gfx.h`）。這個全域只會被寫入這兩個值（0x1AD3C 寫 0xF2、0x1AD5A 寫 1，初值也是 1），取值集合正好等於這個 enum，所以全域註明 `/* enum terrain_hud_panel_x */`（extern 與定義兩處），Ghidra 端宣告成 4 byte 的 `enum terrain_hud_panel_x`。
- 0x51A93 `data_fd2_graphics_forced_tile_anim_frame`（`uint32`）與 0x51A97 `data_fd2_graphics_tile_anim_palette_phase_lookup`（`const uint8[20]`）：0x12106 與 −1 比較，等於 −1 時由 tick 推進畫格計數（0x1210F-0x12158，計數到 0x14 歸 0：0x12138-0x12141），否則把它的值直接寫進畫格計數（0x1215A-0x1215F）；畫格計數再當 20 項相位表的索引（0x12164-0x12169、0x12B80-0x12B85）。新增 `enum tile_anim_frame`：`TILE_ANIM_FRAME_NOT_FORCED = -1`（`gfx.h`）；循環上限 0x14 寫成 `sizeof(data_fd2_graphics_tile_anim_palette_phase_lookup)`（相等比較，`sizeof` 的無號型別不改變跳躍）。0x51A93 在整個程式中沒有任何寫入（資料證據 2 筆讀、0 筆寫），所以執行時永遠是 −1，0x1215A 的分支走不到。
- 三張選單範本（0x51E9F、0x51EAF、0x51ED5，`const int32[4]`）：都以 `MOV ECX,4`／`REP MOVSD` 整張複製到框架（0x16F65-0x16F71、0x1729C-0x172AA、0x18DA7-0x18DB5）。三個 4 是範本的 dword 數，寫成 `sizeof(範本) / sizeof(int32)`；src/ 現在以四個逐項指定表達這個複製，沒有這個字面值，本單位不改寫複製的寫法。元素的意義是對話框四個角落各自的精靈組編號（見「後續事項」537、556）。
- 0x24D8D 的 0xBF：背景緩衝區最後一列的列號，寫成 `BATTLE_VIEW_HEIGHT - 1`（`base_work_area_geometry` 已把同一個函式的 0xC0 定為 `BATTLE_VIEW_HEIGHT`，並指出 0xBF 是它減 1）。
- 0x1D414 的 9 與 0x1D41E 的 0x1B 是法術編號（選單路徑只對 9～0x1B、且不是 0x18 的法術走 `data_fd2_battle_spell_handler_table`：0x1D414-0x1D421），退回給 `consts_spell_id`。
- 其餘全域名稱與型別都不變：旗標與計數是 `uint8`（依據見下一節），六個資源檔名是 `const char[N]`，兩張每章樂曲表是 `const uint8[30]`（`consts_bgm_track` 已決定不加 enum 註解），`data_fd2_audio_bgm_last_set_track_id` 同樣不加註解（同一份紀錄的決定）。

### 7. Ghidra 標籤與引用的處置理由

- 改名的 7 個全域：舊名的標籤處置是 `刪除`，新名由「全域型別」表套用（腳本在沒有標籤的位址建立新名）。0x51B91 另有一個沒有前綴的重複標籤 `ai_post_action_consequence_table`，一併刪除。
- 0x51B19、0x51D01、0x51D71、0x51DE9 各有一個沒有 `data_fd2_` 前綴的重複標籤（`chapter_misc_jump_table`、`special_spell_dispatch_table`、`chapter_init_jump_table`、`chapter_end_jump_table`），刪除，留下與 src/ 同名的那一個。
- 0x51EC5 `data_orphan_51ec5_…`：16 byte（4 個 int32：0、1、2、3），沒有任何引用（資料證據全部是 0），src/ 沒有對應的定義，名稱也不合命名規則，刪除標籤（資料項目留著）。
- `LE_PAGE_68`（0x51548）：落在 0x5152C 字串的中段（資料定義缺陷 `mid:00051548:LE_PAGE_68`）。依 `_unowned_object1` 的結論，`LE_PAGE_n` 的位址是 `0xE548 + (n − 1) × 0x1000`（0xE548 + 67 × 0x1000 = 0x51548），是把 LE page 在檔案中的位移誤當成記憶體位址，刪除後缺陷消失，不寫例外。
- 0x51A96 的引用（來源 0x12169）：`MOVZX EAX,[EAX+0x51A97]` 的 EAX 是畫格計數。Ghidra 沿著 0x1215A-0x1215F 把 0x51A93 的初值 −1 代進去，算出 0x51A97 − 1 = 0x51A96；但 0x1215A 只在 0x51A93 不等於 −1 時才會執行（0x12106-0x1210D），這個位址不會被讀到。刪除引用。
- 遊戲函式的另外 8 筆沒有 fixup 支持的引用是對的，保留：三處 `REP MOVSD`（ECX = 4）各讀範本起點起 16 byte，起點與起點 +4 都是實際讀到的位置；0x187F8 `MOVSD` 讀 0x51EBF 起 4 byte，0x187F9 `MOVSW` 接著讀 0x51EC3 起 2 byte（前面只有一條不帶 REP 的 MOVSD，ESI 正好前進 4）。
- AIL 的字串複製序列（`MOV ECX,n`、`MOV EDI,0x541F4`、`MOV ESI,<字串>`、`REP MOVSD`，之後視長度接 `MOVSW`、`MOVSB`），與相鄰單位 `object2_00050c82` 記下的是同一種：`REP MOVSD` 上的兩筆引用（字串起點與起點 +4，n 最小是 5）是實際讀到的位置，保留；接在 `REP MOVSD` 後面的 `MOVSW`、`MOVSB` 上的引用是 Ghidra 把 `REP MOVSD` 當成只前進 4 byte 算出來的錯誤位址（實際讀的是起點 + n × 4 之後），刪除。本單位共 12 處帶 REP 的序列（0x437AD n=9、0x437D5 n=5、0x43A6D n=8、0x43AE0 n=10、0x43B45 n=10、0x43C3D n=5、0x43E56 n=5、0x43F1D n=7、0x4401F n=6、0x440C1 n=6、0x441D1 n=6、0x45B01 n=10），刪除的是 0x437AF、0x437D7、0x43AE2、0x43C3F、0x43E58、0x43E5A、0x43F1F、0x44021、0x45B03 這 9 筆。0x4434B-0x44351 是四條不帶 REP 的 `MOVSD` 加 `MOVSW`、`MOVSB`，每條前進的量 Ghidra 都算對（0x51624、0x51628、0x5162C、0x51630、0x51634、0x51636），6 筆保留。
- CRT 的引用保留：0x46E72 `MOVSX EDX,word ptr [ESI+EBX*2]` 的 ESI 是 0x51944 或 0x5195E（0x46E2D、0x46E5F），0x472D3、0x472E4 以框架中的同一個表位址加索引讀取（0x472A8、0x472BB），引用指向的是實際被讀的表；0x4D599～0x4D5E1 以 EAX = 0x519BC 起、每筆前進 10 byte（0x4D5E7）讀 10 的次方表，引用的位址是第 0、1 筆的實際位置。
- `DAT_00051944`：0x51944 是 CRT 平年累計日數表（13 個 int16：0、31、59…365，到 0x5195D）的起點，被 mktime（0x46E2D）、__brktime（0x472A8）、__isindst（0x473C8）引用，但 Ghidra 沒有定義這 2 byte，也沒有名稱；取名 `data_crt_year_day_cumulative_nonleap_51944`。同一張表的第 1、2 項與第 3 項起現在分別掛著 `data_crt_time_const_31_days_max_51946`、`data_crt_time_const_59_max_min_or_sec_51948`、`data_crt_year_day_cumulative_nonleap_mar_to_dec_5194a` 三個名不符實的標籤，閏年表（0x5195E 起 13 個 int16）的標籤落在它的第 1 項（0x51960）；這些是外部函式庫的資料定義，本單位不重建（見「交出的事項」）。

## 型別、長度、邊界與依據

- 邊界：0x51A0C 起的資料項目首尾相接，逐一核對（括號內是長度）：0x51A0C（4）、0x51A10（1）、0x51A11（1）、0x51A12（24）、0x51A2A（24）、0x51A42（1）、0x51A43（10）、0x51A4D（12）、0x51A59（12）、0x51A65（11）、0x51A70（9）、0x51A79（10）、0x51A83（4）、0x51A87（4）、0x51A8B（4）、0x51A8F（4）、0x51A93（4）、0x51A97（20）、0x51AAB（1）、0x51AAC（1）、0x51AAD（108）、0x51B19（120）、0x51B91（360）、0x51CF9（4）、0x51CFD（4）、0x51D01（112）、0x51D71（120）、0x51DE9（120）、0x51E61（1）、0x51E62（1）、0x51E63（30）、0x51E81（30）、0x51E9F（16）、0x51EAF（16）、0x51EBF（6）、0x51EC5（16，沒有引用、src/ 沒有對應）、0x51ED5（16）到 0x51EE4。
- 唯讀：資料證據中沒有任何寫入的有 0x51A12、0x51A2A、六個檔名字串、0x51A87、0x51A8B、0x51A93、0x51A97、0x51AAD、五張函式指標表、兩張樂曲表、三張選單範本與 0x51EBF。其中 0x51A93、0x51B91、0x51D01 在 src/ 沒有 `const`，本階段不加（可能改變資料所在的區段，見「交出的事項」）。
- `spell_palette_flash_table` 的大小 108：0x51AAD 到下一個全域 0x51B19；三個平面的起點 0x51AAD、0x51AD1、0x51AF5 相距 0x24。
- `enum cursor_overlay_mode` 是 4 byte（註明在 `uint32` 的 0x51A83）；`enum terrain_hud_panel_x` 是 4 byte（註明在 `uint32` 的 0x51A0C）；`chapter_event_handler_idx`、`tile_anim_frame` 沒有註明在任何欄位或全域（0x51A8F 平常存的是處理函式索引、0x51A93 的 enum 只是哨兵值，取值集合都不等於 enum），由腳本取放得下的最小大小。
- 新增的 enum 常數只用在指定、相等比較與 switch 的 case，沒有大小比較，不需要 `(int)` 轉型。`TILE_ANIM_FRAME_NOT_FORCED` 是負值，與 `uint32` 全域比較時寫成 `(uint32)TILE_ANIM_FRAME_NOT_FORCED`。
- Ghidra 型別：`cursor_overlay_mode` 在 `/fd2/battle`，`chapter_event_handler_idx` 在 `/fd2/field`，`terrain_hud_panel_x`、`tile_anim_frame` 在 `/fd2/gfx`，`spell_palette_flash_table` 在 `/fd2/anim`。

全域的寬度與號性（對應「全域型別」表）：

- 0x51A0C：兩處寫入都是 dword 立即數（0x1AD3C 寫 0xF2、0x1AD5A 寫 1），0x1AD6C 以 dword 加到位址；沒有號性證據，維持 `uint32`；只取 `enum terrain_hud_panel_x` 的兩個值，註明這個 enum。
- 0x51A10：0x24D39 以 AL 寫入，五處讀取都是 `MOVZX`（0x24D41、0x24D59、0x24D86、0x24DAC、0x24DC9），無號 byte。
- 0x51A11：0x25982 `MOVZX` 後與 dword 參數比較，0x25997 以 AL 寫入，無號 byte。
- 0x51A42：0x11892 `CMP byte`、0x1189B `DEC byte`，只與 0 比較，維持 `uint8`。
- 0x51A8F：dword 的立即數寫入與相等比較（0x1198A、0x119A6），0x13A95 寫入的是 `MOVZX` 讀出的 byte（0x13A7F），讀出後當 ×4 的索引（0x11996-0x1199C），無號。
- 0x51A93：0x12106 dword 比較、0x1215A dword 讀出後原樣寫進畫格計數；沒有號性證據，維持 `uint32`。
- 0x51AAB、0x51AAC、0x51E61、0x51E62：全部以 byte 存取，讀取是 `MOVZX` 後 `TEST`（0x1AD0C、0x1AD1B、0x172C4、0x172DA、0x17306）或 `CMP byte,0`（0x25A3A、0x25AB1），寫入是 0、1 或 `XOR byte,1`（0x173BA），布林 byte。
- 0x51CF9、0x51CFD：寫入的是 `data_fd2_battle_cursor_world_x`、`data_fd2_battle_cursor_world_y`（`uint32`）的值（0x1BE01-0x1BE10、0x1D250、0x1D25A），讀出後以 dword 推入（0x2220F-0x22235），維持 `uint32`。
- 兩張樂曲表：全部以 `MOVZX byte` 讀（0x1A507、0x1A50E 等），無號 byte。
- 五張函式指標表：以 `CALL dword ptr [EAX*4+表]` 間接呼叫；參數個數依呼叫點的推入與清除（章節行動後處理與章節事件處理是 1 個：0x1197A-0x11982、0x1199B-0x119A3；法術處理是 3 個：0x15416-0x15426；章節初始化與結束沒有推入：0x25E23、0x25E3A）。

## 全域型別

| 位址 | 全域 | 型別 | 依據 |
| --- | --- | --- | --- |
| 00051a0c | data_fd2_ui_terrain_hud_panel_offset | uint32 /* enum terrain_hud_panel_x */ | 0001ad3c, 0001ad5a, 0001ad6c |
| 00051a10 | data_fd2_graphics_text_scroll_pending_line_count | uint8 | 00024d39, 00024d41, 00024d86 |
| 00051a11 | data_fd2_audio_bgm_last_set_track_id | uint8 | 00025982, 00025997 |
| 00051a12 | data_fd2_battle_tile_attr_ap_modifier_table | const int32[6] | 0001ed08-0001ed0c, 0001eda7-0001edbf, 000143f1-0001440f |
| 00051a2a | data_fd2_battle_tile_attr_dp_modifier_table | const int32[6] | 0001ed10-0001ed14, 0001edec-0001ee04, 00014413-0001442c |
| 00051a42 | data_fd2_ui_click_debounce_skip_count | uint8 | 00011892, 0001189b |
| 00051a43 | data_fd2_string_resource_filename_fdtxt_dat | const char[10] | 000101e9, 000108b7 |
| 00051a4d | data_fd2_string_resource_filename_fdother_dat | const char[12] | 00010131, 00010753 |
| 00051a59 | data_fd2_string_resource_filename_fdfield_dat | const char[12] | 0001015d, 0001020f |
| 00051a65 | data_fd2_string_resource_filename_fdshap_dat | const char[11] | 00010244, 0001025e |
| 00051a70 | data_fd2_string_resource_filename_dato_dat | const char[9] | 000161b8, 0001629d |
| 00051a79 | data_fd2_string_resource_filename_fdmus_dat | const char[10] | 000259f5 |
| 00051a83 | data_fd2_battle_cursor_overlay_mode | uint32 /* enum cursor_overlay_mode */ | 000115dc-000115ea, 000122e6, 000126d0, 00011b87, 00012d1f, 00012d28 |
| 00051a87 | data_fd2_battle_view_window_width_tiles | const uint32 | 00012715-00012724, 00013363-00013374, 0002007b-00020088 |
| 00051a8b | data_fd2_battle_view_window_height_tiles | const uint32 | 00012736-00012745, 00012ef9-00012f0a, 000200a1-000200ae |
| 00051a8f | data_fd2_chapter_pending_event_handler_idx | uint32 | 00013a7f-00013a95, 0001198a-000119a6 |
| 00051a93 | data_fd2_graphics_forced_tile_anim_frame | uint32 | 00012106, 0001215a-0001215f |
| 00051a97 | data_fd2_graphics_tile_anim_palette_phase_lookup | const uint8[20] | 00012138-00012141, 00012164-00012169, 00012b80-00012b85 |
| 00051aab | data_fd2_ui_terrain_hud_user_enabled | uint8 | 0001ad0c-0001ad15, 000173ba, 00017306 |
| 00051aac | data_fd2_ui_play_active_flag | uint8 | 0001ad1b-0001ad24, 000135b4, 000135d4 |
| 00051aad | data_fd2_animation_spell_palette_flash_table | const spell_palette_flash_table | 0001d700, 0001d715, 0001d72a, 0002b855, 0002b86a, 0002b87f |
| 00051b19 | data_fd2_chapter_post_action_handler_table | void (*const [30])(uint32) | 00011975-00011982 |
| 00051b91 | data_fd2_chapter_event_handler_table | void (*[90])(uint32) | 00011996-000119a3, 0001a854-0001a85a |
| 00051cf9 | data_fd2_battle_teleport_dest_world_x | uint32 | 0001be01-0001be06, 00022215 |
| 00051cfd | data_fd2_battle_teleport_dest_world_y | uint32 | 0001be0b-0001be10, 0002220f |
| 00051d01 | data_fd2_battle_spell_handler_table | void (*[28])(uint32, uint32, uint8 *) | 00015416-00015426, 0001d470-0001d479 |
| 00051d71 | data_fd2_chapter_init_handler_table | void (*const [30])(void) | 00025e3a |
| 00051de9 | data_fd2_chapter_end_handler_table | void (*const [30])(void) | 00025e23 |
| 00051e61 | data_fd2_audio_bgm_enabled_flag | uint8 | 000172c4, 00025a3a, 0001736e |
| 00051e62 | data_fd2_audio_sfx_enabled_flag | uint8 | 000172da, 00025ab1, 000173cf |
| 00051e63 | data_fd2_audio_per_chapter_player_turn_bgm_track | const uint8[30] | 0001a507, 0001a610 |
| 00051e81 | data_fd2_audio_per_chapter_enemy_turn_bgm_track | const uint8[30] | 0001a50e, 0001a57a |
| 00051e9f | data_fd2_ui_field_command_menu_options_template | const int32[4] | 00016f65-00016f71 |
| 00051eaf | data_fd2_ui_game_options_menu_slots_template | const int32[4] | 0001729c-000172aa |
| 00051ebf | data_fd2_string_ui_render_decimal_format_template | const char[6] | 000187f3-000187f9 |
| 00051ed5 | data_fd2_ui_inline_action_menu_template | const int32[4] | 00018da7-00018db5 |

## 後續事項

- 42：成立。0x126D0-0x126F1：模式 6 把 `[tile map + (游標 y × 地圖寬 + 游標 x) × 4 + 7]` 清成 0，這是 tile map 每格的 +3 byte（殘餘步數標記），不是游標旗標。`src/field/chinit.c` 中這個全域定義前的註解由本單位改寫（見「套用」）；`src/gfx/rndscene.c` fd2_paint_cursor_overlay_pattern 的函式標頭（「phase 6: clear cursor flag」）本單位不動，交給逐函式改寫（見「交出的事項」）。
- 43：成立，改名 `data_fd2_battle_cursor_overlay_mode` 並新增 `enum cursor_overlay_mode`（設計第 1 部分）。依據：000122e6, 000122fc, 00012309, 00012385, 000124b8, 000126d0
- 75：成立。0x11B87 `CMP dword ptr [0x51A83],0`／0x11B8E JZ 到 0x11B9A 返回，不等於 0 才落到 0x11B90 重繪；0 的意思是「不畫游標疊圖」，不是「沒有戰鬥動畫在執行」。fd2_cursor_move_up、fd2_cursor_move_down（0x11BE6）的函式標頭交給逐函式改寫；全域已改名。
- 77：成立，同 75（0x11C98 的比較與 0x11C9F 的 JZ）；fd2_cursor_move_left 與 fd2_cursor_move_right（0x11C45）的函式標頭交給逐函式改寫。
- 338：成立，改名 `data_fd2_battle_tile_attr_ap_modifier_table`（設計第 3 部分）。依據：0001ed08-0001ed0c, 0001eda7-0001edbf
- 350：成立，改名 `data_fd2_battle_view_window_width_tiles`、`data_fd2_battle_view_window_height_tiles`（設計第 2 部分）。依據：00012715-00012724, 000216b9-000216c6, 00021692-0002169f
- 398：統一為模式值。0x24CB5 的 `MOV dword ptr [0x51A83],0` 與同函式 0x24C54 以 ESI（0x24C2B `XOR ESI,ESI`）寫入的 0 是同一個值 `CURSOR_OVERLAY_NONE`；現行第 1 階段紀錄中 I:00024cb5:1 已是 named_const，本單位以「決定」表認領。
- 405：同 398；0x23021、0x23069、0x23971、0x24CB5 都是 `CURSOR_OVERLAY_NONE`。
- 537：成立。0x174FB-0x17511：fd2_open_settings_dialog_with_slide 以「第 1 個參數的第 i 項 × 3 + 第 2 個參數的第 i 項 × 2」算精靈編號，所以範本的值是精靈組編號（每組 3 個精靈），不是文字 ID；0x172C4-0x17318 每一圈以 0x12、0x14、0x16、0x18 加上開關狀態重算四項。`src/table/uitab.c` 的資料註解由本單位改正（見「套用」）；`src/ui_menu/menucfg.c` fd2_game_options_menu_loop 的函式標頭（「text-token labels」）交給逐函式改寫。
- 556：成立。0x18DA7-0x18DB5 把範本複製到框架，0x18E5B-0x18E67 把這份複本的位址當第 1 個參數傳給 fd2_open_settings_dialog_with_slide（0x1741C），與 537 是同一個參數：每個角落的精靈組編號。`src/table/uitab.c` 的資料註解由本單位改正；`src/ui_menu/menu.c` fd2_player_inline_action_menu_dispatch 的函式標頭交給逐函式改寫。

其他紀錄交給本單位的事項：

- `item_effect` 紀錄（I:0001513d:1、I:0001bd11:1，0x15139-0x15140、0x1BD0D-0x1BD14）：道具的範圍值還有 4，寫入的模式值是 6。已納入設計第 1 部分的值域說明；兩筆都寫 `CURSOR_OVERLAY_AREA_0`（「範圍值 + 2」的基底）。0x15145-0x1514D：寫入之後才判斷距離類別，小於 0x10 才呼叫 fd2_pan_cursor_to_tile_animated（0x1515B），其餘走 0x15168 的分支，該分支在 0x151DD 另外直接寫入 6 再平移（0x15287）。
- `spell_effect` 紀錄（I:000153ae:1、I:0001d185:1，0x153AA-0x153B1、0x1D181-0x1D188）：法術的範圍值還有 5、7、9，寫入的模式值是 7、9、11。已納入值域說明：這三個值沒有 enum 常數，在 fd2_paint_cursor_overlay_pattern 走到 0x126D7 的 JNZ 返回（不畫），在 fd2_pan_cursor_to_tile_animated 每格等 1 tick（0x12D1F-0x12D38）。兩筆都寫 `CURSOR_OVERLAY_AREA_0`。
- `object3_00060000` 紀錄（「交出的事項」給本單位的一則；0x51B19、0x51B91、0x51D01、0x51D71、0x51DE9）：該單位已刪除 `table.h` 中沒有使用處的 `CHAPTER_INIT_HANDLER_SLOTS`、`CHAPTER_END_HANDLER_SLOTS`、`CHAPTER_POST_ACTION_SLOTS`、`CHAPTER_EVENT_HANDLER_SLOTS`、`SPELL_DISPATCH_SLOTS`，請本單位決定表長要不要另訂常數。結論：不另訂 enum 常數，五張表的表長維持宣告中的字面值（30、90、28、30、30）。依據是五個呼叫點都沒有任何與表長相關的立即數或界限檢查，索引讀出後直接 `CALL dword ptr [EAX*4+表]`：
  - 0x51B19：0x11975 `MOV EAX,[0x53C03]`（章節編號）、0x1197A `PUSH ESI`、0x1197B `CALL [EAX*4+0x51B19]`、0x11982 `ADD ESP,4`。
  - 0x51B91：0x1198A `CMP dword ptr [0x51A8F],0xFF`／0x11994 JZ（比的是「沒有待處理事件」的哨兵 `CHAPTER_EVENT_HANDLER_NONE`，不是表長）、0x11996 `MOV EAX,[0x51A8F]`、0x1199C `CALL [EAX*4+0x51B91]`、0x119A3 `ADD ESP,4`。
  - 0x51D01：0x1540F `MOV EAX,[0x53C2F]`、0x1541F `CALL [EAX*4+0x51D01]`、0x15426 `ADD ESP,0xC`；0x1D461-0x1D466 以 `MOVZX` 讀出法術編號、0x1D479 `CALL [EAX*4+0x51D01]`、0x1D480 `ADD ESP,0xC`。選單路徑在 0x1D414-0x1D421 有 9 與 0x1B 的範圍判斷，但那是法術編號的範圍（已退回 `consts_spell_id`，見「交出的事項」），0x1B 雖然是表的最後一個索引，判斷是 0x1D414 `CMP EAX,9`／0x1D417 JL、0x1D419 `CMP EAX,0x18`／0x1D41C JZ、0x1D41E `CMP EAX,0x1B`／0x1D421 JLE 夾出的法術區間（區間外走 0x1D423 的另一條路徑），比的是「哪些法術經由這張表施放」而不是表長，AI 路徑（0x1540F）則完全不檢查，不足以作為表長常數的依據。
  - 0x51D71：0x25E35 `MOV EAX,[0x53C03]`、0x25E3A `CALL [EAX*4+0x51D71]`，沒有推入、沒有比較。
  - 0x51DE9：0x25E1E `MOV EAX,[0x53C03]`、0x25E23 `CALL [EAX*4+0x51DE9]`，沒有推入、沒有比較。
  
  表長在 asm 中只表現為資料項目的長度（Ghidra 的 `pointer[30]`、`pointer[90]`、`pointer[28]`、`pointer[30]`、`pointer[30]`，即 0x78、0x168、0x70、0x78、0x78 byte，首尾與相鄰全域相接，見「型別、長度、邊界與依據」），沒有程式碼使用它，所以不需要名稱；三張以章節編號索引的表長 30 是章節數，若日後有章節數的 enum 常數可以改用（推論，不在本單位範圍，也沒有 asm 用到它）。src/ 不修改。

## 重大翻案

- 名為「戰鬥動畫相位」的全域（0x51A83）其實是「游標疊圖模式」：0 不畫、1 只畫游標、2～5 是效果範圍 0～3 的範圍框、6 是清掉游標所在格的步數標記；src/ 與 Ghidra 把 0 解釋成「沒有動畫在跑」、把 6 解釋成「清除游標旗標」都是錯的。依據：000122e6, 000126d0-000126f1, 00011b87-00011b8e
- 名為「視窗最大 x／y」的兩個全域（0x51A87、0x51A8B，值 13、8）其實是視窗的寬與高（格數）；合法的最大位移是 12 與 7。依據：00012715-00012724, 00013363-00013374
- 名為「移動力地形修正表」的表（0x51A12）修正的是攻擊力，與移動力無關；src/ 註解寫的「也套用到移動消耗」沒有任何 asm 依據。依據：0001ed08-0001ed0c, 0001eda7-0001edbf
- 名為「AI 行動後果表」的函式指標表（0x51B91）其實是全部章節事件處理函式的表，回合事件、踩格事件、掉落事件與我方行動都經由它呼叫，不是 AI 專用。依據：0001a854-0001a85a, 00019511, 0001ac1a, 0001198a-0001199c
- 遊戲選項選單與行動選單的範本表（0x51EAF、0x51ED5、0x51E9F）存的是對話框四個角落的精靈組編號，不是文字 ID 或選項編號。依據：000174fb-00017511, 00018e5b-00018e67
- 傳送目的格的兩個全域（0x51CF9、0x51CFD）在原版映像中的初值是 0x12、0x12，src/ 卻定義成沒有初值（0）；src/ 註解說「一定先寫後讀」只對選單路徑成立，敵方 AI 的施法路徑不經過寫入點就可以呼叫傳送法術的處理函式（是否真的會發生是推論，沒有 runtime 證據）。依據：0001be01-0001be10, 0002220f-00022215, 0001540f-0001541f

## 交出的事項

- 給 `consts_spell_id`：I:0001d414:1（0x1D414 的 9）與 I:0001d41e:1（0x1D41E 的 0x1B）是法術編號，本單位退回。兩者夾出走 `data_fd2_battle_spell_handler_table` 的範圍（9～0x1B，0x1D419 另外排除 0x18）；0x1B 同時是這張 28 項表的最後一個索引。
- 給 `object2_00053a81`：I:00012138:1（0x12138 的 0x14，`data_fd2_battle_tile_map_anim_frame_counter` 的循環上限）已由本單位認領成 `sizeof(data_fd2_graphics_tile_anim_palette_phase_lookup)`，該單位不必再處理。
- 給 `rest_battle_btl_turn`：fd2_check_tile_event_post_action 中 0x13A87 `CMP EDX,0xFF` 的 0xFF（格事件紀錄 +0x33 的處理函式索引的「沒有」值）與本單位的 `CHAPTER_EVENT_HANDLER_NONE` 同義，請寫同一個常數。
- 給 `rest_input_input`：fd2_wait_for_action_target_input 中 0x115E5 的 1 是 `CURSOR_OVERLAY_CURSOR_ONLY`（模式大於它時減 1 得掃描距離，也就是範圍值 + 1）；`src/input/input.c` 的區域變數 `anim_phase_ref` 的名稱在逐函式改寫時一併改掉。
- 給 `rest_ui_menu_menucfg`：fd2_game_options_menu_loop 中 0x172D3、0x172E9、0x172FF、0x17315 的 0x12、0x14、0x16、0x18 與 `data_fd2_ui_game_options_menu_slots_template` 的四個值相同，都是精靈組編號的基底（加上開關狀態 0 或 1），框架上的範本複本每一圈都被它們重算覆寫（0x172D6、0x172EC、0x17302、0x17318）。
- 給逐函式改寫（第 36 張）：本單位不動函式標頭，下列標頭還留著舊名或錯誤的說法：`src/gfx/rndscene.c` fd2_paint_cursor_overlay_pattern（「anim_phase」「phase 6: clear cursor flag」）；`src/ui_menu/cursor.c` 四個 fd2_cursor_move_*（「anim_phase == 0」表示沒有動畫）、fd2_pan_cursor_and_window（「Resets anim_phase」）；`src/field/chinit.c` 各章初始化函式與 `src/field/chevt2.c` 中提到 `data_fd2_battle_anim_phase` 的標頭；`src/ui_menu/menucfg.c` fd2_game_options_menu_loop（「text-token labels」）；`src/ui_menu/menu.c` fd2_player_inline_action_menu_dispatch（「slot ids」）；`src/battle/btl_turn.c` 第 638 行與 `src/field/chevt2.c` 第 500 行提到 `data_fd2_battle_ai_post_action_consequence_table` 的標頭；`src/gfx/rndstat.c` fd2_render_terrain_info_hud_panel。函式 fd2_set_battle_anim_phase_to_1（0x35C18，只把模式設成 `CURSOR_OVERLAY_CURSOR_ONLY`）的名稱也含舊詞。
- 給編排者（工具、知識庫與紀錄中的舊名）：七個全域改名後，下列檔案還有舊名，套用者的提交範圍不含它們：`tools/chevt_audit/enum_live_consequence.py`、`tools/code_emit/data/emit_issues.json`、`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info.json`、`tools/src_refine/data/src_info_by_name.json`、`tools/src_refine/data/baseline_hash.txt`；`program_info/battle.md`、`program_info/field.md`、`program_info/ui_menu.md`、`rebuild_info/equivalence/watcom_abi.md`；`rebuild_info/records/_index.md`「全域型別」範例的 `data_fd2_battle_anim_phase`；`rebuild_info/records/classify/` 與 `functions/` 共 93 個檔的說明文字（不是 `named_const` 的 `target`）。舊名與新名一對一：`data_fd2_battle_anim_phase`→`data_fd2_battle_cursor_overlay_mode`（0x51A83）、`data_fd2_battle_view_window_max_x`→`data_fd2_battle_view_window_width_tiles`（0x51A87）、`data_fd2_battle_view_window_max_y`→`data_fd2_battle_view_window_height_tiles`（0x51A8B）、`data_fd2_battle_tile_attr_mv_modifier_table`→`data_fd2_battle_tile_attr_ap_modifier_table`（0x51A12）、`data_fd2_battle_tile_attr_def_modifier_table`→`data_fd2_battle_tile_attr_dp_modifier_table`（0x51A2A）、`data_fd2_battle_ai_post_action_consequence_idx`→`data_fd2_chapter_pending_event_handler_idx`（0x51A8F）、`data_fd2_battle_ai_post_action_consequence_table`→`data_fd2_chapter_event_handler_table`（0x51B91）。單位清單（`.scratch/src-ghidra-refine-run/data_units.tsv`）中本單位的 `name:` 種子也是舊名。
- 給之後走完整關卡的票：（1）0x51CF9、0x51CFD 兩個傳送目的格全域在原版映像的初值是 0x12（0x51CF9 起的 8 byte 是 `12 00 00 00 12 00 00 00`），`src/ui_menu/status.c` 定義成沒有初值；fd2_execute_ai_offensive_spell 以最佳法術編號直接索引法術處理表（0x1540F-0x1541F），不經過兩個寫入點（0x1BE06、0x1D250），法術編號不小於 0x0A 就走這張表（0x153DE-0x153E5、0x1540A），表的第 0x17 項是 fd2_cast_spell_17_teleport（0x2218A）；若敵方施放法術 0x17，它在 0x2220F-0x22215 讀到的就是初值（敵方是否會選中法術 0x17 是推論）。改成有初值會改變 FD2.EXE 的資料，不在本階段套用。（2）0x51A93 `data_fd2_graphics_forced_tile_anim_frame`、0x51B91 `data_fd2_chapter_event_handler_table`、0x51D01 `data_fd2_battle_spell_handler_table` 沒有任何寫入，src/ 卻沒有 `const`；加上 `const` 可能改變資料所在的區段。（3）0x51EC5 起 16 byte（4 個 int32：0、1、2、3）是原版中沒有任何引用的資料，src/ 沒有對應的定義。（4）0x51A93 永遠是 −1，fd2_composite_battle_tile_map 中 0x1215A-0x1215F 的分支走不到（痕跡候選）。
- 給 `consts_spell_id`（或擁有法術數常數的單位）：`spell_palette_flash_table` 三個陣列的長度 36 是法術數；`SPELL_COUNT` 改成 enum 常數並可由 `anim.h` 取得後，改用它。
- 給編排者（Ghidra 資料定義，外部函式庫）：CRT 的兩張累計日數表（0x51944 與 0x5195E，各 13 個 int16）現在被切成 `undefined`（0x51944）、0x51946、0x51948、0x5194A（含閏年表開頭）、0x51960 五段，標籤名（「31 days max」「59 max min or sec」「mar to dec」）與內容不符；本單位只替 0x51944 取名。另外 0x514CA、0x514F2、0x5150A、0x51596、0x515D5、0x515F1、0x51621、0x51637、0x5166B 這 9 個 `data_ail_string_*` 標籤落在對齊用的填充 byte 上，程式引用的字串起點分別是 0x514CC、0x514F4、0x5150C、0x51598、0x515D8、0x515F4、0x51624、0x51638、0x5166C（引用的指令：0x437A8、0x437D0、0x43A67、0x43E51、0x4401A、0x440BC、0x44341、0x44408、0x4487E），與 `object2_00050c82` 記下的是同一種現象。

## 套用

src/ 的修改只有全域改名、新增 enum 與 struct、把字面值換成常數名、資料定義的註解，不改任何運算。FD2.EXE 預期只有名稱的差異（七個全域的符號名）與未初始化全域換位的差異，以 `apply.py gate` 判定。函式標頭註解一律不動（Ghidra 的 plate 因此不變）：下面說「程式碼中」的取代都不包含註解內的文字，註解只改明列的資料定義註解。行號以本紀錄寫成時的 src/ 為準，已移動時以原文定位。

1. 七個全域改名。在下列檔案的程式碼中（註解以外），把舊名整字取代成新名：
   - `data_fd2_battle_anim_phase` → `data_fd2_battle_cursor_overlay_mode`：`src/battle/btl_ai.c`、`src/battle/btl_aitg.c`、`src/battle/btl_init.c`、`src/battle/btl_turn.c`、`src/dialog/dialog.c`、`src/field/chend1.c`、`src/field/chend2.c`、`src/field/chevt1.c`、`src/field/chevt2.c`、`src/field/chinit.c`、`src/field/chtrans.c`、`src/gfx/rndscene.c`、`src/input/input.c`、`src/life/main.c`、`src/spell/spelleff.c`、`src/spell/spellsel.c`、`src/ui_menu/cursor.c`、`src/ui_menu/menu.c`、`src/ui_menu/status.c`、`tests/include/fieldfix.h`。
   - `data_fd2_battle_view_window_max_x` → `data_fd2_battle_view_window_width_tiles`，`data_fd2_battle_view_window_max_y` → `data_fd2_battle_view_window_height_tiles`：`src/anim/anicombt.c`、`src/anim/aniui.c`、`src/anim/aniwalk.c`、`src/gfx/blittile.c`、`src/gfx/rndscene.c`、`src/spell/spellcin.c`、`src/ui_menu/menufld.c`。
   - `data_fd2_battle_tile_attr_mv_modifier_table` → `data_fd2_battle_tile_attr_ap_modifier_table`，`data_fd2_battle_tile_attr_def_modifier_table` → `data_fd2_battle_tile_attr_dp_modifier_table`：`src/battle/battle.c`、`src/battle/btl_aisc.c`、`src/gfx/rndstat.c`。
   - `data_fd2_battle_ai_post_action_consequence_idx` → `data_fd2_chapter_pending_event_handler_idx`：`src/battle/btl_ai.c`、`src/battle/btl_turn.c`、`src/ui_menu/menu.c`。
   - `data_fd2_battle_ai_post_action_consequence_table` → `data_fd2_chapter_event_handler_table`：`src/battle/btl_ai.c`、`src/battle/btl_turn.c`、`src/ui_menu/menu.c`、`src/ui_menu/menufld.c`。
   - `src/table/btltab.c`（這個檔沒有函式，全部註解都是資料定義的註解）：程式碼與註解中的上列七個舊名全部整字取代成新名（註解中跨行斷開的 `data_fd2_battle_tile_attr_def_` 與下一行的 ` * modifier_table` 改成 `data_fd2_battle_tile_attr_dp_` 與 ` * modifier_table`）。
2. `src/include/battle.h`：
   - 在 `/* ---- globals ---- */` 之前加入：

```c
/* What the battle scene draws on the cursor tile, kept in
 * data_fd2_battle_cursor_overlay_mode and drawn by
 * fd2_paint_cursor_overlay_pattern. Item and spell targeting store
 * CURSOR_OVERLAY_AREA_0 + the effect's area value without a range check, so
 * values above 6 occur (area 5, 7, 9 give 7, 9, 11): they draw nothing. */
enum cursor_overlay_mode {
    CURSOR_OVERLAY_NONE        = 0, /* nothing; cursor steps skip the immediate redraw and pans do not wait a tick per tile */
    CURSOR_OVERLAY_CURSOR_ONLY = 1, /* cursor sprite 0 on the cursor tile */
    CURSOR_OVERLAY_AREA_0      = 2, /* effect area 0: sprite 1 on the cursor tile; also the base added to an area value */
    CURSOR_OVERLAY_AREA_1      = 3, /* effect area 1: diamond of radius 1 (5 tiles) */
    CURSOR_OVERLAY_AREA_2      = 4, /* effect area 2: diamond of radius 2 (13 tiles) */
    CURSOR_OVERLAY_AREA_3      = 5, /* effect area 3: diamond of radius 3 (21 tiles drawn; the 4 on-axis tiles at distance 1 get no sprite) */
    CURSOR_OVERLAY_CLEAR_MARK  = 6  /* no sprite; clears the residual-step mark (+3 byte) of the cursor's tile-map cell, and pans do not wait */
};

```

   - `extern uint32 data_fd2_battle_anim_phase;                               /* 0x51A83 */` 改成 `extern uint32 data_fd2_battle_cursor_overlay_mode; /* enum cursor_overlay_mode */ /* 0x51A83 */`。
   - 刪除 `extern uint32 data_fd2_battle_ai_post_action_consequence_idx;           /* 0x51A8F */` 這一行（移到 `field.h`）。
   - `extern const int32  data_fd2_battle_tile_attr_mv_modifier_table[6];           /* 0x51A12 */` 改成 `extern const int32  data_fd2_battle_tile_attr_ap_modifier_table[6];           /* 0x51A12 */`；`extern const int32  data_fd2_battle_tile_attr_def_modifier_table[6];          /* 0x51A2A */` 改成 `extern const int32  data_fd2_battle_tile_attr_dp_modifier_table[6];           /* 0x51A2A */`。
3. `src/include/field.h`：
   - 在 `/* ---- globals ---- */` 之前加入：

```c
/* data_fd2_chapter_pending_event_handler_idx while no tile event is pending;
 * otherwise it holds an index into data_fd2_chapter_event_handler_table. */
enum chapter_event_handler_idx {
    CHAPTER_EVENT_HANDLER_NONE = 0xFF
};

```

   - `extern void (*data_fd2_battle_ai_post_action_consequence_table[90])(uint32); /* 0x51B91 */` 改成下面兩行：

```c
extern void (*data_fd2_chapter_event_handler_table[90])(uint32); /* 0x51B91 */
extern uint32 data_fd2_chapter_pending_event_handler_idx;        /* 0x51A8F */
```

4. `src/include/ui_menu.h`：`extern const uint32 data_fd2_battle_view_window_max_x;                        /* 0x51A87 */` 改成 `extern const uint32 data_fd2_battle_view_window_width_tiles;                  /* 0x51A87 */`；`extern const uint32 data_fd2_battle_view_window_max_y;                        /* 0x51A8B */` 改成 `extern const uint32 data_fd2_battle_view_window_height_tiles;                 /* 0x51A8B */`。
5. `src/include/gfx.h`：在 `#pragma pack(1)`（`enum palette_cycle` 之後的那一個）之前加入：

```c
/* Values of data_fd2_ui_terrain_hud_panel_offset: the x offset in pixels of
 * the terrain-info panel inside the battle view, chosen by
 * fd2_render_terrain_info_hud_panel so the panel does not cover the cursor. */
enum terrain_hud_panel_x {
    TERRAIN_HUD_PANEL_X_LEFT  = 1,
    TERRAIN_HUD_PANEL_X_RIGHT = 0xF2
};

/* data_fd2_graphics_forced_tile_anim_frame while no frame is forced: the
 * tile-animation frame counter then advances with the BIOS tick. */
enum tile_anim_frame {
    TILE_ANIM_FRAME_NOT_FORCED = -1
};

```

   - `extern uint32 data_fd2_ui_terrain_hud_panel_offset;               /* 0x51A0C */`（第 142 行）改成 `extern uint32 data_fd2_ui_terrain_hud_panel_offset; /* enum terrain_hud_panel_x */ /* 0x51A0C */`。

6. `src/include/anim.h`：
   - 在 `/* ---- globals ---- */` 之前加入：

```c
#pragma pack(1)

/* data_fd2_animation_spell_palette_flash_table @ 0x51AAD -- the colour the
 * VGA DAC entry 0 is flashed to while a spell is cast, one entry per spell id
 * (36 spells), stored as three planes. */
typedef struct {
    uint8 r[36];  /* +0x00  red component, by spell id */
    uint8 g[36];  /* +0x24  green component, by spell id */
    uint8 b[36];  /* +0x48  blue component, by spell id */
} spell_palette_flash_table;

ASSERT_OFFSET(spell_palette_flash_table, r, 0x00);
ASSERT_OFFSET(spell_palette_flash_table, g, 0x24);
ASSERT_OFFSET(spell_palette_flash_table, b, 0x48);
ASSERT_SIZE(spell_palette_flash_table, 108);

#pragma pack()

```

   - `extern const uint8 data_fd2_animation_spell_palette_flash_table[108];   /* 0x51AAD  36*3 RGB planes R/G/B */` 改成 `extern const spell_palette_flash_table data_fd2_animation_spell_palette_flash_table; /* 0x51AAD */`。
7. `src/table/anitab.c`：
   - `const uint8 data_fd2_animation_spell_palette_flash_table[108] = {` 改成 `const spell_palette_flash_table data_fd2_animation_spell_palette_flash_table = {`（初始值清單與結尾的 `};` 不動）。
   - 定義前的註解：從 ` * data_fd2_animation_spell_palette_flash_table @ 0x51AAD  (108 bytes, uint8[108])` 這一行起，到 ` *     outp(0x3C9, table[spell_id]);            // R  (same +0/+0x24/+0x48 trio)` 這一行為止（目前第 40～56 行），整段換成下面的內容；前面的 ` * ----` 分隔行與後面從 ` * Each byte is fed to the 8-bit VGA palette DAC data port` 起的各行不動。舊註解的 `(no struct field, no stride>1)` 與以 `pattern_id + 0x24`、`+ 0x48` 寫的虛擬碼和新的 struct 版面矛盾，所以一併改掉（asm：0x1D700、0x1D715、0x1D72A 分別讀 `[EBX+0x51AAD]`、`[EBX+0x51AD1]`、`[EBX+0x51AF5]`，就是 r、g、b 三個欄位）。

```c
 * data_fd2_animation_spell_palette_flash_table @ 0x51AAD  (108 bytes, spell_palette_flash_table)
 *
 * Per-spell VGA DAC index-0 flash colour table: three 36-byte planes, one
 * per colour component, each indexed by spell_id (0x00..0x23 == 0..35):
 *   r @ +0x00 (offset  0..35)
 *   g @ +0x24 (offset 36..71)
 *   b @ +0x48 (offset 72..107)
 *
 * The three planes are the r/g/b fields of spell_palette_flash_table; both
 * readers index every plane with the same spell_id:
 *   fd2_play_spell_palette_flash_with_sfx @ 0x1D700
 *     outp(0x3C9, table.r[spell_id]);   // 0x1D700 [EBX+0x51AAD]
 *     outp(0x3C9, table.g[spell_id]);   // 0x1D715 [EBX+0x51AD1]
 *     outp(0x3C9, table.b[spell_id]);   // 0x1D72A [EBX+0x51AF5]
 *   fd2_play_figani_animation_loop @ 0x2B855
 *     outp(0x3C9, table.r[spell_id]);   // then .g / .b (0x2B855, 0x2B86A, 0x2B87F)
```
8. `src/anim/anicine.c` fd2_play_figani_animation_loop（第 1180～1187 行的三個 `outp(0x3C9, …)`）：`data_fd2_animation_spell_palette_flash_table[spell_id]);` 改成 `data_fd2_animation_spell_palette_flash_table.r[spell_id]);`；跨兩行的 `data_fd2_animation_spell_palette_flash_table[spell_id` 與 `+ 0x24]);` 合成一行 `data_fd2_animation_spell_palette_flash_table.g[spell_id]);`；跨兩行的 `data_fd2_animation_spell_palette_flash_table[spell_id` 與 `+ 0x48]);` 合成一行 `data_fd2_animation_spell_palette_flash_table.b[spell_id]);`。
9. `src/spell/spellsel.c`：
   - fd2_play_spell_palette_flash_with_sfx（第 524～528 行）：`data_fd2_animation_spell_palette_flash_table[spell_id]);` 改成 `data_fd2_animation_spell_palette_flash_table.r[spell_id]);`；`data_fd2_animation_spell_palette_flash_table[spell_id + 0x24]);` 改成 `data_fd2_animation_spell_palette_flash_table.g[spell_id]);`；`data_fd2_animation_spell_palette_flash_table[spell_id + 0x48]);` 改成 `data_fd2_animation_spell_palette_flash_table.b[spell_id]);`。
   - 第 397 行（步驟 1 改名之後）`data_fd2_battle_cursor_overlay_mode = (uint32)pSpell->area + 2;` 的 `+ 2;` 改成 `+ CURSOR_OVERLAY_AREA_0;`。
10. 游標疊圖模式的常數。步驟 1 改名之後，在步驟 1 第一項列出的全部檔案中：
    - 每一行 `data_fd2_battle_cursor_overlay_mode = 0;` 改成 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;`（src/ 共 120 行，`tests/include/fieldfix.h` 1 行）。
    - 每一行 `data_fd2_battle_cursor_overlay_mode = 1;` 改成 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;`（src/ 共 29 行）。**排除** `src/field/chinit.c` 檔尾的定義行 `uint32 data_fd2_battle_cursor_overlay_mode = 1;`（它也含這段字串，含它共 30 行）：那一行是本步驟最後一項整段替換的終點錨點，由最後一項處理，這一項不要動它。
    - `src/battle/btl_ai.c`：`data_fd2_battle_cursor_overlay_mode = 6;` 改成 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CLEAR_MARK;`；兩行以 `data_fd2_battle_cursor_overlay_mode = ` 開頭、以 `+ 2;` 結尾的指定（第 275 行的法術範圍、第 375 行的道具範圍），結尾的 `+ 2;` 改成 `+ CURSOR_OVERLAY_AREA_0;`（等號右邊其餘的運算式不動，不論當時寫的是位移還是欄位名）。
    - `src/ui_menu/status.c` 第 718 行：同樣把以 `data_fd2_battle_cursor_overlay_mode = ` 開頭那一行結尾的 `+ 2;` 改成 `+ CURSOR_OVERLAY_AREA_0;`。
    - `src/ui_menu/cursor.c`：四行 `if (data_fd2_battle_cursor_overlay_mode == 0) {` 改成 `if (data_fd2_battle_cursor_overlay_mode == CURSOR_OVERLAY_NONE) {`；兩行 `if ((data_fd2_battle_cursor_overlay_mode != 0)` 改成 `if ((data_fd2_battle_cursor_overlay_mode != CURSOR_OVERLAY_NONE)`；兩行 `&& (data_fd2_battle_cursor_overlay_mode != 6)) {` 改成 `&& (data_fd2_battle_cursor_overlay_mode != CURSOR_OVERLAY_CLEAR_MARK)) {`。
    - `src/gfx/rndscene.c` fd2_paint_cursor_overlay_pattern 的 switch：`case 1:`、`case 2:`、`case 3:`、`case 4:`、`case 5:`、`case 6:` 依序改成 `case CURSOR_OVERLAY_CURSOR_ONLY:`、`case CURSOR_OVERLAY_AREA_0:`、`case CURSOR_OVERLAY_AREA_1:`、`case CURSOR_OVERLAY_AREA_2:`、`case CURSOR_OVERLAY_AREA_3:`、`case CURSOR_OVERLAY_CLEAR_MARK:`。
    - `src/field/chinit.c` 檔尾的定義：從 `/* data_fd2_battle_anim_phase @ 0x51A83  (.object2, dword)` 到 `uint32 data_fd2_battle_anim_phase = 1;`（步驟 1 之後這一行的名稱已是新名）整段換成：

```c
/* data_fd2_battle_cursor_overlay_mode @ 0x51A83  (.object2, dword)
 *
 * What the battle scene draws on the cursor tile (enum cursor_overlay_mode).
 * fd2_paint_cursor_overlay_pattern compares it with 1..6 and draws nothing
 * for any other value; the cursor steppers skip their immediate redraw while
 * it is CURSOR_OVERLAY_NONE; fd2_pan_cursor_to_tile_animated waits one BIOS
 * tick per tile unless it is CURSOR_OVERLAY_NONE or CURSOR_OVERLAY_CLEAR_MARK.
 * Item and spell targeting store CURSOR_OVERLAY_AREA_0 + the effect's area
 * value; fd2_wait_for_action_target_input reads the value back as a scan
 * distance (the value minus 1 when it is above 1). Cutscenes, turn changes
 * and AI moves set CURSOR_OVERLAY_NONE and restore CURSOR_OVERLAY_CURSOR_ONLY
 * afterwards. The static image value is 1.
 */
uint32 data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY; /* enum cursor_overlay_mode */
```

11. 章節事件的常數（步驟 1 改名之後）：
    - `src/battle/btl_ai.c`：三行 `data_fd2_chapter_pending_event_handler_idx = 0xFF;` 改成 `data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;`；三行 `if (data_fd2_chapter_pending_event_handler_idx != 0xFF) {` 改成 `if (data_fd2_chapter_pending_event_handler_idx != CHAPTER_EVENT_HANDLER_NONE) {`。
    - `src/ui_menu/menu.c`：三行 `data_fd2_chapter_pending_event_handler_idx = 0xff;`（第 109、254、353 行）改成 `data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;`；第 113 行的 `!= 0xff) {`（上一行是 `if (data_fd2_chapter_pending_event_handler_idx`）改成 `!= CHAPTER_EVENT_HANDLER_NONE) {`；第 250 行 `if (data_fd2_chapter_pending_event_handler_idx != 0xff) {` 改成 `if (data_fd2_chapter_pending_event_handler_idx != CHAPTER_EVENT_HANDLER_NONE) {`。
    - `src/ui_menu/menu.c` 檔尾的定義：從 ` * data_fd2_battle_ai_post_action_consequence_idx @ 0x51A8F (.object2), 4 bytes.` 的上一行 `/*` 到 `uint32 data_fd2_battle_ai_post_action_consequence_idx = 0xFF;`（步驟 1 之後這一行的名稱已是新名）整段換成：

```c
/*
 * data_fd2_chapter_pending_event_handler_idx @ 0x51A8F (.object2), 4 bytes.
 * Index into data_fd2_chapter_event_handler_table of the tile event the
 * acting unit has just triggered, or CHAPTER_EVENT_HANDLER_NONE. The action
 * loops of the player, the NPC and the enemy phases set it to
 * CHAPTER_EVENT_HANDLER_NONE before a unit acts;
 * fd2_check_tile_event_post_action stores the handler index of the event
 * record of the tile the unit stands on when that record names this unit.
 * After the action the loops call the indexed handler with the unit's index
 * when the value is not CHAPTER_EVENT_HANDLER_NONE.
 * Accessed as a full dword; the stored value is an 8-bit index. Initial
 * value 0xFF.
 */
uint32 data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;
```

12. `src/table/btltab.c`（步驟 1 之後）資料定義註解的更正：
    - `data_fd2_battle_tile_attr_ap_modifier_table` 的註解中，` * Per-tile-attribute movement/AP percent modifier table. Indexed by the` 改成 ` * Per-tile-attribute AP percent modifier table. Indexed by the`；` * Each element is a SIGNED 32-bit percentage applied to a unit's AP` 與下一行 ` * (and to movement cost) when it stands on that terrain, e.g.` 改成 ` * Each element is a SIGNED 32-bit percentage applied to a unit's AP` 與 ` * when it stands on that terrain, e.g.`。
    - `data_fd2_battle_tile_attr_dp_modifier_table` 的註解中，` * movement/AP table at 0x51A12; both are int[6] and indexed by the` 改成 ` * AP table at 0x51A12; both are int[6] and indexed by the`；` * const: read-only data, zero game-side write xrefs (same as the MV` 改成 ` * const: read-only data, zero game-side write xrefs (same as the AP`。
    - `data_fd2_battle_view_window_width_tiles` 的註解中，` * Battle view-window maximum x extent, in map tiles (value 13). This is a` 改成 ` * Battle view-window width, in map tiles (value 13). This is a`；` *      origin_x-1 <= x <= origin_x + view_window_max_x (and the y sibling` 改成 ` *      origin_x <= x < origin_x + view_window_width_tiles (and the y sibling`；` *      src_cx_fp_base = origin_x*0xC00 + view_window_max_x*0x600  (16:6 fixed` 改成 ` *      src_cx_fp_base = origin_x*0xC00 + view_window_width_tiles*0x600  (16:6 fixed`；` * 0x51A8B is the sibling y extent (data_fd2_battle_view_window_height_tiles = 8),` 不動。
    - `data_fd2_battle_view_window_height_tiles` 的註解中，` * Battle view-window maximum y extent, in 24x24 map-tile units (value 8).` 改成 ` * Battle view-window height, in 24x24 map-tile units (value 8).`；` *      origin_y <= y < origin_y + view_window_max_y (and the x sibling` 改成 ` *      origin_y <= y < origin_y + view_window_height_tiles (and the x sibling`；` *      src_cy_fp_base = origin_y*0xC00 + view_window_max_y*0x600  (16:6 fixed` 改成 ` *      src_cy_fp_base = origin_y*0xC00 + view_window_height_tiles*0x600  (16:6 fixed`。
    - `data_fd2_chapter_event_handler_table` 的註解中，從 ` * The symbol is named for its primary battle-system role: the enemy-AI/turn` 到 ` * resetting the latch to 0xFF. The same table is reused directly (no latch) by` 這七行換成：

```c
 * The action loops of the player, the NPC and the enemy phases latch an
 * index into the sibling scalar data_fd2_chapter_pending_event_handler_idx
 * @ 0x51A8F (set by fd2_check_tile_event_post_action when the acting unit
 * steps on a tile event that names it); after the action, if the index is
 * not CHAPTER_EVENT_HANDLER_NONE, they call table[idx](char_idx) and reset
 * the latch. The same table is used directly (no latch) by
```

13. `src/gfx/rndscene.c`：`uint32 data_fd2_graphics_forced_tile_anim_frame = 0xffffffff;` 改成 `uint32 data_fd2_graphics_forced_tile_anim_frame = (uint32)TILE_ANIM_FRAME_NOT_FORCED;`；fd2_composite_battle_tile_map 中 `if (data_fd2_graphics_forced_tile_anim_frame == 0xffffffff) {` 改成 `if (data_fd2_graphics_forced_tile_anim_frame == (uint32)TILE_ANIM_FRAME_NOT_FORCED) {`；`if (data_fd2_battle_tile_map_anim_frame_counter == 0x14) {` 改成 `if (data_fd2_battle_tile_map_anim_frame_counter == sizeof(data_fd2_graphics_tile_anim_palette_phase_lookup)) {`。
14. `src/gfx/rndstat.c`（三項，依序做；不要用全檔字串取代）：
    - fd2_render_terrain_info_hud_panel 中第 809 行（0x1AD3C 對應的那一行，縮排 8 格、上一行是 `&& data_fd2_battle_cursor_screen_x < 3) {`）`        data_fd2_ui_terrain_hud_panel_offset = 0xf2;` 改成 `        data_fd2_ui_terrain_hud_panel_offset = TERRAIN_HUD_PANEL_X_RIGHT;`。
    - 同一函式中第 812 行（0x1AD5A 對應的那一行，縮排 8 格、上一行是 `&& data_fd2_battle_cursor_screen_x > 9) {`）`        data_fd2_ui_terrain_hud_panel_offset = 1;` 改成 `        data_fd2_ui_terrain_hud_panel_offset = TERRAIN_HUD_PANEL_X_LEFT;`。**排除**檔尾的定義行 `uint32 data_fd2_ui_terrain_hud_panel_offset = 1;`（它也含 `data_fd2_ui_terrain_hud_panel_offset = 1;` 這段字串）：這一項只改函式內那一行，定義行由下一項單獨處理。
    - 檔尾（第 1082 行）的定義行 `uint32 data_fd2_ui_terrain_hud_panel_offset = 1;` 改成 `uint32 data_fd2_ui_terrain_hud_panel_offset = TERRAIN_HUD_PANEL_X_LEFT; /* enum terrain_hud_panel_x */`。
15. `src/dialog/dialog.c` fd2_scroll_text_screen_up_by_lines：`for (i = 0xBF - (int32)(uint32)data_fd2_graphics_text_scroll_pending_line_count; i >= 0; i--) {` 的 `0xBF` 改成 `(int32)(BATTLE_VIEW_HEIGHT - 1)`。
16. `src/table/uitab.c` 資料定義註解的更正（這個檔沒有函式）：
    - `data_fd2_ui_field_command_menu_options_template` 的註解中，` * Field command menu option list: 4 x int32 entries { 7, 5, 6, 4 }.` 改成 ` * Field command menu corner sprite groups: 4 x int32 entries { 7, 5, 6, 4 },` 並在其後加一行 ` * one per dialog corner (sprite id = group * 3 + corner state * 2).`。
    - `data_fd2_ui_game_options_menu_slots_template` 的註解中，` * Game options menu base text-token IDs: 4 x int32 entries` 改成 ` * Game options menu base sprite groups, one per dialog corner: 4 x int32 entries`；` * ON/OFF (or Slow/Fast) label variant. Read-only; the source array is never` 改成 ` * ON/OFF (or Slow/Fast) sprite group. Read-only; the source array is never`。
    - `data_fd2_ui_inline_action_menu_template` 的註解中，` * Inline action submenu option list: 4 x int32 entries { 0, 1, 2, 3 }` 改成 ` * Inline action submenu corner sprite groups: 4 x int32 entries { 0, 1, 2, 3 }`。
17. `tests/` 除 `tests/include/fieldfix.h`（步驟 1 與步驟 10）以外沒有要改的地方：其餘測試原始檔沒有使用改名的七個全域，也沒有以索引讀 `data_fd2_animation_spell_palette_flash_table`（`tests/testglob.c` 只在註解提到它）。

### 手動

五張函式指標表在「全域型別」表的列（0x51B19、0x51B91、0x51D01、0x51D71、0x51DE9）型別含函式，`ghidra_apply.py` 在規劃階段就把它們列為做不到的項目；以 `--hand-done` 執行時這五列整列略過（型別與改名都不做），其餘操作照常套用，其中「Ghidra 標籤」表對這五個位址的 `刪除` 列照樣由腳本執行。下面五項由套用者在 `ghidra_apply.py --hand-done` 執行完之後以 MCP 處理。五張表的 Ghidra 型別都維持現有的 `pointer[N]`，不改成函式指標型別：現有型別的長度（0x78、0x168、0x70、0x78、0x78）就是 src/ 的項數 × 4 byte，資料定義不必動，只核對名稱。

- 0x51B19 `data_fd2_chapter_post_action_handler_table`：Ghidra 型別維持 `/pointer[30]`（0x78 byte）。名稱不變：腳本刪掉重複標籤 `chapter_misc_jump_table` 後，確認 0x51B19 只剩 `data_fd2_chapter_post_action_handler_table` 一個標籤且是 primary；不是就以 MCP 把它設成 primary、刪掉其他標籤。
- 0x51B91 `data_fd2_chapter_event_handler_table`：Ghidra 型別維持 `/pointer[90]`（0x168 byte）。名稱要手動建立：腳本依「Ghidra 標籤」表刪掉這個位址的兩個舊標籤 `ai_post_action_consequence_table` 與 `data_fd2_battle_ai_post_action_consequence_table` 後，以 MCP 在 0x51B91 建立標籤 `data_fd2_chapter_event_handler_table`（global namespace），並確認它是這個位址唯一、primary 的標籤；若兩個舊標籤仍在，先以 MCP 刪除再建立。
- 0x51D01 `data_fd2_battle_spell_handler_table`：Ghidra 型別維持 `/pointer[28]`（0x70 byte）。名稱不變：腳本刪掉重複標籤 `special_spell_dispatch_table` 後，確認 0x51D01 只剩 `data_fd2_battle_spell_handler_table` 一個標籤且是 primary。
- 0x51D71 `data_fd2_chapter_init_handler_table`：Ghidra 型別維持 `/pointer[30]`（0x78 byte）。名稱不變：腳本刪掉重複標籤 `chapter_init_jump_table` 後，確認 0x51D71 只剩 `data_fd2_chapter_init_handler_table` 一個標籤且是 primary。
- 0x51DE9 `data_fd2_chapter_end_handler_table`：Ghidra 型別維持 `/pointer[30]`（0x78 byte）。名稱不變：腳本刪掉重複標籤 `chapter_end_jump_table` 後，確認 0x51DE9 只剩 `data_fd2_chapter_end_handler_table` 一個標籤且是 primary。
- 在 `ghidra_apply.py` 套用之後、`unit.py check` 之前：0x51944 已有新標籤 `data_crt_year_day_cumulative_nonleap_51944`，它之後是一般的資料標籤，要有自己的處置；在本紀錄「## Ghidra 標籤」表 `DAT_00051944` 那一列的下一列加入這一列（設計階段標籤還不存在，所以先不寫在表中）：`| 00051944 | data_crt_year_day_cumulative_nonleap_51944 | 外部 | Watcom C 執行期函式庫的平年累計日數表（13 個 int16：0、31、59…365）的起點；只被 mktime、__brktime、__isindst 引用 | 00046e2d, 000472a8, 000473c8 |`。
- 在 `ghidra_apply.py` 套用之後：0x51A42、0x51E61、0x51E62 的資料型別若仍是 `undefined1`，確認已被腳本改成 `uint8`（「全域型別」表）；沒有就以 MCP 套用 `uint8`。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 000514ca | data_ail_string_err_mdi_cannot_alloc_driver_mem_514ca | 外部 | 外部函式庫 Miles AIL（libs/ailv3/ailv3.lib）的錯誤訊息字串；只被 AIL_internal_mdi_driver_setup_full 複製到錯誤訊息緩衝區 0x541F4（字串起點 0x514CC） | 000437a8, 000437ad |
| 000514f2 | data_ail_string_err_mdi_driver_required_514f2 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_mdi_driver_setup_full 複製到 0x541F4（字串起點 0x514F4） | 000437d0, 000437d5 |
| 0005150a | data_ail_string_err_xmidi_sound_hardware_not_found_5150a | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_mdi_driver_setup_full 複製到 0x541F4（字串起點 0x5150C） | 00043a67, 00043a6d |
| 0005152c | data_ail_string_err_init_instrument_mgr_5152c | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_mdi_driver_setup_full 複製到 0x541F4 | 00043ad9, 00043ae0 |
| 00051548 | LE_PAGE_68 | 刪除 |  | 00043ad9 |
| 00051555 | data_orphan_string_51555_T_space_3b_final_unreachable_unknown | 外部 | 外部函式庫 Miles AIL 兩個錯誤訊息字串之間的對齊空白（3 byte，下一個字串從 4 的倍數位址 0x51558 開始）；沒有任何引用 | 00043ad9, 00043b3f |
| 00051558 | data_ail_string_err_alloc_sequence_struct_51558 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_mdi_driver_setup_full 複製到 0x541F4 | 00043b3f, 00043b45 |
| 00051580 | data_ail_string_err_out_of_timer_handles_mdi_51580 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_mdi_driver_setup_full 複製到 0x541F4 | 00043c36, 00043c3d |
| 00051596 | data_ail_string_err_mdi_driver_file_not_found_51596 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_install_MDI_driver_file_inner 複製到 0x541F4（字串起點 0x51598） | 00043e51, 00043e56 |
| 000515af | data_orphan_string_515af_space_1b_final_unreachable_unknown | 外部 | 外部函式庫 Miles AIL 兩個字串之間的對齊空白（1 byte，下一個字串從 0x515B0 開始）；沒有任何引用 | 00043e51, 00043ef8 |
| 000515b0 | data_ail_string_filename_mdi_ini_515b0 | 外部 | 外部函式庫 Miles AIL 的檔名字串 MDI.INI；只被 AIL_internal_install_MDI_INI_inner 引用 | 00043ef8 |
| 000515b8 | data_ail_string_err_open_mdi_ini_515b8 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_install_MDI_INI_inner 複製到 0x541F4 | 00043f18, 00043f1d |
| 000515d5 | data_ail_string_err_out_of_sequence_handles_515d5 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_allocate_sequence_handle_inner 複製到 0x541F4（字串起點 0x515D8） | 0004401a, 0004401f |
| 000515f1 | data_ail_string_err_invalid_xmidi_sequence_515f1 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_init_sequence_inner 複製到 0x541F4（字串起點 0x515F4，兩處） | 000440bc, 000440c1, 000441ca, 000441d1 |
| 0005160c | data_ail_string_xmidi_chunk_id_timb_5160c | 外部 | 外部函式庫 Miles AIL 的 XMIDI 區塊識別字；只被 AIL_internal_init_sequence_inner 引用 | 00044128 |
| 00051614 | data_ail_string_xmidi_chunk_id_rbrn_51614 | 外部 | 外部函式庫 Miles AIL 的 XMIDI 區塊識別字；只被 AIL_internal_init_sequence_inner 引用 | 00044143 |
| 0005161c | data_ail_string_xmidi_chunk_id_evnt_5161c | 外部 | 外部函式庫 Miles AIL 的 XMIDI 區塊識別字；只被 AIL_internal_init_sequence_inner 引用 | 0004415e |
| 00051621 | data_ail_string_err_no_timbres_loaded_51621 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_init_sequence_inner 複製到 0x541F4（字串起點 0x51624） | 00044341, 0004434b-00044351 |
| 00051637 | data_ail_string_err_cannot_install_timbre_bank_u_51637 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息格式字串；只被 AIL_internal_init_sequence_inner 引用（字串起點 0x51638） | 00044408 |
| 0005166b | data_ail_string_err_cannot_install_timbre_bank_u_patch_u_5166b | 外部 | 外部函式庫 Miles AIL 的錯誤訊息格式字串；只被 AIL_internal_install_timbre_inner 引用（字串起點 0x5166C） | 0004487e |
| 000516a0 | data_ail_string_err_insufficient_mem_hwave_desc_516a0 | 外部 | 外部函式庫 Miles AIL 的錯誤訊息字串；只被 AIL_internal_create_wave_synthesizer_inner 複製到 0x541F4 | 00045afc, 00045b01 |
| 000516cc | data_crt_string_err_fp_not_loaded_516cc | 外部 | Watcom C 執行期函式庫的字串；只被 __FpAbort 引用 | 00046b43 |
| 000516f0 | data_crt_string_tzset_env_var_tz_516f0 | 外部 | Watcom C 執行期函式庫的字串 TZ；只被 tzset 引用 | 00046f1f |
| 000516f4 | data_crt_string_matherr_fn_name_acos_516f4 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表（0x538C0 起）指向 | 000538c0 |
| 000516f9 | data_crt_string_matherr_fn_name_asin_516f9 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538c4 |
| 000516fe | data_crt_string_matherr_fn_name_sqrt_516fe | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538c8 |
| 00051703 | data_crt_string_matherr_fn_name_exp_51703 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538cc |
| 00051707 | data_crt_string_matherr_fn_name_cosh_51707 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538d0 |
| 0005170c | data_crt_string_matherr_fn_name_sinh_5170c | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538d4 |
| 00051711 | data_crt_string_matherr_fn_name_pow_51711 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538d8 |
| 00051715 | data_crt_string_math_fn_name_acosh_51715 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538dc |
| 0005171b | data_crt_string_matherr_fn_name_log2_5171b | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538e0 |
| 00051720 | data_crt_string_matherr_fn_name_log_51720 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538e4 |
| 00051724 | data_crt_string_math_fn_name_log10_51724 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538e8 |
| 0005172a | data_crt_string_math_fn_name_atanh_5172a | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538ec |
| 00051730 | data_crt_string_math_fn_name_atan2_51730 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538f0 |
| 00051736 | data_crt_string_matherr_fn_name_ipow_51736 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538f4 |
| 0005173b | data_crt_string_math_fn_name_dpowi_5173b | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538f8 |
| 00051741 | data_crt_string_matherr_fn_name_cos_51741 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 000538fc |
| 00051745 | data_crt_string_matherr_fn_name_sin_51745 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 00053900 |
| 00051749 | data_crt_string_matherr_fn_name_tan_51749 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 00053904 |
| 0005174d | data_crt_string_matherr_fn_name_y0_5174d | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 00053908 |
| 00051750 | data_crt_string_matherr_fn_name_y1_51750 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 0005390c |
| 00051753 | data_crt_string_matherr_fn_name_yn_51753 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 00053910 |
| 00051756 | data_crt_string_matherr_fn_name_mod_51756 | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 00053914 |
| 0005175a | data_crt_string_math_fn_name_cotan_5175a | 外部 | Watcom C 執行期函式庫的數學函式名稱字串；只被 CRT 的函式名稱指標表指向 | 00053918 |
| 00051760 | data_crt_string_dpmi_vendor_dos4g_51760 | 外部 | Watcom C 執行期函式庫的字串；只被 __hook387 引用 | 00049955 |
| 00051770 | data_crt_string_matherr_domain_51770 | 外部 | Watcom C 執行期函式庫的 matherr 訊息字串；只被 0x51980 的訊息指標表指向 | 00051984, 0004cd0d |
| 0005177d | data_crt_string_matherr_sing_5177d | 外部 | Watcom C 執行期函式庫的 matherr 訊息字串；只被 0x51980 的訊息指標表指向 | 00051988, 0004cd0d |
| 00051792 | data_crt_string_matherr_overflow_51792 | 外部 | Watcom C 執行期函式庫的 matherr 訊息字串；只被 0x51980 的訊息指標表指向 | 0005198c, 0004cd0d |
| 000517a7 | data_crt_string_matherr_underflow_517a7 | 外部 | Watcom C 執行期函式庫的 matherr 訊息字串；只被 0x51980 的訊息指標表指向 | 00051990, 0004cd0d |
| 000517bd | data_crt_string_matherr_tloss_517bd | 外部 | Watcom C 執行期函式庫的 matherr 訊息字串；只被 0x51980 的訊息指標表指向 | 00051994, 0004cd0d |
| 000517d8 | data_crt_string_matherr_ploss_517d8 | 外部 | Watcom C 執行期函式庫的 matherr 訊息字串；只被 0x51980 的訊息指標表指向 | 00051998, 0004cd0d |
| 000517f5 | data_crt_string_matherr_msg_in_517f5 | 外部 | Watcom C 執行期函式庫的字串；只被 _matherr 引用 | 0004cd21 |
| 000517fc | data_crt_string_ieee_text_inf_517fc | 外部 | Watcom C 執行期函式庫的字串 inf；只被 __Nan_Inf 讀取 | 0004d433 |
| 00051800 | data_crt_string_ieee_text_nan_51800 | 外部 | Watcom C 執行期函式庫的字串 nan；只被 __Nan_Inf 讀取 | 0004d43b |
| 00051804 | data_crt_string_asctime_month_wday_packed_51804 | 外部 | Watcom C 執行期函式庫的月份與星期名稱字串；只被 _asctime 引用 | 0003fc6f, 0003fc4e |
| 00051840 | data_ail_ini_parser_ctype_table | 外部 | 外部函式庫的字元分類表；只被 AIL_internal_parse_int_with_base 與 AIL_internal_API_read_INI_inner 引用 | 0003f298, 0003f369 |
| 00051946 | data_crt_time_const_31_days_max_51946 | 外部 | Watcom C 執行期函式庫的平年累計日數表（0x51944 起 13 個 int16）的第 1 項；只被 __brktime、__isindst 引用 | 000472d3, 000473c1 |
| 00051948 | data_crt_time_const_59_max_min_or_sec_51948 | 外部 | Watcom C 執行期函式庫的平年累計日數表的第 2 項；只被 __isindst 引用 | 00047491 |
| 0005194a | data_crt_year_day_cumulative_nonleap_mar_to_dec_5194a | 外部 | Watcom C 執行期函式庫的平年累計日數表的第 3 項起；資料項目還含 0x5195E 起的閏年表開頭，只被 mktime、__brktime、__isindst 引用 | 00046e5f, 00046e72 |
| 00051960 | data_crt_year_day_cumulative_leap_jan_to_dec_51960 | 外部 | Watcom C 執行期函式庫的閏年累計日數表（0x5195E 起 13 個 int16）的第 1 項起；只被 __brktime、__isindst 引用 | 000472d3, 000473b1 |
| 00051978 | data_crt_ieee_pos_infinity_51978 | 外部 | Watcom C 執行期函式庫的 double 常數；只被 __math2err、strtod 讀取 | 0004970e, 0004d295 |
| 00051980 | data_crt_matherr_error_msg_ptr_table_base_51980 | 外部 | Watcom C 執行期函式庫的 matherr 訊息指標表；只被 _matherr 引用 | 0004cd0d |
| 00051984 | data_crt_matherr_error_msg_ptr_domain_51984 | 外部 | Watcom C 執行期函式庫的 matherr 訊息指標表（0x51980）的第 1 項 | 0004cd0d |
| 00051988 | data_crt_matherr_error_msg_ptr_singularity_51988 | 外部 | Watcom C 執行期函式庫的 matherr 訊息指標表的第 2 項 | 0004cd0d |
| 0005198c | data_crt_matherr_error_msg_ptr_overflow_5198c | 外部 | Watcom C 執行期函式庫的 matherr 訊息指標表的第 3 項 | 0004cd0d |
| 00051990 | data_crt_matherr_error_msg_ptr_underflow_51990 | 外部 | Watcom C 執行期函式庫的 matherr 訊息指標表的第 4 項 | 0004cd0d |
| 00051994 | data_crt_matherr_error_msg_ptr_tloss_51994 | 外部 | Watcom C 執行期函式庫的 matherr 訊息指標表的第 5 項 | 0004cd0d |
| 00051998 | data_crt_matherr_error_msg_ptr_ploss_51998 | 外部 | Watcom C 執行期函式庫的 matherr 訊息指標表的第 6 項 | 0004cd0d |
| 0005199c | data_crt_ieee_pos_infinity_5199c | 外部 | Watcom C 執行期函式庫的 double 常數；只被 _Scale10V 讀取 | 0004d549 |
| 000519a4 | data_crt_ieee_neg_infinity_519a4 | 外部 | Watcom C 執行期函式庫的 double 常數；只被 _Scale10V 讀取 | 0004d566 |
| 000519ac | data_crt_ieee_dbl_max_519ac | 外部 | Watcom C 執行期函式庫的 double 常數；只被 _Scale10V 讀取 | 0004d554 |
| 000519b4 | data_crt_ieee_dbl_min_neg_519b4 | 外部 | Watcom C 執行期函式庫的 double 常數；只被 _Scale10V 讀取 | 0004d571 |
| 000519bc | data_crt_scale10_lookup_table_519bc | 外部 | Watcom C 執行期函式庫的 10 的次方表（每筆 int16 指數加 double）；只被 _Scale10V 引用 | 0004d581, 0004d5cb |
| 000519be | data_crt_scale10_value_1e216_519be | 外部 | Watcom C 執行期函式庫的 10 的次方表第 0 筆的 double；只被 _Scale10V 讀取 | 0004d599, 0004d5b1 |
| 000519c6 | data_crt_scale10_exp10_108_519c6 | 外部 | Watcom C 執行期函式庫的 10 的次方表第 1 筆的指數；只被 _Scale10V 讀取 | 0004d5cb, 0004d5e7 |
| 000519c8 | data_crt_scale10_value_1e108_519c8 | 外部 | Watcom C 執行期函式庫的 10 的次方表第 1 筆的 double；只被 _Scale10V 讀取 | 0004d5d5, 0004d5e7 |
| 000519d0 | data_crt_scale10_lookup_table_continuation_519d0 | 外部 | Watcom C 執行期函式庫的 10 的次方表第 2 筆起；_Scale10V 以每筆 10 byte 逐筆前進讀取 | 0004d5e7, 0004d5cb |
| 00051a0c | data_fd2_ui_terrain_hud_panel_offset | 同名 | data_fd2_ui_terrain_hud_panel_offset | 0001ad3c, 0001ad5a, 0001ad6c |
| 00051a10 | data_fd2_graphics_text_scroll_pending_line_count | 同名 | data_fd2_graphics_text_scroll_pending_line_count | 00024d39, 00024d41 |
| 00051a11 | data_fd2_audio_bgm_last_set_track_id | 同名 | data_fd2_audio_bgm_last_set_track_id | 00025982, 00025997 |
| 00051a12 | data_fd2_battle_tile_attr_mv_modifier_table | 刪除 |  | 0001eda7-0001edbf |
| 00051a2a | data_fd2_battle_tile_attr_def_modifier_table | 刪除 |  | 0001edec-0001ee04 |
| 00051a42 | data_fd2_ui_click_debounce_skip_count | 同名 | data_fd2_ui_click_debounce_skip_count | 00011892, 0001189b |
| 00051a43 | data_fd2_string_resource_filename_fdtxt_dat | 同名 | data_fd2_string_resource_filename_fdtxt_dat | 000101e9 |
| 00051a4d | data_fd2_string_resource_filename_fdother_dat | 同名 | data_fd2_string_resource_filename_fdother_dat | 00010131 |
| 00051a59 | data_fd2_string_resource_filename_fdfield_dat | 同名 | data_fd2_string_resource_filename_fdfield_dat | 0001015d |
| 00051a65 | data_fd2_string_resource_filename_fdshap_dat | 同名 | data_fd2_string_resource_filename_fdshap_dat | 00010244 |
| 00051a70 | data_fd2_string_resource_filename_dato_dat | 同名 | data_fd2_string_resource_filename_dato_dat | 000161b8 |
| 00051a79 | data_fd2_string_resource_filename_fdmus_dat | 同名 | data_fd2_string_resource_filename_fdmus_dat | 000259f5 |
| 00051a83 | data_fd2_battle_anim_phase | 刪除 |  | 000122e6-000126f6 |
| 00051a87 | data_fd2_battle_view_window_max_x | 刪除 |  | 00012715-00012724, 00013363-00013374 |
| 00051a8b | data_fd2_battle_view_window_max_y | 刪除 |  | 00012736-00012745, 00012ef9-00012f0a |
| 00051a8f | data_fd2_battle_ai_post_action_consequence_idx | 刪除 |  | 00013a7f-00013a95, 0001198a-000119a6 |
| 00051a93 | data_fd2_graphics_forced_tile_anim_frame | 同名 | data_fd2_graphics_forced_tile_anim_frame | 00012106, 0001215a |
| 00051a97 | data_fd2_graphics_tile_anim_palette_phase_lookup | 同名 | data_fd2_graphics_tile_anim_palette_phase_lookup | 00012169, 00012b85 |
| 00051aab | data_fd2_ui_terrain_hud_user_enabled | 同名 | data_fd2_ui_terrain_hud_user_enabled | 0001ad0c, 000173ba |
| 00051aac | data_fd2_ui_play_active_flag | 同名 | data_fd2_ui_play_active_flag | 0001ad1b, 000135b4 |
| 00051aad | data_fd2_animation_spell_palette_flash_table | 同名 | data_fd2_animation_spell_palette_flash_table | 0001d700, 0001d715, 0001d72a |
| 00051b19 | chapter_misc_jump_table | 刪除 |  | 0001197b |
| 00051b19 | data_fd2_chapter_post_action_handler_table | 同名 | data_fd2_chapter_post_action_handler_table | 0001197b |
| 00051b91 | ai_post_action_consequence_table | 刪除 |  | 0001199c |
| 00051b91 | data_fd2_battle_ai_post_action_consequence_table | 刪除 |  | 0001199c, 0001a85a |
| 00051cf9 | data_fd2_battle_teleport_dest_world_x | 同名 | data_fd2_battle_teleport_dest_world_x | 0001be06, 00022215 |
| 00051cfd | data_fd2_battle_teleport_dest_world_y | 同名 | data_fd2_battle_teleport_dest_world_y | 0001be10, 0002220f |
| 00051d01 | data_fd2_battle_spell_handler_table | 同名 | data_fd2_battle_spell_handler_table | 0001d479, 0001541f |
| 00051d01 | special_spell_dispatch_table | 刪除 |  | 0001d479 |
| 00051d71 | chapter_init_jump_table | 刪除 |  | 00025e3a |
| 00051d71 | data_fd2_chapter_init_handler_table | 同名 | data_fd2_chapter_init_handler_table | 00025e3a |
| 00051de9 | chapter_end_jump_table | 刪除 |  | 00025e23 |
| 00051de9 | data_fd2_chapter_end_handler_table | 同名 | data_fd2_chapter_end_handler_table | 00025e23 |
| 00051e61 | data_fd2_audio_bgm_enabled_flag | 同名 | data_fd2_audio_bgm_enabled_flag | 00025a3a, 0001736e |
| 00051e62 | data_fd2_audio_sfx_enabled_flag | 同名 | data_fd2_audio_sfx_enabled_flag | 00025ab1, 000173cf |
| 00051e63 | data_fd2_audio_per_chapter_player_turn_bgm_track | 同名 | data_fd2_audio_per_chapter_player_turn_bgm_track | 0001a507 |
| 00051e81 | data_fd2_audio_per_chapter_enemy_turn_bgm_track | 同名 | data_fd2_audio_per_chapter_enemy_turn_bgm_track | 0001a50e |
| 00051e9f | data_fd2_ui_field_command_menu_options_template | 同名 | data_fd2_ui_field_command_menu_options_template | 00016f6c, 00016f71 |
| 00051eaf | data_fd2_ui_game_options_menu_slots_template | 同名 | data_fd2_ui_game_options_menu_slots_template | 000172a5, 000172aa |
| 00051ebf | data_fd2_string_ui_render_decimal_format_template | 同名 | data_fd2_string_ui_render_decimal_format_template | 000187f3, 000187f8 |
| 00051ec5 | data_orphan_51ec5_int4_0_1_2_3_duplicate_final_unreachable_unknown | 刪除 |  | 000187f3-000187f9, 00018db0 |
| 00051ed5 | data_fd2_ui_inline_action_menu_template | 同名 | data_fd2_ui_inline_action_menu_template | 00018db0, 00018db5 |
| 00051944 | DAT_00051944 | 取名 | data_crt_year_day_cumulative_nonleap_51944 | 00046e2d, 00046e72 |
| 00051944 | data_crt_year_day_cumulative_nonleap_51944 | 外部 | Watcom C 執行期函式庫的平年累計日數表（13 個 int16：0、31、59…365）的起點；只被 mktime、__brktime、__isindst 引用 | 00046e2d, 000472a8, 000473c8 |
| 00051a96 | ref:00012169 | 刪除引用 |  | 00012106-0001210d, 0001215a-00012169 |
| 00051e9f | ref:00016f71 | 保留引用 |  | 00016f65-00016f71 |
| 00051ea3 | ref:00016f71 | 保留引用 |  | 00016f65-00016f71 |
| 00051eaf | ref:000172aa | 保留引用 |  | 0001729c-000172aa |
| 00051eb3 | ref:000172aa | 保留引用 |  | 0001729c-000172aa |
| 00051ebf | ref:000187f8 | 保留引用 |  | 000187f3-000187f8 |
| 00051ec3 | ref:000187f9 | 保留引用 |  | 000187f3-000187f9 |
| 00051ed5 | ref:00018db5 | 保留引用 |  | 00018da7-00018db5 |
| 00051ed9 | ref:00018db5 | 保留引用 |  | 00018da7-00018db5 |
| 000514cc | ref:000437ad | 保留引用 |  | 0004379e-000437ad |
| 000514d0 | ref:000437ad | 保留引用 |  | 0004379e-000437ad |
| 000514d0 | ref:000437af | 刪除引用 |  | 0004379e-000437af |
| 000514f4 | ref:000437d5 | 保留引用 |  | 000437c6-000437d5 |
| 000514f8 | ref:000437d5 | 保留引用 |  | 000437c6-000437d5 |
| 000514f8 | ref:000437d7 | 刪除引用 |  | 000437c6-000437d7 |
| 0005150c | ref:00043a6d | 保留引用 |  | 00043a58-00043a6d |
| 00051510 | ref:00043a6d | 保留引用 |  | 00043a58-00043a6d |
| 0005152c | ref:00043ae0 | 保留引用 |  | 00043acd-00043ae0 |
| 00051530 | ref:00043ae0 | 保留引用 |  | 00043acd-00043ae0 |
| 00051530 | ref:00043ae2 | 刪除引用 |  | 00043acd-00043ae2 |
| 00051558 | ref:00043b45 | 保留引用 |  | 00043b34-00043b45 |
| 0005155c | ref:00043b45 | 保留引用 |  | 00043b34-00043b45 |
| 00051580 | ref:00043c3d | 保留引用 |  | 00043c2a-00043c3d |
| 00051584 | ref:00043c3d | 保留引用 |  | 00043c2a-00043c3d |
| 00051584 | ref:00043c3f | 刪除引用 |  | 00043c2a-00043c3f |
| 00051598 | ref:00043e56 | 保留引用 |  | 00043e47-00043e56 |
| 0005159c | ref:00043e56 | 保留引用 |  | 00043e47-00043e56 |
| 0005159c | ref:00043e58 | 刪除引用 |  | 00043e47-00043e58 |
| 0005159e | ref:00043e5a | 刪除引用 |  | 00043e47-00043e5a |
| 000515b8 | ref:00043f1d | 保留引用 |  | 00043f0e-00043f1d |
| 000515bc | ref:00043f1d | 保留引用 |  | 00043f0e-00043f1d |
| 000515bc | ref:00043f1f | 刪除引用 |  | 00043f0e-00043f1f |
| 000515d8 | ref:0004401f | 保留引用 |  | 00044010-0004401f |
| 000515dc | ref:0004401f | 保留引用 |  | 00044010-0004401f |
| 000515dc | ref:00044021 | 刪除引用 |  | 00044010-00044021 |
| 000515f4 | ref:000440c1 | 保留引用 |  | 000440b2-000440c1 |
| 000515f8 | ref:000440c1 | 保留引用 |  | 000440b2-000440c1 |
| 000515f4 | ref:000441d1 | 保留引用 |  | 000441c0-000441d1 |
| 000515f8 | ref:000441d1 | 保留引用 |  | 000441c0-000441d1 |
| 00051624 | ref:0004434b | 保留引用 |  | 00044341-0004434b |
| 00051628 | ref:0004434c | 保留引用 |  | 00044341-0004434c |
| 0005162c | ref:0004434d | 保留引用 |  | 00044341-0004434d |
| 00051630 | ref:0004434e | 保留引用 |  | 00044341-0004434e |
| 00051634 | ref:0004434f | 保留引用 |  | 00044341-0004434f |
| 00051636 | ref:00044351 | 保留引用 |  | 00044341-00044351 |
| 000516a0 | ref:00045b01 | 保留引用 |  | 00045af2-00045b01 |
| 000516a4 | ref:00045b01 | 保留引用 |  | 00045af2-00045b01 |
| 000516a4 | ref:00045b03 | 刪除引用 |  | 00045af2-00045b03 |
| 00051944 | ref:00046e72 | 保留引用 |  | 00046e2d, 00046e72 |
| 0005195e | ref:00046e72 | 保留引用 |  | 00046e5f, 00046e72 |
| 00051946 | ref:000472d3 | 保留引用 |  | 000472a8, 000472cd-000472d3 |
| 00051960 | ref:000472d3 | 保留引用 |  | 000472bb, 000472cd-000472d3 |
| 00051944 | ref:000472e4 | 保留引用 |  | 000472a8, 000472df-000472e4 |
| 0005195e | ref:000472e4 | 保留引用 |  | 000472bb, 000472df-000472e4 |
| 000519be | ref:0004d599 | 保留引用 |  | 0004d581, 0004d599 |
| 000519be | ref:0004d5b1 | 保留引用 |  | 0004d581, 0004d5b1 |
| 000519bc | ref:0004d5cb | 保留引用 |  | 0004d581, 0004d5cb |
| 000519c6 | ref:0004d5cb | 保留引用 |  | 0004d5e7, 0004d5cb |
| 000519be | ref:0004d5d5 | 保留引用 |  | 0004d581, 0004d5d5 |
| 000519c8 | ref:0004d5d5 | 保留引用 |  | 0004d5e7, 0004d5d5 |
| 000519bc | ref:0004d5e1 | 保留引用 |  | 0004d581, 0004d5e1 |
| 000519c6 | ref:0004d5e1 | 保留引用 |  | 0004d5e7, 0004d5e1 |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:g:data_fd2_battle_anim_phase | 0x0 | 118 | CURSOR_OVERLAY_NONE | 00011b87-00011b8e, 00012d1f-00012d26, 000126d0-000126f6 | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| m:g:data_fd2_battle_anim_phase | 0x1 | 27 | CURSOR_OVERLAY_CURSOR_ONLY | 000122e6-000122ef | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| m:g:data_fd2_battle_ai_post_action_consequence_idx | 0xff | 11 | CHAPTER_EVENT_HANDLER_NONE | 0001198a-000119a6, 00013a87-00013a95 | 沒有待處理的格事件；行動前寫入、行動後比較 |
| m:g:data_fd2_battle_anim_phase | 0x6 | 4 | CURSOR_OVERLAY_CLEAR_MARK | 000126d0-000126f1, 00012d28-00012d2f, 000151dd | 清掉游標格的殘餘步數標記；平移時不等 tick |
| m:b:ret:fd2_get_item_effect_entry+0x12 | 0x2 | 2 | CURSOR_OVERLAY_AREA_0 | 00015139-00015140, 0001bd0d-0001bd14 | 道具的範圍值加上這個基底得疊圖模式 |
| m:b:ret:fd2_get_spell_effect_entry+0x4 | 0x2 | 2 | CURSOR_OVERLAY_AREA_0 | 000153aa-000153b1, 0001d181-0001d188 | 法術的範圍值加上這個基底得疊圖模式 |
| local:fd2_field_command_menu_loop:input_result_or_iter | 0x4 | 1 | sizeof(data_fd2_ui_field_command_menu_options_template) / sizeof(int32) | 00016f65-00016f71 | REP MOVSD 的次數，整張範本的 dword 數；src/ 目前以四個逐項指定表達，沒有這個字面值 |
| local:fd2_game_options_menu_loop:input_or_iter | 0x4 | 1 | sizeof(data_fd2_ui_game_options_menu_slots_template) / sizeof(int32) | 0001729c-000172aa | 同上 |
| local:fd2_player_inline_action_menu_dispatch:result_or_iter | 0x4 | 1 | sizeof(data_fd2_ui_inline_action_menu_template) / sizeof(int32) | 00018da7-00018db5 | 同上 |
| m:g:data_fd2_battle_anim_phase | 0x2 | 1 | CURSOR_OVERLAY_AREA_0 | 000122fc-00012305 | switch 的 case：效果範圍 0，游標格畫精靈 1 |
| m:g:data_fd2_battle_anim_phase | 0x3 | 1 | CURSOR_OVERLAY_AREA_1 | 00012309-00012312 | switch 的 case：半徑 1 的菱形 |
| m:g:data_fd2_battle_anim_phase | 0x4 | 1 | CURSOR_OVERLAY_AREA_2 | 00012385-00012392 | switch 的 case：半徑 2 的菱形 |
| m:g:data_fd2_battle_anim_phase | 0x5 | 1 | CURSOR_OVERLAY_AREA_3 | 000124b8-000124c5 | switch 的 case：半徑 3 的菱形（畫 21 格，距離 1 的 4 個同軸格不畫） |
| m:g:data_fd2_battle_tile_map_anim_frame_counter | 0x14 | 1 | sizeof(data_fd2_graphics_tile_anim_palette_phase_lookup) | 00012132-00012141, 00012164-00012169 | 畫格計數的循環上限等於相位表的項數 20；相等比較 |
| m:g:data_fd2_graphics_forced_tile_anim_frame | 0xffffffff | 1 | TILE_ANIM_FRAME_NOT_FORCED | 00012106-0001210d | 沒有指定畫格的值 −1；src/ 寫成 (uint32)TILE_ANIM_FRAME_NOT_FORCED |
| m:g:data_fd2_graphics_text_scroll_pending_line_count | 0xbf | 1 | BATTLE_VIEW_HEIGHT - 1 | 00024d67-00024d6c, 00024d86-00024d96 | 背景緩衝區最後一列的列號；同函式的 0xC0 已由 base_work_area_geometry 定為 BATTLE_VIEW_HEIGHT |
| m:g:data_fd2_ui_terrain_hud_panel_offset | 0x1 | 1 | TERRAIN_HUD_PANEL_X_LEFT | 0001ad48-0001ad5a, 0001ad6c | 面板在左側時的 x 位移 |
| m:g:data_fd2_ui_terrain_hud_panel_offset | 0xf2 | 1 | TERRAIN_HUD_PANEL_X_RIGHT | 0001ad2a-0001ad3c, 0001ad6c | 面板在右側時的 x 位移 |
| m:stack[] | 0x9 | 1 | - | 0001d40c-0001d417 | → consts_spell_id 法術編號 0x09，走法術處理表的範圍下界；常數屬於法術編號的列舉 |
| m:stack[] | 0x1b | 1 | - | 0001d41e-0001d421 | → consts_spell_id 法術編號 0x1B，走法術處理表的範圍上界（也是 28 項表的最後一個索引）；常數屬於法術編號的列舉 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001d36b:1 | CURSOR_OVERLAY_AREA_0 | 0x1D366-0x1D36B 把模式值減去這個基底還原成範圍值；src/ 目前直接重讀法術的範圍欄，沒有這個減法 |
| M:00012106:R | data_fd2_graphics_forced_tile_anim_frame | 全域本身，與 TILE_ANIM_FRAME_NOT_FORCED 比較 |
| M:0001215a:R | data_fd2_graphics_forced_tile_anim_frame | 全域本身，原樣寫進畫格計數 |
| M:000143f1:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；以地形類別索引的攻擊力修正百分比 |
| M:0001455b:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；以地形類別索引的攻擊力修正百分比 |
| M:0002a080:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；以地形類別索引的攻擊力修正百分比 |
| M:0001eda7:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；以地形類別索引的攻擊力修正百分比 |
| M:0001add1:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；地形資訊面板顯示的攻擊力修正值 |
| M:00014413:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；以地形類別索引的防禦力修正百分比 |
| M:00014573:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；以地形類別索引的防禦力修正百分比 |
| M:0002a0c5:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；以地形類別索引的防禦力修正百分比 |
| M:0001edec:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；以地形類別索引的防禦力修正百分比 |
| M:0001adf1:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；地形資訊面板顯示的防禦力修正值 |
| M:0001199c:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| M:0001712d:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| M:0001d890:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| M:0001d95c:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| M:0001d9ec:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| M:00019511:R | data_fd2_chapter_event_handler_table | 表改名；以踩格事件的撿取參數索引 |
| M:0001a85a:R | data_fd2_chapter_event_handler_table | 表改名；以回合事件紀錄的 +4 byte 索引 |
| M:0001ac1a:R | data_fd2_chapter_event_handler_table | 表改名；以掉落紀錄的值索引 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010483:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001060c:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001198a:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| M:0001199c:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| I:000119a6:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| I:00011b87:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00011be6:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00011c45:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00011c98:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00012106:1 | TILE_ANIM_FRAME_NOT_FORCED | 沒有指定畫格的值 −1；src/ 寫成 (uint32)TILE_ANIM_FRAME_NOT_FORCED |
| M:00012106:R | data_fd2_graphics_forced_tile_anim_frame | 全域本身，與 TILE_ANIM_FRAME_NOT_FORCED 比較 |
| I:00012138:1 | sizeof(data_fd2_graphics_tile_anim_palette_phase_lookup) | 畫格計數的循環上限等於相位表的項數 20；相等比較 |
| M:0001215a:R | data_fd2_graphics_forced_tile_anim_frame | 全域本身，原樣寫進畫格計數 |
| I:000122e6:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:000122fc:1 | CURSOR_OVERLAY_AREA_0 | switch 的 case：效果範圍 0，游標格畫精靈 1 |
| I:00012309:1 | CURSOR_OVERLAY_AREA_1 | switch 的 case：半徑 1 的菱形 |
| I:00012385:1 | CURSOR_OVERLAY_AREA_2 | switch 的 case：半徑 2 的菱形 |
| I:000124b8:1 | CURSOR_OVERLAY_AREA_3 | switch 的 case：半徑 3 的菱形（畫 21 格，距離 1 的 4 個同軸格不畫） |
| I:000126d0:1 | CURSOR_OVERLAY_CLEAR_MARK | 清掉游標格的殘餘步數標記；平移時不等 tick |
| I:00012d1f:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00012d28:1 | CURSOR_OVERLAY_CLEAR_MARK | 清掉游標格的殘餘步數標記；平移時不等 tick |
| I:00012d58:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00012d61:1 | CURSOR_OVERLAY_CLEAR_MARK | 清掉游標格的殘餘步數標記；平移時不等 tick |
| I:000135bb:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000135ca:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:000135f2:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00013bcd:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00013be1:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00013d2e:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00013f86:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00013fbf:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001410e:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:000141f5:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00014226:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| M:000143f1:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；以地形類別索引的攻擊力修正百分比 |
| M:00014413:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；以地形類別索引的防禦力修正百分比 |
| M:0001455b:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；以地形類別索引的攻擊力修正百分比 |
| M:00014573:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；以地形類別索引的防禦力修正百分比 |
| I:00015041:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001513d:1 | CURSOR_OVERLAY_AREA_0 | 道具的範圍值加上這個基底得疊圖模式 |
| I:000151dd:1 | CURSOR_OVERLAY_CLEAR_MARK | 清掉游標格的殘餘步數標記；平移時不等 tick |
| I:0001528f:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000153ae:1 | CURSOR_OVERLAY_AREA_0 | 法術的範圍值加上這個基底得疊圖模式 |
| I:000153ca:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00015474:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000154a2:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000154ce:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00015504:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00015518:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:000165c4:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000165de:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00016f65:1 | sizeof(data_fd2_ui_field_command_menu_options_template) / sizeof(int32) | REP MOVSD 的次數，整張範本的 dword 數；src/ 目前以四個逐項指定表達，沒有這個字面值 |
| I:000170b0:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00017104:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| I:0001711b:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| M:0001712d:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| I:00017159:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001729c:1 | sizeof(data_fd2_ui_game_options_menu_slots_template) / sizeof(int32) | 同上 |
| I:000188bd:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| I:00018a14:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00018a2e:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00018da7:1 | sizeof(data_fd2_ui_inline_action_menu_template) / sizeof(int32) | 同上 |
| M:00019511:R | data_fd2_chapter_event_handler_table | 表改名；以踩格事件的撿取參數索引 |
| I:0001a5f0:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001a79f:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| M:0001a85a:R | data_fd2_chapter_event_handler_table | 表改名；以回合事件紀錄的 +4 byte 索引 |
| I:0001a8d4:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001a8e7:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001a9b8:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| M:0001ac1a:R | data_fd2_chapter_event_handler_table | 表改名；以掉落紀錄的值索引 |
| I:0001ad3c:1 | TERRAIN_HUD_PANEL_X_RIGHT | 面板在右側時的 x 位移 |
| I:0001ad5a:1 | TERRAIN_HUD_PANEL_X_LEFT | 面板在左側時的 x 位移 |
| M:0001add1:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；地形資訊面板顯示的攻擊力修正值 |
| M:0001adf1:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；地形資訊面板顯示的防禦力修正值 |
| I:0001bd11:1 | CURSOR_OVERLAY_AREA_0 | 道具的範圍值加上這個基底得疊圖模式 |
| I:0001bd6c:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001be15:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001be28:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001be60:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001be73:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001d185:1 | CURSOR_OVERLAY_AREA_0 | 法術的範圍值加上這個基底得疊圖模式 |
| I:0001d25f:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001d278:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001d36b:1 | CURSOR_OVERLAY_AREA_0 | 0x1D366-0x1D36B 把模式值減去這個基底還原成範圍值；src/ 目前直接重讀法術的範圍欄，沒有這個減法 |
| I:0001d36e:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001d3c9:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001d3e2:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001d3f3:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0001d414:1 | - | → consts_spell_id 法術編號 0x09，走法術處理表的範圍下界；常數屬於法術編號的列舉 |
| I:0001d41e:1 | - | → consts_spell_id 法術編號 0x1B，走法術處理表的範圍上界（也是 28 項表的最後一個索引）；常數屬於法術編號的列舉 |
| I:0001d4b1:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:0001d853:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| I:0001d87e:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| M:0001d890:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| I:0001d8f8:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| I:0001d94a:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| M:0001d95c:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| I:0001d9b0:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| I:0001d9da:1 | CHAPTER_EVENT_HANDLER_NONE | 沒有待處理的格事件；行動前寫入、行動後比較 |
| M:0001d9ec:R | data_fd2_chapter_event_handler_table | 表改名；以 data_fd2_chapter_pending_event_handler_idx 索引 |
| M:0001eda7:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；以地形類別索引的攻擊力修正百分比 |
| M:0001edec:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；以地形類別索引的防禦力修正百分比 |
| I:000205e5:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0002065f:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00022205:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00022247:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00023021:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023069:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0002345b:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0002352d:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023572:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000236a6:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0002372f:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023971:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023ae4:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023bc6:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023c33:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023d68:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023da3:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023dde:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023f21:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023faa:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00023fe5:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00024046:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00024081:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00024253:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0002428e:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00024822:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0002486b:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000248e5:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00024cb5:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00024d8d:1 | BATTLE_VIEW_HEIGHT - 1 | 背景緩衝區最後一列的列號；同函式的 0xC0 已由 base_work_area_geometry 定為 BATTLE_VIEW_HEIGHT |
| I:00024f4b:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00024f86:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00024fcc:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00025007:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00025170:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000251be:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000251f9:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0002536f:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000253aa:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000253e5:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0002544e:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00025564:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000255cd:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00025636:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000257e3:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00025860:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00025929:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| M:0002a080:R | data_fd2_battle_tile_attr_ap_modifier_table | 表改名；以地形類別索引的攻擊力修正百分比 |
| M:0002a0c5:R | data_fd2_battle_tile_attr_dp_modifier_table | 表改名；以地形類別索引的防禦力修正百分比 |
| I:0003238a:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000323d3:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032455:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032490:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000324cb:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032510:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0003253d:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0003258e:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000325c9:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032604:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0003264b:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032686:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000326cb:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032706:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032741:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0003277c:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000327c3:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032822:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032876:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000328f4:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032d6e:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032dc3:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032e2c:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032edb:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032f43:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032f7e:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00032ffe:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0003307f:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000330f4:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0003315a:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0003319f:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:000332df:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:0003339d:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033557:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033610:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033657:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033808:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033d85:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033dab:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00033dc9:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033e88:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033f29:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00033f69:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00034250:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00034638:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
| I:00035951:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00035c18:1 | CURSOR_OVERLAY_CURSOR_ONLY | 只在游標格畫精靈 0；26 筆寫入與 0x122E6 的比較 |
| I:00035fda:1 | CURSOR_OVERLAY_NONE | 游標疊圖模式「不畫疊圖」；118 筆都是對 0x51A83 的立即數寫入或相等比較，說明一致 |
