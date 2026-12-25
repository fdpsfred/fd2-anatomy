# params_rsrc_rsrc
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的候選是傳給 src/rsrc/rsrc.c 三個函式的常數：fd2_dialog_open_speaker_portrait（0x1956B）的肖像編號、fd2_load_and_fade_in_cinematic_image（0x1F81E）的 ANI.DAT 動畫編號與 FDOTHER.DAT 色盤編號、fd2_load_chapter_battle_data（0x1088D）的章號。全部沿用 src/ 已有的列舉，只補三種新成員與一個哨兵常數；本單位沒有全域、沒有 Ghidra 資料項目。

### 肖像編號：沿用 enum char_id

fd2_dialog_open_speaker_portrait 0x19576 把第 1 個參數放進 EBX，0x1966A-0x19676 原樣推給 fd2_load_dat_resource 讀 DATO.DAT（檔名 0x51A70），所以它是 DATO.DAT 的資源編號。已審核通過的 params_dialog_dialog 已裁定 DATO.DAT 的索引就是 `enum char_id` 的編號空間（fd2_display_dialog_scene 以 `runtime_char.form_id` 當索引），本單位沿用，不另訂肖像列舉。

- **0x4B（9 筆）**：9 個呼叫處都是 `PUSH 0x4B` 緊接 `CALL 0x1956B`（0x100BD、0x171D0、0x19F1A、0x1A1AA、0x1A25B、0x2CC29、0x2D0D1、0x31D3C、0x31E0B），呼叫者是存檔錯誤、欄位指令選單、狀態／存檔／讀檔／離開選單、兩個章節轉換、出擊確認與必要角色不在隊伍的錯誤訊息。0x4B 在 `enum char_id` 是 `UNIT_SYSTEM_SPEAKER`（名稱頁空白、沒有單位以它出場）；DATO.DAT 第 0x4B 筆是一張完整的 80×80 肖像（以 tools/decoders/dato_decoder.py 解出的 4 個表情），也就是系統對話框的說話者。寫成 `UNIT_SYSTEM_SPEAKER`，並在 header 註解補上它的肖像用途。
- **0x80～0x84（各 1 筆）**：0x195FC、0x19610、0x19624、0x19638、0x1964C 依序 `CMP EBX,0x80`～`CMP EBX,0x84`，相等時把肖像的繪製位置設成固定值（0x19604 的 0x10BB、0x19618 的 0x6AB、0x1962C 的 0xF63、0x19640 的 0x576、0x19654 的 0xE3C），其他值用 0x19660 的 0x9017。這五個值的來源是 data_fd2_ui_town_menu_speaker_portrait_id_table（read_memory 0x52659：81 80 00 82 83 84），由 0x2E3D8 等 20 處 `MOVZX EAX,byte ptr [EAX+0x52659]` 或 `[0x52659]`、`[0x5265D]` 讀出後推入。它們在 `enum char_id` 是 `UNIT_WEAPON_SHOP_SPEAKER`～`UNIT_MYSTERY_SHOP_SPEAKER`（名稱頁空白），DATO.DAT 0x80～0x84 各是一張完整肖像。寫成這五個成員，header 註解補上肖像用途。

`UNIT_UNUSED_*` 這個名稱來自 assets/proper_nouns.md 的對照表（「名稱頁空白；未出場」），以單位身分說仍然正確；這些編號的肖像被當成系統對話框與章節開頭選單的說話者，是否改成依用途取的識別字要改對照表，交給編排者（見「交出的事項」）。

### ANI.DAT 動畫編號：enum ani_animation 補 4～8

fd2_load_and_fade_in_cinematic_image 0x1F872-0x1F87A 把第 1 個參數原樣交給 fd2_play_ani_file_animation_sequence（0x20421）的 `anim_idx`，所以它是 ANI.DAT 的動畫編號。已 commit 的 params_anim_anispell 在 `src/include/anim.h` 定義了 `enum ani_animation`（0～3），並把 4～8 交給本單位補成員。呼叫者 fd2_title_attract_and_main_menu 的捲動迴圈以 ESI 計列，從 0x217 遞減，到特定列時插播動畫：

| 列 | asm | 動畫、每格毫秒、色盤 |
| --- | --- | --- |
| 0x14A | 0x1FB36 `CMP ESI,0x14A`；0x1FB43-0x1FB49；0x1FB51-0x1FB57 `JMP 0x1FAE8` | 先 4（0x5A ms，色盤 0x63），再 5（0x32 ms，色盤 0） |
| 0xD2 | 0x1FB59 `CMP ESI,0xD2`；0x1FB66-0x1FB6C；0x1FB74-0x1FB7A `JMP 0x1FAE8` | 先 6（0x5A，0x63），再 7（0x32，0） |
| 0x6E | 0x1FB7F `CMP ESI,0x6E`；0x1FB89-0x1FB8F `JMP 0x1FAE8` | 8（0x5A，0x63） |
| 0x19 | 0x1FADD `CMP ESI,0x19`；0x1FAE2-0x1FAE8 | 0（0xF，色盤 0），已是 `ANI_HIDDEN_STAGE_UNLOCK` |

迴圈遞減，所以時間順序是 0x14A、0xD2、0x6E 三個插播點。名稱依呼叫它的程式取（enum 的命名規則：Named after the code that plays them），動畫畫面內容沒有 asm 證據，不寫進名稱：

| 常數 | 值 | 依據 |
| --- | --- | --- |
| `ANI_ATTRACT_INSERT_1_PART_1` | 4 | 第 1 個插播點（列 0x14A）的第 1 段：0x1FB47 `PUSH 0x4`、0x1FB49 `CALL 0x1F81E` |
| `ANI_ATTRACT_INSERT_1_PART_2` | 5 | 第 1 個插播點的第 2 段：0x1FB55 `PUSH 0x5`、0x1FB57 `JMP 0x1FAE8` |
| `ANI_ATTRACT_INSERT_2_PART_1` | 6 | 第 2 個插播點（列 0xD2）的第 1 段：0x1FB6A `PUSH 0x6`、0x1FB6C `CALL 0x1F81E` |
| `ANI_ATTRACT_INSERT_2_PART_2` | 7 | 第 2 個插播點的第 2 段：0x1FB78 `PUSH 0x7`、0x1FB7A `JMP 0x1FAE8` |
| `ANI_ATTRACT_INSERT_3` | 8 | 第 3 個插播點（列 0x6E），只有一段：0x1FB8D `PUSH 0x8`、0x1FB8F `JMP 0x1FAE8` |

ANI.DAT 9 筆的內容互不相同（以 fd2_game_files/ANI.DAT 的位移表切出每筆、比較檔頭後的雜湊），所以五個編號各自命名。fd2_load_and_fade_in_cinematic_image 的 `anim_idx` 參數加 `/* enum ani_animation */`（Ghidra 中 `ani_animation` 4 byte，與 `uint32` 同寬）。

### FDOTHER.DAT 色盤編號：沿用 enum fdother_resource

0x1F828 `CMP [ESP+0xC],-1` 不相等時，0x1F843-0x1F852 把第 3 個參數推給 fd2_load_dat_resource 讀 FDOTHER.DAT（0x51A4D），結果存進 0x53A65（data_fd2_vga_palette_data_ptr），所以第 3 個參數是 FDOTHER.DAT 的色盤資源編號。

- **0（3 筆：0x1FAE2、0x1FB51、0x1FB74）**：資源 0 是 `FDOTHER_BASE_PALETTE`（地圖與選單的 VGA 色盤），這裡同樣當色盤載入，沿用，header 註解補上這個用途。
- **0x63（3 筆：0x1FB43、0x1FB66、0x1FB89）**：資源 0x63 是 `FDOTHER_ATTRACT_ANI_PALETTE`，註解原本只寫「ANI.DAT animation 3 的色盤」，這裡也是動畫 4、6、8 的色盤，註解改成涵蓋四個動畫。
- **−1（1 筆：0x1F828）**：哨兵，等於它時跳過清畫面與載入（0x1F82D `JZ 0x1F85F`），保留目前的色盤。沒有呼叫者傳 −1（三個 CALL 與三個 JMP 推入的都是 0 或 0x63），但它是函式介面的一部分，具名：在 `src/include/rsrc.h` 新增 `enum cinematic_palette_arg` 的 `CINEMATIC_PALETTE_KEEP = -1`。`palette_idx` 參數不加 enum 註明（Ghidra 中 `fdother_resource` 是 1 byte，與 `uint32` 參數不同寬，而且 −1 不是資源編號）。

### 章號：沿用 enum chapter_id，補 CH30_ENDING_MAP

- **0xD（I:00010ae1:1）**：0x10AE1 `CMP dword ptr [ESP+0x1C],0xD`（第 1 個參數 `chapter_id`）、0x10AE6 `JGE`：章號小於 0xD（CH01～CH13）、而且 0x10AE8 `CMP EBP,0x6` 欄位索引是 6、0x10AED-0x10AF4 名冊這筆的 +8 角色編號不是 2 時，0x10B06-0x10B13 把這一格清成死亡。0xD 是 `CH14`：src/ 寫成 `(int)chapter_id < (int)CH14`，與 src/field/chtrans.c 的 `(int)CH28` 同一寫法；左邊是有號數，常數的 `(int)` 不影響指令（src_conventions.md「enum 常數在三種用法要寫成 `(int)常數`」）。
- **0x1E（I:0002c435:0）**：0x2C435 `PUSH 0x1E`、0x2C437 `CALL 0x1088D`，是 fd2_play_final_chapter_30_ending 載入的章號。另一個呼叫者 fd2_chapter_30_end 在 0x25855 `INC dword ptr [0x53C03]`（目前章號，CH30 加 1）之後 0x2586A 推入目前章號呼叫同一函式（0x25870），所以 0x1E 是 CH30 之後的結局地圖（FDFIELD.DAT 資源 0x5A～0x5C、FDTXT.DAT 資源 0x1F），不是第 31 章。`enum chapter_id` 已有同類的 `CH01_PROLOGUE_MAP_A`／`_B`（0x20、0x1F），補 `CH30_ENDING_MAP = 0x1E`；fd2_load_chapter_battle_data 的 `chapter_id` 參數加 `/* enum chapter_id */`（Ghidra 中 `chapter_id` 4 byte）。

## 型別、長度、邊界與依據

- 全部是 enum 常數，不改任何儲存型別。呼叫處都是 `PUSH imm8`（0x4B、0x0、0x4、0x5、0x6、0x7、0x8、0x63、0x1E），交給 `uint32` 參數；比較是 `CMP EBX,imm32`（0x80～0x84，0x195FC 起）、`CMP dword ptr [ESP+0xC],-1`（0x1F828）與 `CMP dword ptr [ESP+0x1C],0xD`／`JGE`（0x10AE1，read_memory `83 7C 24 1C 0D 7D`，有號比較）。enum 常數換掉字面後值不變，Watcom 9.5a 產生同一個立即數；0x10AE1 的比較左邊是 `(int)chapter_id`，是有號比較，右邊寫成 `(int)CH14`。其餘 enum 常數都用在 `==`／`!=` 或當參數推入，不涉及號性。
- `palette_idx != (uint32)CINEMATIC_PALETTE_KEEP` 與 `palette_idx != 0xffffffff` 同值，產生同一個 `CMP ...,-1`。
- aniend.c 中先把常數存進區域變數再呼叫的寫法（`anim_idx = 0;` 等）保留結構，只換值的寫法。
- Ghidra enum 大小：`ani_animation` 4 byte、`chapter_id` 4 byte（新成員 8、0x1E 都放得下，參數同為 4 byte）；`char_id` 1 byte，只改成員註解，不註明到 `uint32` 參數上；新的 `cinematic_palette_arg` 不註明到任何參數或欄位。

## 後續事項

followups.tsv 沒有線索。其他單位交給本單位的事項逐項核對如下：

1. params_anim_anispell「交出的事項」（rebuild_info/records/data/params_anim_anispell.md，0x1FAE6、0x1FB47、0x1FB55、0x1FB6A、0x1FB78、0x1FB8D）：fd2_load_and_fade_in_cinematic_image 第 1 個參數是 ANI.DAT 動畫編號。核對 0x1F872-0x1F87A 原樣轉交 0x20421，同意；0 用 `ANI_HIDDEN_STAGE_UNLOCK`，4～8 依捲動列補成 `ANI_ATTRACT_INSERT_*` 五個成員，參數註明 `/* enum ani_animation */`。該單位已 commit 並已套用（`src/include/anim.h` 已有 `enum ani_animation`），本紀錄不需要前置單位。
2. consts_race_id「交出的事項」交給 params_rsrc_rsrc（或擁有該參數的單位）的一項：fd2_place_spawn_group_and_dump_tmp 的 `target_race_id` 是否真的是種族編號。已由擁有該參數的 param_fd2_load_chapter_portraits_and_dump_tmp（已 commit）裁決：不是種族，是出場紀錄 +0x15 的出場群組（0x10BE4-0x10BEA），改名交第 36 張。本單位沒有該參數的候選，不另處理。

## 重大翻案

- src/rsrc/rsrc.c 說 fd2_load_and_fade_in_cinematic_image 用在「章節結局動畫」，其實三個呼叫處都在標題 attract 的捲動畫面中（0x1FAE8、0x1FB49、0x1FB6C，另有三處 JMP 到 0x1FAE8），用途是在捲動到特定列時插播 ANI 動畫。
- 傳給 fd2_load_chapter_battle_data 的章號 0x1E 不是「第 30 章」：第 30 章是 0x1D，0x1E 是 fd2_chapter_30_end 把章號加 1 之後載入的結局地圖（0x25855 `INC dword ptr [0x53C03]`、0x2586A 推入目前章號、0x25870 與 0x2C437 都呼叫 0x1088D、0x2C435 `PUSH 0x1E`）。舊說法出自 src/anim/aniend.c fd2_play_final_chapter_30_ending 函式標頭第 714 行「load chapter-30 battle data (idx 0x1E)」與第 743 行「chapter-30 battle data row (idx 0x1E)」，以及第 1 階段紀錄 I:0002c435:0 的 target「章號 30（0x1E）」；這兩行註解在「## 套用」第 6 步改正。

## 交出的事項

- **編排者（交使用者定案）**：assets/proper_nouns.md 角色編號 0x4B 與 0x80～0x84 的識別字是 `UNUSED_4B`、`UNUSED_80`～`UNUSED_84`（名稱頁空白、未出場）。它們的 DATO.DAT 肖像實際被使用：0x4B 是 9 個系統對話框的說話者（0x100BD、0x171D0、0x19F1A、0x1A1AA、0x1A25B、0x2CC29、0x2D0D1、0x31D3C、0x31E0B），0x80～0x84 是章節開頭選單說話者表 data_fd2_ui_town_menu_speaker_portrait_id_table（0x52659，由 fd2_run_town_shop_menu、fd2_run_town_tavern_menu 與買、賣、給、裝備、狀態、存檔、讀檔選單共 20 處讀取）的五個值，由 fd2_dialog_open_speaker_portrait 畫在固定位置（0x195FC-0x19654）。是否改成依用途取的識別字（例如系統說話者、各選單的說話者）要改對照表，本單位只在 header 註解寫出用途，src/ 暫用現有名稱。
- **object2_00052539（已 commit）**：data_fd2_ui_town_menu_speaker_portrait_id_table（0x52659，src/table/chtab3.c）的初值 `{ 0x81, 0x80, 0x00, 0x82, 0x83, 0x84 }` 是 DATO.DAT 肖像編號（0x2E3D8 等讀出後推給 0x1956B），可寫成 `UNIT_TAVERN_SPEAKER, UNIT_WEAPON_SHOP_SPEAKER, CHAR_SOL, UNIT_ITEM_SHOP_SPEAKER, UNIT_CHURCH_SPEAKER, UNIT_MYSTERY_SHOP_SPEAKER`，在該單位重看時處理（若上一項改了識別字就用新名稱）。

## 套用

src/ 的修改只是在既有 enum 新增成員、新增一個單成員 enum、參數的 enum 註記、把字面值換成值相同的 enum 常數，以及註解。FD2.EXE 預期完全不變（`apply.py gate` 應判定 identical）。行號以本紀錄寫成時的 src/ 為準，已移動時以原文定位。tests/ 沒有使用這些字面值或函式的 C 程式碼，不必改。

1. `src/include/anim.h` 的 `enum ani_animation`：
   - `    ANI_TITLE_ATTRACT       = 3  /* first ANI animation of the title attract */` 改成下面整段（第一行只是加上逗號）：

```c
    ANI_TITLE_ATTRACT       = 3, /* first ANI animation of the title attract */
    ANI_ATTRACT_INSERT_1_PART_1 = 4, /* title attract scroll, row 0x14A: first part, palette FDOTHER_ATTRACT_ANI_PALETTE */
    ANI_ATTRACT_INSERT_1_PART_2 = 5, /* title attract scroll, row 0x14A: second part, palette FDOTHER_BASE_PALETTE */
    ANI_ATTRACT_INSERT_2_PART_1 = 6, /* title attract scroll, row 0xD2: first part, palette FDOTHER_ATTRACT_ANI_PALETTE */
    ANI_ATTRACT_INSERT_2_PART_2 = 7, /* title attract scroll, row 0xD2: second part, palette FDOTHER_BASE_PALETTE */
    ANI_ATTRACT_INSERT_3        = 8  /* title attract scroll, row 0x6E, palette FDOTHER_ATTRACT_ANI_PALETTE */
```

2. `src/include/rsrc.h`：
   - `enum fdother_resource` 中 `    FDOTHER_BASE_PALETTE                  = 0x00, /* VGA palette of maps and menus, into data_fd2_vga_palette_data_ptr */` 改成 `    FDOTHER_BASE_PALETTE                  = 0x00, /* VGA palette of maps and menus, into data_fd2_vga_palette_data_ptr; also of ANI.DAT animations 0, 5 and 7 in the title attract */`。
   - 同 enum 中 `    FDOTHER_ATTRACT_ANI_PALETTE           = 0x63, /* palette of the title attract ANI.DAT animation 3 */` 改成 `    FDOTHER_ATTRACT_ANI_PALETTE           = 0x63, /* palette of the title attract ANI.DAT animations 3, 4, 6 and 8 */`。
   - 在 `/* Fixed resource indices of BG.DAT (data_fd2_string_resource_filename_bg_dat).` 那一行之前插入下面整段（後面空一行）：

```c
/* palette_idx of fd2_load_and_fade_in_cinematic_image: any other value is the
 * FDOTHER.DAT resource loaded as the palette. */
enum cinematic_palette_arg {
    CINEMATIC_PALETTE_KEEP = -1  /* skip the screen clear and the load: keep the current palette */
};
```

   - 第 174 行 `void fd2_load_chapter_battle_data(uint32 chapter_id);` 改成 `void fd2_load_chapter_battle_data(uint32 /* enum chapter_id */ chapter_id);`。
   - 第 178 行 `void fd2_load_and_fade_in_cinematic_image(uint32 anim_idx, uint32 per_frame_delay,` 改成 `void fd2_load_and_fade_in_cinematic_image(uint32 /* enum ani_animation */ anim_idx, uint32 per_frame_delay,`（下一行不動）。
3. `src/include/common.h`：
   - `enum chapter_id` 中 `    CH26 = 0x19, CH27 = 0x1A, CH28 = 0x1B, CH29 = 0x1C, CH30 = 0x1D,` 的下一行（`    CH01_PROLOGUE_MAP_B = 0x1F, ...` 之前）插入 `    CH30_ENDING_MAP     = 0x1E, /* ending map after CH30: fd2_chapter_30_end advances to it, fd2_play_final_chapter_30_ending loads it */`。
   - `enum char_id` 中 `    UNIT_SYSTEM_SPEAKER               = 0x4B, /* blank name page */` 改成 `    UNIT_SYSTEM_SPEAKER               = 0x4B, /* blank name page; its DATO.DAT portrait is the speaker of the system dialogs (save, quit, chapter transition, sortie, errors) */`。
   - 同 enum 中 `    UNIT_WEAPON_SHOP_SPEAKER               = 0x80, /* blank name page */` 到 `    UNIT_MYSTERY_SHOP_SPEAKER               = 0x84, /* blank name page */` 五行，各把 `/* blank name page */` 改成 `/* blank name page; DATO.DAT portrait of a chapter-intro-menu speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */`（成員名與值不動）。
4. `src/rsrc/rsrc.c`：
   - 第 376 行 `        if (((int)chapter_id < 0xd && char_iter == 6` 改成 `        if (((int)chapter_id < (int)CH14 && char_iter == 6`（常數也轉成 `int`，保持 0x10AE6 的有號 `JGE`）。
   - 第 293 行 `void fd2_load_chapter_battle_data(uint32 chapter_id)` 改成 `void fd2_load_chapter_battle_data(uint32 /* enum chapter_id */ chapter_id)`。
   - 第 525、527、529、531、533 行的 `portrait_id == 0x80`、`0x81`、`0x82`、`0x83`、`0x84` 依序改成 `portrait_id == UNIT_WEAPON_SHOP_SPEAKER`、`UNIT_TAVERN_SPEAKER`、`UNIT_ITEM_SHOP_SPEAKER`、`UNIT_CHURCH_SPEAKER`、`UNIT_MYSTERY_SHOP_SPEAKER`（只換常數）。
   - 第 562-563 行 ` * sequence, then fades the screen to black. Used during the chapter` 與 ` * ending cinematic (fd2_title_attract_and_main_menu, 3 sites).` 改成 ` * sequence, then fades the screen to black. Used by the title attract` 與 ` * scroll to insert ANI animations (fd2_title_attract_and_main_menu, 3 sites).`。
   - 第 585 行 `void fd2_load_and_fade_in_cinematic_image(uint32 anim_idx, uint32 per_frame_delay,` 改成 `void fd2_load_and_fade_in_cinematic_image(uint32 /* enum ani_animation */ anim_idx, uint32 per_frame_delay,`。
   - 第 588 行 `    if (palette_idx != 0xffffffff) {` 改成 `    if (palette_idx != (uint32)CINEMATIC_PALETTE_KEEP) {`。
5. `src/anim/aniend.c` fd2_title_attract_and_main_menu：
   - 第 144 行 `            palette_idx_arg = 0;` 改成 `            palette_idx_arg = FDOTHER_BASE_PALETTE;`；第 146 行 `            anim_idx = 0;` 改成 `            anim_idx = ANI_HIDDEN_STAGE_UNLOCK;`。
   - 第 157 行 `                fd2_load_and_fade_in_cinematic_image(4, 0x5A, 99);` 改成 `                fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_1_PART_1, 0x5A, FDOTHER_ATTRACT_ANI_PALETTE);`。
   - 第 158 行 `                palette_idx_arg = 0;` 改成 `                palette_idx_arg = FDOTHER_BASE_PALETTE;`；第 160 行 `                anim_idx = 5;` 改成 `                anim_idx = ANI_ATTRACT_INSERT_1_PART_2;`。
   - 第 170 行 `                fd2_load_and_fade_in_cinematic_image(6, 0x5A, 99);` 改成 `                fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_2_PART_1, 0x5A, FDOTHER_ATTRACT_ANI_PALETTE);`。
   - 第 171 行 `                palette_idx_arg = 0;` 改成 `                palette_idx_arg = FDOTHER_BASE_PALETTE;`；第 173 行 `                anim_idx = 7;` 改成 `                anim_idx = ANI_ATTRACT_INSERT_2_PART_2;`。
   - 第 183 行 `                palette_idx_arg = 99;` 改成 `                palette_idx_arg = FDOTHER_ATTRACT_ANI_PALETTE;`；第 185 行 `                anim_idx = 8;` 改成 `                anim_idx = ANI_ATTRACT_INSERT_3;`。
6. `src/anim/aniend.c` fd2_play_final_chapter_30_ending：
   - 第 782 行 `    fd2_load_chapter_battle_data(0x1E);` 改成 `    fd2_load_chapter_battle_data(CH30_ENDING_MAP);`。
   - 函式標頭第 714 行 ` *   - load chapter-30 battle data (idx 0x1E); set the dialog portrait blit` 改成 ` *   - load the CH30_ENDING_MAP battle data (0x1E, the ending map after CH30); set the dialog portrait blit`（下一行 ` *     offset to 0xC88` 不動）。
   - 函式標頭第 743 行 ` *   chapter-30 battle data row (idx 0x1E)` 改成 ` *   CH30_ENDING_MAP battle data row (0x1E)`。
7. 0x4B 的 9 個呼叫處，`fd2_dialog_open_speaker_portrait(0x4b);` 或 `(0x4B);` 一律改成 `fd2_dialog_open_speaker_portrait(UNIT_SYSTEM_SPEAKER);`（只換常數，縮排不動）：
   - `src/field/chtrans.c` 第 421 行（fd2_chapter_transition_menu）與第 501 行（fd2_enter_town_facility）。
   - `src/life/main.c` 第 344 行（fd2_load_save_and_init_engine）。
   - `src/ui_menu/menu.c` 第 139 行（fd2_field_command_menu_loop）。
   - `src/ui_menu/menufld.c` 第 301、362、384 行（fd2_field_menu_status_save_load_quit_dispatch）。
   - `src/ui_menu/promote.c` 第 958 行（fd2_run_recruitment_or_branch_screen）。
   - `src/util/misc.c` 第 207 行（fd2_require_char_id_in_active_party）。

修改的 .c 都 include `fd2.h`，由它帶入 common.h、anim.h、rsrc.h，不必加 include。

### 手動

無。`enum ani_animation`、`enum chapter_id` 的新成員、`enum char_id` 的註解與新的 `enum cinematic_palette_arg` 由 ghidra_apply.py 依 header 套用；兩個參數的 enum 註明與 Ghidra 中的 enum 同為 4 byte，也由腳本套用。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_dialog_open_speaker_portrait#0 | 0x4b | 9 | UNIT_SYSTEM_SPEAKER | 000100bd, 000171d0, 00019f1a, 0001a1aa, 0001a25b, 0002cc29, 0002d0d1, 00031d3c, 00031e0b, 0001966a-00019676 | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| param:fd2_load_and_fade_in_cinematic_image#2 | 0x0 | 3 | FDOTHER_BASE_PALETTE | 0001fae2, 0001fb51, 0001fb74, 0001f843-0001f85a | FDOTHER.DAT 資源 0 當色盤載入 |
| param:fd2_load_and_fade_in_cinematic_image#2 | 0x63 | 3 | FDOTHER_ATTRACT_ANI_PALETTE | 0001fb43, 0001fb66, 0001fb89, 0001f843-0001f85a | FDOTHER.DAT 資源 0x63 當色盤載入 |
| param:fd2_dialog_open_speaker_portrait#0 | 0x80 | 1 | UNIT_WEAPON_SHOP_SPEAKER | 000195fc, 00019604, 00052659 | DATO.DAT 肖像編號 0x80，固定位置 0x10BB |
| param:fd2_dialog_open_speaker_portrait#0 | 0x81 | 1 | UNIT_TAVERN_SPEAKER | 00019610, 00019618, 00052659 | DATO.DAT 肖像編號 0x81，固定位置 0x6AB |
| param:fd2_dialog_open_speaker_portrait#0 | 0x82 | 1 | UNIT_ITEM_SHOP_SPEAKER | 00019624, 0001962c, 00052659 | DATO.DAT 肖像編號 0x82，固定位置 0xF63 |
| param:fd2_dialog_open_speaker_portrait#0 | 0x83 | 1 | UNIT_CHURCH_SPEAKER | 00019638, 00019640, 00052659 | DATO.DAT 肖像編號 0x83，固定位置 0x576 |
| param:fd2_dialog_open_speaker_portrait#0 | 0x84 | 1 | UNIT_MYSTERY_SHOP_SPEAKER | 0001964c, 00019654, 00052659 | DATO.DAT 肖像編號 0x84，固定位置 0xE3C |
| param:fd2_load_and_fade_in_cinematic_image#0 | 0x0 | 1 | ANI_HIDDEN_STAGE_UNLOCK | 0001fadd, 0001fae6, 0001fae8, 0001f87a | ANI.DAT 動畫 0，捲動列 0x19 |
| param:fd2_load_and_fade_in_cinematic_image#0 | 0x4 | 1 | ANI_ATTRACT_INSERT_1_PART_1 | 0001fb36, 0001fb47, 0001fb49, 0001f87a | ANI.DAT 動畫 4，捲動列 0x14A 第 1 段 |
| param:fd2_load_and_fade_in_cinematic_image#0 | 0x5 | 1 | ANI_ATTRACT_INSERT_1_PART_2 | 0001fb55, 0001fb57, 0001fae8, 0001f87a | ANI.DAT 動畫 5，捲動列 0x14A 第 2 段 |
| param:fd2_load_and_fade_in_cinematic_image#0 | 0x6 | 1 | ANI_ATTRACT_INSERT_2_PART_1 | 0001fb59, 0001fb6a, 0001fb6c, 0001f87a | ANI.DAT 動畫 6，捲動列 0xD2 第 1 段 |
| param:fd2_load_and_fade_in_cinematic_image#0 | 0x7 | 1 | ANI_ATTRACT_INSERT_2_PART_2 | 0001fb78, 0001fb7a, 0001fae8, 0001f87a | ANI.DAT 動畫 7，捲動列 0xD2 第 2 段 |
| param:fd2_load_and_fade_in_cinematic_image#0 | 0x8 | 1 | ANI_ATTRACT_INSERT_3 | 0001fb7f, 0001fb8d, 0001fb8f, 0001f87a | ANI.DAT 動畫 8，捲動列 0x6E |
| param:fd2_load_and_fade_in_cinematic_image#2 | 0xffffffff | 1 | CINEMATIC_PALETTE_KEEP | 0001f828, 0001f82d | 哨兵：等於它時跳過清畫面與載入 |
| param:fd2_load_chapter_battle_data#0 | 0xd | 1 | (int)CH14 | 00010ae1, 00010ae6, 00010ae8, 00010aed-00010af4 | 章號小於 CH14（CH01～CH13）時第 6 格只給角色 2 |
| param:fd2_load_chapter_battle_data#0 | 0x1e | 1 | CH30_ENDING_MAP | 0002c435, 0002c437, 00025855, 0002586a | CH30 之後的結局地圖 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000100bd:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| I:00010ae1:1 | (int)CH14 | 章號小於 CH14（CH01～CH13）時第 6 格只給角色 2 |
| I:000171d0:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| I:000195fc:1 | UNIT_WEAPON_SHOP_SPEAKER | DATO.DAT 肖像編號 0x80，固定位置 0x10BB |
| I:00019610:1 | UNIT_TAVERN_SPEAKER | DATO.DAT 肖像編號 0x81，固定位置 0x6AB |
| I:00019624:1 | UNIT_ITEM_SHOP_SPEAKER | DATO.DAT 肖像編號 0x82，固定位置 0xF63 |
| I:00019638:1 | UNIT_CHURCH_SPEAKER | DATO.DAT 肖像編號 0x83，固定位置 0x576 |
| I:0001964c:1 | UNIT_MYSTERY_SHOP_SPEAKER | DATO.DAT 肖像編號 0x84，固定位置 0xE3C |
| I:00019f1a:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| I:0001a1aa:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| I:0001a25b:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| I:0001f828:1 | CINEMATIC_PALETTE_KEEP | 哨兵：等於它時跳過清畫面與載入 |
| I:0001fae2:0 | FDOTHER_BASE_PALETTE | FDOTHER.DAT 資源 0 當色盤載入 |
| I:0001fae6:0 | ANI_HIDDEN_STAGE_UNLOCK | ANI.DAT 動畫 0，捲動列 0x19 |
| I:0001fb43:0 | FDOTHER_ATTRACT_ANI_PALETTE | FDOTHER.DAT 資源 0x63 當色盤載入 |
| I:0001fb47:0 | ANI_ATTRACT_INSERT_1_PART_1 | ANI.DAT 動畫 4，捲動列 0x14A 第 1 段 |
| I:0001fb51:0 | FDOTHER_BASE_PALETTE | FDOTHER.DAT 資源 0 當色盤載入 |
| I:0001fb55:0 | ANI_ATTRACT_INSERT_1_PART_2 | ANI.DAT 動畫 5，捲動列 0x14A 第 2 段 |
| I:0001fb66:0 | FDOTHER_ATTRACT_ANI_PALETTE | FDOTHER.DAT 資源 0x63 當色盤載入 |
| I:0001fb6a:0 | ANI_ATTRACT_INSERT_2_PART_1 | ANI.DAT 動畫 6，捲動列 0xD2 第 1 段 |
| I:0001fb74:0 | FDOTHER_BASE_PALETTE | FDOTHER.DAT 資源 0 當色盤載入 |
| I:0001fb78:0 | ANI_ATTRACT_INSERT_2_PART_2 | ANI.DAT 動畫 7，捲動列 0xD2 第 2 段 |
| I:0001fb89:0 | FDOTHER_ATTRACT_ANI_PALETTE | FDOTHER.DAT 資源 0x63 當色盤載入 |
| I:0001fb8d:0 | ANI_ATTRACT_INSERT_3 | ANI.DAT 動畫 8，捲動列 0x6E |
| I:0002c435:0 | CH30_ENDING_MAP | CH30 之後的結局地圖 |
| I:0002cc29:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| I:0002d0d1:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| I:00031d3c:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
| I:00031e0b:0 | UNIT_SYSTEM_SPEAKER | DATO.DAT 肖像編號 0x4B：系統對話框的說話者 |
