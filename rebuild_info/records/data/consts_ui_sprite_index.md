# consts_ui_sprite_index
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位為四張精靈表的精靈索引命名。候選 161 筆都是 `named_const`，全部由其他單位退回或由編排者指派（object2_00053a81、object2_00053f42、param_fd2_blit_indexed_sprite_rle、param_fd2_blit_sheet_sprite_at_offset、param_fd2_render_decimal_number_to_buffer、params_anim_anicombt、params_gfx_blitspr、params_gfx_rndscene、params_gfx_rndstat、rest_anim_aniui、rest_battle_btl_turn、rest_gfx_rndstat、rest_input_input）。另外認領同批未 commit 的 rest_life_main、rest_ui_menu_shop 交來的 4 筆（見「## 後續事項」）。

精靈表的版面除了讀 asm，也以 `fd2_game_files/FDOTHER.DAT` 解出每張精靈的寬高（LMI1 表頭之後 +6 起的位移表，每項指向 `[寬 u16][高 u16]` 加 RLE 串流；解碼用 `tools/decoders/rle_decoder.py` 的 `rle_decode_sized`），並用 FDOTHER.DAT[0] 基本色盤上色看圖。以下寫到的「顏色」都是基本色盤下的顏色；精靈表本身的像素值是 palette 索引（數字組的主色：0x1F 組是 0xA9、0x2A 組是 0x10、0x77 組是 0x91），執行時色盤若不同顏色也會不同（推論：UI 畫面用的是基本色盤，未以實跑驗證）。

### 1. UI 精靈表 `enum ui_sprite`（gfx.h，FDOTHER.DAT[5]，`data_fd2_ui_anim_sprite_sheet_ptr`）

每一處的精靈表引數都是 `PUSH dword ptr [0x53A81]` 或以 [0x53A81] 查位移表（見各組依據）。

- **對話框外框（1～0x11）**：`fd2_assemble_dialog_frame_layered`（0x168B6）以參數 4、5 為內部的寬高（16 像素一格）。EBP 是左上角；1 畫在 EBP（3×3 左上角）、2 在 EBP+3+寬×16（右上角）、3 在 EBP+3×pitch+高×16×pitch（左下角）、4 在右下角（0x16906-0x16976）。5 畫在 EBP+3（上邊第一格）、6 在 EBP+0x13+(寬−2)×16（上邊最後一格）、7 與 8 是下邊的第一格與最後一格（0x1697E-0x169ED）；0xE 在 EBP+3×pitch（左邊第一格）、0xF 在右邊第一格、0x10、0x11 是左右邊最後一格（0x169F5-0x16A52）；9、0xC 是上、下邊中間的格（迴圈 0x16A65-0x16AA7，寬−2 次），0xA、0xB 是左、右邊中間的格（0x16AB4-0x16AFC，高−2 次），0xD 鋪滿內部（0x16B02-0x16B39）。精靈寬高相符：1～4 是 3×3、5～9 與 0xC 是 16×3、0xA、0xB、0xE～0x11 是 3×16、0xD 是 16×16。所以 5～8、0xE～0x11 是四條邊的第一格與最後一格，不是第 1 階段說的「內側角」「次要角」。命名 `UI_SPRITE_FRAME_*`。
- **提示箭頭 0x12、0x13**：`fd2_wait_for_input_dialog_with_blink` 0x16C6D 以 ESI = 0x12 起，每 3 次步進 0x16D29 加 1，0x16D2A `CMP ESI,0x14` 到 0x14 就 0x16D2F 改回 0x12，0x16D34 推入當精靈索引；兩格交替（14×10）。0x14 寫成 `UI_SPRITE_PROMPT_ARROW + UI_PROMPT_ARROW_FRAME_COUNT`。按鍵後 0x16DB2 以 0xD（16×16 的外框內部底色）蓋掉箭頭，是 `UI_SPRITE_FRAME_FILL`。
- **橫條 0x17～0x1E**：`fd2_render_horizontal_bar_segments`（0x17D6F）以呼叫者給的基底畫左端（0x17D8F）、基底+1 畫中段（0x17DAA-0x17DAF）、基底+2 畫右端（0x17DC8-0x17DCC）；空條每欄畫 0x1D（0x17DE0）、最後畫 0x1E（0x17DF4）。HP 條基底 0x17（0x18007、0x18CCE），MP 條基底 0x1A（0x18022、0x18CED）。`fd2_render_combat_hp_bar_segments`（0x1E739）直接用 0x17、0x18、0x19 與 0x1D、0x1E（0x1E759-0x1E7DF）。命名 `UI_SPRITE_HP_BAR_START`、`_MIDDLE`、`_END`、`UI_SPRITE_MP_BAR_START`、`UI_SPRITE_BAR_EMPTY`、`UI_SPRITE_BAR_EMPTY_END`。
- **數字組**：`fd2_render_decimal_number_to_buffer`（0x187D6）把第 4 個參數加到 ASCII 數字再減 0x30（0x18862-0x18866）當精靈索引（0x18879）；3 位數且大於 999 時畫 第 4 個參數 + 10（0x1880F-0x18822）；2 位數且大於 99 時畫固定的 0x5D（0x18838、0x18817）。精靈表中三組各 11 張：0x1F～0x28 是白色 '0'～'9'、0x29 是白色「???」；0x2A～0x33 是綠色數字、0x34 是綠色「???」；0x77～0x80 是黃色數字、0x81 是黃色「???」；0x5D 是綠色「??」（12×8）。命名 `UI_SPRITE_DIGITS_WHITE`、`UI_SPRITE_DIGITS_GREEN`、`UI_SPRITE_DIGITS_YELLOW`、`UI_SPRITE_TWO_DIGIT_OVERFLOW`，+10 是 `UI_DIGIT_SET_OVERFLOW`。
- **0x29**：`fd2_render_inventory_item_grid` 0x186AF 與 `fd2_render_shop_item_grid` 0x2DE5B 在道具沒有主數值時畫它。它就是白色數字組的「???」，命名 `UI_SPRITE_VALUE_UNKNOWN`（註解寫明它也是 `UI_SPRITE_DIGITS_WHITE + UI_DIGIT_SET_OVERFLOW`）。
- **隊伍旗 0x35、0x36**：0x18244 `MOV ESI,0x35`，0x18249 讀 runtime_char +6（`team`）為 0（`TEAM_ENEMY`）時 0x18251 改成 0x36。命名 `UI_SPRITE_TEAM_FLAG_ALLY`、`UI_SPRITE_TEAM_FLAG_ENEMY`。
- **異常狀態圖示 0x37～0x39**：0x1827F 讀 runtime_char +0x25+ESI（`status_turns[STATUS_POISON + i]`，ESI 0～2，0x18276 `CMP ESI,0x3`），不為 0 時 0x18288 畫 0x37+ESI。命名 `UI_SPRITE_STATUS_ICON_FIRST`。
- **道具框 0x3B～0x3F**：類型小於 0x15 是 0x3B（0x18753、0x2DF59）、小於 0x20 是 0x3C（0x184F9、0x2DC9D）、其他 0x3D（0x18500、0x2DCA4）；`fd2_render_inventory_item_grid` 在格子旗標 0x40（已裝備）時 0x1850C 加 3，得 0x3E、0x3F。命名 `UI_SPRITE_ITEM_BOX_WEAPON`、`_ARMOR`、`_OTHER`、`_WEAPON_EQUIPPED`、`_ARMOR_EQUIPPED`，加 3 是 `UI_ITEM_BOX_EQUIPPED_OFFSET`（= `UI_SPRITE_ITEM_BOX_WEAPON_EQUIPPED - UI_SPRITE_ITEM_BOX_WEAPON`）。0x18505 的加 3 不看類型：類型 ≥ 0x20 的格子若有旗標 0x40 會畫 0x40（攻擊力圖示，21×8，不是框）。推論：只有武器與防具會被裝備，這種情形不會發生；未驗證。
- **數值圖示 0x40～0x43**：類型 < 0x15 畫 0x40 並顯示 +1 的 int16（攻擊力，0x185C8、0x2DD6A），< 0x20 畫 0x41（防禦力，0x18602、0x2DDA4），類型 0x20 且 +0xD 為 5（HP 回復）畫 0x42（0x1862D、0x2DDCF），為 0xB（MP 回復）畫 0x43（0x1865E、0x2DE00）。命名 `UI_SPRITE_ICON_AP`、`_DP`、`_HP`、`_MP`。
- **死亡動畫 0x44～0x4F**：`fd2_play_death_animation_and_mark_dead` 0x1DDB6、0x1DE23 `LEA EBX,[EDI+0x44]`，EDI 是畫格 0～11，以 [0x53A81] 的位移表取精靈（0x1DDBF、0x1DE2C）。命名 `UI_SPRITE_DEATH_ANIM_FIRST`。
- **回合旗幟 0x50～0x52**：`fd2_render_phase_banner_frame`（0x1F42D）把第 2 個參數的精靈畫在左邊（x = 0x55 − 位移，0x1F439-0x1F461），固定的 0x51 畫在右邊（x = 位移 + 0xA5，0x1F46B-0x1F48F）；滑入、滑出同樣以參數加 0x51（0x1F274-0x1F2AE）。呼叫者 `fd2_run_full_turn_cycle` 在敵方回合前傳 0x52（0x1A525、0x1A539）、我方回合傳 0x50（0x1A5CF、0x1A5E6）。命名 `UI_SPRITE_PHASE_BANNER_PLAYER`、`UI_SPRITE_PHASE_BANNER_ENEMY`、`UI_SPRITE_PHASE_BANNER_RIGHT`。同函式 0x1F43D、0x1F46D 的 0x52 是 y 座標，與敵方旗幟只是同值，不是本單位的候選。
- **回合數動畫 0x53～0x5B**：0x1A63D／0x104BE `LEA EAX,[ESI/EBX+0x53]` 畫第 0～8 格（0x1A638／0x104B9 `CMP ...,0x9`），之後的放大動畫固定畫最後一格 0x5B（0x1A6AD、0x1052E）。命名 `UI_SPRITE_TURN_BANNER_FIRST`、`UI_SPRITE_TURN_BANNER_LAST`。
- **0x5C**：`fd2_draw_spell_selection_list` 0x1CF52 在每個法術的 MP 消耗數字（0x1CF89，綠色 2 位數）左邊畫的 20×8 圖示，命名 `UI_SPRITE_SPELL_LIST_MP`。
- **飄浮數字 0x5E、0x69**：`fd2_show_damage_number` 的第 2 個參數。0x1E1BD-0x1E1C7 把它加上 sprintf 出的每位 ASCII 數字再減 0x30，存進 0x53C6C 的佇列；`fd2_animate_spell_projectile_paths` 0x1E03F-0x1E049 以 [0x53A81] 的位移表取精靈，0x1E0B0 交給 `fd2_blit_sprite_with_decoded_pixels`（0x4E85B）畫。它在 0x4E87B 逐像素呼叫 `fd2_decode_dialog_pixel_byte`（0x4E916），像素為 0 時不畫（0x4E880-0x4E884）。所以這兩組精靈不是其他精靈的 RLE 格式，而是「大於 0xC0 的 byte 為後一 byte 的重複次數」的像素串（用 `tools/decoders/rle_decoder.py` 的 `dialog_pixel_decode` 解出）。兩組各 11 張 6×7（0x6C 是 5×7）：'0'～'9' 之後一張「?」（0x68、0x73），字形相同，只有顏色不同——0x5E 組是 palette 0xC8、0xCA（基本色盤下是白色帶淡藍陰影，與白色數字組的 0xA9、0xAD 相近），0x69 組是 0x11、0x13（綠色，與綠色數字組的 0x10、0x12 相近），外框都是 0xFE（黑）。用途不能拿來命名：0x5E 組除了傷害（道具的攻擊效果、攻擊法術、全畫面閃光法術、目標法術兩型、異常狀態附加的傷害、地震），`fd2_apply_item_stat_modifier_with_anim` 在 0x210D8 `ADD word ptr [EAX],DX` 把道具的永久能力提升加到能力值之後，0x210DF `PUSH 0x5e`、0x210E5 呼叫 `fd2_show_damage_number`，也用它畫提升量（src/spell/spelleff.c 第 185 行，`USE_EFFECT_RAISE_AP`／`_DP`／`_DX`／`_HP_MAX`／`_MP_MAX`／`_MOVE_RANGE`）；0x69 組用於回復（MP 回復道具、解除異常狀態的回復、群體回復、回復法術）與暫時增益（AP、DP、DX 提升法術）。所以依字形與顏色命名 `UI_SPRITE_FLOAT_DIGITS_WHITE`（0x5E）、`UI_SPRITE_FLOAT_DIGITS_GREEN`（0x69），比照 param_fd2_blit_24x24_at_window_relative_pos 的 `enum cursor_sprite`（名稱描述精靈畫出的樣子，不是它在某個用途中的角色）與本 enum 三組數字的 `_WHITE`／`_GREEN`／`_YELLOW`。
- **正負號 0x83、0x84**：`fd2_render_signed_modifier_with_icon` 0x1AEBC 預設 0x83，值為負時 0x1AECC 改 0x84，0x1AEE3 起以位移表取精靈。精靈是「+」與「−」。命名 `UI_SPRITE_SIGN_PLUS`、`UI_SPRITE_SIGN_MINUS`。
- **部隊總覽 0x85～0x88**：`fd2_render_party_status_overview_content` 依序把 0x85 畫在 (0x6D,0x13)、0x86 在 (0x4B,0x25)、0x87 在 (0x4B,0x9B)、0x88 在 (0x81,0xAC)（0x1B432-0x1B491）。依寬高：0x85（102×17）蓋住章號 (0x8F,0x18) 與回合數 (0xBC,0x18)；0x86（170×117）蓋住勝利與敗北條件文字（y 0x3D、0x74）；0x87（170×16）蓋住三隊存活數（y 0x9F）；0x88（63×15）蓋住金錢（(0x8C,0xB0)）。所以它們依序是章與回合的標題列、條件面板、存活數列、金錢欄（由位置與大小推得，未看圖確認文字內容）。命名 `UI_SPRITE_OVERVIEW_CHAPTER_TURN`、`UI_SPRITE_OVERVIEW_CONDITIONS`、`UI_SPRITE_OVERVIEW_TEAM_COUNTS`、`UI_SPRITE_OVERVIEW_GOLD`。
- **0x89**：`fd2_run_recruitment_or_branch_screen` 0x3199F 把它（86×86）畫在招募畫面面板緩衝區 +0x8C5，即第 7 列第 5 欄，狀態畫面左上面板（肖像框）的位置；命名 `UI_SPRITE_RECRUIT_LEFT_PANEL`。

### 2. 角色資源精靈表 `enum portrait_sheet_sprite`（gfx.h，FDOTHER.DAT[6]，`data_fd2_resource_portrait_sheet_ptr`）

- 0x27～0x30：`fd2_animate_combat_speech_bubbles` 0x1EB64 `LEA ESI,[EBX+0x27]`，EBX 0～9（0x1EB5B `CMP EBX,0xA`），畫在戰鬥者的 `combat_bubble_pos`，精靈表是 [0x53AD1]（0x1EB7E）。這 10 格的寬高由 43×9 長到 82×16，最後一格 0x30 就是 `fd2_render_combat_combatant_panels` 在同一位置畫的戰鬥面板底框（0x1E64D、0x1E6CA，精靈表 [0x53AD1]）。所以這段動畫是戰鬥面板展開的過程。命名 `PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST`（0x27）、`PORTRAIT_SHEET_COMBAT_PANEL`（0x30）。
- 0x4A、0x4B：`fd2_animate_spell_full_screen_flash` 0x1CAD3、0x1CAFA 推給 `fd2_composite_chars_with_spell_effect_overlay` 的第 4 個參數（在每個目標上合成的 24×24 精靈），兩張分別合成到兩個緩衝區再交替顯示。命名 `PORTRAIT_SHEET_SPELL_FLASH_A`、`PORTRAIT_SHEET_SPELL_FLASH_B`。
- 沿用 spell.h `enum warp_portal_open_anim` 的寫法：同一張表的其他索引由各自的子系統命名，本 enum 只放本單位的四個值。

### 3. 選單畫面圖集 `enum menu_screen_sprite`（ui_menu.h，`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` [0x54147]）

這張圖集依畫面載入不同的 FDOTHER.DAT 項目，解出的幾個項目在下列索引的寬高都相同（0：320×200 背景；3～0xA：24×20；0xB～0xE：8×9；0xF：6×8；0x11：8×9），程式也不分載入的是哪一項就用同一組索引（object2_00053f42 的設計第 6 項）。

- 0：全畫面背景（0x2E3AC、0x2E5B0）。同一張圖集在 `fd2_run_chapter_intro_menu_typeB`／`typeC` 的同一用法（0x2FCC6、0x2FEAE、0x30770、0x30924）在第 1 階段歸為 `plain_value`、src/ 是字面 0；本單位的兩筆也保留字面 0，與它們一致。
- 3：角落精靈。`fd2_render_chapter_intro_dialog_panels` 0x2DA4D-0x2DA58 以 游標×2 + 3 + 畫格/2 取精靈；`fd2_wait_input_with_chapter_dialog_blink` 0x2D8F2 `LEA EDX,[ESI+ESI+3]`，ESI 等於游標時 0x2D8FE 加 1；`fd2_animate_chapter_intro_dialog_wings` 0x2D746 同樣是 i×2+3。角落 i 是 3+2i（未選）與 4+2i（選中）。命名 `MENU_SCREEN_SPRITE_CORNER_FIRST`。
- 0xB、0xD：`fd2_render_chapter_intro_dialog_panels` 在捲動位置不為 0 時以 0xB + 畫格/2 畫在 0xA972A（第 120 列第 298 欄，0x2DAC5、0x2DB5A，0x2DAE8），在 捲動位置 + 可見格數 < 項目數 時以 0xD + 畫格/2 畫在 0xAE36A（第 181 列第 298 欄，0x2DB13、0x2DBA8，0x2DB26）；不能捲動時兩處都改畫位移表 +0x4A 的精靈（索引 0x11，0x2DADF、0x2DB3D、0x2DB74、0x2DBC2）。所以 0xB／0xC 是上方的「上面還有」箭頭、0xD／0xE 是下方的「下面還有」箭頭，不是第 1 階段說的左右箭頭。命名 `MENU_SCREEN_SPRITE_SCROLL_UP`、`MENU_SCREEN_SPRITE_SCROLL_DOWN`，0x11 一併定義為 `MENU_SCREEN_SPRITE_SCROLL_NONE`（它的使用處是位移表的位移 +0x4A，不是本單位的候選，src/ 不改）。
- 0xF：價格左邊的金幣圖示（`fd2_render_shop_item_grid` 0x2DE89、`fd2_render_promote_members_grid` 0x30B1F，精靈表 0x2DE8B、0x30B21 `PUSH [0x54147]`）。命名 `MENU_SCREEN_SPRITE_GOLD`。它與 UI 精靈表的 0xF（0x16A07，外框右邊第一格）是不同表的不同精靈。
- 0x17：`fd2_animate_shop_transaction_feedback` 武器店、道具店、教會、神秘商店四個分支的交易動畫都從 0x17 起（0x2F4DE、0x2F51F、0x2F577、0x2F60F）。命名 `MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST`。

### 4. 標題主選單精靈表 `enum title_menu_sprite`（gfx.h，FDOTHER.DAT[7]，`FDOTHER_TITLE_MENU_SPRITES`）

`fd2_title_attract_and_main_menu` 0x1FD3D 以 0 畫全畫面面板（保留字面 0，理由同上）。`fd2_render_title_menu_options`（0x1FF79）第 i 個選項預設畫 2i+1，第 2 個參數等於 i 時改畫 2i+2（0x1FF83/0x1FF8F、0x1FFB2/0x1FFBE、0x1FFE1/0x1FFED），三列在 0xACD81、0xAD8C1、0xAE401。精靈 1～6 的寬高是兩兩一組（61×7、62×7、62×8）。選項 i 是主選單的第 i 個選項：選單迴圈回傳選中的索引，`fd2_main_menu_dispatcher` 0x25ECD 為 0 時開新遊戲（0x25ED6 章號清 0）、0x25F3F 為 1 時載入 FDOTHER.DAT 0xD 進存檔選擇畫面、其他是讀戰場存檔（rest_life_main 設計第 3 項）。命名 `TITLE_MENU_SPRITE_NEW_GAME`、`_NEW_GAME_SELECTED`、`TITLE_MENU_SPRITE_LOAD_SLOT`、`_LOAD_SLOT_SELECTED`、`TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE`、`_LOAD_BATTLE_SAVE_SELECTED`。

### 5. 版面位移 `enum ui_sprite_layout`（gfx.h）

`UI_DIGIT_SET_OVERFLOW = 10`（0x18813）、`UI_ITEM_BOX_EQUIPPED_OFFSET`（0x1850C）、`UI_PROMPT_ARROW_FRAME_COUNT = 2`（0x16D2A）。它們是精靈之間的距離或格數，不是精靈索引，所以不放進 `enum ui_sprite`。

## 型別、長度、邊界與依據

- 四個 enum 的值域是 0～0x89。所有使用處都是指派、加法、相等比較、傳參與回傳，沒有有號大小比較：0x16D2A `CMP ESI,0x14`／`JNZ`、0x1FF88 等 `CMP`／`JNZ`、0x18249／0x1824F `TEST`／`JNZ`。常數與 `int` 相加的地方不涉及有號的比較或除法：`(uint32)(step + UI_SPRITE_TURN_BANNER_FIRST)` 的和轉成 uint32，`fd2_animate_shop_transaction_feedback` 的 `frame + MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST` 直接傳給 `fd2_blit_indexed_sprite_rle` 的 uint32 參數；`fd2_render_chapter_intro_dialog_panels` 的 `data_fd2_chapter_intro_dialog_anim_frame_idx / 2 + MENU_SCREEN_SPRITE_SCROLL_UP` 的除法在加上常數之前，在 int32 的全域上做（0x2DAB7-0x2DAC5）。
- 不在任何參數、回傳或欄位上註明 `/* enum X */`：這些索引經通用的繪製函式（`fd2_blit_sheet_sprite_at_offset` 等）傳給不同的精靈表，參數不屬於單一 enum；`fd2_render_decimal_number_to_buffer` 的第 4 個參數、`fd2_show_damage_number` 的第 2 個參數雖然只收一張表的值，但都是 `uint32`，只在 src/ 用常數，不改 Ghidra 的參數型別。所以不涉及既有 enum 的大小。
- 本單位沒有全域，也沒有 struct。

## 後續事項

followups.tsv 沒有內容。其他紀錄「## 交出的事項」中交給本單位的各項：

1. object2_00053a81（UI 精靈表、角色資源精靈表的索引 47 筆，0x1DDB6、0x1DE23、0x1EB64、0x184F9-0x18753、0x2DA55 等）：成立，全部認領，見「## 決定」與「## 個別決定」。它提到的 `data_fd2_menu_dialog_box_sprite_sheet_ptr`（0x53A89）的索引不在本單位的候選中。
2. object2_00053f42（選單畫面圖集 9 筆：0x2DAC5、0x2DB5A、0x2DB13、0x2DBA8、0x2F4DE、0x2F51F、0x2F577、0x2F60F、0x30B1F；與不能捲動時的 0x11，0x2DADF 等）：成立，認領 9 筆；0xB／0xD 依 asm 改判為上下箭頭（設計第 3 節）；0x11 定義成 `MENU_SCREEN_SPRITE_SCROLL_NONE`，它的使用處是位移表位移 +0x4A，交逐函式改寫（「## 交出的事項」）。
3. param_fd2_blit_indexed_sprite_rle（18 筆，0x186AF、0x2DE5B、0x18838、0x1B432-0x1B491、0x3199F、0x2F51F、0x2E3AC、0x2E5B0、0x1FD3D、0x1FF83-0x1FFED）：成立，全部認領；三處背景 0 保留字面（設計第 3、4 節）。它提醒的 0x186A4、0x18598 `ADD ...,0x5d` 是數字的 x 位移、不是精靈索引：讀 0x18598-0x1859B、0x186A0-0x186A7 確認是位址運算，不納入。
4. param_fd2_blit_sheet_sprite_at_offset（UI 精靈表 42 筆與選單圖集金幣 2 筆）：成立，全部認領；0x16C6D、0x16D2A 一併處理（`UI_SPRITE_PROMPT_ARROW`、`UI_SPRITE_PROMPT_ARROW + UI_PROMPT_ARROW_FRAME_COUNT`）。它問的 0x3D + 3 = 0x40：0x18505 `TEST byte ptr [ESP+0x10],0x40` 不看類型，類型 ≥ 0x20 而有旗標 0x40 時確實會畫 0x40（設計第 1 節道具框一項）。
5. param_fd2_render_decimal_number_to_buffer（43 筆，0x2A、0x1F、0x77 與 0x18813 的 +10）：成立，全部認領。它要求一併改的 src/ 註解與參數名 `color`／`dx_color`（0x18767、0x18776、0x1AF02、0x30B54、0x180FD-0x18178）屬於函式標頭或區域變數，本單位只換常數，交逐函式改寫（「## 交出的事項」）。
6. params_anim_anicombt（0x5E 9 筆、0x69 7 筆、0x50、0x52 各 2 筆，並請一併核對 0x51）：成立，全部認領；0x51 是右半邊的固定精靈（0x1F299、0x1F37B、0x1F46B，三筆都在候選中）；0x1F43D、0x1F46D 的 0x52 是 y 座標，不合併（設計第 1 節）。
7. params_gfx_blitspr（0x5B 2 筆、0x51 3 筆、0x30 2 筆）：成立，全部認領。
8. params_gfx_rndscene（0x1CAD3、0x1CAFA 的 0x4A、0x4B）：成立，認領為 `PORTRAIT_SHEET_SPELL_FLASH_A`／`_B`。
9. params_gfx_rndstat（0x17、0x1A 4 筆）：成立，認領。
10. rest_anim_aniui（D:0002d746:1 的 3）：成立，認領為 `MENU_SCREEN_SPRITE_CORNER_FIRST`。
11. rest_battle_btl_turn（D:0001a63d:1 的 0x53）：成立，認領為 `UI_SPRITE_TURN_BANNER_FIRST`。
12. rest_gfx_rndstat（D:00018288:1、I:0001850c:1、I:0001aebc:1、I:0001aecc:1）：成立，認領。
13. rest_input_input（I:00016c6d:1、I:00016d2a:1、D:0002d8f2:1）：成立，認領。
14. rest_life_main（同批，未 commit；D:000104be:1 的 0x53，以及同函式 0x1052E 的 0x5B）：成立。0x104BE `LEA EAX,[EBX+0x53]` 與 `fd2_run_full_turn_cycle` 0x1A63D 是同一段回合數動畫，認領為 `UI_SPRITE_TURN_BANNER_FIRST`（D:000104be:1 不在本單位候選中，寫在「## 個別決定」）；0x1052E 已在候選中（`UI_SPRITE_TURN_BANNER_LAST`）。依據：000104be, 000104d0, 0001052e, 00010546。
15. rest_ui_menu_shop（同批，未 commit；I:0002efa3:1、I:0002efab:1、I:0002efb1:1）：成立。`fd2_pick_stat_compare_color` 的三個回傳值由唯一呼叫者當 `fd2_render_decimal_number_to_buffer` 的第 4 個參數，是三組數字的基底；相等回 0x1F（0x2EFA3）、有號小於回 0x2A（0x2EFAB）、有號大於回 0x77（0x2EFB1）。認領為 `UI_SPRITE_DIGITS_WHITE`、`UI_SPRITE_DIGITS_GREEN`、`UI_SPRITE_DIGITS_YELLOW`（寫在「## 個別決定」）。它請一併改的 shop.c 標頭註解交逐函式改寫。

## 重大翻案

1. 數字溢位時畫的不是「MAX」與「99+」：解出 FDOTHER.DAT[5] 的精靈，3 位數超過 999 時畫的（數字組基底 +10：0x29、0x34、0x81）與 2 位數超過 99 時畫的 0x5D 都是問號「???」「??」（src/gfx/rndstat.c `fd2_render_decimal_number_to_buffer` 標頭的說法不對）。依據：00018813, 00018838。
2. 三組數字的顏色不是註解寫的「0x2A 白、0x77 紅、0x1F 紅」（rndstat.c）或「0x1F 紅、0x2A 白、0x77 橘」（shop.c）：在基本色盤下 0x1F 組是白色、0x2A 組是綠色、0x77 組是黃色。依據：00018862, 00018879。
3. 對話框外框精靈 5～8 與 0xE～0x11 是四條邊的第一格與最後一格（16×3、3×16），不是第 1 階段說的「內側角」「次要角」。依據：0001697e-000169ed, 000169f5-00016a52。
4. 章節開場選單的捲動箭頭 0xB、0xD 是畫在上方與下方的「上面還有」「下面還有」箭頭，不是左右（上一頁、下一頁）箭頭。依據：0002dae8, 0002db26。
5. 部隊總覽畫面的 0x85～0x88 依位置與大小是「章與回合」標題列、勝敗條件面板、三隊存活數列與金錢欄，不是 rndstat.c 註解寫的「章標籤、回合標籤、金錢標籤、名冊標籤」。依據：0001b432-0001b491。
6. `fd2_animate_combat_speech_bubbles` 播的不是對話氣泡：10 格精靈逐漸長大，最後一格就是戰鬥面板底框 0x30，這段是戰鬥面板展開的動畫。依據：0001eb64, 0001e64d。

## 交出的事項

- 給逐函式改寫（第 36 張）：下列標頭註解與名稱和本設計矛盾，改寫該函式時更正（本單位只換常數，不動函式標頭，以免與 Ghidra plate 不一致）——src/gfx/rndstat.c `fd2_render_decimal_number_to_buffer` 標頭的「MAX」「99+」與顏色（0x18813、0x18838）、`fd2_render_number_white_when_full` 標頭的「red」與區域變數 `color`（0x18767、0x18776）、`fd2_render_full_char_stat_panel` 標頭的顏色與區域變數 `color`、`dx_color`（0x180FD-0x18178）、`fd2_render_party_status_overview_content` 標頭的四個標籤說明（0x1B432-0x1B491）、`fd2_render_title_menu_options` 標頭的「chapter-overview status tabs」（它是標題主選單的三個選項，0x1FF79）；src/ui_menu/shop.c `fd2_pick_stat_compare_color` 標頭的顏色（0x2EF9D-0x2EFB1）；src/gfx/rndmenu.c 第 731 行「orange (colour 0x77)」（0x30B54）；src/anim/anicombt.c `fd2_show_damage_number` 標頭把 0x5E／0x69 寫成字元 '^'／'i' 與紅綠色（實際是白色與綠色兩組飄浮數字，且 0x5E 組也用於道具的永久能力提升 0x210DF；0x1E0DB、0x1E1BD）、`fd2_animate_combat_speech_bubbles` 標頭的「speech-bubble」（0x1EB64）。
- 給逐函式改寫（第 36 張）：以位移表位移直接取精靈的地方可改用本設計的常數（`sheet + 6 + 索引 × 4`），它們是其他單位的 `array_elem`／`field_offset` 紀錄，本單位不改——UI 精靈表 +0x56（索引 0x14，狀態畫面右上面板，0x17F31 等與 src/gfx/rndstat.c 第 154 行、src/ui_menu/promote.c 第 776 行）、+0x5A（0x15，下方面板）、+0x5E（0x16，src/gfx/rndstat.c 第 726 行）、+0x20E（0x82，src/gfx/rndstat.c 第 820 行）；選單畫面圖集 +0x4A（`MENU_SCREEN_SPRITE_SCROLL_NONE`，0x2DADF、0x2DB3D、0x2DB74、0x2DBC2，src/gfx/rndmenu.c 第 113、128、132、147 行一帶）與 +0x4E～+0x5E（0x12～0x16，`fd2_render_party_roster_with_item_stat_preview` 0x2ED35-0x2EE89）。要命名時把對應索引加進本設計的 enum。
- 給編排者（第 74 張，函式改名）：`fd2_animate_combat_speech_bubbles`（0x1EB05）播的是戰鬥面板展開動畫（「## 重大翻案」第 6 項），函式名稱與行為不符；`fd2_render_title_menu_options`（0x1FF79）畫的是標題主選單的選項，名稱已由詞彙補充請求 15 更正。依據：0001eb64, 0001ff83。
- 給痕跡調查（第 68 張）：`fd2_render_inventory_item_grid` 0x18505-0x1850C 對類型 ≥ 0x20 的道具也在旗標 0x40 時把框加 3，結果是攻擊力圖示 0x40；推論消耗品不會有已裝備旗標，這條路徑不會走到，未驗證。依據：00018500, 00018505, 0001850c。

## 套用

前置單位：無。本設計只新增 enum 並把字面值換成常數，不改函式標頭與註解。

1. **src/include/gfx.h**：在 HEAD 第 355 行 `/* data_fd2_graphics_forced_tile_anim_frame while no frame is forced: the` 之前（緊接 `enum title_menu_highlight { ... };` 與其後空行之後）插入下面整段（含最後的空行）：

```c
/* Sprite indices of the UI sprite sheet FDOTHER.DAT[5]
 * (data_fd2_ui_anim_sprite_sheet_ptr, FDOTHER_UI_ANIM_SPRITES). Colours are
 * those of the FDOTHER.DAT[0] base palette. A digit set holds '0'..'9' from
 * its first sprite on and a "???" sprite at + UI_DIGIT_SET_OVERFLOW, which
 * fd2_render_decimal_number_to_buffer draws for a 3-digit value above 999. */
enum ui_sprite {
    UI_SPRITE_FRAME_CORNER_TOP_LEFT     = 0x01, /* 3x3 corners of the dialog frame (fd2_assemble_dialog_frame_layered) */
    UI_SPRITE_FRAME_CORNER_TOP_RIGHT    = 0x02,
    UI_SPRITE_FRAME_CORNER_BOTTOM_LEFT  = 0x03,
    UI_SPRITE_FRAME_CORNER_BOTTOM_RIGHT = 0x04,
    UI_SPRITE_FRAME_TOP_FIRST           = 0x05, /* 16x3: first cell of the top edge */
    UI_SPRITE_FRAME_TOP_LAST            = 0x06, /* 16x3: last cell of the top edge */
    UI_SPRITE_FRAME_BOTTOM_FIRST        = 0x07, /* 16x3: first cell of the bottom edge */
    UI_SPRITE_FRAME_BOTTOM_LAST         = 0x08, /* 16x3: last cell of the bottom edge */
    UI_SPRITE_FRAME_TOP                 = 0x09, /* 16x3: top edge cells between the first and the last */
    UI_SPRITE_FRAME_LEFT                = 0x0A, /* 3x16: left edge rows between the first and the last */
    UI_SPRITE_FRAME_RIGHT               = 0x0B, /* 3x16: right edge rows between the first and the last */
    UI_SPRITE_FRAME_BOTTOM              = 0x0C, /* 16x3: bottom edge cells between the first and the last */
    UI_SPRITE_FRAME_FILL                = 0x0D, /* 16x16: inside of the frame; also erases the prompt arrow */
    UI_SPRITE_FRAME_LEFT_FIRST          = 0x0E, /* 3x16: first row of the left edge */
    UI_SPRITE_FRAME_RIGHT_FIRST         = 0x0F, /* 3x16: first row of the right edge */
    UI_SPRITE_FRAME_LEFT_LAST           = 0x10, /* 3x16: last row of the left edge */
    UI_SPRITE_FRAME_RIGHT_LAST          = 0x11, /* 3x16: last row of the right edge */
    UI_SPRITE_PROMPT_ARROW              = 0x12, /* first of the UI_PROMPT_ARROW_FRAME_COUNT frames of the blinking "more" arrow */
    UI_SPRITE_HP_BAR_START              = 0x17, /* HP bar: left end; + 1 filled middle, + 2 right end of the fill */
    UI_SPRITE_HP_BAR_MIDDLE             = 0x18,
    UI_SPRITE_HP_BAR_END                = 0x19,
    UI_SPRITE_MP_BAR_START              = 0x1A, /* MP bar, same layout as the HP bar: 0x1A..0x1C */
    UI_SPRITE_BAR_EMPTY                 = 0x1D, /* empty segment of an HP or MP bar */
    UI_SPRITE_BAR_EMPTY_END             = 0x1E, /* right end of an HP or MP bar after empty segments */
    UI_SPRITE_DIGITS_WHITE              = 0x1F, /* white digit set: 0x1F..0x28, "???" 0x29 */
    UI_SPRITE_VALUE_UNKNOWN             = 0x29, /* "???" (UI_SPRITE_DIGITS_WHITE + UI_DIGIT_SET_OVERFLOW): an item with no value to show */
    UI_SPRITE_DIGITS_GREEN              = 0x2A, /* green digit set: 0x2A..0x33, "???" 0x34 */
    UI_SPRITE_TEAM_FLAG_ALLY            = 0x35, /* status panel flag of a unit not on TEAM_ENEMY */
    UI_SPRITE_TEAM_FLAG_ENEMY           = 0x36, /* status panel flag of a TEAM_ENEMY unit */
    UI_SPRITE_STATUS_ICON_FIRST         = 0x37, /* icon i (0..2) of status_turns[STATUS_POISON + i] */
    UI_SPRITE_ITEM_BOX_WEAPON           = 0x3B, /* box behind an item of type below ITEM_TYPE_ARMOR_FIRST */
    UI_SPRITE_ITEM_BOX_ARMOR            = 0x3C, /* box behind an item of type below ITEM_TYPE_CONSUMABLE */
    UI_SPRITE_ITEM_BOX_OTHER            = 0x3D, /* box behind any other item */
    UI_SPRITE_ITEM_BOX_WEAPON_EQUIPPED  = 0x3E, /* UI_SPRITE_ITEM_BOX_WEAPON of an equipped slot */
    UI_SPRITE_ITEM_BOX_ARMOR_EQUIPPED   = 0x3F, /* UI_SPRITE_ITEM_BOX_ARMOR of an equipped slot */
    UI_SPRITE_ICON_AP                   = 0x40, /* label before an attack value */
    UI_SPRITE_ICON_DP                   = 0x41, /* label before a defence value */
    UI_SPRITE_ICON_HP                   = 0x42, /* label before an HP amount */
    UI_SPRITE_ICON_MP                   = 0x43, /* label before an MP amount */
    UI_SPRITE_DEATH_ANIM_FIRST          = 0x44, /* frame 0 of the 12-frame death animation (0x44..0x4F) */
    UI_SPRITE_PHASE_BANNER_PLAYER       = 0x50, /* left part of the phase banner at the start of a player phase */
    UI_SPRITE_PHASE_BANNER_RIGHT        = 0x51, /* right part of the phase banner, shared by both phases */
    UI_SPRITE_PHASE_BANNER_ENEMY        = 0x52, /* left part of the phase banner at the start of the enemy phase */
    UI_SPRITE_TURN_BANNER_FIRST         = 0x53, /* frame 0 of the 9-frame turn-number banner */
    UI_SPRITE_TURN_BANNER_LAST          = 0x5B, /* frame 8: the fully drawn turn-number banner */
    UI_SPRITE_SPELL_LIST_MP             = 0x5C, /* label before the MP cost in the spell list */
    UI_SPRITE_TWO_DIGIT_OVERFLOW        = 0x5D, /* green "??" drawn for a 2-digit value above 99 */
    UI_SPRITE_FLOAT_DIGITS_WHITE        = 0x5E, /* white floating digits '0'..'9' 0x5E..0x67, "?" 0x68: damage and permanent item stat raises */
    UI_SPRITE_FLOAT_DIGITS_GREEN        = 0x69, /* green floating digits '0'..'9' 0x69..0x72, "?" 0x73: healing and temporary buffs */
    UI_SPRITE_DIGITS_YELLOW             = 0x77, /* yellow digit set: 0x77..0x80, "???" 0x81 */
    UI_SPRITE_SIGN_PLUS                 = 0x83, /* "+" before a non-negative modifier */
    UI_SPRITE_SIGN_MINUS                = 0x84, /* "-" before a negative modifier */
    UI_SPRITE_OVERVIEW_CHAPTER_TURN     = 0x85, /* party overview: header behind the chapter and turn numbers */
    UI_SPRITE_OVERVIEW_CONDITIONS       = 0x86, /* party overview: panel behind the victory and defeat conditions */
    UI_SPRITE_OVERVIEW_TEAM_COUNTS      = 0x87, /* party overview: strip behind the per-team unit counts */
    UI_SPRITE_OVERVIEW_GOLD             = 0x88, /* party overview: box behind the party gold */
    UI_SPRITE_RECRUIT_LEFT_PANEL        = 0x89  /* recruitment screen: 86x86 image in the upper-left panel */
};

/* Distances and frame counts within the UI sprite sheet (enum ui_sprite). */
enum ui_sprite_layout {
    UI_DIGIT_SET_OVERFLOW       = 10, /* "???" sprite after '0'..'9' of a digit set */
    UI_ITEM_BOX_EQUIPPED_OFFSET = UI_SPRITE_ITEM_BOX_WEAPON_EQUIPPED - UI_SPRITE_ITEM_BOX_WEAPON, /* 3: added for an equipped slot */
    UI_PROMPT_ARROW_FRAME_COUNT = 2   /* frames of the blinking prompt arrow */
};

/* Sprite indices of the sheet at data_fd2_resource_portrait_sheet_ptr
 * (FDOTHER.DAT[6], FDOTHER_PORTRAIT_SPRITES) used by the combat panel and
 * fd2_animate_spell_full_screen_flash. */
enum portrait_sheet_sprite {
    PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST = 0x27, /* frame 0 of the 10-frame opening of the combat panel (0x27..0x30) */
    PORTRAIT_SHEET_COMBAT_PANEL            = 0x30, /* the opened combat panel, last frame of the opening */
    PORTRAIT_SHEET_SPELL_FLASH_A           = 0x4A, /* sprite composited on each target for the first flash image */
    PORTRAIT_SHEET_SPELL_FLASH_B           = 0x4B  /* sprite composited on each target for the second flash image */
};

/* Sprite indices of the title main-menu sheet FDOTHER.DAT[7]
 * (FDOTHER_TITLE_MENU_SPRITES). Sprite 0 is the full-screen panel; menu
 * option i (0..2) is drawn with sprite 2i + 1, or 2i + 2 while selected. */
enum title_menu_sprite {
    TITLE_MENU_SPRITE_NEW_GAME                  = 1,
    TITLE_MENU_SPRITE_NEW_GAME_SELECTED         = 2,
    TITLE_MENU_SPRITE_LOAD_SLOT                 = 3,
    TITLE_MENU_SPRITE_LOAD_SLOT_SELECTED        = 4,
    TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE          = 5,
    TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE_SELECTED = 6
};

```

2. **src/include/ui_menu.h**：在 HEAD 第 143 行 `/* ---- globals ---- */` 之前插入下面整段（含最後的空行；同批其他單位若也在這一行之前插入了別的段落，本段放在 `/* ---- globals ---- */` 正前方即可，與它們的先後無關）：

```c
/* Sprite indices shared by the FDOTHER.DAT menu-screen atlases loaded into
 * data_fd2_ui_menu_screen_sprite_atlas_buf_ptr: every atlas uses these
 * indices for the same sprites. Sprite 0 is the full-screen background. */
enum menu_screen_sprite {
    MENU_SCREEN_SPRITE_CORNER_FIRST     = 0x03, /* corner i (0..3) of the intro dialog: 3 + 2i, lit 4 + 2i */
    MENU_SCREEN_SPRITE_SCROLL_UP        = 0x0B, /* 2 frames: arrow above a list that scrolls up */
    MENU_SCREEN_SPRITE_SCROLL_DOWN      = 0x0D, /* 2 frames: arrow below a list that scrolls down */
    MENU_SCREEN_SPRITE_GOLD             = 0x0F, /* coin before a price */
    MENU_SCREEN_SPRITE_SCROLL_NONE      = 0x11, /* drawn in place of either arrow when the list cannot scroll that way */
    MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST = 0x17  /* first frame of the facility's transaction animation */
};

```

3. **src/dialog/dialog.c** `fd2_assemble_dialog_frame_layered`（HEAD 第 600～672 行）：下列每一行只把行尾 `data_fd2_ui_anim_sprite_sheet_ptr, <值>);` 的值換掉（行號是 HEAD 的）：
   - 第 601 行 `1);` → `UI_SPRITE_FRAME_CORNER_TOP_LEFT);`
   - 第 605 行 `2);` → `UI_SPRITE_FRAME_CORNER_TOP_RIGHT);`
   - 第 610 行 `3);` → `UI_SPRITE_FRAME_CORNER_BOTTOM_LEFT);`
   - 第 613 行 `4);` → `UI_SPRITE_FRAME_CORNER_BOTTOM_RIGHT);`
   - 第 616 行 `5);` → `UI_SPRITE_FRAME_TOP_FIRST);`
   - 第 620 行 `6);` → `UI_SPRITE_FRAME_TOP_LAST);`
   - 第 623 行 `7);` → `UI_SPRITE_FRAME_BOTTOM_FIRST);`
   - 第 625 行 `8);` → `UI_SPRITE_FRAME_BOTTOM_LAST);`
   - 第 628 行 `0xe);` → `UI_SPRITE_FRAME_LEFT_FIRST);`
   - 第 632 行 `0xf);` → `UI_SPRITE_FRAME_RIGHT_FIRST);`
   - 第 636 行 `0x10);` → `UI_SPRITE_FRAME_LEFT_LAST);`
   - 第 638 行 `0x11);` → `UI_SPRITE_FRAME_RIGHT_LAST);`
   - 第 644 行 `9);` → `UI_SPRITE_FRAME_TOP);`
   - 第 648 行 `0xc);`（獨占一行的 `                                    0xc);`）→ `UI_SPRITE_FRAME_BOTTOM);`
   - 第 658 行 `0xa);` → `UI_SPRITE_FRAME_LEFT);`
   - 第 661 行 `0xb);`（獨占一行）→ `UI_SPRITE_FRAME_RIGHT);`
   - 第 671 行 `0xd);`（獨占一行）→ `UI_SPRITE_FRAME_FILL);`
   套用前以 HEAD 核對每一行確實是該位置的那一個字面值（第 601～671 行之間的 `fd2_blit_sheet_sprite_at_offset` 呼叫依序是 1、2、3、4、5、6、7、8、0xe、0xf、0x10、0x11、9、0xc、0xa、0xb、0xd）。
4. **src/input/input.c**：
   - 第 169 行 `            sprite_idx = i * 2 + 3;` → `            sprite_idx = i * 2 + MENU_SCREEN_SPRITE_CORNER_FIRST;`（0x2D8F2）
   - 第 344 行 `    arrow_sprite_idx = 0x12;` → `    arrow_sprite_idx = UI_SPRITE_PROMPT_ARROW;`（0x16C6D）
   - 第 365 行 `            data_fd2_ui_anim_sprite_sheet_ptr, 0x12);` → `            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_PROMPT_ARROW);`（0x16CD0）
   - 第 378 行 `                    if (arrow_sprite_idx == 0x14) {` → `                    if (arrow_sprite_idx == UI_SPRITE_PROMPT_ARROW + UI_PROMPT_ARROW_FRAME_COUNT) {`（0x16D2A）
   - 第 379 行 `                        arrow_sprite_idx = 0x12;` → `                        arrow_sprite_idx = UI_SPRITE_PROMPT_ARROW;`（0x16D2F）
   - 第 409 行 `            data_fd2_ui_anim_sprite_sheet_ptr, 0x0D);` → `            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_FILL);`（0x16DB2）
5. **src/gfx/rndstat.c**（行號是 HEAD 的；每項只換指定的字面值）：
   - 第 91 行 `0x1d);` → `UI_SPRITE_BAR_EMPTY);`；第 93 行 `final_sprite = 0x1e;` → `final_sprite = UI_SPRITE_BAR_EMPTY_END;`
   - 第 233 行 `SCREEN_PITCH, 0x17,` → `SCREEN_PITCH, UI_SPRITE_HP_BAR_START,`；第 235 行 `SCREEN_PITCH, 0x1a,` → `SCREEN_PITCH, UI_SPRITE_MP_BAR_START,`
   - 第 250、252、254 行 `0x2a, 2);` → `UI_SPRITE_DIGITS_GREEN, 2);`
   - 第 257、262、272 行 `? 0x77 : 0x2a;` → `? UI_SPRITE_DIGITS_YELLOW : UI_SPRITE_DIGITS_GREEN;`
   - 第 269 行 `0x2a, 3);` → `UI_SPRITE_DIGITS_GREEN, 3);`
   - 第 295 行 `(rc->team == 0) ? 0x36 : 0x35);` → `(rc->team == 0) ? UI_SPRITE_TEAM_FLAG_ENEMY : UI_SPRITE_TEAM_FLAG_ALLY);`
   - 第 303 行 `(uint32)(i + 0x37));` → `(uint32)(i + UI_SPRITE_STATUS_ICON_FIRST));`
   - 第 482、484、486 行 `bg_sprite = 0x3b;`／`0x3c;`／`0x3d;` → `bg_sprite = UI_SPRITE_ITEM_BOX_WEAPON;`／`UI_SPRITE_ITEM_BOX_ARMOR;`／`UI_SPRITE_ITEM_BOX_OTHER;`
   - 第 489 行 `bg_sprite = bg_sprite + 3;` → `bg_sprite = bg_sprite + UI_ITEM_BOX_EQUIPPED_OFFSET;`
   - 第 509、516、523、530 行 `0x40);`／`0x41);`／`0x42);`／`0x43);` → `UI_SPRITE_ICON_AP);`／`UI_SPRITE_ICON_DP);`／`UI_SPRITE_ICON_HP);`／`UI_SPRITE_ICON_MP);`
   - 第 512、519、526、533 行 `(uint32)value, 0x2a, 3);` → `(uint32)value, UI_SPRITE_DIGITS_GREEN, 3);`
   - 第 540 行 `0x29);` → `UI_SPRITE_VALUE_UNKNOWN);`
   - 第 567 行 `color = (current == max) ? 0x1f : 0x2a;` → `color = (current == max) ? UI_SPRITE_DIGITS_WHITE : UI_SPRITE_DIGITS_GREEN;`
   - 第 654 行 `sprite_base_idx + 10);` → `sprite_base_idx + UI_DIGIT_SET_OVERFLOW);`
   - 第 659 行 `data_fd2_ui_anim_sprite_sheet_ptr, 0x5d);` → `data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_TWO_DIGIT_OVERFLOW);`
   - 第 729 行 `stride, 0x17,` → `stride, UI_SPRITE_HP_BAR_START,`；第 731 行 `stride, 0x1a,` → `stride, UI_SPRITE_MP_BAR_START,`
   - 第 735 行 `rc->level, 0x1f, 2);` → `rc->level, UI_SPRITE_DIGITS_WHITE, 2);`
   - 第 901 行 `sign_sprite_idx = 0x83;` → `sign_sprite_idx = UI_SPRITE_SIGN_PLUS;`；第 903 行 `sign_sprite_idx = 0x84;` → `sign_sprite_idx = UI_SPRITE_SIGN_MINUS;`
   - 第 913 行 `0x1f, 2);` → `UI_SPRITE_DIGITS_WHITE, 2);`
   - 第 961、963、965、967 行 `0x85);`／`0x86);`／`0x87);`／`0x88);` → `UI_SPRITE_OVERVIEW_CHAPTER_TURN);`／`UI_SPRITE_OVERVIEW_CONDITIONS);`／`UI_SPRITE_OVERVIEW_TEAM_COUNTS);`／`UI_SPRITE_OVERVIEW_GOLD);`
   - 第 972 行 `0x2a, 2);`、第 975 行 `0x2a, 3);` → `UI_SPRITE_DIGITS_GREEN, 2);`、`UI_SPRITE_DIGITS_GREEN, 3);`
   - 第 978 行 `0x1f, GOLD_DISPLAY_DIGITS);` → `UI_SPRITE_DIGITS_WHITE, GOLD_DISPLAY_DIGITS);`
   - 第 984、987、990 行 `0x2a, 2);` → `UI_SPRITE_DIGITS_GREEN, 2);`
   - 第 1045、1047、1052、1054、1060、1062 行 `sprite_idx = 1;`／`2;`／`3;`／`4;`／`5;`／`6;` → `sprite_idx = TITLE_MENU_SPRITE_NEW_GAME;`／`TITLE_MENU_SPRITE_NEW_GAME_SELECTED;`／`TITLE_MENU_SPRITE_LOAD_SLOT;`／`TITLE_MENU_SPRITE_LOAD_SLOT_SELECTED;`／`TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE;`／`TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE_SELECTED;`
6. **src/gfx/rndscene.c**：
   - 第 746、762 行 `0x30);` → `PORTRAIT_SHEET_COMBAT_PANEL);`
   - 第 819、843 行 `0x1d);` → `UI_SPRITE_BAR_EMPTY);`；第 824 行 `0x17);` → `UI_SPRITE_HP_BAR_START);`；第 828 行 `0x18);` → `UI_SPRITE_HP_BAR_MIDDLE);`；第 832 行 `0x19);` → `UI_SPRITE_HP_BAR_END);`；第 849 行 `0x1e);` → `UI_SPRITE_BAR_EMPTY_END);`
   - 第 960 行 `x_offset + 0xa5, 0x52, 0x51);` → `x_offset + 0xa5, 0x52, UI_SPRITE_PHASE_BANNER_RIGHT);`（只換最後的 0x51；0x52 是 y 座標，不動）
7. **src/gfx/rndmenu.c**：
   - 第 101 行 `+ cursor_idx * 2 + 3) * 4);` → `+ cursor_idx * 2 + MENU_SCREEN_SPRITE_CORNER_FIRST) * 4);`
   - 第 116、135 行 `/ 2 + 0xB) * 4);` → `/ 2 + MENU_SCREEN_SPRITE_SCROLL_UP) * 4);`；第 124、143 行 `/ 2 + 0xD) * 4);` → `/ 2 + MENU_SCREEN_SPRITE_SCROLL_DOWN) * 4);`
   - 第 288、290、292 行 `category_icon = 0x3b;`／`0x3c;`／`0x3d;` → `UI_SPRITE_ITEM_BOX_WEAPON;`／`UI_SPRITE_ITEM_BOX_ARMOR;`／`UI_SPRITE_ITEM_BOX_OTHER;`
   - 第 313、319、325、331 行行尾 `0x40);`／`0x41);`／`0x42);`／`0x43);` → `UI_SPRITE_ICON_AP);`／`UI_SPRITE_ICON_DP);`／`UI_SPRITE_ICON_HP);`／`UI_SPRITE_ICON_MP);`
   - 第 316、322、328、334 行 `stat_value, 0x2a, 3);` → `stat_value, UI_SPRITE_DIGITS_GREEN, 3);`
   - 第 338 行 `0x29);` → `UI_SPRITE_VALUE_UNKNOWN);`
   - 第 343、805 行 `atlas_buf_ptr, 0xf);` → `atlas_buf_ptr, MENU_SCREEN_SPRITE_GOLD);`
   - 第 350 行 `price, 0x77, 5);` → `price, UI_SPRITE_DIGITS_YELLOW, 5);`；第 810 行 `            0x77, 5);` → `            UI_SPRITE_DIGITS_YELLOW, 5);`
   - 第 986 行 `max_chars, 0x1f, 2);` → `max_chars, UI_SPRITE_DIGITS_WHITE, 2);`；第 991 行 `max_chars - count, 0x2a, 2);` → `max_chars - count, UI_SPRITE_DIGITS_GREEN, 2);`
8. **src/anim/anicombt.c**：
   - 第 279 行 `char_idx_array, 0x4a);` → `char_idx_array, PORTRAIT_SHEET_SPELL_FLASH_A);`；第 284 行 `char_idx_array, 0x4b);` → `char_idx_array, PORTRAIT_SHEET_SPELL_FLASH_B);`
   - 第 537、555 行 `(frame_iter + 0x44) * 4 + 6)` → `(frame_iter + UI_SPRITE_DEATH_ANIM_FIRST) * 4 + 6)`
   - 第 1080 行 `sprite_id = frame_iter + 0x27;` → `sprite_id = frame_iter + PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST;`
   - 第 1172、1236 行 `0xa9, 0x56, 0x51);` → `0xa9, 0x56, UI_SPRITE_PHASE_BANNER_RIGHT);`
9. **src/anim/aniui.c**：
   - 第 372 行 `+ 6 + (corner_iter * 2 + 3) * 4),` → `+ 6 + (corner_iter * 2 + MENU_SCREEN_SPRITE_CORNER_FIRST) * 4),`
   - 第 579、596、615 行 `(uint32)(frame + 0x17));` → `(uint32)(frame + MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST));`；第 586 行 `atlas_buf_ptr, 0x17);` → `atlas_buf_ptr, MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST);`
10. **src/battle/btl_turn.c**：
    - 第 536、538 行 `(0x52);` → `(UI_SPRITE_PHASE_BANNER_ENEMY);`；第 566、568 行 `(0x50);` → `(UI_SPRITE_PHASE_BANNER_PLAYER);`
    - 第 580 行 `sprite_idx = (uint32)(step + 0x53);` → `sprite_idx = (uint32)(step + UI_SPRITE_TURN_BANNER_FIRST);`
    - 第 586、608 行 `data_fd2_battle_turn_counter, 0x2A, 3);` → `data_fd2_battle_turn_counter, UI_SPRITE_DIGITS_GREEN, 3);`
    - 第 604 行 `(uint32)(step * step + 0x54), 0x5B);` → `(uint32)(step * step + 0x54), UI_SPRITE_TURN_BANNER_LAST);`
11. **src/life/main.c**（同批 rest_life_main 也改這個檔，以下以字串定位，每個字串在 HEAD 只出現一次）：
    - `(uint32)(i + 0x53));` → `(uint32)(i + UI_SPRITE_TURN_BANNER_FIRST));`（0x104BE）
    - `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91), SCREEN_PITCH, data_fd2_battle_turn_counter, 0x2A, 3);` → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91), SCREEN_PITCH, data_fd2_battle_turn_counter, UI_SPRITE_DIGITS_GREEN, 3);`（0x104E7）
    - `(uint32)(sq + 0x54), 0x5B);` → `(uint32)(sq + 0x54), UI_SPRITE_TURN_BANNER_LAST);`（0x1052E）
    - `WORK_AREA_PITCH, data_fd2_battle_turn_counter, 0x2A, 3);` → `WORK_AREA_PITCH, data_fd2_battle_turn_counter, UI_SPRITE_DIGITS_GREEN, 3);`（0x10558）
12. **src/spell/spellsel.c**：第 173 行 `0x5c);` → `UI_SPRITE_SPELL_LIST_MP);`；第 177 行 `mp_cost, 0x2a, 2);` → `mp_cost, UI_SPRITE_DIGITS_GREEN, 2);`
13. **src/spell/spelleff.c** 與 **src/spell/spellcin.c**：`fd2_show_damage_number` 呼叫的第 2 個引數——
    - spelleff.c 第 132、185、231、293、531、584、639 行的 `0x5E,` 與第 1106 行的 `0x5e,`，spellcin.c 第 146 行的 `0x5e,` → `UI_SPRITE_FLOAT_DIGITS_WHITE,`
    - spelleff.c 第 81、389、477、723、818、913 行與 spellcin.c 第 276 行的 `0x69,` → `UI_SPRITE_FLOAT_DIGITS_GREEN,`
14. **src/ui_menu/chintro.c**：第 149、155、464、470 行 `data_fd2_shared_party_total_gold, 0x1f, GOLD_DISPLAY_DIGITS);` 的 `0x1f` → `UI_SPRITE_DIGITS_WHITE`。第 139、206 行的背景索引 0 不動。
15. **src/ui_menu/promote.c**（同批 rest_ui_menu_promote 也改這個檔，以字串定位）：`data_fd2_ui_anim_sprite_sheet_ptr, 0x89);` → `data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_RECRUIT_LEFT_PANEL);`；`data_fd2_shared_party_total_gold, 0x1f, GOLD_DISPLAY_DIGITS);` → `data_fd2_shared_party_total_gold, UI_SPRITE_DIGITS_WHITE, GOLD_DISPLAY_DIGITS);`（兩個字串在 HEAD 各出現一次）。
16. **src/ui_menu/shop.c**（同批 rest_ui_menu_shop 也改這個檔，以字串定位）：`        return 0x1f;` → `        return UI_SPRITE_DIGITS_WHITE;`、`        return 0x2a;` → `        return UI_SPRITE_DIGITS_GREEN;`、`    return 0x77;` → `    return UI_SPRITE_DIGITS_YELLOW;`（各出現一次）。標頭註解不動。
17. src/anim/aniend.c 不改（0x1FD3D 的背景索引 0 保留字面）。
18. 所有 .c 都只 include `fd2.h`，它帶入 gfx.h 與 ui_menu.h，不需新增 include。tests/：本設計只新增名稱；套用前以 `grep -rnw "ui_sprite\|ui_sprite_layout\|portrait_sheet_sprite\|title_menu_sprite\|menu_screen_sprite" src tests` 與 `grep -rn "UI_SPRITE_\|UI_DIGIT_SET_OVERFLOW\|UI_ITEM_BOX_EQUIPPED_OFFSET\|UI_PROMPT_ARROW_FRAME_COUNT\|PORTRAIT_SHEET_\|TITLE_MENU_SPRITE_\|MENU_SCREEN_SPRITE_" src tests` 確認除了本設計的插入與使用處沒有撞名。
19. 若 `apply.py gate` 不是 identical：先找出哪個檔的哪一段不同。若差異落在 `fd2_render_chapter_intro_dialog_panels`（rndmenu.c 第 101、116、124、135、143 行）、`fd2_wait_input_with_chapter_dialog_blink`（input.c 第 169 行）、`fd2_animate_chapter_intro_dialog_wings`（aniui.c 第 372 行）或 `fd2_animate_shop_transaction_feedback`（aniui.c 第 579、596、615 行），把該處的常數寫成 `(int)常數`（例如 `(int)MENU_SCREEN_SPRITE_SCROLL_UP`）再 gate；仍不同就回報 blocked。

Ghidra：五個 enum 由 `ghidra_apply.py` 依 header 建立（`ui_sprite`、`ui_sprite_layout`、`portrait_sheet_sprite`、`title_menu_sprite` 在 `/fd2/gfx`，`menu_screen_sprite` 在 `/fd2/ui_menu`；Ghidra 中目前沒有這些名稱，`search_data_types` 查過 "sprite" 與 "menu"）。本設計沒有 `/* enum X */` 註明，沒有全域、沒有標籤項目。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_render_decimal_number_to_buffer#3 | 0x2a | 27 | UI_SPRITE_DIGITS_GREEN | 00018862, 0001886a, 00018879, 000185e0, 0001a666, 0001b4b6, 0002dd82, 00031ee3 | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| param:fd2_render_decimal_number_to_buffer#3 | 0x1f | 10 | UI_SPRITE_DIGITS_WHITE | 00018862, 00018879, 00018776, 00018d04, 0001b4f2, 0001af02, 0002e407, 000307c6, 00030fcc, 00031eab | 白色數字組（0x1F～0x28）的基底 |
| param:fd2_show_damage_number#1 | 0x5e | 9 | UI_SPRITE_FLOAT_DIGITS_WHITE | 0001e1bd, 0001e03f, 0001e0b0, 000210d8, 000210df, 0002115c, 00021280, 0002180e, 00022de2 | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| param:fd2_show_damage_number#1 | 0x69 | 7 | UI_SPRITE_FLOAT_DIGITS_GREEN | 0001e1bd, 0001e03f, 0001e0b0, 00020e03, 000211f4, 000227f5, 00022b9e | 綠色飄浮數字組（0x69～0x72、「?」0x73）；用於回復與暫時增益，依顏色命名 |
| param:fd2_render_decimal_number_to_buffer#3 | 0x77 | 5 | UI_SPRITE_DIGITS_YELLOW | 00018862, 00018879, 00018101, 0002deda, 00030b54 | 黃色數字組（0x77～0x80）的基底 |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#5 | 0x51 | 3 | UI_SPRITE_PHASE_BANNER_RIGHT | 0001f299, 0001f37b, 0001f46b, 0001f489 | 回合旗幟右半邊的固定精靈 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x0 | 3 | 0 | 0002e3ac, 0002e5b0, 0001fd3d | 各圖集的全畫面背景；與 typeB／typeC 同一用法（第 1 階段 `plain_value`）一致，保留字面 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xf | 3 | MENU_SCREEN_SPRITE_GOLD | 0002de89, 0002de8b, 00030b1f, 00030b21 | 選單畫面圖集的金幣圖示；0x16A07 是 UI 精靈表，另見「## 個別決定」 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x1d | 3 | UI_SPRITE_BAR_EMPTY | 00017de0, 0001e7ae, 0001e7ca | 橫條的空段 |
| m:g:data_fd2_chapter_intro_dialog_anim_frame_idx | 0xb | 2 | MENU_SCREEN_SPRITE_SCROLL_UP | 0002dac5, 0002dae8, 0002db5a | 上方的捲動箭頭（第 120 列），不是左箭頭 |
| m:g:data_fd2_chapter_intro_dialog_anim_frame_idx | 0xd | 2 | MENU_SCREEN_SPRITE_SCROLL_DOWN | 0002db13, 0002db26, 0002dba8 | 下方的捲動箭頭（第 181 列），不是右箭頭 |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#5 | 0x30 | 2 | PORTRAIT_SHEET_COMBAT_PANEL | 0001e64d, 0001e6ca | 角色資源精靈表的戰鬥面板底框 |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#5 | 0x5b | 2 | UI_SPRITE_TURN_BANNER_LAST | 0001052e, 00010546, 0001a6ad, 0001a6c5 | 回合數動畫的最後一格 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x29 | 2 | UI_SPRITE_VALUE_UNKNOWN | 000186af, 0002de5b | 沒有主數值的道具畫「???」 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xd | 2 | UI_SPRITE_FRAME_FILL | 00016b02, 00016db2 | 外框內部底色；0x16DB2 用它蓋掉提示箭頭，是同一張精靈 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x12 | 2 | UI_SPRITE_PROMPT_ARROW | 00016cd0, 00016d2f, 00016d34 | 提示箭頭第一格 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x1e | 2 | UI_SPRITE_BAR_EMPTY_END | 00017df4, 0001e7df | 空段之後的右端 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x40 | 2 | UI_SPRITE_ICON_AP | 000185c8, 0002dd6a | 攻擊力數值前的圖示 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x41 | 2 | UI_SPRITE_ICON_DP | 00018602, 0002dda4 | 防禦力數值前的圖示 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x42 | 2 | UI_SPRITE_ICON_HP | 0001862d, 0002ddcf | 使用效果 5（HP 回復）數值前的圖示 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x43 | 2 | UI_SPRITE_ICON_MP | 0001865e, 0002de00 | 使用效果 0xB（MP 回復）數值前的圖示 |
| param:fd2_render_hp_or_mp_bar_proportional#2 | 0x17 | 2 | UI_SPRITE_HP_BAR_START | 00018007, 00018cce, 00017d8f | HP 條的基底 |
| param:fd2_render_hp_or_mp_bar_proportional#2 | 0x1a | 2 | UI_SPRITE_MP_BAR_START | 00018022, 00018ced, 00017d8f | MP 條的基底 |
| local:fd2_render_inventory_item_grid:icon_or_addr | 0x3 | 1 | UI_ITEM_BOX_EQUIPPED_OFFSET | 00018505, 0001850c | 已裝備的框 = 未裝備的框 + 3 |
| local:fd2_render_inventory_item_grid:icon_or_addr | 0x3b | 1 | UI_SPRITE_ITEM_BOX_WEAPON | 0001874a, 00018753 | 類型 < 0x15 |
| local:fd2_render_inventory_item_grid:icon_or_addr | 0x3c | 1 | UI_SPRITE_ITEM_BOX_ARMOR | 000184f4, 000184f9 | 類型 < 0x20 |
| local:fd2_render_inventory_item_grid:icon_or_addr | 0x3d | 1 | UI_SPRITE_ITEM_BOX_OTHER | 00018500 | 其他類型 |
| local:fd2_render_signed_modifier_with_icon:sign_sprite_idx | 0x83 | 1 | UI_SPRITE_SIGN_PLUS | 0001aebc | 「+」 |
| local:fd2_render_signed_modifier_with_icon:sign_sprite_idx | 0x84 | 1 | UI_SPRITE_SIGN_MINUS | 0001aecc | 「−」 |
| local:fd2_wait_for_input_dialog_with_blink:arrow_sprite_idx | 0x12 | 1 | UI_SPRITE_PROMPT_ARROW | 00016c6d | 提示箭頭第一格 |
| local:fd2_wait_for_input_dialog_with_blink:arrow_sprite_idx | 0x14 | 1 | UI_SPRITE_PROMPT_ARROW + UI_PROMPT_ARROW_FRAME_COUNT | 00016d29, 00016d2a, 00016d2f | 兩格循環的結束值 |
| m:g:data_fd2_ui_menu_cursor_idx | 0x3 | 1 | MENU_SCREEN_SPRITE_CORNER_FIRST | 0002da4d, 0002da55, 0002da60 | 角落 i 是 3 + 2i |
| param:fd2_animate_phase_banner_slide_in#0 | 0x50 | 1 | UI_SPRITE_PHASE_BANNER_PLAYER | 0001a5cf, 0001f274 | 我方回合旗幟左半邊 |
| param:fd2_animate_phase_banner_slide_in#0 | 0x52 | 1 | UI_SPRITE_PHASE_BANNER_ENEMY | 0001a525, 0001f274 | 敵方回合旗幟左半邊 |
| param:fd2_animate_phase_banner_slide_out#0 | 0x50 | 1 | UI_SPRITE_PHASE_BANNER_PLAYER | 0001a5e6 | 我方回合旗幟左半邊 |
| param:fd2_animate_phase_banner_slide_out#0 | 0x52 | 1 | UI_SPRITE_PHASE_BANNER_ENEMY | 0001a539 | 敵方回合旗幟左半邊 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x1 | 1 | TITLE_MENU_SPRITE_NEW_GAME | 0001ff83, 0001ff94 | 主選單選項 0 未選 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x2 | 1 | TITLE_MENU_SPRITE_NEW_GAME_SELECTED | 0001ff88, 0001ff8f | 主選單選項 0 選中 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x3 | 1 | TITLE_MENU_SPRITE_LOAD_SLOT | 0001ffb2 | 主選單選項 1 未選 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x4 | 1 | TITLE_MENU_SPRITE_LOAD_SLOT_SELECTED | 0001ffbe | 主選單選項 1 選中 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x5 | 1 | TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE | 0001ffe1 | 主選單選項 2 未選 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x6 | 1 | TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE_SELECTED | 0001ffed | 主選單選項 2 選中 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x17 | 1 | MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST | 0002f51f, 0002f521 | 交易動畫第一格 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x5d | 1 | UI_SPRITE_TWO_DIGIT_OVERFLOW | 00018838, 00018817 | 2 位數溢位的「??」 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x85 | 1 | UI_SPRITE_OVERVIEW_CHAPTER_TURN | 0001b432 | 總覽的章與回合標題列 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x86 | 1 | UI_SPRITE_OVERVIEW_CONDITIONS | 0001b44f | 總覽的勝敗條件面板 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x87 | 1 | UI_SPRITE_OVERVIEW_TEAM_COUNTS | 0001b46c | 總覽的存活數列 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x88 | 1 | UI_SPRITE_OVERVIEW_GOLD | 0001b491 | 總覽的金錢欄 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x89 | 1 | UI_SPRITE_RECRUIT_LEFT_PANEL | 0003199f, 000319a4 | 招募畫面左上面板 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x1 | 1 | UI_SPRITE_FRAME_CORNER_TOP_LEFT | 00016906 | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x2 | 1 | UI_SPRITE_FRAME_CORNER_TOP_RIGHT | 00016918 | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x3 | 1 | UI_SPRITE_FRAME_CORNER_BOTTOM_LEFT | 0001693e | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x4 | 1 | UI_SPRITE_FRAME_CORNER_BOTTOM_RIGHT | 00016962 | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x5 | 1 | UI_SPRITE_FRAME_TOP_FIRST | 0001697e, 00016987 | 畫在 EBP+3，上邊第一格（第 1 階段說「內側左上角」） |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x6 | 1 | UI_SPRITE_FRAME_TOP_LAST | 00016993, 000169a7 | 上邊最後一格 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x7 | 1 | UI_SPRITE_FRAME_BOTTOM_FIRST | 000169bd | 下邊第一格 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x8 | 1 | UI_SPRITE_FRAME_BOTTOM_LAST | 000169d9 | 下邊最後一格 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x9 | 1 | UI_SPRITE_FRAME_TOP | 00016a65 | 上邊中間的格 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xa | 1 | UI_SPRITE_FRAME_LEFT | 00016ab4 | 左邊中間的列 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xb | 1 | UI_SPRITE_FRAME_RIGHT | 00016ad8 | 右邊中間的列 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xc | 1 | UI_SPRITE_FRAME_BOTTOM | 00016a81 | 下邊中間的格 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xe | 1 | UI_SPRITE_FRAME_LEFT_FIRST | 000169f5 | 左邊第一列 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x10 | 1 | UI_SPRITE_FRAME_LEFT_LAST | 00016a20 | 左邊最後一列（第 1 階段說「次要角」） |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x11 | 1 | UI_SPRITE_FRAME_RIGHT_LAST | 00016a44 | 右邊最後一列 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x17 | 1 | UI_SPRITE_HP_BAR_START | 0001e759 | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x18 | 1 | UI_SPRITE_HP_BAR_MIDDLE | 0001e772 | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x19 | 1 | UI_SPRITE_HP_BAR_END | 0001e78c | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x35 | 1 | UI_SPRITE_TEAM_FLAG_ALLY | 00018244 | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x36 | 1 | UI_SPRITE_TEAM_FLAG_ENEMY | 00018249, 00018251 | team 為 0 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x3b | 1 | UI_SPRITE_ITEM_BOX_WEAPON | 0002df59 | 商店格的類型框 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x3c | 1 | UI_SPRITE_ITEM_BOX_ARMOR | 0002dc9d | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x3d | 1 | UI_SPRITE_ITEM_BOX_OTHER | 0002dca4 | |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x5c | 1 | UI_SPRITE_SPELL_LIST_MP | 0001cf52 | |
| param:fd2_composite_chars_with_spell_effect_overlay#3 | 0x4a | 1 | PORTRAIT_SHEET_SPELL_FLASH_A | 0001cad3 | |
| param:fd2_composite_chars_with_spell_effect_overlay#3 | 0x4b | 1 | PORTRAIT_SHEET_SPELL_FLASH_B | 0001cafa | |
| param:fd2_render_decimal_number_to_buffer#3 | 0xa | 1 | UI_DIGIT_SET_OVERFLOW | 0001880f, 00018813 | 數字組的「???」相對基底的位置 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00016a07:0 | UI_SPRITE_FRAME_RIGHT_FIRST | 0xF 這一組中只有它的精靈表是 [0x53A81]（0x16A09）：外框右邊第一列，不是金幣 |
| D:0001eb64:1 | PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST | 0x1EB64 `LEA ESI,[EBX+0x27]`，精靈表 [0x53AD1]（0x1EB7E） |
| D:0001ddb6:1 | UI_SPRITE_DEATH_ANIM_FIRST | 0x1DDB6 `LEA EBX,[EDI+0x44]`，0x1DDBF 查 [0x53A81] 的位移表 |
| D:0001de23:1 | UI_SPRITE_DEATH_ANIM_FIRST | 0x1DE23，畫格 6～11 |
| D:00018288:1 | UI_SPRITE_STATUS_ICON_FIRST | 0x18288 `LEA EAX,[ESI+0x37]` |
| D:0001a63d:1 | UI_SPRITE_TURN_BANNER_FIRST | 0x1A63D `LEA EAX,[ESI+0x53]` |
| D:000104be:1 | UI_SPRITE_TURN_BANNER_FIRST | 0x104BE `LEA EAX,[EBX+0x53]`；rest_life_main 交來，不在本單位候選中 |
| D:0002d746:1 | MENU_SCREEN_SPRITE_CORNER_FIRST | 0x2D746 `LEA EDX,[ESI+ESI+3]`，0x2D74F 查 [0x54147] 的位移表 |
| D:0002d8f2:1 | MENU_SCREEN_SPRITE_CORNER_FIRST | 0x2D8F2 `LEA EDX,[ESI+ESI+3]`，選中的角落 0x2D8FE 加 1 |
| D:0002f4de:1 | MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST | 0x2F4DE `LEA EAX,[EBX+0x17]`（武器店），0x2F4E2 推入 [0x54147] |
| D:0002f577:1 | MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST | 教會分支 |
| D:0002f60f:1 | MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST | 神秘商店分支 |
| I:0002efa3:1 | UI_SPRITE_DIGITS_WHITE | `fd2_pick_stat_compare_color` 相等時的回傳；rest_ui_menu_shop 交來，不在本單位候選中 |
| I:0002efab:1 | UI_SPRITE_DIGITS_GREEN | 有號小於時的回傳；rest_ui_menu_shop 交來 |
| I:0002efb1:1 | UI_SPRITE_DIGITS_YELLOW | 有號大於時的回傳；rest_ui_menu_shop 交來 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:000104be:1 | UI_SPRITE_TURN_BANNER_FIRST | 0x104BE `LEA EAX,[EBX+0x53]`；rest_life_main 交來，不在本單位候選中 |
| I:000104e7:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001052e:0 | UI_SPRITE_TURN_BANNER_LAST | 回合數動畫的最後一格 |
| I:00010558:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:00016906:0 | UI_SPRITE_FRAME_CORNER_TOP_LEFT |  |
| I:00016918:0 | UI_SPRITE_FRAME_CORNER_TOP_RIGHT |  |
| I:0001693e:0 | UI_SPRITE_FRAME_CORNER_BOTTOM_LEFT |  |
| I:00016962:0 | UI_SPRITE_FRAME_CORNER_BOTTOM_RIGHT |  |
| I:0001697e:0 | UI_SPRITE_FRAME_TOP_FIRST | 畫在 EBP+3，上邊第一格（第 1 階段說「內側左上角」） |
| I:00016993:0 | UI_SPRITE_FRAME_TOP_LAST | 上邊最後一格 |
| I:000169bd:0 | UI_SPRITE_FRAME_BOTTOM_FIRST | 下邊第一格 |
| I:000169d9:0 | UI_SPRITE_FRAME_BOTTOM_LAST | 下邊最後一格 |
| I:000169f5:0 | UI_SPRITE_FRAME_LEFT_FIRST | 左邊第一列 |
| I:00016a07:0 | UI_SPRITE_FRAME_RIGHT_FIRST | 0xF 這一組中只有它的精靈表是 [0x53A81]（0x16A09）：外框右邊第一列，不是金幣 |
| I:00016a20:0 | UI_SPRITE_FRAME_LEFT_LAST | 左邊最後一列（第 1 階段說「次要角」） |
| I:00016a44:0 | UI_SPRITE_FRAME_RIGHT_LAST | 右邊最後一列 |
| I:00016a65:0 | UI_SPRITE_FRAME_TOP | 上邊中間的格 |
| I:00016a81:0 | UI_SPRITE_FRAME_BOTTOM | 下邊中間的格 |
| I:00016ab4:0 | UI_SPRITE_FRAME_LEFT | 左邊中間的列 |
| I:00016ad8:0 | UI_SPRITE_FRAME_RIGHT | 右邊中間的列 |
| I:00016b02:0 | UI_SPRITE_FRAME_FILL | 外框內部底色；0x16DB2 用它蓋掉提示箭頭，是同一張精靈 |
| I:00016c6d:1 | UI_SPRITE_PROMPT_ARROW | 提示箭頭第一格 |
| I:00016cd0:0 | UI_SPRITE_PROMPT_ARROW | 提示箭頭第一格 |
| I:00016d2a:1 | UI_SPRITE_PROMPT_ARROW + UI_PROMPT_ARROW_FRAME_COUNT | 兩格循環的結束值 |
| I:00016d2f:1 | UI_SPRITE_PROMPT_ARROW | 提示箭頭第一格 |
| I:00016db2:0 | UI_SPRITE_FRAME_FILL | 外框內部底色；0x16DB2 用它蓋掉提示箭頭，是同一張精靈 |
| I:00017de0:0 | UI_SPRITE_BAR_EMPTY | 橫條的空段 |
| I:00017df4:0 | UI_SPRITE_BAR_EMPTY_END | 空段之後的右端 |
| I:00018007:0 | UI_SPRITE_HP_BAR_START | HP 條的基底 |
| I:00018022:0 | UI_SPRITE_MP_BAR_START | MP 條的基底 |
| I:000180a0:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:000180bd:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:000180da:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:000180fd:1 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:00018101:1 | UI_SPRITE_DIGITS_YELLOW | 黃色數字組（0x77～0x80）的基底 |
| I:0001812a:1 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001812e:1 | UI_SPRITE_DIGITS_YELLOW | 黃色數字組（0x77～0x80）的基底 |
| I:00018151:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:00018174:1 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:00018178:1 | UI_SPRITE_DIGITS_YELLOW | 黃色數字組（0x77～0x80）的基底 |
| I:00018244:1 | UI_SPRITE_TEAM_FLAG_ALLY |  |
| I:00018251:1 | UI_SPRITE_TEAM_FLAG_ENEMY | team 為 0 |
| D:00018288:1 | UI_SPRITE_STATUS_ICON_FIRST | 0x18288 `LEA EAX,[ESI+0x37]` |
| I:000184f9:1 | UI_SPRITE_ITEM_BOX_ARMOR | 類型 < 0x20 |
| I:00018500:1 | UI_SPRITE_ITEM_BOX_OTHER | 其他類型 |
| I:0001850c:1 | UI_ITEM_BOX_EQUIPPED_OFFSET | 已裝備的框 = 未裝備的框 + 3 |
| I:000185c8:0 | UI_SPRITE_ICON_AP | 攻擊力數值前的圖示 |
| I:000185e0:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:00018602:0 | UI_SPRITE_ICON_DP | 防禦力數值前的圖示 |
| I:0001861a:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001862d:0 | UI_SPRITE_ICON_HP | 使用效果 5（HP 回復）數值前的圖示 |
| I:00018645:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001865e:0 | UI_SPRITE_ICON_MP | 使用效果 0xB（MP 回復）數值前的圖示 |
| I:00018694:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:000186af:0 | UI_SPRITE_VALUE_UNKNOWN | 沒有主數值的道具畫「???」 |
| I:00018753:1 | UI_SPRITE_ITEM_BOX_WEAPON | 類型 < 0x15 |
| I:00018767:1 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:00018776:1 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:00018813:1 | UI_DIGIT_SET_OVERFLOW | 數字組的「???」相對基底的位置 |
| I:00018838:0 | UI_SPRITE_TWO_DIGIT_OVERFLOW | 2 位數溢位的「??」 |
| I:00018cce:0 | UI_SPRITE_HP_BAR_START | HP 條的基底 |
| I:00018ced:0 | UI_SPRITE_MP_BAR_START | MP 條的基底 |
| I:00018d04:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:0001a525:0 | UI_SPRITE_PHASE_BANNER_ENEMY | 敵方回合旗幟左半邊 |
| I:0001a539:0 | UI_SPRITE_PHASE_BANNER_ENEMY | 敵方回合旗幟左半邊 |
| I:0001a5cf:0 | UI_SPRITE_PHASE_BANNER_PLAYER | 我方回合旗幟左半邊 |
| I:0001a5e6:0 | UI_SPRITE_PHASE_BANNER_PLAYER | 我方回合旗幟左半邊 |
| D:0001a63d:1 | UI_SPRITE_TURN_BANNER_FIRST | 0x1A63D `LEA EAX,[ESI+0x53]` |
| I:0001a666:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001a6ad:0 | UI_SPRITE_TURN_BANNER_LAST | 回合數動畫的最後一格 |
| I:0001a6d7:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001aebc:1 | UI_SPRITE_SIGN_PLUS | 「+」 |
| I:0001aecc:1 | UI_SPRITE_SIGN_MINUS | 「−」 |
| I:0001af02:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:0001b432:0 | UI_SPRITE_OVERVIEW_CHAPTER_TURN | 總覽的章與回合標題列 |
| I:0001b44f:0 | UI_SPRITE_OVERVIEW_CONDITIONS | 總覽的勝敗條件面板 |
| I:0001b46c:0 | UI_SPRITE_OVERVIEW_TEAM_COUNTS | 總覽的存活數列 |
| I:0001b491:0 | UI_SPRITE_OVERVIEW_GOLD | 總覽的金錢欄 |
| I:0001b4b6:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001b4d6:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001b4f2:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:0001b514:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001b538:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001b559:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0001cad3:0 | PORTRAIT_SHEET_SPELL_FLASH_A |  |
| I:0001cafa:0 | PORTRAIT_SHEET_SPELL_FLASH_B |  |
| I:0001cf52:0 | UI_SPRITE_SPELL_LIST_MP |  |
| I:0001cf89:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| D:0001ddb6:1 | UI_SPRITE_DEATH_ANIM_FIRST | 0x1DDB6 `LEA EBX,[EDI+0x44]`，0x1DDBF 查 [0x53A81] 的位移表 |
| D:0001de23:1 | UI_SPRITE_DEATH_ANIM_FIRST | 0x1DE23，畫格 6～11 |
| I:0001e64d:0 | PORTRAIT_SHEET_COMBAT_PANEL | 角色資源精靈表的戰鬥面板底框 |
| I:0001e6ca:0 | PORTRAIT_SHEET_COMBAT_PANEL | 角色資源精靈表的戰鬥面板底框 |
| I:0001e759:0 | UI_SPRITE_HP_BAR_START |  |
| I:0001e772:0 | UI_SPRITE_HP_BAR_MIDDLE |  |
| I:0001e78c:0 | UI_SPRITE_HP_BAR_END |  |
| I:0001e7ae:0 | UI_SPRITE_BAR_EMPTY | 橫條的空段 |
| I:0001e7ca:0 | UI_SPRITE_BAR_EMPTY | 橫條的空段 |
| I:0001e7df:0 | UI_SPRITE_BAR_EMPTY_END | 空段之後的右端 |
| D:0001eb64:1 | PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST | 0x1EB64 `LEA ESI,[EBX+0x27]`，精靈表 [0x53AD1]（0x1EB7E） |
| I:0001f299:0 | UI_SPRITE_PHASE_BANNER_RIGHT | 回合旗幟右半邊的固定精靈 |
| I:0001f37b:0 | UI_SPRITE_PHASE_BANNER_RIGHT | 回合旗幟右半邊的固定精靈 |
| I:0001f46b:0 | UI_SPRITE_PHASE_BANNER_RIGHT | 回合旗幟右半邊的固定精靈 |
| I:0001fd3d:0 | 0 | 各圖集的全畫面背景；與 typeB／typeC 同一用法（第 1 階段 `plain_value`）一致，保留字面 |
| I:0001ff83:1 | TITLE_MENU_SPRITE_NEW_GAME | 主選單選項 0 未選 |
| I:0001ff8f:1 | TITLE_MENU_SPRITE_NEW_GAME_SELECTED | 主選單選項 0 選中 |
| I:0001ffb2:1 | TITLE_MENU_SPRITE_LOAD_SLOT | 主選單選項 1 未選 |
| I:0001ffbe:1 | TITLE_MENU_SPRITE_LOAD_SLOT_SELECTED | 主選單選項 1 選中 |
| I:0001ffe1:1 | TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE | 主選單選項 2 未選 |
| I:0001ffed:1 | TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE_SELECTED | 主選單選項 2 選中 |
| I:00020e03:0 | UI_SPRITE_FLOAT_DIGITS_GREEN | 綠色飄浮數字組（0x69～0x72、「?」0x73）；用於回復與暫時增益，依顏色命名 |
| I:00020fab:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| I:000210df:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| I:0002115c:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| I:000211f4:0 | UI_SPRITE_FLOAT_DIGITS_GREEN | 綠色飄浮數字組（0x69～0x72、「?」0x73）；用於回復與暫時增益，依顏色命名 |
| I:00021280:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| I:00021312:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| I:00021410:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| I:0002150b:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| I:0002180e:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| I:00021b84:0 | UI_SPRITE_FLOAT_DIGITS_GREEN | 綠色飄浮數字組（0x69～0x72、「?」0x73）；用於回復與暫時增益，依顏色命名 |
| I:000227f5:0 | UI_SPRITE_FLOAT_DIGITS_GREEN | 綠色飄浮數字組（0x69～0x72、「?」0x73）；用於回復與暫時增益，依顏色命名 |
| I:0002293a:0 | UI_SPRITE_FLOAT_DIGITS_GREEN | 綠色飄浮數字組（0x69～0x72、「?」0x73）；用於回復與暫時增益，依顏色命名 |
| I:00022a55:0 | UI_SPRITE_FLOAT_DIGITS_GREEN | 綠色飄浮數字組（0x69～0x72、「?」0x73）；用於回復與暫時增益，依顏色命名 |
| I:00022b9e:0 | UI_SPRITE_FLOAT_DIGITS_GREEN | 綠色飄浮數字組（0x69～0x72、「?」0x73）；用於回復與暫時增益，依顏色命名 |
| I:00022de2:0 | UI_SPRITE_FLOAT_DIGITS_WHITE | 白色飄浮數字組（0x5E～0x67、「?」0x68）；用於傷害，也用於道具的永久能力提升（0x210D8 加到能力值後 0x210DF 推入 0x5E），所以依顏色命名 |
| D:0002d746:1 | MENU_SCREEN_SPRITE_CORNER_FIRST | 0x2D746 `LEA EDX,[ESI+ESI+3]`，0x2D74F 查 [0x54147] 的位移表 |
| D:0002d8f2:1 | MENU_SCREEN_SPRITE_CORNER_FIRST | 0x2D8F2 `LEA EDX,[ESI+ESI+3]`，選中的角落 0x2D8FE 加 1 |
| I:0002da55:1 | MENU_SCREEN_SPRITE_CORNER_FIRST | 角落 i 是 3 + 2i |
| I:0002dac5:1 | MENU_SCREEN_SPRITE_SCROLL_UP | 上方的捲動箭頭（第 120 列），不是左箭頭 |
| I:0002db13:1 | MENU_SCREEN_SPRITE_SCROLL_DOWN | 下方的捲動箭頭（第 181 列），不是右箭頭 |
| I:0002db5a:1 | MENU_SCREEN_SPRITE_SCROLL_UP | 上方的捲動箭頭（第 120 列），不是左箭頭 |
| I:0002dba8:1 | MENU_SCREEN_SPRITE_SCROLL_DOWN | 下方的捲動箭頭（第 181 列），不是右箭頭 |
| I:0002dc9d:1 | UI_SPRITE_ITEM_BOX_ARMOR |  |
| I:0002dca4:1 | UI_SPRITE_ITEM_BOX_OTHER |  |
| I:0002dd6a:0 | UI_SPRITE_ICON_AP | 攻擊力數值前的圖示 |
| I:0002dd82:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0002dda4:0 | UI_SPRITE_ICON_DP | 防禦力數值前的圖示 |
| I:0002ddbc:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0002ddcf:0 | UI_SPRITE_ICON_HP | 使用效果 5（HP 回復）數值前的圖示 |
| I:0002dde7:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0002de00:0 | UI_SPRITE_ICON_MP | 使用效果 0xB（MP 回復）數值前的圖示 |
| I:0002de3e:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
| I:0002de5b:0 | UI_SPRITE_VALUE_UNKNOWN | 沒有主數值的道具畫「???」 |
| I:0002de89:0 | MENU_SCREEN_SPRITE_GOLD | 選單畫面圖集的金幣圖示；0x16A07 是 UI 精靈表，另見「## 個別決定」 |
| I:0002deda:0 | UI_SPRITE_DIGITS_YELLOW | 黃色數字組（0x77～0x80）的基底 |
| I:0002df59:1 | UI_SPRITE_ITEM_BOX_WEAPON | 商店格的類型框 |
| I:0002e3ac:0 | 0 | 各圖集的全畫面背景；與 typeB／typeC 同一用法（第 1 階段 `plain_value`）一致，保留字面 |
| I:0002e407:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:0002e43c:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:0002e5b0:0 | 0 | 各圖集的全畫面背景；與 typeB／typeC 同一用法（第 1 階段 `plain_value`）一致，保留字面 |
| I:0002efa3:1 | UI_SPRITE_DIGITS_WHITE | `fd2_pick_stat_compare_color` 相等時的回傳；rest_ui_menu_shop 交來，不在本單位候選中 |
| I:0002efab:1 | UI_SPRITE_DIGITS_GREEN | 有號小於時的回傳；rest_ui_menu_shop 交來 |
| I:0002efb1:1 | UI_SPRITE_DIGITS_YELLOW | 有號大於時的回傳；rest_ui_menu_shop 交來 |
| D:0002f4de:1 | MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST | 0x2F4DE `LEA EAX,[EBX+0x17]`（武器店），0x2F4E2 推入 [0x54147] |
| I:0002f51f:0 | MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST | 交易動畫第一格 |
| D:0002f577:1 | MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST | 教會分支 |
| D:0002f60f:1 | MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST | 神秘商店分支 |
| I:000307c6:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:000307fb:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:00030b1f:0 | MENU_SCREEN_SPRITE_GOLD | 選單畫面圖集的金幣圖示；0x16A07 是 UI 精靈表，另見「## 個別決定」 |
| I:00030b54:0 | UI_SPRITE_DIGITS_YELLOW | 黃色數字組（0x77～0x80）的基底 |
| I:00030fcc:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:0003199f:0 | UI_SPRITE_RECRUIT_LEFT_PANEL | 招募畫面左上面板 |
| I:00031eab:0 | UI_SPRITE_DIGITS_WHITE | 白色數字組（0x1F～0x28）的基底 |
| I:00031ee3:0 | UI_SPRITE_DIGITS_GREEN | 綠色數字組（0x2A～0x33）的基底；全部成員的說明都是數字 0 的基底索引 |
