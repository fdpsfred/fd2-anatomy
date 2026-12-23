# base_work_area_geometry
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

新增一組列舉常數 `enum battle_view_geometry`，放在 `src/include/gfx.h`（src/gfx/ 子系統；Ghidra 型別放 `/fd2/gfx`），是戰場畫面的幾何：圖塊、戰場視窗、合成戰場畫面用的工作區。這是基礎詞彙：之後的單位寫戰場畫面的位址、緩衝區大小與座標換算時都引用這些名稱，不另取同義的名稱。

| 常數 | 值 | 意義 |
| --- | --- | --- |
| TILE_SIZE | 0x18 | 戰場圖塊的邊長（24 像素）：圖塊的寬、高，也是緊密排列的圖塊影像的列距。用在「格數換成像素」的乘法、24×24 圖塊繪製函式的列計數與欄計數、每列複製一個圖塊寬的長度 |
| BATTLE_VIEW_WIDTH | 13 × TILE_SIZE（0x138） | 戰場視窗的寬：每列的像素數，也是每列的 byte 數。用在複製一整列視窗的長度、欄計數的上限、右緣裁切 |
| BATTLE_VIEW_HEIGHT | 8 × TILE_SIZE（0xC0） | 戰場視窗的高：列數。用在複製的列數、列計數的上限、結束列 |
| BATTLE_VIEW_PITCH | BATTLE_VIEW_WIDTH（0x138） | 與視窗同尺寸（312 寬）緩衝區的列距，用在繪製函式的列距引數；目前只有章節索引 0x17 時 `data_fd2_graphics_static_bg_buffer_ptr`（0x53AFF）指向的背景緩衝區是這種版面，其他章節的 [0x53AFF] 不是（見下方裁決） |
| BATTLE_VIEW_SCREEN_OFFSET | 4 × SCREEN_PITCH + 4（0x504） | 戰場視窗左上角在畫面與每個 320 寬緩衝區中的 byte 位移（第 4 列第 4 欄） |
| WORK_AREA_PITCH | 19 × TILE_SIZE（0x1C8） | 工作區的列距：相鄰兩列起點相隔的 byte 數。用在繪製函式的列距引數、「列指標前進一列」的加法、「列號換成 byte 位移」的乘法 |
| WORK_AREA_SIZE | WORK_AREA_PITCH × 14 × TILE_SIZE（0x25680） | 工作區的總 byte 數（列距 0x1C8 × 0x150 列）。用在配置工作區與同大小的快照、整塊複製與清除 |
| WORK_AREA_VIEW_OFFSET | 3 × TILE_SIZE × WORK_AREA_PITCH + 3 × TILE_SIZE（0x8088） | 戰場視窗左上角在工作區中的 byte 位移（第 72 列第 72 欄） |

工作區是 `data_fd2_large_game_state_buffer_ptr`（0x53A49，全域本身屬於 object2_00053a49）指向的緩衝區：0x25D42 `PUSH 0x25680` 後 malloc，回傳值存進這個全域。戰場畫面先合成在工作區的視窗位置（基底加 0x8088、列距 0x1C8），再以 `fd2_blit_rectangle` 把 0x138 × 0xC0 的視窗複製到畫面的 0xA0504（0x11D12-0x11D2C：列數 0xC0、每列 0x138 byte、來源列距 0x1C8、來源是工作區加 0x8088）。動畫函式另外以 malloc(0x25680) 配置快照與備份，與工作區同大小、同版面，所以同樣以 0x8088 與 0x1C8 取視窗位置（例如 0x2227E 配置、0x222A4 加 0x8088、0x22362 以 0x25680 整塊複製回工作區）；這些緩衝區共用同一組名稱，不為每個緩衝區各取一套。0x2CD04 配置、存進 `data_fd2_battle_scene_tile_gfx_ptr`（0x53A5D）的緩衝區在章節轉場選單中也是這個版面（0x2CD64 列距 0x1C8、0x2CD6E 加 0x8088、0x2CF93 以 0x25680 複製到工作區）。

常數值寫成由圖塊邊長組成的運算式，表明它們之間必然的關係；值都與原本的字面值相同。0x138 = 13 × 0x18 與 0xC0 = 8 × 0x18 是視窗的格數：`fd2_composite_battle_tile_map` 的呼叫在列距之後傳入欄數 0xD 與列數 8（`src/gfx/rndscene.c` 第 102 行）。0x1C8 = 19 × 0x18、0x25680 = 0x1C8 × 14 × 0x18、0x8088 = 72 × 0x1C8 + 72 是算術上的恆等式；「工作區是 19 × 14 格、視窗四周各留 3 格邊界」是由這些等式得到的推論，沒有單獨一條指令直接寫出 19、14 或 3，佐證是視窗外一格的繪製：往左走時合成位移設為一個圖塊寬並多畫一欄（0x130A6）、往上走時合成列位移設為一個圖塊高（0x132B3）。

寬與列距的值相同而各取一個名稱，沿用 base_screen_dimensions 的做法（SCREEN_WIDTH 與 SCREEN_PITCH）：繪製函式把列距與寬當成兩個獨立的引數（0x120C6-0x120D5：列數 0xC0、每列 0x138 byte、來源列距 0x138、來源 [0x53AFF]），傳給列距引數的 0x138 寫成 BATTLE_VIEW_PITCH，傳給寬度引數與當成整列長度的寫成 BATTLE_VIEW_WIDTH。圖塊只取一個名稱 TILE_SIZE：圖塊是正方形，寬、高與緊密排列時的列距在程式中是同一個數，分成三個名稱沒有讀的人需要的區別。

每一組的寫法依「這個位置在被呼叫函式或運算式中的角色」決定：

- 繪製函式的列距引數（`fd2_blit_rectangle` 第 4 個引數與 0x216F2 的第 2 個引數、`fd2_composite_battle_tile_map` 第 2 個引數、各個精靈／圖塊／數字／HP 條繪製函式的列距引數）、列指標加 0x1C8、列號乘 0x1C8：WORK_AREA_PITCH。第 1 階段的說明寫成「工作區列距」「目的緩衝區列距」，差別只在緩衝區是工作區本身還是同版面的快照，全部同義。
- 加到工作區（或同版面緩衝區）基底上的 0x8088，以及捲動時 blit 來源位移的初值 0x8088（0x12EE3、0x13044、0x131BE、0x1334D）：WORK_AREA_VIEW_OFFSET。
- malloc 的大小、memmove 與 memset 的長度 0x25680：WORK_AREA_SIZE。
- `fd2_blit_rectangle` 第 5 個引數、欄計數、右緣裁切的 0x138：BATTLE_VIEW_WIDTH；第 6 個引數、列計數、圓形動畫的結束列 0xC0：BATTLE_VIEW_HEIGHT。
- 視窗內格欄、格列乘 0x18，24×24 圖塊繪製函式的列數、每列欄數與「列距減 0x18」，寫進圖塊庫標頭的寬與高：TILE_SIZE。

裁決的幾處：

- `fd2_animate_warp_teleport_char` 0x223E4 `MOV byte ptr [ESP+0x14],0x18`：迴圈逐列把工作區的一段複製到畫面，每列複製 0x18 byte（0x2240A `PUSH 0x18` 後 memmove），列數是 0x18；來源從格的頂端往上 6 列起（0x223CC `LEA EBX,[EAX−0xAB0]`），目的格在視窗第 0 列時列數改成 0x12 並跳過上面 6 列（0x223F5-0x22400）。複製的是一個圖塊寬、一個圖塊高的區塊，列數寫 TILE_SIZE。
- `expr:INT_ADD` 0x18 那一組（2 筆）是兩種意義：0x1222B `ADD EDI,0x18` 是目的指標右移一個圖塊，寫 TILE_SIZE；0x15C17 是 AI 法術計分的權重，退回 rest_battle_btl_aisc。
- `fd2_composite_battle_tile_map` 的 0x11FCF、0x1208A、0x120F1 以 IMUL 把 `data_fd2_battle_compose_parallax_scroll_y_rows` 乘 0x1C8：這三處不用函式自己的列距參數而寫死工作區的列距，值的意義仍是工作區列距，寫 WORK_AREA_PITCH。
- 0x1C350 以 0x1C8 當 `fd2_tile_blit_24x24_solid_color` 的第 3 個引數：callee 把它當列距（0x4DDE6 減 0x18），它的低 byte 0xC8 同時是填色值。引數的來源是工作區列距，寫 WORK_AREA_PITCH；填色值只是這個數的低 byte，不另具名。
- `fd2_scroll_static_bg_down_by_rows` 0x24D67 `MOV EBX,0xC0`：0xC0 減每次捲動的列數 N 得底部 N 列的第一列（0x24D6C），是 [0x53AFF] 背景緩衝區的總列數；這個緩衝區每列 0x138 byte（0x24D6E、0x24D98），就是視窗的尺寸，寫 BATTLE_VIEW_HEIGHT。
- `fd2_blit_battle_view_mosaic`（0x4E816-0x4E856）與 `fd2_blit_buffer_with_per_row_offset`（0x4EBA4-0x4EBD2）處理 320 寬緩衝區中的視窗範圍：起點加 0x504（第 4 列第 4 欄）、0xC0 列、每列 0x138 byte（或 0x4E 個 dword）、每列結束後目的指標再加 8 補到列距 0x140。0x504 取名 BATTLE_VIEW_SCREEN_OFFSET，8 寫成 `SCREEN_PITCH - BATTLE_VIEW_WIDTH`，0x4E 寫成 `BATTLE_VIEW_WIDTH / 4`。
- [0x53AFF] 的背景緩衝區只有在章節索引 0x17 時是視窗尺寸：`fd2_load_chapter_background_layers` 0x107D4 `CMP dword ptr [0x53C03],0x17` 成立時以 0x107DD `PUSH 0xEA00`（= 0x138 × 0xC0）配置、存進 [0x53AFF]（0x107EA），再以列距 0x138 解壓背景（0x1080B-0x10810）；`fd2_composite_battle_tile_map` 也只在 0x12096 `CMP dword ptr [0x53C03],0x17` 成立的分支以 0x138 當來源列距（0x120D0-0x120D5），`fd2_scroll_static_bg_down_by_rows`（0x24D48-0x24D9D）的呼叫者是這個分支（0x120B1）、0x17 的載入路徑與 `fd2_chapter_24_end`。章節索引 0x11、0x15、0x16、0x1B 時同一個全域指向別種尺寸的緩衝區：載入時寬是 EDI（0x10701、0x10718 `MOV EDI,0x198` 是 0x15、0x16；0x11、0x1B 沿用進入分支前的值，src/ 是 0x1CE），大小是寬 × 高（0x10736-0x10744），合成時 0x12018 `MOV EBX,0x1CE`（0x11、0x1B）或 0x1201F `MOV EBX,0x198`（0x15、0x16）經 0x1202E `PUSH EBX` 成為 `fd2_blit_rectangle` 的來源列距，來源是 0x1203A 的 [0x53AFF]。所以 BATTLE_VIEW_PITCH 只用在章節索引 0x17 的三個函式路徑，0x1CE 與 0x198 不屬於本單位。
- src/ 把 0x8088 與相鄰的位移合寫成一個字面值的地方（0x75d8 = 0x8088 − 0xAB0、0x8250 = 0x8088 + 0x1C8、0x808b = 0x8088 + 3），asm 中 0x8088 是獨立的立即數（例如 0x1C3D3 `ADD` 0x8088 與 0x1C403 的 0xAB0、0x224C1 與 0x224E9、0x1E692 與 0x1E69B）。套用時改寫成加括號的常數運算式，編譯器先摺成同一個常數，FD2.EXE 不變。`fd2_animate_warp_portal_open_at` 例外：0x8088 與 0x1C8 之間隔著欄、列位移的加總，src/ 照原版分開加。

值等於 0x18、0xC0 而不是幾何的立即數（道具使用效果代碼、章節索引、角色編號、法術編號、RLE 遮罩、調色盤索引等）逐筆退回，見「決定」與「個別決定」。

第 1 階段歸為 stride_part 的乘數（`IMUL reg,reg,0x1C8`、`IMUL reg,reg,0x18`、`IMUL reg,reg,0x138`，例如 0x1987E、0x1CE6A、0x24D48）不是必要候選，本紀錄不認領；它們在 src/ 的寫法（`* 0x1c8`、`* 0x18`、`* 0x138`）與必要候選是同一個字面值、同一個意義，套用清單一併換成常數名。

## 型別、長度、邊界與依據

- 八個常數都是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這個 enum，所以沒有 `/* enum battle_view_geometry */` 註記，也不影響任何版面。enum 常數在這些用法中編成立即數，與原本的字面值產生相同的指令，FD2.EXE 不變。
- 本單位的有號比較：0x1F612 `CMP ECX,0x138` 接 0x1F618 JGE、0x1F69D `CMP dword ptr [ESP+8],0xC0` 接 0x1F6A5 JGE（`fd2_blit_scaled_tile_map_view`）；0x219D6 `CMP EDX,0x138` 接 0x219DC JL（`fd2_render_circle_anim_row`）、0x220CC 同樣的比較（`fd2_render_filled_circle_band_anim`）。`fd2_blit_scaled_tile_map_view` 的兩處寫成 `out_col < BATTLE_VIEW_WIDTH`、`out_row < BATTLE_VIEW_HEIGHT`：迴圈變數是 `int32`，與有號數比大小的 enum 常數不必轉型；`fd2_render_circle_anim_row` 寫成 `cx + half_width >= BATTLE_VIEW_WIDTH`，兩邊同樣是有號數；`fd2_render_filled_circle_band_anim` 寫成 `(int)BATTLE_VIEW_WIDTH - 1 < (int32)(…)`，這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。其餘使用處是引數、指定、加減與乘法，號性不影響產生的指令。
- 工作區大小 0x25680：0x25D42 `PUSH 0x25680` 後 malloc，回傳值存進 [0x53A49]；0x339CC 以同一長度 memset 整個工作區；0x1C311／0x1C322 配置同大小的快照並整塊複製。0x25680 = 0x1C8 × 0x150。
- 工作區列距 0x1C8：0x17634、0x176A5、0x22113、0x2241E `ADD reg,0x1C8`（列指標前進一列；0x2241E 的同一個迴圈在 0x22418 以 0x140 前進畫面的列）；0x219F7 `IMUL EBX,ESI,0x1C8`（列號換成位移，0x219FD 再加 0x8088）。
- 視窗位移 0x8088：0x219F1-0x21A05：工作區基底加 0x8088 加列 × 0x1C8 加左端欄；0x223A2 `ADD EAX,0x8088` 後加（格欄 × 0x18）與（格列 × 0x2AC0）。0x8088 = 0x48 × 0x1C8 + 0x48。
- 視窗寬 0x138、高 0xC0：0x4E830 `MOV AH,0xC0`（列計數）、0x4E835 `MOV CX,0x138`（欄計數）；0x1F612、0x1F69D 的上限比較；0x219DE `MOV EDX,0x138` 後 0x219E3 減圓心欄得裁切後的右半段寬。
- 視窗大小緩衝區的列距 0x138：0x120D0 `PUSH 0x138`（`fd2_blit_rectangle` 第 4 個引數，來源是 0x120D5 推入的 [0x53AFF]）、0x1080B `PUSH 0x138`（`fd2_rle_blit_sprite` 第 5 個引數，目的是 0x10810 推入的 [0x53AFF]）。
- 圖塊邊長 0x18：0x139DE、0x139E3 把 0x18 寫進圖塊庫標頭的寬與高（word），0x13A1E 以 0x18 當圖塊庫的列距；七個 24×24 圖塊繪製函式以 0x18 當列計數與每列欄計數的初值（例如 0x4DEEE、0x4DEF0）並以列距減 0x18 當換列的前進量（例如 0x4DEE9）；0x1EC58、0x1EC6A 以 IMUL 把視窗內的格欄、格列換成像素。
- 視窗在 320 寬緩衝區中的位移 0x504：0x4E816、0x4E81C `ADD reg,0x504`；0x1F5EA `LEA ECX,[EAX+0x504]`；0x1B273 `ADD EBX,0x504`（EBX 是 0x1B1F7 `PUSH 0xFA00` 後 malloc 的 320 寬快照，0x1B27A 把 0x138 × 0xC0 的視窗複製進去）；每列結束補 8（0x4E849、0x4EBCD）使列距為 0x140。0x504 = 4 × 0x140 + 4。

## 後續事項

followups.tsv 沒有分派給本單位的事項。其他紀錄「交出的事項」中交給本單位的：

1. base_screen_dimensions：`fd2_blit_battle_view_mosaic` 0x4E849 與 `fd2_blit_buffer_with_per_row_offset` 0x4EBCD 的 8 是 SCREEN_PITCH 減視窗寬 0x138。結論：確認。0x4E835 `MOV CX,0x138` 的內層迴圈每列寫 0x138 byte 後，0x4E849 `ADD EDI,8`；0x4EBB4 `MOV ECX,0x4E`、0x4EBB9 `REP MOVSD` 每列複製 0x138 byte 後，0x4EBCD `ADD EDI,8`，來源列則以 0x4EBBC `ADD ESI,0x140` 前進。兩筆（I:0004e849:1、I:0004ebcd:1）由本單位認領，寫成 `SCREEN_PITCH - BATTLE_VIEW_WIDTH`；0x4EBB4 的 0x4E（I:0004ebb4:1）一併認領，寫成 `BATTLE_VIEW_WIDTH / 4`。
2. base_screen_dimensions：0x1F5EA、0x4E816、0x4E81C、0x216EC 的 0x504 是 320 寬緩衝區中第 4 列第 4 欄。結論：確認，是戰場視窗左上角在 320 寬緩衝區中的位移：0x4E816、0x4E81C 之後處理 0xC0 列 × 0x138 欄（0x4E830、0x4E835）；0x1F5EA 之後輸出 0xC0 列 × 0x138 欄（0x1F612、0x1F69D）；0x216EC 的位址是 `fd2_blit_rectangle` 的來源，同一個呼叫複製 0x138 × 0xC0（0x216D8、0x216DD）。取名 BATTLE_VIEW_SCREEN_OFFSET，四筆（D:0001f5ea:1、I:0004e816:1、I:0004e81c:1、I:000216ec:1）由本單位認領。同義的第五筆是 `fd2_open_party_status_overview_screen` 的 I:0001b273:1（原本是 rest_ui_menu_status 的候選）：0x1B1F7 `PUSH 0xFA00` 後 malloc 的回傳值放在 EBX（0x1B201），是 320 寬的畫面快照；0x1B273 `ADD EBX,0x504`、0x1B279 `PUSH EBX` 成為 0x1B27A `fd2_blit_rectangle` 的目的，同一個呼叫的目的列距是 0x1B26E `PUSH 0x140`、來源是 0x1B263-0x1B268 的工作區加 0x8088、來源列距 0x1B25E `PUSH 0x1c8`、每列 0x1B259 `PUSH 0x138`、列數 0x1B254 `PUSH 0xc0`。把視窗複製到 320 寬緩衝區的第 4 列第 4 欄，與上面四筆同義，一併由本單位認領。

## 重大翻案

- 0x8088 不是「工作區在大緩衝區裡的起點」，而是戰場視窗左上角在工作區裡的位置（第 72 列第 72 欄）。既有說法在 `program_info/gfx.md`「像素常數」（「0x8088 = render workspace 在 large_game_state_buffer 內的起點」）與 `src/gfx/rndscene.c` 的註解（把 0x8088 稱為 char-layer base、backdrop base）。依據：0x219F1-0x21A05 把緩衝區基底加 0x8088、再加列 × 0x1C8、再加欄，0x8088 之前的 byte 同樣是以列距 0x1C8 定址的像素；往左、往上捲動時合成的起點在 0x8088 之前（0x130A6 之後 0x130DB `ADD EAX,0x8070`，0x132B3 之後 0x132D8 `ADD EAX,0x55C8`）；戰鬥面板與狀態總覽畫在 0x8088 往上 4 列、往左 4 欄的 0x7964（0x1E6B6、0x1E70A、0x1B343）。
- 0x53A49 的全域（`data_fd2_large_game_state_buffer_ptr`）指向的不是「遊戲狀態」，而是合成戰場畫面用的工作區，整個 0x25680 byte 都是像素。既有說法是這個全域的名稱，以及 `program_info/gfx.md` 把它稱為 large_game_state_buffer、只把 0x8088 之後當成 render workspace。依據：0x25D42 `PUSH 0x25680` 後 malloc，回傳值在 0x25D4F 存進 [0x53A49]；0x339CC 以 0x25680 清除整塊；0x1F5E5-0x1F5FC 還把同一個緩衝區當成 320 寬的畫面緩衝區，從開頭清 0xFA00 byte，再從 0x504 處（0x1F5EA）畫 0x138 × 0xC0 的視窗。全域的改名屬於 object2_00053a49，本單位只定幾何常數。

## 交出的事項

- new:consts_spell_id：法術編號 0x18 破龍擊的 4 筆（0x1D419、0x277B5、0x2B70A、0x2A7DB）已在本紀錄退回；單位清單沒有法術編號列舉的單位，提議新增。
- consts_char_id：角色編號 0x18 希爾法的 4 筆（0x1BDD0、0x24310、0x31D1B、0x31CA9）已退回。
- consts_item_use_effect：使用效果代碼 0x18 的 3 筆（0x15933、0x15941、0x20F64）已退回。
- object2_00053a81：與 `data_fd2_chapter_current_chapter_id` 比較的章節索引 0x18 的 3 筆（0x106B7、0x11F2C、0x2A2BC）已退回。
- rest_anim_anidec（0x36B2A、0x36B2D、0x36BEC、0x36BEF、0x36AF3、0x36B07）、rest_field_chevt2（0x35FFD、0x3602F）、rest_ui_menu_menufld（0x2028A）、rest_ui_menu_menucfg（0x17315）、rest_gfx_blitspr（0x4E91E）、rest_gfx_blittile（0x4DE6C）、rest_battle_btl_aisc（0x15C17）、param_fd2_blit_sheet_sprite_at_offset（0x1E772）、param_fd2_cutscene_event_trigger（0x34707）、params_dialog_dialog（0x2BF33）：值等於 0x18 或 0xC0 而不是幾何的立即數，已退回。
- 持有下列紀錄的單位（各函式所在檔案的 rest_ 單位）：下列 11 筆原本不是本單位的候選，值由本單位的幾何決定，已由本單位認領（個別決定），原單位不必再處理：D:0001cb56:1、D:0001dd7a:1、D:0002256a:1（LEA 位移 0x8088）；D:0001f5ea:1、I:000216ec:1、I:0004e816:1、I:0004e81c:1、I:0001b273:1（0x504 五筆；最後一筆 0x1B273 `ADD EBX,0x504` 原本是 rest_ui_menu_status 的候選）；I:0004e849:1、I:0004ebcd:1（8）；I:0004ebb4:1（0x4E）。
- param_fd2_blit_rectangle：視窗在 VGA 畫面上的位址 0xA0504（例如 0x14087 `PUSH 0xA0504`，src/ 有 48 處）等於 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`，建議以這個寫法表示。
- param_fd2_composite_battle_tile_map：傳給 `fd2_composite_battle_tile_map` 的視窗格數 0xD 與 8（例如 0x11CD8 的呼叫）：BATTLE_VIEW_WIDTH 與 BATTLE_VIEW_HEIGHT 的值寫成 13 × TILE_SIZE 與 8 × TILE_SIZE，該單位為格數取名後可以改用它的名稱。往左、往上走時的合成起點 0x8070（0x130A6 之後的呼叫，`src/anim/aniwalk.c` 第 165 行）等於 `WORK_AREA_VIEW_OFFSET - TILE_SIZE`，0x55C8（0x132B3 之後的呼叫，第 245 行）等於 `WORK_AREA_VIEW_OFFSET - TILE_SIZE * WORK_AREA_PITCH`。
- 含有本單位常數的合成值由持有該紀錄的單位以本單位的名稱表示。這些值在 asm 中是一個合成後的立即數（或移位與加法的結果），不含獨立的本單位常數，所以本單位不認領；每項列出位置、asm 位址與持有紀錄的單位（寫「推論」的拆法只有算術依據）：
  - 0x2AC0 = `TILE_SIZE * WORK_AREA_PITCH`（一列圖塊的 byte 數）：以移位與加法算出的地方沒有立即數，例如 0x223B4-0x223C8、0x128BD-0x128D1、0x176FD-0x17711（×0x2AC0）與 0x17A04 的 ×0x18 接 0x17A39 的 ×0x1C8；寫成立即數的是設定對話框的 I:0001772c:1、I:00017a22:1（見下）。src/ 寫成 `* 0x2ac0`／`* 0x2AC0` 的各行由持有該函式紀錄的 rest_ 單位改寫。
  - 0xAB0 = `6 * WORK_AREA_PITCH`（6 條像素列）：I:0001c403:1（0x1C403）、0x1CCCF、0x1CE97、0x1DC23、0x32AA9；rest_spell_spellcin 的 D:000223cc:1（0x223CC `LEA EBX,[EAX-0xAB0]`，`src/spell/spellcin.c` 第 696 行）與 I:000223fa:1（0x223FA `ADD EBX,0xab0`：目的格在視窗第 0 列時把 0x223CC 減掉的 6 列加回；src/ 第 700 行寫成 `src_row = src_base;`，沒有字面值）。同一處 0x22400 `ADD ESI,0x780`（I:00022400:1，第 699 行）= `6 * SCREEN_PITCH`，是畫面那一側對應的 6 列。
  - 0x720 = `4 * WORK_AREA_PITCH`（4 條像素列），四筆：rest_gfx_rndscene 的 I:00012893:1（0x12893 `MOV ECX,0x720`，面向 0）與 I:000128ab:1（0x128AB `MOV ECX,0xfffff8e0` = −0x720，面向 2），ECX 在 0x128E2 `IMUL EBX,ECX` 乘上行走相位後加進工作區中的目的位移（另兩個面向是 0x1289F 的 −4 與 0x128B2 的 4，往左、往右 4 欄），`src/gfx/rndscene.c` 第 295、299 行；object2_00053a81 的 I:00012f0c:1（0x12F0C `MOV EDI,0x720`，0x12F2F `ADD EBP,EDI` 每畫格加到初值 0x8088 的 blit 來源位移，0x12F40-0x12F45 加上工作區基底當 `fd2_blit_rectangle` 的來源，`src/anim/aniwalk.c` 第 83 行）與 I:000131f6:1（0x131F6 `MOV EBP,0xfffff8e0`，0x13241 `ADD EDI,EBP`，0x13252-0x13257，第 222 行，寫成 `-4 * WORK_AREA_PITCH`）。
  - 0x1560 = `12 * WORK_AREA_PITCH`（D:00013730:1）。
  - `fd2_paint_char_sprite_at_world_pos`（0x128D9、0x12961 所在的函式）的 0x75D8（`src/gfx/rndscene.c` 第 328 行）= `WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH`；0x808B 中的 +3（0x1E69B）。
  - 設定對話框四個角落精靈相對游標格的位移（rest_ui_menu_menucfg，8 筆）：`fd2_close_settings_dialog_with_slide` 的 I:00017715:1（0x17715，0xFFFFDC60 = −0x23A0 = `-20 * WORK_AREA_PITCH`）、I:0001771c:1（0x1771C，0x378 = `2 * WORK_AREA_PITCH - TILE_SIZE`）、I:00017724:1（0x17724，0x3A8 = `2 * WORK_AREA_PITCH + TILE_SIZE`）、I:0001772c:1（0x1772C，0x2AC0 = `TILE_SIZE * WORK_AREA_PITCH`），`src/ui_menu/menucfg.c` 第 216-219 行；`fd2_repaint_settings_dialog_borders` 的 I:00017a0b:1、I:00017a12:1、I:00017a1a:1、I:00017a22:1（0x17A0B、0x17A12、0x17A1A、0x17A22，同樣四個值），第 370-373 行。四個值存進堆疊上的 int32[4]，以 0x1776C `MOV EAX,[ESP+ESI*4+8]`／0x17A42 `MOV EAX,[ESP+ESI*4]` 讀出，加到「工作區 + 0x8088 + 游標格欄 × 0x18 + 游標格列 × 0x2AC0」上（0x176E9-0x17713 與 0x17770；0x179EF-0x17A04、0x17A39-0x17A4D），當 0x4E9E4 的目的，列距引數是 0x1C8（0x17766、0x17A47）。「−20 列／下 2 列左右各一個圖塊寬／下一個圖塊高」的拆法是推論。同一個函式每畫格的位移 0x8E8 = `5 * WORK_AREA_PITCH`（0x177CB `ADD dword ptr [ESP],0x8e8`、0x177DC `SUB dword ptr [ESP+0xc],0x8e8`，第 222、225 行）也由該單位表示；另兩項的每畫格位移 6（0x177D2、0x177D7）是欄數，不含本單位常數。
  - 0xEA00 = `BATTLE_VIEW_PITCH * BATTLE_VIEW_HEIGHT`（0x107DD 的 malloc 大小，`src/rsrc/rsrc.c` 第 156 行）；0xBF = `BATTLE_VIEW_HEIGHT - 1`（I:00024d8d:1，0x24D8D）。
  - 圖塊庫每個圖塊的 byte 數 0x240 = `TILE_SIZE * TILE_SIZE`（0x139F5-0x139FA、0x13A20-0x13A25 的移位）。
  - 0x1E00 = `TILE_SIZE * SCREEN_PITCH`（0x223D4-0x223D9）；0x9FD84 = `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET - 6 * SCREEN_PITCH`（0x223DC）。
- object2_00053a49：下列 16 筆是加到 [0x53A49]（或「[0x53A49] + 0x8088」）上的單一立即數，值由本單位的 0x8088 與列距 0x1C8 推得，但 asm 中是一個合成後的立即數（不像 0x75D8、0x8250、0x808B 那樣另有獨立的 0x8088），所以不是本單位的候選，由持有紀錄的 object2_00053a49 以本單位的名稱表示：
  - 0x7964 = `WORK_AREA_VIEW_OFFSET - 4 * WORK_AREA_PITCH - 4`（視窗左上角往上 4 列、往左 4 欄，即畫面 (0,0) 對應到工作區的位置；也可寫成 `WORK_AREA_VIEW_OFFSET - BATTLE_VIEW_SCREEN_OFFSET / SCREEN_PITCH * WORK_AREA_PITCH - 4`，建議用前一種）：I:0001e6b6:1（0x1E6B1 `MOV EAX,[0x53A49]`、0x1E6B6 `ADD EAX,0x7964`、0x1E6BC 呼叫 0x1E7F6，`src/gfx/rndscene.c` 第 750 行）、I:0001e70a:1（0x1E70A，同一個 callee，第 759 行）、I:0001b343:1（0x1B343 `ADD EAX,0x7964`、0x1B349 呼叫 0x1B41D，`src/ui_menu/status.c` 第 487 行）。三處的前一個引數都是 0x1C8（0x1E6AC、0x1E700、0x1B339）。
  - 0x8084 = `WORK_AREA_VIEW_OFFSET - 4`（往左 4 欄，對應畫面第 0 欄；列的 −4 另由 0x199E0、0x19CB7 的 `LEA [ESI-4]` 乘 0x1C8 提供）：I:000199ef:1（0x199EF `ADD EDX,0x8084`，`src/dialog/dialog.c` 第 953 行）、I:00019cc5:1（0x19CC5 `ADD EAX,0x8084`，第 1054 行）。
  - 0x8089 = `WORK_AREA_VIEW_OFFSET + 1`（往右 1 欄，對應畫面第 5 欄；列由 0x1987B、0x19A70、0x19C76 的 `LEA [ESI+0x6C]` 乘 0x1C8 提供）：I:0001988a:1（0x1988A `ADD EDX,0x8089`，`src/dialog/dialog.c` 第 852 行）、I:00019a7e:1（0x19A7E，第 973 行）、I:00019c84:1（0x19C84，第 1062 行）。
  - 0x812F = `WORK_AREA_VIEW_OFFSET + 0xA7`（視窗第 0xA7 欄；列由前面的「列 + 0x5A」乘 0x1C8 提供）：I:00010573:1（`fd2_load_save_and_init_engine`：0x10565 `LEA EDX,[ESI+0x5a]`、0x10568 `IMUL EDX,EDX,0x1c8`、0x1056E `MOV EAX,[0x53A49]`、0x10573 `ADD EAX,0x812f`、0x10578 `ADD EAX,EDX`、0x1057B 呼叫 0x187D6，前一個引數是 0x10560 `PUSH 0x1c8`；`src/life/main.c` 第 500 行）、I:0001a6f2:1（`fd2_run_full_turn_cycle`：0x1A6E4 `ADD EDI,0x5a`、0x1A6E7 `IMUL EDI,EDI,0x1c8`、0x1A6ED、0x1A6F2 `ADD EAX,0x812f`、0x1A6FA 呼叫 0x187D6，0x1A6DF `PUSH 0x1c8`；`src/battle/btl_turn.c` 第 604 行）。
  - 0x1A59C = `WORK_AREA_VIEW_OFFSET + 164 * WORK_AREA_PITCH + 244`（視窗第 164 列第 244 欄，即畫面 (248,168)；拆法是算術上的恆等式，列與欄的意義是推論）：I:00019805:1（`fd2_animate_dialog_page_advance_collapse`：0x197FF `MOV EDI,[0x53A49]`、0x19805 `ADD EDI,0x1a59c`；`src/dialog/dialog.c` 第 833 行）、I:00019996:1（`fd2_dialog_yes_no_prompt_loop`：0x19990、0x19996 `ADD EDI,0x1a59c`，0x19AAD-0x19AB4 把 EDI 加上堆疊上的位移當 0x4E9E4 的目的，列距引數是 0x19AA7 `PUSH 0x1c8`；第 945 行）。
  - 0x1A20C = `WORK_AREA_VIEW_OFFSET + 162 * WORK_AREA_PITCH + 244`（畫面 (248,166)；列與欄的意義是推論）：I:0002cfbc:1（`fd2_render_chapter_intro_overlay`：0x2CFB7 `MOV EAX,[0x53A49]`、0x2CFBC `ADD EAX,0x1a20c`、0x2CFC2 呼叫 0x4E8AF，列距引數是 0x2CFAC `PUSH 0x1c8`；`src/gfx/rndmenu.c` 第 185 行）。
  - 0x1ACC4 = `WORK_AREA_VIEW_OFFSET + 168 * WORK_AREA_PITCH + 252`（畫面 (256,172)；列與欄的意義是推論）：I:0002cfe1:1（同一個函式：0x2CFDC、0x2CFE1 `ADD EAX,0x1acc4`，前一個引數是 0x2CFD7 `PUSH 0x1c8`；`src/gfx/rndmenu.c` 第 191 行）。
  - 狀態面板在視窗內的位移 0x984 = `5 * WORK_AREA_PITCH + 0x9C`（第 5 列第 0x9C 欄）與 0x8ED = `5 * WORK_AREA_PITCH + 5`（第 5 列第 5 欄）：I:00018b9f:1（`fd2_wait_input_with_status_panel_repaint`：0x18B96 `CMP dword ptr [0x53AB9],7`、0x18B9F `MOV EDI,0x984`）、I:00018ba6:1（0x18BA6 `MOV EDI,0x8ed`）；0x18C07-0x18C11 把 EDI 加到「[0x53A49] + 0x8088」上當 0x18C6D 的第 1 個引數，列距引數是 0x18C02 `PUSH 0x1c8`；`src/input/input.c` 第 237 行。這兩筆的 0x8088 是獨立的立即數（0x18C0C，已由本單位認領），只有 0x984 與 0x8ED 交出。
- 持有 `fd2_composite_battle_tile_map` 與 `fd2_load_chapter_background_layers` 紀錄的單位：[0x53AFF] 背景緩衝區在章節索引 0x11／0x1B 的列距 0x1CE（0x12018）與 0x15／0x16 的列距 0x198（0x1201F、0x10701、0x10718）不是本單位的幾何，本單位不取名；`src/gfx/rndscene.c` 第 1485、1487 行與 `src/rsrc/rsrc.c` 第 123、127 行維持字面值，由持有紀錄的單位決定。
- 逐函式改寫（第 36 張）：`fd2_composite_battle_tile_map` 的背景矩形路徑在 0x11FCF、0x1208A、0x120F1 寫死 0x1C8，不用自己的列距參數（圖塊路徑在 0x121BE 用參數）；`fd2_tile_blit_24x24_solid_color` 把列距參數的低 byte 當填色值（0x1C350 傳 0x1C8，0x4DDE6 當列距用）。兩者是原版行為，改寫時保留。
- 知識庫翻新：依「重大翻案」的兩項改寫 `program_info/gfx.md`「像素常數」一段（0x8088、large_game_state_buffer 的說法，以及「0x138、0xC0 = clipping」改成視窗的寬與高）與 `src/gfx/rndscene.c` 的註解（`fd2_composite_chars_with_spell_effect_overlay`、`fd2_render_combat_combatant_panels`、`fd2_render_circle_anim_row`、`fd2_render_filled_circle_band_anim` 前的註解中 char-layer base、backdrop base、HP-bar-state base 的說法；0x7964 是面板座標原點，依據 0x1E6B6）。

## 套用

src/ 修改只把字面值換成常數名（或值相同的常數運算式），FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；第 2、3 項不增減行數。

1. `src/include/gfx.h`：在 `#define PIXEL_ADDR(base, pitch, x, y) ((base) + (y) * (pitch) + (x))` 之後、`/* VGA DAC palette: ...` 那段註解之前加入（前後各空一行）：

```c
/* Battle scene geometry. The battlefield is drawn with square tiles of
 * TILE_SIZE pixels. The battle view shows 13 x 8 tiles (BATTLE_VIEW_WIDTH x
 * BATTLE_VIEW_HEIGHT pixels) and sits at column 4 of row 4 of the screen:
 * BATTLE_VIEW_SCREEN_OFFSET bytes into the screen or a screen-sized buffer.
 * The scene is composed in the work area, an off-screen buffer of
 * WORK_AREA_SIZE bytes whose rows are WORK_AREA_PITCH bytes apart; the top
 * left pixel of the view is WORK_AREA_VIEW_OFFSET bytes into it (row 72,
 * column 72). Snapshot and backup copies of the work area share its layout
 * and these constants. */
enum battle_view_geometry {
    TILE_SIZE                 = 0x18,                 /* 24 pixels: width and height of a battle tile, row stride of a packed tile image */
    BATTLE_VIEW_WIDTH         = 13 * TILE_SIZE,       /* 0x138 = 312 pixels, bytes per row */
    BATTLE_VIEW_HEIGHT        = 8 * TILE_SIZE,        /* 0xC0 = 192 rows */
    BATTLE_VIEW_PITCH         = BATTLE_VIEW_WIDTH,    /* row stride of a view-sized (312-wide) buffer */
    BATTLE_VIEW_SCREEN_OFFSET = 4 * SCREEN_PITCH + 4, /* 0x504: top left pixel of the view in a 320-wide buffer */
    WORK_AREA_PITCH           = 19 * TILE_SIZE,       /* 0x1C8 = 456 bytes: row stride of the work area */
    WORK_AREA_SIZE            = WORK_AREA_PITCH * 14 * TILE_SIZE, /* 0x25680 = 153216 bytes (336 rows) */
    WORK_AREA_VIEW_OFFSET     = 3 * TILE_SIZE * WORK_AREA_PITCH + 3 * TILE_SIZE /* 0x8088: top left pixel of the view in the work area */
};
```

2. 字面值換成常數名（規則式，不需判斷）：在 `src/` 全部 `.c` 檔的程式碼中（不含註解與字串），
   - 每個正好是 `0x8088` 的 token 換成 `WORK_AREA_VIEW_OFFSET`；
   - 每個正好是 `0x25680` 的 token 換成 `WORK_AREA_SIZE`；
   - 每個正好是 `0x1c8` 或 `0x1C8` 的 token 換成 `WORK_AREA_PITCH`。

   本紀錄寫成時符合的 token 共 95 個（WORK_AREA_VIEW_OFFSET）、45 個（WORK_AREA_SIZE）、148 個（WORK_AREA_PITCH），分布在 18 個檔；每一個都由判斷者依所在的運算式核對過，沒有其他意義的 0x8088、0x25680 或 0x1C8：0x8088 都是加到工作區或同版面緩衝區基底上的位移（含 `src/anim/aniwalk.c` 第 74、144、212、295 行的 `blit_offset = 0x8088;`）；0x25680 都是 malloc 的大小或 memmove、memset 的長度；0x1C8 都是繪製函式的列距引數、列指標的加法（`src/dialog/dialog.c` 第 710、788 行、`src/gfx/rndscene.c` 第 1163 行、`src/spell/spellcin.c` 第 706 行）或列號的乘數（例如 `src/gfx/rndscene.c` 第 1477、1495、1505 行、`src/anim/aniui.c` 第 116 行的 `(i & 1) * 0x1C8`）。每個檔的 token 數：

| 檔案 | WORK_AREA_VIEW_OFFSET | WORK_AREA_SIZE | WORK_AREA_PITCH |
| --- | --- | --- | --- |
| `src/anim/anicine.c` | 0 | 2 | 0 |
| `src/anim/anicombt.c` | 16 | 14 | 22 |
| `src/anim/anispell.c` | 0 | 1 | 0 |
| `src/anim/aniui.c` | 5 | 7 | 7 |
| `src/anim/aniwalk.c` | 7 | 0 | 9 |
| `src/battle/btl_aitg.c` | 1 | 0 | 4 |
| `src/battle/btl_turn.c` | 5 | 0 | 9 |
| `src/dialog/dialog.c` | 8 | 0 | 16 |
| `src/field/chinit.c` | 0 | 1 | 0 |
| `src/field/chtrans.c` | 3 | 1 | 3 |
| `src/gfx/blittile.c` | 2 | 0 | 3 |
| `src/gfx/rndmenu.c` | 2 | 1 | 5 |
| `src/gfx/rndscene.c` | 9 | 0 | 27 |
| `src/input/input.c` | 7 | 0 | 7 |
| `src/life/main.c` | 3 | 1 | 5 |
| `src/spell/spellcin.c` | 16 | 17 | 19 |
| `src/ui_menu/menucfg.c` | 7 | 0 | 7 |
| `src/ui_menu/status.c` | 4 | 0 | 5 |

3. 呼叫引數（規則式，不需判斷）：在 `src/` 全部 `.c` 檔中，下表每個函式的每一個呼叫（不含函式定義與原型），若「引數」欄那一個引數的文字正好是「字面值」欄的字面值（大小寫視為相同），就換成「改成」欄的名稱；其他引數不動。引數編號從 1 起算。

| 函式 | 引數 | 字面值 | 改成 | 呼叫數 |
| --- | --- | --- | --- | --- |
| fd2_blit_rectangle | 5 | 0x138 | BATTLE_VIEW_WIDTH | 49 |
| fd2_blit_rectangle | 6 | 0xc0 | BATTLE_VIEW_HEIGHT | 49 |
| fd2_render_filled_circle_band_anim | 5 | 0xc0 | BATTLE_VIEW_HEIGHT | 6 |
| fd2_render_circle_anim_row | 6 | 0xc0 | BATTLE_VIEW_HEIGHT | 1 |

   `fd2_blit_rectangle` 的 49 個呼叫（第 5、6 個引數同時符合）分布：src/anim/anicombt.c 12、aniui.c 2、aniwalk.c 4；src/battle/btl_aitg.c 2、btl_turn.c 3；src/dialog/dialog.c 3；src/field/chtrans.c 1；src/gfx/rndmenu.c 1、rndscene.c 4；src/input/input.c 2；src/life/main.c 1；src/spell/spellcin.c 10；src/ui_menu/menucfg.c 2、status.c 2。`fd2_render_filled_circle_band_anim` 的 6 個呼叫在 `src/spell/spellcin.c` 第 543、560、687、829-830、888、990 行，`fd2_render_circle_anim_row` 的呼叫在第 215-216 行。

4. 其餘使用處，逐行修改（每行只換指明的字面值，其餘文字不動）：
   - `src/anim/anicombt.c`：第 85 行（`fd2_animate_status_effect_overlay_flicker`）、第 196 行（`fd2_animate_spell_impact_per_target`）、第 377 行（`fd2_animate_spell_overlay_blink`）的 `* 0x18` → `* TILE_SIZE`，同一行的 `0x75d8` → `(WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH)`；第 466 行（`fd2_play_death_animation_and_mark_dead`）的 `* 0x18` → `* TILE_SIZE`，第 467 行的 `0x75d8` → `(WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH)`；第 649 行（`fd2_animate_spell_projectile_paths`）、第 1001、1002 行（`fd2_animate_attack_hit_sequence`）的 `* 0x18` → `* TILE_SIZE`。
   - `src/anim/aniui.c` `fd2_animate_party_addition_with_appear_effect`：第 710 行的 `* 0x18` → `* TILE_SIZE`；第 711 行的 `0x75D8` → `(WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH)`。
   - `src/anim/aniwalk.c`：第 160 行 `data_fd2_battle_compose_left_edge_clip_offset = 0x18;`、第 243 行 `data_fd2_battle_compose_parallax_scroll_y_rows = 0x18;` 的 `0x18` → `TILE_SIZE`。
   - `src/battle/battle.c` `fd2_compute_combat_bubble_screen_pos`：第 471、474 行的 `* 0x18` → `* TILE_SIZE`。
   - `src/battle/btl_init.c` `fd2_convert_battle_tiles_to_24px`：第 476 行 `*(uint16 *)(bank + 0) = 0x18;`、第 477 行 `*(uint16 *)(bank + 2) = 0x18;`、第 486 行 `0x18);` 的 `0x18` → `TILE_SIZE`。
   - `src/dialog/dialog.c`：第 399、400 行（`fd2_play_dialog_open_animation`）、第 519、520 行（`fd2_close_dialog_panels_then_slide_out_to_cursor`）、第 703 行（`fd2_backup_dialog_area_to_buffer`）、第 780 行（`fd2_restore_dialog_area_from_buffer`）的 `* 0x18` → `* TILE_SIZE`。
   - `src/dialog/dialog.c` `fd2_scroll_static_bg_down_by_rows`：第 1146、1150、1155、1160 行的 `* 0x138` → `* BATTLE_VIEW_PITCH`；第 1148 行的 `0xC0` → `BATTLE_VIEW_HEIGHT`、`* 0x138` → `* BATTLE_VIEW_PITCH`；第 1153 行的 `i * 0x138` → `i * BATTLE_VIEW_PITCH`；第 1156 行 `src, 0x138);` 的 `0x138` → `BATTLE_VIEW_WIDTH`。第 1152 行的 `0xBF` 不動。
   - `src/gfx/blitspr.c` `fd2_blit_battle_view_mosaic`：第 696、697 行的 `0x504` → `BATTLE_VIEW_SCREEN_OFFSET`；第 699 行 `row_remain = 0xC0;` 的 `0xC0` → `BATTLE_VIEW_HEIGHT`；第 702 行 `col_remain = 0x138;` 的 `0x138` → `BATTLE_VIEW_WIDTH`；第 714 行 `dst_iter += 8;` → `dst_iter += SCREEN_PITCH - BATTLE_VIEW_WIDTH;`。
   - `src/gfx/blitspr.c` `fd2_blit_buffer_with_per_row_offset`：第 1436 行 `row_remain = 0xC0;` 的 `0xC0` → `BATTLE_VIEW_HEIGHT`；第 1440 行 `col_remain = 0x4E` 的 `0x4E` → `BATTLE_VIEW_WIDTH / 4`；第 1450 行 `dst_buf += 2;` → `dst_buf += (SCREEN_PITCH - BATTLE_VIEW_WIDTH) / 4;`。
   - `src/gfx/blittile.c`：第 50 行（`fd2_blit_24x24_at_window_relative_pos`）、第 116 行（`fd2_blit_animated_tile_at_pos`）的 `* 0x18` → `* TILE_SIZE`。
   - `src/gfx/blittile.c` `fd2_blit_scaled_tile_map_view`：第 199 行的 `0x504` → `BATTLE_VIEW_SCREEN_OFFSET`；第 202 行 `(int)out_row < 0xC0` 的 `0xC0` → `(int)BATTLE_VIEW_HEIGHT`；第 203 行的 `* 0x18` → `* TILE_SIZE`；第 210 行 `(int)out_col < 0x138` 的 `0x138` → `(int)BATTLE_VIEW_WIDTH`。
   - `src/gfx/blittile.c` 七個 24×24 圖塊繪製函式，每個函式三行：`row_advance = stride - 0x18;`（`fd2_tile_blit_24x24_solid_color` 是 `row_advance = color_or_stride - 0x18;`）、`for (row = 0x18; row != 0; row--) {`、`x_remain = 0x18;` 的 `0x18` → `TILE_SIZE`；其中 `for` 那一行寫成 `row = (int)TILE_SIZE`（不轉型時每個函式多 7 byte，關卡不是 identical）。行號：`fd2_tile_blit_24x24_passthrough` 第 403、405、406 行；`fd2_tile_blit_24x24_with_tint_offset` 第 519、521、522 行；`fd2_tile_blit_24x24_remap` 第 635、637、638 行；`fd2_tile_blit_24x24_solid_color` 第 765、768、769 行；`fd2_tile_blit_24x24_with_dialog_bg_fill` 第 876、878、879 行；`fd2_tile_blit_24x24_with_remap_table` 第 988、990、991 行；`fd2_tile_blit_24x24_dimmed_grayscale` 第 1100、1102、1103 行。同檔第 1112、1122、1137 行的 `+ 0x18` 是調色盤索引，不動。
   - `src/gfx/rndscene.c`：第 306 行（`fd2_paint_char_sprite_at_world_pos`）的 `* 0x18` → `* TILE_SIZE`；第 527 行（`fd2_composite_chars_with_spell_effect_overlay`）的 `* 0x18` → `* TILE_SIZE`，第 528 行的 `0x75d8` → `(WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH)`；第 671 行 `dst_stride * 0x18 +` 與第 672 行（`fd2_paint_char_sprite_at_world_with_mode`）的 `* 0x18` → `* TILE_SIZE`；第 745 行（`fd2_render_combat_combatant_panels`）的 `0x808b` → `(WORK_AREA_VIEW_OFFSET + 3)`；第 1537 行 `row_iter * dst_stride * 0x18` 的 `0x18` → `TILE_SIZE`、第 1570 行 `pDst_row += 0x18;` 的 `0x18` → `TILE_SIZE`（`fd2_composite_battle_tile_map`）。第 328 行的 `0x75d8`、第 823 行的 `0x18`、第 1458 行的 `0x18` 不動。
   - `src/gfx/rndscene.c` `fd2_render_circle_anim_row`：第 1062 行 `if (0x137 < (int32)(half_width + (uint32)cx)) {` 的 `0x137` → `(int)BATTLE_VIEW_WIDTH - 1`；第 1063 行的 `0x138` → `BATTLE_VIEW_WIDTH`。`fd2_render_filled_circle_band_anim`：第 1154 行 `if (0x137 < (int32)(half_width + col_center)) {` 的 `0x137` → `(int)BATTLE_VIEW_WIDTH - 1`；第 1155 行的 `0x138` → `BATTLE_VIEW_WIDTH`。
   - `src/gfx/rndscene.c` `fd2_composite_battle_tile_map`：第 1502 行 `src_stride = 0x138;` 的 `0x138` → `BATTLE_VIEW_PITCH`。
   - `src/rsrc/rsrc.c` `fd2_load_chapter_background_layers`：第 162 行 `data_fd2_graphics_static_bg_buffer_ptr, 0x138, 0xffffffff);` 的 `0x138` → `BATTLE_VIEW_PITCH`。
   - `src/spell/spellcin.c`：第 112 行（`fd2_cast_earthquake_spell_with_screen_shake`）的 `0x504` → `BATTLE_VIEW_SCREEN_OFFSET`；第 199、202 行（`fd2_play_rising_pre_cast_effect`）、第 527、528 行（`fd2_play_variant_b_slide_pre_effect`）、第 670、671、689 行（`fd2_animate_warp_teleport_char`）、第 971、972 行（`fd2_cast_screen_wide_spell_with_fade`）的 `* 0x18` → `* TILE_SIZE`；第 695 行 `row_count = 0x18;` 的 `0x18` → `TILE_SIZE`；第 704 行 `memmove((void *)fb_dst_row, (void *)src_row, 0x18);` 的 `0x18` → `TILE_SIZE`；第 762 行（`fd2_animate_warp_portal_open_at`）與第 818 行（`fd2_animate_warp_out_collapse`）的 `* 0x18` → `* TILE_SIZE`、`0x8250` → `(WORK_AREA_VIEW_OFFSET + WORK_AREA_PITCH)`。第 696 行的 `0xab0`、第 1101 行的 `0x18` 不動。
   - `src/ui_menu/status.c` `fd2_open_party_status_overview_screen`：第 461 行 `fd2_blit_rectangle(snapshot_buf + 0x504, SCREEN_PITCH,` 的 `0x504` → `BATTLE_VIEW_SCREEN_OFFSET`。
   - `src/ui_menu/menucfg.c`：第 128 行（`fd2_open_settings_dialog_with_slide`）、第 213 行（`fd2_close_settings_dialog_with_slide`）、第 367 行（`fd2_repaint_settings_dialog_borders`）的 `* 0x18` → `* TILE_SIZE`。第 51 行的 `0x18` 不動。

`src/` 的組語檔與 `tests/` 沒有要改的地方（`tests/include/fieldfix.h` 第 76 行的 `0x8088` 是測試工具自己的字面值，不動）。Ghidra 的 `battle_view_geometry` enum 由 `ghidra_apply.py` 依 header 建立在 `/fd2/gfx`；本單位沒有全域，也沒有 Ghidra 標籤。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:g:data_fd2_large_game_state_buffer_ptr | 0x8088 | 83 | WORK_AREA_VIEW_OFFSET | 00011ce2, 00011d26, 000219fd | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| param:fd2_blit_rectangle#4 | 0x138 | 51 | BATTLE_VIEW_WIDTH | 00011d17, 000120cb | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| param:fd2_blit_rectangle#5 | 0xc0 | 51 | BATTLE_VIEW_HEIGHT | 00011d12, 000120c6 | 第 6 個引數：複製的列數，複製一整個視窗高 |
| param:fd2_blit_rectangle#3 | 0x1c8 | 47 | WORK_AREA_PITCH | 00011d1c, 00021752 | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| param:fd2_composite_battle_tile_map#1 | 0x1c8 | 27 | WORK_AREA_PITCH | 00011cd8 | 第 2 個引數：目的緩衝區列距 |
| param:memmove#2 | 0x25680 | 22 | WORK_AREA_SIZE | 0001c322, 00022362 | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| param:malloc#0 | 0x25680 | 20 | WORK_AREA_SIZE | 00025d42, 0001c311 | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| expr:INT_SUB | 0x18 | 9 | TILE_SIZE | 0001ec58, 0001ec6a | IMUL：視窗內的格欄或格列換成像素 |
| param:fd2_blit_sprite_with_decoded_pixels#2 | 0x1c8 | 8 | WORK_AREA_PITCH | 000224ee | 第 3 個引數：目的列距 |
| m:g:data_fd2_battle_cursor_screen_x | 0x18 | 7 | TILE_SIZE | 000165e8, 000175e4 | IMUL：游標所在的視窗欄換成像素或列內 byte 位移 |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#2 | 0x1c8 | 6 | WORK_AREA_PITCH | 00010536 | 第 3 個引數：目的列距 |
| param:fd2_blit_sprite_with_stride_setup#2 | 0x1c8 | 6 | WORK_AREA_PITCH | 0001751e | 第 3 個引數：目的列距 |
| param:fd2_render_filled_circle_band_anim#4 | 0xc0 | 6 | BATTLE_VIEW_HEIGHT | 00022377 | 第 5 個引數：圓形區段的結束列（不含），到視窗最下一列為止 |
| ret:malloc | 0x8088 | 6 | WORK_AREA_VIEW_OFFSET | 0001c48c, 000222a4 | 加到 malloc 回傳的快照上：快照與工作區同版面 |
| param:fd2_tile_blit_24x24_passthrough#2 | 0x1c8 | 5 | WORK_AREA_PITCH | 00012787 | 第 3 個引數：目的列距 |
| expr:INT_ADD | 0x1c8 | 4 | WORK_AREA_PITCH | 00017634, 0002241e | 列指標前進一列 |
| m:g:data_fd2_battle_cursor_screen_y | 0x18 | 4 | TILE_SIZE | 000165f6 | IMUL：游標所在的視窗列換成像素 |
| param:fd2_cleanup_dialog_sprite_buffer#2 | 0x1c8 | 4 | WORK_AREA_PITCH | 000105b9 | 第 3 個引數：目的列距 |
| param:fd2_paint_char_sprite_at_world_with_mode#1 | 0x1c8 | 4 | WORK_AREA_PITCH | 00014050 | 第 2 個引數：目的列距 |
| param:fd2_render_terrain_info_hud_panel#1 | 0x1c8 | 4 | WORK_AREA_PITCH | 00011cfa | 第 2 個引數：目的列距 |
| expr:INT_SUB | 0x8088 | 3 | WORK_AREA_VIEW_OFFSET | 000223a2 | 工作區基底加上它得到視窗原點 |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0x18 | 3 | - | 00015933, 00015941, 00020f64 | → consts_item_use_effect：道具使用效果代碼 0x18（item_effect 的 use_effect 與它比較），不是圖塊邊長 |
| m:g:data_fd2_battle_compose_parallax_scroll_y_rows | 0x1c8 | 3 | WORK_AREA_PITCH | 00011fcf, 0001208a, 000120f1 | IMUL：背景矩形的列位移；這三處不用列距參數而寫死工作區列距 |
| m:g:data_fd2_chapter_current_chapter_id | 0x18 | 3 | - | 000106b7, 00011f2c, 0002a2bc | → object2_00053a81：與 data_fd2_chapter_current_chapter_id 比較的章節索引 0x18（第 25 章），屬於該全域取值的列舉 |
| m:stack[] | 0x8088 | 3 | WORK_AREA_VIEW_OFFSET | 000216fb, 00021769 | 加到堆疊上保存的工作區指標 |
| expr:INT_ADD | 0x18 | 2 | TILE_SIZE | 0001222b | ADD EDI,0x18：目的指標右移一個圖塊；同組的 0x15C17 另列在個別決定 |
| expr:INT_ADD | 0x138 | 2 | BATTLE_VIEW_WIDTH | 000219d6, 000219dc, 000220cc | CMP 後接有號 JL：圓的右端與視窗寬比較（右緣裁切） |
| local:fd2_tile_blit_24x24_passthrough:UNNAMED | 0x18 | 2 | TILE_SIZE | 0004dee9, 0004deee | 列距減圖塊寬、列計數初值 |
| local:fd2_tile_blit_24x24_with_dialog_bg_fill:UNNAMED | 0x18 | 2 | TILE_SIZE | 0004df5b, 0004df60 | 列距減圖塊寬、列計數初值 |
| m:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:?+0x0[]+0x0[]+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:?+0x0[]+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:?+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:?\|ptr:b:?[]+0x0[]+0x0[]+0x0[]+0x0 | 0xc0 | 2 | - | 00036b2a, 00036b2d | → rest_anim_anidec：ANI 解碼器 RLE 命令 byte 的 run 標頭遮罩與判斷值 0xC0，是檔案格式常數，不是視窗高 |
| m:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:?+0x0[]+0x0[]+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:?+0x0[]+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:?+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:?\|ptr:b:?[]+0x0[]+0x0[]+0x0[]+0x0 | 0xc0 | 2 | - | 00036bec, 00036bef | → rest_anim_anidec：ANI 解碼器 RLE 命令 byte 的 run 標頭遮罩與判斷值 0xC0，是檔案格式常數，不是視窗高 |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x10 | 0x18 | 2 | - | 00035ffd, 0003602f | → rest_field_chevt2：第 30 章事件中角色槽索引的基準 0x18（角色槽 = 0x18 − 階段值），是劇情規則數值 |
| param:fd2_render_combatant_hp_bar_proportional#1 | 0x1c8 | 2 | WORK_AREA_PITCH | 0001e6ac | 第 2 個引數：目的列距 |
| param:fd2_render_decimal_number_to_buffer#1 | 0x1c8 | 2 | WORK_AREA_PITCH | 00010560 | 第 2 個引數：目的列距 |
| expr:INT_ADD | 0x8088 | 1 | WORK_AREA_VIEW_OFFSET | 00012795 | 工作區基底加上它得到視窗原點圖塊左上角 |
| expr:INT_ADD\|local:fd2_open_tactical_overview_zoom:anim_phase\|local:fd2_open_tactical_overview_zoom:anim_phase | 0x18 | 1 | - | 0002028a | → rest_ui_menu_menufld：游標方塊的調色盤基底色 0x18，是調色盤索引 |
| expr:INT_EQUAL | 0x18 | 1 | - | 00017315 | → rest_ui_menu_menucfg：選單精靈組編號基底 0x18 |
| local:fd2_ani_decoder_chunk_palette_fill_byte:iVar2 | 0xc0 | 1 | - | 00036af3 | → rest_anim_anidec：色盤緩衝區 0x300 byte 以 dword 計的次數 0xC0（REP STOSD／MOVSD 的 ECX），不是視窗高 |
| local:fd2_ani_decoder_chunk_palette_load_literal:iVar1 | 0xc0 | 1 | - | 00036b07 | → rest_anim_anidec：色盤緩衝區 0x300 byte 以 dword 計的次數 0xC0（REP STOSD／MOVSD 的 ECX），不是視窗高 |
| local:fd2_animate_warp_teleport_char:iVar2 | 0x18 | 1 | TILE_SIZE | 000223e4, 000223f5, 0002240a | 逐列複製的列數：一個圖塊高（在視窗第 0 列時 0x223F5 改成 0x12）；每列複製 0x18 byte（0x2240A） |
| local:fd2_blit_buffer_with_per_row_offset:row_remain | 0xc0 | 1 | BATTLE_VIEW_HEIGHT | 0004eba4, 0004ebd0 | BP 列計數的初值：處理一整個視窗高 |
| local:fd2_blit_scaled_tile_map_view:out_col | 0x138 | 1 | BATTLE_VIEW_WIDTH | 0001f612, 0001f618 | 欄計數上限，CMP 後接有號 JGE |
| local:fd2_blit_scaled_tile_map_view:out_row | 0xc0 | 1 | BATTLE_VIEW_HEIGHT | 0001f69d, 0001f6a5 | 列計數上限，CMP 後接有號 JGE |
| local:fd2_blit_battle_view_mosaic:col_remain | 0x138 | 1 | BATTLE_VIEW_WIDTH | 0004e835, 0004e846 | CX 欄計數的初值：每列處理一整個視窗寬 |
| local:fd2_blit_battle_view_mosaic:row_remain | 0xc0 | 1 | BATTLE_VIEW_HEIGHT | 0004e830, 0004e854 | AH 列計數的初值：處理一整個視窗高 |
| local:fd2_tile_blit_24x24_dimmed_grayscale:UNNAMED | 0x18 | 1 | TILE_SIZE | 0004de6e | 列計數初值：圖塊高 |
| local:fd2_tile_blit_24x24_remap:UNNAMED | 0x18 | 1 | TILE_SIZE | 0004dcdf | 列計數初值：圖塊高 |
| local:fd2_tile_blit_24x24_solid_color:UNNAMED | 0x18 | 1 | TILE_SIZE | 0004ddf0 | 列計數初值：圖塊高 |
| local:fd2_tile_blit_24x24_with_remap_table:UNNAMED | 0x18 | 1 | TILE_SIZE | 0004dd6b | 列計數初值：圖塊高 |
| local:fd2_tile_blit_24x24_with_tint_offset:UNNAMED | 0x18 | 1 | TILE_SIZE | 0004dc54 | 列計數初值：圖塊高 |
| local:fd2_walk_step_down:scroll_delta_y | 0x8088 | 1 | WORK_AREA_VIEW_OFFSET | 00012ee3 | blit 來源相對工作區基底的位移初值 |
| local:fd2_walk_step_left:scroll_delta_x | 0x8088 | 1 | WORK_AREA_VIEW_OFFSET | 00013044 | blit 來源相對工作區基底的位移初值 |
| local:fd2_walk_step_right:scroll_delta_x | 0x8088 | 1 | WORK_AREA_VIEW_OFFSET | 0001334d | blit 來源相對工作區基底的位移初值 |
| local:fd2_walk_step_up:scroll_delta_y | 0x8088 | 1 | WORK_AREA_VIEW_OFFSET | 000131be | blit 來源相對工作區基底的位移初值 |
| m:b:local:fd2_decode_dialog_pixel_byte:stream_cursor+0x0 | 0xc0 | 1 | - | 0004e91e | → rest_gfx_blitspr：對話像素串流格式中直接像素值的上限 0xC0（CMP AL,0xC0 後接無號 JA），是資料格式常數 |
| m:b:param:fd2_render_combat_combatant_panels#0+0x4 | 0x1c8 | 1 | WORK_AREA_PITCH | 0001e687 | IMUL：列號換成 byte 位移 |
| m:b:param:fd2_tile_blit_24x24_dimmed_grayscale#0\|ptr:b:param:fd2_tile_blit_24x24_dimmed_grayscale#0\|ptr:b:?+0x0[]+0x1 | 0x18 | 1 | - | 0004de6c | → rest_gfx_blittile：灰階色帶在色盤中的起始索引 0x18，是調色盤索引 |
| m:b:ret:malloc+0x0 | 0x18 | 1 | TILE_SIZE | 000139de | 寫進圖塊庫標頭的圖塊寬 |
| m:b:ret:malloc+0x0[] | 0x18 | 1 | TILE_SIZE | 000139e3 | 寫進圖塊庫標頭的圖塊高 |
| m:f:runtime_char.char_id | 0x18 | 1 | - | 0001bdd0 | → consts_char_id：角色編號 0x18 希爾法（SYLPHA） |
| m:g:data_fd2_battle_compose_left_edge_clip_offset | 0x18 | 1 | TILE_SIZE | 000130a6 | 左移一欄圖塊：合成位移設為一個圖塊寬 |
| m:g:data_fd2_battle_compose_parallax_scroll_y_rows | 0x18 | 1 | TILE_SIZE | 000132b3 | 上移一列圖塊：合成列位移設為一個圖塊高 |
| m:g:data_fd2_battle_scene_tile_gfx_ptr | 0x8088 | 1 | WORK_AREA_VIEW_OFFSET | 0002cd6e | 加到與工作區同版面的緩衝區 [0x53A5D] 上 |
| m:g:data_fd2_chapter_intro_portrait_pose_x_column_table[] | 0x8088 | 1 | WORK_AREA_VIEW_OFFSET | 0002d03e | 工作區基底加上它，是肖像目的位址的基底 |
| m:g:data_fd2_graphics_static_bg_scroll_row_count | 0xc0 | 1 | BATTLE_VIEW_HEIGHT | 00024d67, 00024d6c | 視窗大小背景緩衝區的總列數：0xC0 − N 是底部 N 列的第一列 |
| m:g:data_fd2_large_game_state_buffer_ptr | 0x1c8 | 1 | WORK_AREA_PITCH | 000224e9 | 圖塊左上角往下一條像素列 |
| m:stack[] | 0x18 | 1 | - | 0001d419 | → new:consts_spell_id：法術編號 0x18 破龍擊（DRAGON_BREAKER）；單位清單沒有法術編號列舉的單位 |
| param:fd2_animate_warp_out_collapse#2 | 0x1c8 | 1 | WORK_AREA_PITCH | 00022594 | 圖塊左上角往下一條像素列 |
| param:fd2_blit_palette_remap_with_sprite_mask#2 | 0x1c8 | 1 | WORK_AREA_PITCH | 00021cec | 第 3 個引數：目的列距 |
| param:fd2_blit_rectangle#1 | 0x1c8 | 1 | WORK_AREA_PITCH | 000216f2 | 第 2 個引數：目的地列距（目的是與工作區同版面的額外工作區） |
| param:fd2_blit_rectangle#3 | 0x138 | 1 | BATTLE_VIEW_PITCH | 000120d0, 000120d5 | 第 4 個引數：來源列距；來源 [0x53AFF] 在章節索引 0x17 時是視窗大小的背景緩衝區（0x12096） |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x18 | 1 | - | 0001e772 | → param_fd2_blit_sheet_sprite_at_offset：UI 精靈表的精靈索引 0x18（HP 條填滿部分的中段） |
| param:fd2_cast_screen_wide_spell_with_fade#0 | 0x18 | 1 | TILE_SIZE | 00024632 | IMUL：圓心的視窗欄換成像素 |
| param:fd2_cast_screen_wide_spell_with_fade#1 | 0x18 | 1 | TILE_SIZE | 0002463e | IMUL：圓心的視窗列換成像素 |
| param:fd2_composite_chars_with_spell_effect_overlay#0 | 0x8088 | 1 | WORK_AREA_VIEW_OFFSET | 0001cbc6 | 加到第 1 個參數（與工作區同版面的緩衝區） |
| param:fd2_cutscene_event_trigger#0 | 0x18 | 1 | - | 00034707 | → param_fd2_cutscene_event_trigger：過場事件編號 0x18 |
| param:fd2_dialog_sprite_blit_normal#2 | 0x1c8 | 1 | WORK_AREA_PITCH | 0002cfac | 第 3 個引數：目的列距 |
| param:fd2_display_dialog_scene#3 | 0x1c8 | 1 | WORK_AREA_PITCH | 0002cfd7 | 第 4 個引數：輸出區列距 |
| param:fd2_execute_special_attack_skill#1 | 0x18 | 1 | - | 000277b5 | → new:consts_spell_id：法術編號 0x18 破龍擊（DRAGON_BREAKER）；單位清單沒有法術編號列舉的單位 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x18 | 1 | - | 00024310 | → consts_char_id：角色編號 0x18 希爾法（SYLPHA） |
| param:fd2_pin_required_char_to_party_slot1#0 | 0x18 | 1 | - | 00031d1b | → consts_char_id：角色編號 0x18 希爾法（SYLPHA） |
| param:fd2_play_figani_animation_loop#1 | 0x18 | 1 | - | 0002b70a | → new:consts_spell_id：法術編號 0x18 破龍擊（DRAGON_BREAKER）；單位清單沒有法術編號列舉的單位 |
| param:fd2_play_spell_cast_sequence#1 | 0x18 | 1 | - | 0002a7db | → new:consts_spell_id：法術編號 0x18 破龍擊（DRAGON_BREAKER）；單位清單沒有法術編號列舉的單位 |
| param:fd2_render_circle_anim_row#0 | 0x138 | 1 | BATTLE_VIEW_WIDTH | 000219de, 000219e3 | 右緣越界時右半段寬度 = 視窗寬 − 圓心欄 |
| param:fd2_render_circle_anim_row#4 | 0x1c8 | 1 | WORK_AREA_PITCH | 000219f7 | IMUL：列號換成 byte 位移 |
| param:fd2_render_circle_anim_row#5 | 0xc0 | 1 | BATTLE_VIEW_HEIGHT | 00021943 | 第 6 個引數：結束列 |
| param:fd2_render_combat_hp_bar_segments#1 | 0x1c8 | 1 | WORK_AREA_PITCH | 0001e67c | 第 2 個引數：目的列距 |
| param:fd2_render_filled_circle_band_anim#0 | 0x138 | 1 | BATTLE_VIEW_WIDTH | 000220d4 | 右緣越界時右半段寬度 = 視窗寬 − 圓心欄 |
| param:fd2_render_filled_circle_band_anim#3 | 0x1c8 | 1 | WORK_AREA_PITCH | 000220f1 | IMUL：起始列換成 byte 位移 |
| param:fd2_render_mini_char_status_panel#1 | 0x1c8 | 1 | WORK_AREA_PITCH | 00018c02 | 第 2 個引數：目的列距 |
| param:fd2_render_party_status_overview_content#1 | 0x1c8 | 1 | WORK_AREA_PITCH | 0001b339 | 第 2 個引數：目的列距 |
| param:fd2_require_char_id_in_active_party#1 | 0x18 | 1 | - | 00031ca9 | → consts_char_id：角色編號 0x18 希爾法（SYLPHA） |
| param:fd2_rle_blit_sprite#4 | 0x138 | 1 | BATTLE_VIEW_PITCH | 0001080b, 00010810 | 第 5 個引數：目的列距；目的 [0x53AFF] 在章節索引 0x17 時是視窗大小的背景緩衝區（0x107D4） |
| param:fd2_rle_blit_sprite#4 | 0x1c8 | 1 | WORK_AREA_PITCH | 0002cd64 | 第 5 個引數：目的列距 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x18 | 1 | - | 0002bf33 | → params_dialog_dialog：DATO.DAT 肖像編號 0x18 |
| param:fd2_tile_blit_24x24_dimmed_grayscale#2 | 0x18 | 1 | TILE_SIZE | 0004de65 | 列距減圖塊寬 |
| param:fd2_tile_blit_24x24_dimmed_grayscale#2 | 0x1c8 | 1 | WORK_AREA_PITCH | 00012961 | 第 3 個引數：目的列距 |
| param:fd2_tile_blit_24x24_passthrough#2 | 0x18 | 1 | TILE_SIZE | 00013a1e | 第 3 個引數：目的列距；目的是每列 24 byte 緊密排列的圖塊庫 |
| param:fd2_tile_blit_24x24_remap#2 | 0x18 | 1 | TILE_SIZE | 0004dcd8 | 列距減圖塊寬 |
| param:fd2_tile_blit_24x24_solid_color#2 | 0x18 | 1 | TILE_SIZE | 0004dde6 | 列距減圖塊寬 |
| param:fd2_tile_blit_24x24_solid_color#2 | 0x1c8 | 1 | WORK_AREA_PITCH | 0001c350 | 第 3 個引數：目的列距（它的低 byte 0xC8 同時被 callee 當填色值） |
| param:fd2_tile_blit_24x24_with_remap_table#2 | 0x18 | 1 | TILE_SIZE | 0004dd64 | 列距減圖塊寬 |
| param:fd2_tile_blit_24x24_with_remap_table#2 | 0x1c8 | 1 | WORK_AREA_PITCH | 00012bf9 | 第 3 個引數：目的列距 |
| param:fd2_tile_blit_24x24_with_tint_offset#2 | 0x18 | 1 | TILE_SIZE | 0004dc43 | 列距減圖塊寬 |
| param:fd2_tile_blit_24x24_with_tint_offset#2 | 0x1c8 | 1 | WORK_AREA_PITCH | 0001cdef | 第 3 個引數：目的列距 |
| param:memmove#2 | 0x18 | 1 | TILE_SIZE | 0002240a | 每列複製一個圖塊寬的 byte 數 |
| param:memmove#2 | 0x138 | 1 | BATTLE_VIEW_WIDTH | 00024d98 | 每次搬移整整一列的長度 |
| param:memset#2 | 0x25680 | 1 | WORK_AREA_SIZE | 000339cc | 第 3 個引數：把整個工作區清成 0 的長度 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001c3d3:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x1C403 的 0xAB0 合寫成 0x75d8，套用後寫成 (WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH) |
| I:0001c5d2:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088：目的位址的基底；src/ 與 0xAB0 合寫成 0x75d8 |
| I:0001cca2:1 | WORK_AREA_VIEW_OFFSET | 第 1 個參數加 0x8088；src/ 與 0x1CCCF 的 0xAB0 合寫成 0x75d8 |
| I:0001ce72:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x1CE97 的 0xAB0 分在兩個敘述，各寫成一個常數 |
| I:0001dbf9:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x1DC23 的 0xAB0 合寫成 0x75d8 |
| I:0001e692:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x1E69B 的 +3 合寫成 0x808b，套用後寫成 (WORK_AREA_VIEW_OFFSET + 3) |
| I:000224c1:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088：工作區起點加上它再加欄位移（0x224C6）；0x224E9 的 0x1C8 在加上列位移之後另外加，src/ 也分開寫 |
| I:00032a80:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x32AA9 的 0xAB0 合寫成 0x75D8 |
| D:0001cb56:1 | WORK_AREA_VIEW_OFFSET | LEA 位移 0x8088：第二個工作區（與工作區同版面）中的視窗左上角；不在候選中，值與意義屬於本物件 |
| D:0001dd7a:1 | WORK_AREA_VIEW_OFFSET | LEA 位移 0x8088：暫存緩衝區（與工作區同版面）中的視窗左上角；不在候選中，值與意義屬於本物件 |
| D:0002256a:1 | WORK_AREA_VIEW_OFFSET | LEA EBX,[EBP+0x8088]：快照中的視窗左上角；src/ 與 0x22594 的 0x1C8 合寫成 0x8250；不在候選中，值與意義屬於本物件 |
| I:0004dc56:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004dce1:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004dd6d:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004ddf2:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004de70:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004def0:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004df62:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:00015c17:1 | - | → rest_battle_btl_aisc：AI 法術計分權重 0x18（法術傷害大於目標 HP 時的分數），是遊戲規則數值；同組的 0x1222B 才是圖塊寬 |
| D:0001f5ea:1 | BATTLE_VIEW_SCREEN_OFFSET | LEA ECX,[EAX+0x504]：320 寬緩衝區中視窗左上角（第 4 列第 4 欄）；base_screen_dimensions 交來，不在候選中 |
| I:000216ec:1 | BATTLE_VIEW_SCREEN_OFFSET | 320 寬畫面緩衝區中視窗左上角的位移 0x504；base_screen_dimensions 交來，不在候選中 |
| I:0004e816:1 | BATTLE_VIEW_SCREEN_OFFSET | ADD ESI,0x504：來源緩衝區中視窗左上角；base_screen_dimensions 交來，不在候選中 |
| I:0004e81c:1 | BATTLE_VIEW_SCREEN_OFFSET | ADD EDI,0x504：目的緩衝區中視窗左上角；base_screen_dimensions 交來，不在候選中 |
| I:0001b273:1 | BATTLE_VIEW_SCREEN_OFFSET | ADD EBX,0x504：320 寬快照緩衝區（0x1B1F7 malloc 0xFA00）中視窗左上角，0x1B27A fd2_blit_rectangle 的目的；原本是 rest_ui_menu_status 的候選，值與意義屬於本物件 |
| I:0004e849:1 | SCREEN_PITCH - BATTLE_VIEW_WIDTH | ADD EDI,8：每列寫完視窗寬後補到畫面列距；base_screen_dimensions 交來，不在候選中 |
| I:0004ebcd:1 | SCREEN_PITCH - BATTLE_VIEW_WIDTH | ADD EDI,8：每列複製視窗寬後補到畫面列距；src/ 的目的指標是 uint32 *，寫成 (SCREEN_PITCH - BATTLE_VIEW_WIDTH) / 4；base_screen_dimensions 交來，不在候選中 |
| I:0004ebb4:1 | BATTLE_VIEW_WIDTH / 4 | MOV ECX,0x4E：REP MOVSD 的次數，視窗寬以 dword 計；不在候選中，值由視窗寬決定 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010536:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00010540:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00010560:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:00010583:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00010588:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001058d:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00010597:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000105b9:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:000105c3:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000106b7:1 | - | → object2_00053a81：與 data_fd2_chapter_current_chapter_id 比較的章節索引 0x18（第 25 章），屬於該全域取值的列舉 |
| I:0001080b:0 | BATTLE_VIEW_PITCH | 第 5 個引數：目的列距；目的 [0x53AFF] 在章節索引 0x17 時是視窗大小的背景緩衝區（0x107D4） |
| I:00011cd8:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00011ce2:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00011cfa:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:00011d04:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00011d12:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00011d17:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00011d1c:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00011d26:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00011f2c:1 | - | → object2_00053a81：與 data_fd2_chapter_current_chapter_id 比較的章節索引 0x18（第 25 章），屬於該全域取值的列舉 |
| I:00011fa4:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00011fa9:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00011fcf:2 | WORK_AREA_PITCH | IMUL：背景矩形的列位移；這三處不用列距參數而寫死工作區列距 |
| I:00012024:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00012029:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001208a:2 | WORK_AREA_PITCH | IMUL：背景矩形的列位移；這三處不用列距參數而寫死工作區列距 |
| I:000120c6:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:000120cb:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:000120d0:0 | BATTLE_VIEW_PITCH | 第 4 個引數：來源列距；來源 [0x53AFF] 在章節索引 0x17 時是視窗大小的背景緩衝區（0x12096） |
| I:000120f1:2 | WORK_AREA_PITCH | IMUL：背景矩形的列位移；這三處不用列距參數而寫死工作區列距 |
| I:0001222b:1 | TILE_SIZE | ADD EDI,0x18：目的指標右移一個圖塊；同組的 0x15C17 另列在個別決定 |
| I:00012787:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00012795:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到視窗原點圖塊左上角 |
| I:0001294b:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00012961:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00012bbf:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到視窗原點 |
| I:00012be2:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00012bf9:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00012ee3:1 | WORK_AREA_VIEW_OFFSET | blit 來源相對工作區基底的位移初值 |
| I:00012f31:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00012f36:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00012f3b:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00012fa8:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00012fb2:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00013044:1 | WORK_AREA_VIEW_OFFSET | blit 來源相對工作區基底的位移初值 |
| I:000130a6:1 | TILE_SIZE | 左移一欄圖塊：合成位移設為一個圖塊寬 |
| I:000130d1:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:000130fa:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:000130ff:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00013104:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:000131be:1 | WORK_AREA_VIEW_OFFSET | blit 來源相對工作區基底的位移初值 |
| I:00013224:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001322e:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00013243:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00013248:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001324d:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:000132b3:1 | TILE_SIZE | 上移一列圖塊：合成列位移設為一個圖塊高 |
| I:000132ce:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001334d:1 | WORK_AREA_VIEW_OFFSET | blit 來源相對工作區基底的位移初值 |
| I:0001339b:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:000133a0:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:000133a5:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00013412:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001341c:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000136f3:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:000136fd:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00013780:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00013785:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001378a:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00013794:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000139de:1 | TILE_SIZE | 寫進圖塊庫標頭的圖塊寬 |
| I:000139e3:1 | TILE_SIZE | 寫進圖塊庫標頭的圖塊高 |
| I:00013a1e:0 | TILE_SIZE | 第 3 個引數：目的列距；目的是每列 24 byte 緊密排列的圖塊庫 |
| I:00014050:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:0001405a:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00014068:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001406d:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00014072:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001407c:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000140a6:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:000140b0:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000140be:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:000140c3:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:000140c8:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:000140d2:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00015933:1 | - | → consts_item_use_effect：道具使用效果代碼 0x18（item_effect 的 use_effect 與它比較），不是圖塊邊長 |
| I:00015941:1 | - | → consts_item_use_effect：道具使用效果代碼 0x18（item_effect 的 use_effect 與它比較），不是圖塊邊長 |
| I:00015c17:1 | - | → rest_battle_btl_aisc：AI 法術計分權重 0x18（法術傷害大於目標 HP 時的分數），是遊戲規則數值；同組的 0x1222B 才是圖塊寬 |
| I:000165e8:2 | TILE_SIZE | IMUL：游標所在的視窗欄換成像素或列內 byte 位移 |
| I:000165f6:2 | TILE_SIZE | IMUL：游標所在的視窗列換成像素 |
| I:00016ba8:2 | TILE_SIZE | IMUL：游標所在的視窗欄換成像素或列內 byte 位移 |
| I:00016bb6:2 | TILE_SIZE | IMUL：游標所在的視窗列換成像素 |
| I:00017315:1 | - | → rest_ui_menu_menucfg：選單精靈組編號基底 0x18 |
| I:00017446:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000174b2:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:000174bc:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000174cf:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:000174d9:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001751e:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001754c:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00017551:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00017556:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00017560:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000175e4:2 | TILE_SIZE | IMUL：游標所在的視窗欄換成像素或列內 byte 位移 |
| I:000175ec:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00017634:1 | WORK_AREA_PITCH | 列指標前進一列 |
| I:00017655:2 | TILE_SIZE | IMUL：游標所在的視窗欄換成像素或列內 byte 位移 |
| I:0001765d:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000176a5:1 | WORK_AREA_PITCH | 列指標前進一列 |
| I:000176e9:2 | TILE_SIZE | IMUL：游標所在的視窗欄換成像素或列內 byte 位移 |
| I:000176f0:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00017766:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00017794:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00017799:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001779e:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:000177a8:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00017912:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001791c:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001792f:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:00017939:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00017951:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00017956:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001795b:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00017965:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000179f4:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00017a47:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00018bdf:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00018be9:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00018c02:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:00018c0c:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00018c1c:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:00018c26:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00018c34:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00018c39:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00018c3e:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00018c48:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00019839:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00019843:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000198b4:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:000198cf:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:000198d4:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:000198d9:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:000198e3:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00019a27:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00019a31:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00019aa7:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00019ac2:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00019ac7:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00019acc:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00019ad6:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00019b74:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00019b7e:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00019cef:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00019d30:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00019d35:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00019d3a:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00019d44:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001a383:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:0001a38d:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001a3a2:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001a3a7:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001a3ac:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001a3b6:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001a45e:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:0001a468:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001a484:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001a489:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001a48e:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001a498:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001a6b5:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001a6bf:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001a6df:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:0001a702:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001a707:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001a70c:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001a716:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001a738:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001a742:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001b237:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001b241:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001b254:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001b259:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001b25e:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001b268:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001b273:1 | BATTLE_VIEW_SCREEN_OFFSET | ADD EBX,0x504：320 寬快照緩衝區（0x1B1F7 malloc 0xFA00）中視窗左上角，0x1B27A fd2_blit_rectangle 的目的；原本是 rest_ui_menu_status 的候選，值與意義屬於本物件 |
| I:0001b31c:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001b326:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001b339:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:0001b351:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001b356:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001b35b:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001b365:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001bdd0:1 | - | → consts_char_id：角色編號 0x18 希爾法（SYLPHA） |
| I:0001c311:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0001c322:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0001c350:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距（它的低 byte 0xC8 同時被 callee 當填色值） |
| I:0001c3d3:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x1C403 的 0xAB0 合寫成 0x75d8，套用後寫成 (WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH) |
| I:0001c425:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001c42a:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001c42f:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001c451:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001c456:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001c45b:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001c465:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001c48c:1 | WORK_AREA_VIEW_OFFSET | 加到 malloc 回傳的快照上：快照與工作區同版面 |
| I:0001c496:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001c49b:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001c4a0:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001c51f:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0001c53e:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0001c5c9:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:0001c5d2:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088：目的位址的基底；src/ 與 0xAB0 合寫成 0x75d8 |
| I:0001c600:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001c617:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001c61c:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001c621:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001c62b:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001c692:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0001caeb:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0001cb11:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001cb16:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001cb1b:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001cb25:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001cb47:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001cb4c:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001cb51:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| D:0001cb56:1 | WORK_AREA_VIEW_OFFSET | LEA 位移 0x8088：第二個工作區（與工作區同版面）中的視窗左上角；不在候選中，值與意義屬於本物件 |
| I:0001cbbd:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001cbc6:1 | WORK_AREA_VIEW_OFFSET | 加到第 1 個參數（與工作區同版面的緩衝區） |
| I:0001cc07:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001cca2:1 | WORK_AREA_VIEW_OFFSET | 第 1 個參數加 0x8088；src/ 與 0x1CCCF 的 0xAB0 合寫成 0x75d8 |
| I:0001cd03:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001cd3c:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0001cd4d:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0001cd65:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001cd6a:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001cd6f:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001cd79:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001cda5:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0001cdef:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001ce72:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x1CE97 的 0xAB0 分在兩個敘述，各寫成一個常數 |
| I:0001ceb9:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001cebe:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001cec3:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001cecc:1 | WORK_AREA_VIEW_OFFSET | 加到 malloc 回傳的快照上：快照與工作區同版面 |
| I:0001d419:1 | - | → new:consts_spell_id：法術編號 0x18 破龍擊（DRAGON_BREAKER）；單位清單沒有法術編號列舉的單位 |
| I:0001dbf9:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x1DC23 的 0xAB0 合寫成 0x75d8 |
| I:0001dc70:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001dc75:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001dc7a:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001dc85:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001dcc2:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001dccd:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001dd52:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0001dd75:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| D:0001dd7a:1 | WORK_AREA_VIEW_OFFSET | LEA 位移 0x8088：暫存緩衝區（與工作區同版面）中的視窗左上角；不在候選中，值與意義屬於本物件 |
| I:0001ddc3:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001ddda:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001dddf:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001dde4:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001ddef:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001de30:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001de47:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001de4c:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001de51:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001de5c:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001de85:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0001df85:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0001df96:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0001dfae:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001dfb3:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001dfb8:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001dfc2:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001dfee:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0001e051:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:0001e059:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到視窗原點 |
| I:0001e0a9:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001e630:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001e63a:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001e65c:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001e666:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001e67c:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:0001e687:2 | WORK_AREA_PITCH | IMUL：列號換成 byte 位移 |
| I:0001e692:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x1E69B 的 +3 合寫成 0x808b，套用後寫成 (WORK_AREA_VIEW_OFFSET + 3) |
| I:0001e6ac:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:0001e6da:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001e6e4:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001e700:0 | WORK_AREA_PITCH | 第 2 個引數：目的列距 |
| I:0001e718:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001e71d:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001e722:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001e72d:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001e772:0 | - | → param_fd2_blit_sheet_sprite_at_offset：UI 精靈表的精靈索引 0x18（HP 條填滿部分的中段） |
| I:0001e9f5:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:0001ea09:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:0001ec58:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:0001ec6a:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:0001f3f1:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0001f3fb:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001f449:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001f454:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001f479:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001f483:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001f499:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0001f49e:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0001f4a3:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0001f4ad:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001f4cf:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001f4d9:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0001f4e8:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0001f4f2:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| D:0001f5ea:1 | BATTLE_VIEW_SCREEN_OFFSET | LEA ECX,[EAX+0x504]：320 寬緩衝區中視窗左上角（第 4 列第 4 欄）；base_screen_dimensions 交來，不在候選中 |
| I:0001f612:1 | BATTLE_VIEW_WIDTH | 欄計數上限，CMP 後接有號 JGE |
| I:0001f69d:1 | BATTLE_VIEW_HEIGHT | 列計數上限，CMP 後接有號 JGE |
| I:0002028a:1 | - | → rest_ui_menu_menufld：游標方塊的調色盤基底色 0x18，是調色盤索引 |
| I:00020f64:1 | - | → consts_item_use_effect：道具使用效果代碼 0x18（item_effect 的 use_effect 與它比較），不是圖塊邊長 |
| I:000215bd:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:000215d2:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:000216d8:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:000216dd:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:000216ec:1 | BATTLE_VIEW_SCREEN_OFFSET | 320 寬畫面緩衝區中視窗左上角的位移 0x504；base_screen_dimensions 交來，不在候選中 |
| I:000216f2:0 | WORK_AREA_PITCH | 第 2 個引數：目的地列距（目的是與工作區同版面的額外工作區） |
| I:000216fb:1 | WORK_AREA_VIEW_OFFSET | 加到堆疊上保存的工作區指標 |
| I:00021748:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0002174d:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00021752:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00021769:1 | WORK_AREA_VIEW_OFFSET | 加到堆疊上保存的工作區指標 |
| I:000218cd:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:000218e0:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:000218ea:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:00021909:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0002190e:1 | WORK_AREA_VIEW_OFFSET | 加到 malloc 回傳的快照上：快照與工作區同版面 |
| I:0002192e:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00021943:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：結束列 |
| I:00021962:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00021967:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0002196c:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00021976:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000219d6:1 | BATTLE_VIEW_WIDTH | CMP 後接有號 JL：圓的右端與視窗寬比較（右緣裁切） |
| I:000219de:1 | BATTLE_VIEW_WIDTH | 右緣越界時右半段寬度 = 視窗寬 − 圓心欄 |
| I:000219f7:2 | WORK_AREA_PITCH | IMUL：列號換成 byte 位移 |
| I:000219fd:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00021c81:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00021cec:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00021d03:1 | WORK_AREA_VIEW_OFFSET | 加到堆疊上保存的工作區指標 |
| I:00021d17:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00021d1c:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00021d21:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00021d2b:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00021ec6:2 | TILE_SIZE | IMUL：游標所在的視窗欄換成像素或列內 byte 位移 |
| I:00021ed4:2 | TILE_SIZE | IMUL：游標所在的視窗列換成像素 |
| I:00021ede:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:00021efd:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00021f02:1 | WORK_AREA_VIEW_OFFSET | 加到 malloc 回傳的快照上：快照與工作區同版面 |
| I:00021f28:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00021f3f:0 | BATTLE_VIEW_HEIGHT | 第 5 個引數：圓形區段的結束列（不含），到視窗最下一列為止 |
| I:00021f54:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00021f59:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00021f5e:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00021f68:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00021fbc:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00021fd3:0 | BATTLE_VIEW_HEIGHT | 第 5 個引數：圓形區段的結束列（不含），到視窗最下一列為止 |
| I:00021fe8:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00021fed:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00021ff2:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00021ffc:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000220cc:1 | BATTLE_VIEW_WIDTH | CMP 後接有號 JL：圓的右端與視窗寬比較（右緣裁切） |
| I:000220d4:1 | BATTLE_VIEW_WIDTH | 右緣越界時右半段寬度 = 視窗寬 − 圓心欄 |
| I:000220ea:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000220f1:2 | WORK_AREA_PITCH | IMUL：起始列換成 byte 位移 |
| I:00022113:1 | WORK_AREA_PITCH | 列指標前進一列 |
| I:0002227e:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0002229f:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:000222a4:1 | WORK_AREA_VIEW_OFFSET | 加到 malloc 回傳的快照上：快照與工作區同版面 |
| I:000222ea:2 | TILE_SIZE | IMUL：游標所在的視窗欄換成像素或列內 byte 位移 |
| I:000222f8:2 | TILE_SIZE | IMUL：游標所在的視窗列換成像素 |
| I:00022362:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00022377:0 | BATTLE_VIEW_HEIGHT | 第 5 個引數：圓形區段的結束列（不含），到視窗最下一列為止 |
| I:000223a2:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到視窗原點 |
| I:000223e4:1 | TILE_SIZE | 逐列複製的列數：一個圖塊高（在視窗第 0 列時 0x223F5 改成 0x12）；每列複製 0x18 byte（0x2240A） |
| I:0002240a:0 | TILE_SIZE | 每列複製一個圖塊寬的 byte 數 |
| I:0002241e:1 | WORK_AREA_PITCH | 列指標前進一列 |
| I:00022498:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:000224c1:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088：工作區起點加上它再加欄位移（0x224C6）；0x224E9 的 0x1C8 在加上列位移之後另外加，src/ 也分開寫 |
| I:000224e9:1 | WORK_AREA_PITCH | 圖塊左上角往下一條像素列 |
| I:000224ee:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00022502:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00022507:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0002250c:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00022516:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| D:0002256a:1 | WORK_AREA_VIEW_OFFSET | LEA EBX,[EBP+0x8088]：快照中的視窗左上角；src/ 與 0x22594 的 0x1C8 合寫成 0x8250；不在候選中，值與意義屬於本物件 |
| I:00022594:1 | WORK_AREA_PITCH | 圖塊左上角往下一條像素列 |
| I:00022599:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:000225c3:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:000225d8:0 | BATTLE_VIEW_HEIGHT | 第 5 個引數：圓形區段的結束列（不含），到視窗最下一列為止 |
| I:000225fe:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00022603:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00022608:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00022612:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:0002267e:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00022693:0 | BATTLE_VIEW_HEIGHT | 第 5 個引數：圓形區段的結束列（不含），到視窗最下一列為止 |
| I:000226a9:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:000226ae:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:000226b3:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:000226bd:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00024310:0 | - | → consts_char_id：角色編號 0x18 希爾法（SYLPHA） |
| I:00024632:2 | TILE_SIZE | IMUL：圓心的視窗欄換成像素 |
| I:0002463e:2 | TILE_SIZE | IMUL：圓心的視窗列換成像素 |
| I:00024649:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:00024668:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:0002466d:1 | WORK_AREA_VIEW_OFFSET | 加到 malloc 回傳的快照上：快照與工作區同版面 |
| I:000246a2:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:000246b7:0 | BATTLE_VIEW_HEIGHT | 第 5 個引數：圓形區段的結束列（不含），到視窗最下一列為止 |
| I:000246cf:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:000246d4:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:000246d9:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:000246e3:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00024b6d:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00024b77:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00024b93:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00024b98:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00024b9d:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00024bb2:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00024d67:1 | BATTLE_VIEW_HEIGHT | 視窗大小背景緩衝區的總列數：0xC0 − N 是底部 N 列的第一列 |
| I:00024d98:0 | BATTLE_VIEW_WIDTH | 每次搬移整整一列的長度 |
| I:00025d42:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:000277b5:1 | - | → new:consts_spell_id：法術編號 0x18 破龍擊（DRAGON_BREAKER）；單位清單沒有法術編號列舉的單位 |
| I:00027f4b:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:00028499:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:000289d3:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:00029063:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0002a2bc:1 | - | → object2_00053a81：與 data_fd2_chapter_current_chapter_id 比較的章節索引 0x18（第 25 章），屬於該全域取值的列舉 |
| I:0002a7db:1 | - | → new:consts_spell_id：法術編號 0x18 破龍擊（DRAGON_BREAKER）；單位清單沒有法術編號列舉的單位 |
| I:0002b569:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0002b70a:1 | - | → new:consts_spell_id：法術編號 0x18 破龍擊（DRAGON_BREAKER）；單位清單沒有法術編號列舉的單位 |
| I:0002bf33:0 | - | → params_dialog_dialog：DATO.DAT 肖像編號 0x18 |
| I:0002cd04:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:0002cd64:0 | WORK_AREA_PITCH | 第 5 個引數：目的列距 |
| I:0002cd6e:1 | WORK_AREA_VIEW_OFFSET | 加到與工作區同版面的緩衝區 [0x53A5D] 上 |
| I:0002cf93:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:0002cfac:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0002cfd7:0 | WORK_AREA_PITCH | 第 4 個引數：輸出區列距 |
| I:0002d01e:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:0002d03e:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它，是肖像目的位址的基底 |
| I:0002d062:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:0002d067:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:0002d06c:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:0002d076:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00031ca9:0 | - | → consts_char_id：角色編號 0x18 希爾法（SYLPHA） |
| I:00031d1b:0 | - | → consts_char_id：角色編號 0x18 希爾法（SYLPHA） |
| I:000329d3:0 | WORK_AREA_SIZE | 配置工作區本身（0x25D42）或與它同大小的快照、備份 |
| I:000329e4:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00032a77:2 | TILE_SIZE | IMUL：視窗內的格欄或格列換成像素 |
| I:00032a80:1 | WORK_AREA_VIEW_OFFSET | ADD 0x8088；src/ 與 0x32AA9 的 0xAB0 合寫成 0x75D8 |
| I:00032aae:0 | WORK_AREA_PITCH | 第 3 個引數：目的列距 |
| I:00032ac2:0 | BATTLE_VIEW_HEIGHT | 第 6 個引數：複製的列數，複製一整個視窗高 |
| I:00032ac7:0 | BATTLE_VIEW_WIDTH | 第 5 個引數：每列複製的 byte 數，複製一整個視窗寬 |
| I:00032acc:0 | WORK_AREA_PITCH | 第 4 個引數：來源列距；來源是工作區或與它同版面的快照 |
| I:00032ad6:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00032af9:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00032b8b:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00032bd7:0 | WORK_AREA_SIZE | 第 3 個引數：工作區與同大小的快照之間整塊複製的長度 |
| I:00032c22:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00032c2c:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:00032ccb:0 | WORK_AREA_PITCH | 第 2 個引數：目的緩衝區列距 |
| I:00032cd5:1 | WORK_AREA_VIEW_OFFSET | 工作區基底加上它得到戰場視窗左上角；之後當繪製目的或 blit 來源 |
| I:000339cc:0 | WORK_AREA_SIZE | 第 3 個引數：把整個工作區清成 0 的長度 |
| I:00034707:0 | - | → param_fd2_cutscene_event_trigger：過場事件編號 0x18 |
| I:00035ffd:1 | - | → rest_field_chevt2：第 30 章事件中角色槽索引的基準 0x18（角色槽 = 0x18 − 階段值），是劇情規則數值 |
| I:0003602f:1 | - | → rest_field_chevt2：第 30 章事件中角色槽索引的基準 0x18（角色槽 = 0x18 − 階段值），是劇情規則數值 |
| I:00036af3:1 | - | → rest_anim_anidec：色盤緩衝區 0x300 byte 以 dword 計的次數 0xC0（REP STOSD／MOVSD 的 ECX），不是視窗高 |
| I:00036b07:1 | - | → rest_anim_anidec：色盤緩衝區 0x300 byte 以 dword 計的次數 0xC0（REP STOSD／MOVSD 的 ECX），不是視窗高 |
| I:00036b2a:1 | - | → rest_anim_anidec：ANI 解碼器 RLE 命令 byte 的 run 標頭遮罩與判斷值 0xC0，是檔案格式常數，不是視窗高 |
| I:00036b2d:1 | - | → rest_anim_anidec：ANI 解碼器 RLE 命令 byte 的 run 標頭遮罩與判斷值 0xC0，是檔案格式常數，不是視窗高 |
| I:00036bec:1 | - | → rest_anim_anidec：ANI 解碼器 RLE 命令 byte 的 run 標頭遮罩與判斷值 0xC0，是檔案格式常數，不是視窗高 |
| I:00036bef:1 | - | → rest_anim_anidec：ANI 解碼器 RLE 命令 byte 的 run 標頭遮罩與判斷值 0xC0，是檔案格式常數，不是視窗高 |
| I:0004dc43:1 | TILE_SIZE | 列距減圖塊寬 |
| I:0004dc54:1 | TILE_SIZE | 列計數初值：圖塊高 |
| I:0004dc56:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004dcd8:1 | TILE_SIZE | 列距減圖塊寬 |
| I:0004dcdf:1 | TILE_SIZE | 列計數初值：圖塊高 |
| I:0004dce1:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004dd64:1 | TILE_SIZE | 列距減圖塊寬 |
| I:0004dd6b:1 | TILE_SIZE | 列計數初值：圖塊高 |
| I:0004dd6d:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004dde6:1 | TILE_SIZE | 列距減圖塊寬 |
| I:0004ddf0:1 | TILE_SIZE | 列計數初值：圖塊高 |
| I:0004ddf2:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004de65:1 | TILE_SIZE | 列距減圖塊寬 |
| I:0004de6c:1 | - | → rest_gfx_blittile：灰階色帶在色盤中的起始索引 0x18，是調色盤索引 |
| I:0004de6e:1 | TILE_SIZE | 列計數初值：圖塊高 |
| I:0004de70:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004dee9:1 | TILE_SIZE | 列距減圖塊寬、列計數初值 |
| I:0004deee:1 | TILE_SIZE | 列距減圖塊寬、列計數初值 |
| I:0004def0:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004df5b:1 | TILE_SIZE | 列距減圖塊寬、列計數初值 |
| I:0004df60:1 | TILE_SIZE | 列距減圖塊寬、列計數初值 |
| I:0004df62:1 | TILE_SIZE | BH 每列剩餘欄數的初值：圖塊寬 |
| I:0004e816:1 | BATTLE_VIEW_SCREEN_OFFSET | ADD ESI,0x504：來源緩衝區中視窗左上角；base_screen_dimensions 交來，不在候選中 |
| I:0004e81c:1 | BATTLE_VIEW_SCREEN_OFFSET | ADD EDI,0x504：目的緩衝區中視窗左上角；base_screen_dimensions 交來，不在候選中 |
| I:0004e830:1 | BATTLE_VIEW_HEIGHT | AH 列計數的初值：處理一整個視窗高 |
| I:0004e835:1 | BATTLE_VIEW_WIDTH | CX 欄計數的初值：每列處理一整個視窗寬 |
| I:0004e849:1 | SCREEN_PITCH - BATTLE_VIEW_WIDTH | ADD EDI,8：每列寫完視窗寬後補到畫面列距；base_screen_dimensions 交來，不在候選中 |
| I:0004e91e:1 | - | → rest_gfx_blitspr：對話像素串流格式中直接像素值的上限 0xC0（CMP AL,0xC0 後接無號 JA），是資料格式常數 |
| I:0004eba4:1 | BATTLE_VIEW_HEIGHT | BP 列計數的初值：處理一整個視窗高 |
| I:0004ebb4:1 | BATTLE_VIEW_WIDTH / 4 | MOV ECX,0x4E：REP MOVSD 的次數，視窗寬以 dword 計；不在候選中，值由視窗寬決定 |
| I:0004ebcd:1 | SCREEN_PITCH - BATTLE_VIEW_WIDTH | ADD EDI,8：每列複製視窗寬後補到畫面列距；src/ 的目的指標是 uint32 *，寫成 (SCREEN_PITCH - BATTLE_VIEW_WIDTH) / 4；base_screen_dimensions 交來，不在候選中 |
