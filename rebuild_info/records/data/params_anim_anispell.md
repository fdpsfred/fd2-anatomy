# params_anim_anispell
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的候選分兩類：fd2_play_ani_file_animation_sequence（0x20421）第 1 個參數 `anim_idx` 的 ANI.DAT 動畫編號與 ANI.DAT 封裝格式的常數（7 筆，本單位認領），以及 fd2_play_spell_cast_sequence（0x2A6BD）第 2 個參數的法術編號（13 筆，退回 `consts_spell_id`）。本單位沒有全域、沒有 Ghidra 資料項目。

### enum ani_animation：ANI.DAT 的動畫編號

fd2_play_ani_file_animation_sequence 0x204AA-0x204B6 把第 1 個參數（0x204AA `MOV EAX,[ESP+0x2C]`，此時堆疊多了 0x204A8 的 `PUSH 0`，就是第 1 個參數）乘 4 加 6 當 ANI.DAT 的檔案位移交給 fseek（0x204B6），所以它是 ANI.DAT 的資源編號。四個固定編號各有一個呼叫處（0x20421 的呼叫者：0x1F9B2、0x1FD14、0x24404、0x2BDCE，加上 fd2_load_and_fade_in_cinematic_image 的 0x1F87A 轉交），名稱依呼叫它的函式與播放時機取；動畫的畫面內容沒有 asm 證據，不寫進名稱。新 enum 放在 `src/include/anim.h`（播放函式在 src/anim/），Ghidra category `/fd2/anim`。

| 常數 | 值 | 用途與依據 |
| --- | --- | --- |
| `ANI_HIDDEN_STAGE_UNLOCK` | 0 | fd2_play_chapter_21_hidden_stage_unlock_cinematic 在 FDOTHER.DAT 0x22 的精靈迴圈之後播放：0x243F9 `CMP ESI,0x45` 迴圈結束，0x24402 `PUSH 0x0`、0x24404 `CALL 0x20421`，之後 0x2440C 起把色盤加到全白。它也是標題 attract 捲動中的插入動畫：fd2_title_attract_and_main_menu 0x1FADD `CMP ESI,0x19` 成立時 0x1FAE6 `PUSH 0x0`、0x1FAE8 `CALL 0x1F81E`（fd2_load_and_fade_in_cinematic_image 的第 1 個參數，0x1F87A 再交給 0x20421）。名稱依本單位候選的那一處取，另一個用途寫在註解 |
| `ANI_TITLE_MENU_REVEAL` | 1 | fd2_title_attract_and_main_menu 在載入主選單面板（FDOTHER.DAT 7、8）之後、畫主選單之前播放：0x1FD12 `PUSH 0x1`、0x1FD14 `CALL 0x20421`。播放函式只對這個編號載入音效庫並在第 0 畫格播放：0x2043F `CMP [ESP+0x28],0x1`（`anim_idx`）、0x20444 `JNZ` 跳過 0x20446-0x20457 的載入；0x2053B `CMP [ESP+0x28],0x1`、0x20542 `TEST ESI,ESI`（畫格計數為 0）後 0x2054D 呼叫 fd2_play_sfx_with_handle |
| `ANI_GAME_ENDING` | 2 | fd2_play_game_ending_cinematic 在結局標題圖淡入之後播放：0x2BDCC `PUSH 0x2`、0x2BDCE `CALL 0x20421` |
| `ANI_TITLE_ATTRACT` | 3 | fd2_title_attract_and_main_menu 第一段 ANI 動畫，在換上色盤 FDOTHER.DAT 0x63（0x1F970-0x1F985）之後播放：0x1F9B0 `PUSH 0x3`、0x1F9B2 `CALL 0x20421` |

- `anim_idx` 只接受 ANI.DAT 的編號，原型與定義的這個參數加 `/* enum ani_animation */`，儲存型別維持 `uint32`。
- fd2_load_and_fade_in_cinematic_image 的固定編號 4～8（0x1FB47、0x1FB55、0x1FB6A、0x1FB78、0x1FB8D）不是本單位的候選，交給 `params_rsrc_rsrc`（見「交出的事項」）；本單位的 enum 只收四個候選的編號。

### ANI.DAT 位移表的起點：沿用 DAT_OFFSET_TABLE_POS

0x204B1 `ADD EAX,0x6` 加在編號 ×4（0x204AE `SHL EAX,0x2`）之後，0x204B4 推入成為 fseek 的位移（0x204B6），與 fd2_load_dat_resource 0x11217-0x1121D 讀 LLLLLL 封裝檔位移表的運算相同；ANI.DAT 開頭也是 6 byte 的簽名加每筆 4 byte 的起點（`resource_info/ani.md`）。所以 6 寫成 `param_fd2_load_dat_resource` 已審核通過、加在 `src/include/rsrc.h` 的 `DAT_OFFSET_TABLE_POS`（`enum dat_archive_layout`），不另訂常數。乘 4 是 stride_part（I:000204ae:1，非必要），保留字面，與該單位的 `index * 4 + DAT_OFFSET_TABLE_POS` 寫法一致。

### 法術編號：退回 consts_spell_id

fd2_play_spell_cast_sequence 0x2A6D1 `MOV EBP,[ESP+0x148]`（4 個 PUSH 加 0x130 的區域空間、返回位址之後的第 2 個參數）把法術編號放進 EBP，13 筆候選全是 `CMP EBP,imm`：0x2A7B3（0x20）、0x2A7DB（0x18）、0x2A7E0（0x1B）、0x2A802（8）、0x2A81F（3）、0x2AB4B、0x2AD1D、0x2ADCC、0x2AFE8、0x2B245、0x2B271（9）、0x2AFD6（7）、0x2AFDF（3）。它們是法術編號列舉的值，`src/` 還沒有這個列舉；單位清單中已有 `consts_spell_id`（法術編號的常數），一律退回該單位，本單位不定義法術常數。

## 型別、長度、邊界與依據

- 全部是 enum 常數，不改任何儲存型別。呼叫處都是 `PUSH imm8`（0x1F9B0、0x1FD12、0x24402、0x2BDCC），交給 `uint32` 參數；比較是 `CMP dword ptr [ESP+0x28],0x1`（0x2043F、0x2053B），等於比較，沒有號性問題。enum 常數換掉字面後值不變，Watcom 9.5a 產生同一個立即數。
- `anim_idx * 4 + DAT_OFFSET_TABLE_POS` 是 `anim_idx * 4 + 6`，codegen 不變（0x204AE-0x204B1）。
- ANI.DAT 有 9 筆（`resource_info/ani.md`，編號 0～8）；本單位只命名有固定呼叫處的 0～3，4～8 由 `params_rsrc_rsrc` 加成員。

## 後續事項

followups.tsv 沒有線索。其他單位交給本單位的事項逐項核對如下：

1. params_library「交出的事項」給 params_anim_anispell、rest_anim_anispell 的一項（rebuild_info/records/data/params_library.md），分三件：
   - 0x204B1 `ADD EAX,0x6`（I:000204b1:1）：核對 0x204A8-0x204B6，`anim_idx`（0x204AA `MOV EAX,[ESP+0x2C]`）乘 4（0x204AE）加 6 後推入為 fseek 的位移（0x204B4、0x204B6 呼叫，0x204A8 推入的 0 是起點），6 是 ANI.DAT 的 LLLLLL 封裝檔頭長度，成立。本單位認領，寫成 `DAT_OFFSET_TABLE_POS`（見「設計」）。這與 params_library 對 FDICON.B24 檔頭長度 6「不沿用 `DAT_OFFSET_TABLE_POS`」的區分一致：ANI.DAT 是 LLLLLL 封裝檔，FDICON.B24 不是。
   - 0x204EA `MOV AX,word ptr [ESI+0xA5]`：讀 0x204D9-0x204E2 讀進的 0xAD byte 串流檔頭的 +0xA5 word，0x204FF `MOVSX` 後當畫格迴圈的上限（0x20504 `CMP ESI,EAX`）。這是記憶體存取的位移，不在本單位的 records.tsv 中，本單位不處理；具名時與 params_library 的 `enum ani_stream_layout` 放在一起，由 params_library 或 rest_anim_anispell 處理。
   - 0x20512 之後的畫格檔頭 +0、+2 的 word：0x20508-0x20512 讀 8 byte 畫格檔頭到 `[ESP]`，0x2051B `MOVZX EAX,word ptr [ESP+0x4]`（一次 PUSH 之後，即 +0）是接著讀的畫格資料長度（0x20524 fread），0x2052D `MOVZX EAX,word ptr [ESP+0x6]`（兩次 PUSH 之後，即 +2）交給 0x20533 的解碼呼叫。兩處都不在本單位的 records.tsv 中，本單位不處理，同樣由 params_library 或 rest_anim_anispell 處理。
2. param_fd2_load_dat_resource 交給 rest_anim_anispell 的「`anim_idx * 4 + 6`（0x204AE-0x204B1）的 6 可寫 `DAT_OFFSET_TABLE_POS`」與上一項第 1 件是同一筆，結論相同；同一項的 `intro_sfx_bank` 與施法者底座精靈表的 FDOTHER 編號不是本單位的候選，仍由 rest_anim_anispell 處理。

## 重大翻案

- src/anim/anispell.c fd2_play_ani_file_animation_sequence 的標頭與第 1 階段紀錄把 ANI.DAT 第 1 段稱為「開場動畫（intro animation）」；實際上它是標題 attract 播完、載入主選單面板之後，主選單出現前的最後一段動畫（0x1FD12），開場的第一段 ANI 動畫是第 3 段（0x1F9B0）。

## 交出的事項

- 給 consts_spell_id：fd2_play_spell_cast_sequence 的 13 筆法術編號比較（0x2A7B3 的 0x20、0x2A7DB 的 0x18、0x2A7E0 的 0x1B、0x2A802 的 8、0x2A81F 與 0x2AFDF 的 3、0x2AFD6 的 7、0x2AB4B、0x2AD1D、0x2ADCC、0x2AFE8、0x2B245、0x2B271 的 9）都是 `CMP EBP,imm`，EBP 是第 2 個參數（0x2A6D1 `MOV EBP,[ESP+0x148]`），已在本紀錄退回。
- 給 params_rsrc_rsrc：fd2_title_attract_and_main_menu 傳給 fd2_load_and_fade_in_cinematic_image 第 1 個參數的 0（0x1FAE6）、4（0x1FB47）、5（0x1FB55）、6（0x1FB6A）、7（0x1FB78）、8（0x1FB8D）是 ANI.DAT 的動畫編號（0x1F87A 轉交 0x20421），請沿用本單位的 `enum ani_animation`：0 用 `ANI_HIDDEN_STAGE_UNLOCK`，4～8 依捲動的列（0x1FB36 的 0x14A、0x1FB59 的 0xD2、0x1FB7F 的 0x6E）補成員；該函式的 `anim_idx` 參數也可註明 `/* enum ani_animation */`。本單位的 enum 在本單位 commit 後才存在，該單位要用時以本單位為前置單位。

## 套用

前置單位：`param_fd2_load_dat_resource`（它在 `src/include/rsrc.h` 新增 `enum dat_archive_layout` 的 `DAT_OFFSET_TABLE_POS`）。套用時 `src/include/rsrc.h` 必須已有 `DAT_OFFSET_TABLE_POS = 6`，沒有就停下回報 blocked。

src/ 的修改只是新增一個 enum、參數的 enum 註記、把字面值換成值相同的 enum 常數，以及一行註解。FD2.EXE 預期完全不變（`apply.py gate` 應判定 identical）。行號以本紀錄寫成時的 src/ 為準，已移動時以原文定位。tests/ 沒有使用這些字面值的 C 程式碼（`tests/func_io/ani_decode.md` 直接驅動解碼器，不經播放函式），不必改。

1. `src/include/anim.h`：在第 6 行 `/* Types, constants, globals and prototypes of the src/anim/ subsystem. */` 與其後的空行之後、`/* FIGANI.DAT resource index = runtime_char.form_id * FIGANI_SHEETS_PER_FORM` 之前插入下面整段（後面空一行）：

```c
/* ANI.DAT animation indices (anim_idx of fd2_play_ani_file_animation_sequence).
 * Named after the code that plays them. */
enum ani_animation {
    ANI_HIDDEN_STAGE_UNLOCK = 0, /* fd2_play_chapter_21_hidden_stage_unlock_cinematic, after its sprite loop; also an insert of the title attract scroll */
    ANI_TITLE_MENU_REVEAL   = 1, /* last animation of the title attract, before the main menu; the only one with an SFX bank */
    ANI_GAME_ENDING         = 2, /* fd2_play_game_ending_cinematic, after the ending title image */
    ANI_TITLE_ATTRACT       = 3  /* first ANI animation of the title attract */
};
```

2. `src/include/anim.h` 第 346 行：`void fd2_play_ani_file_animation_sequence(uint32 anim_idx, uint32 per_frame_delay,` 改成 `void fd2_play_ani_file_animation_sequence(uint32 /* enum ani_animation */ anim_idx, uint32 per_frame_delay,`（下一行不動）。
3. `src/anim/anispell.c` fd2_play_ani_file_animation_sequence：
   - 第 36 行 ` * anim_idx == 1 is the intro animation: it also loads FDOTHER.DAT[0x4E] as` 改成 ` * anim_idx == ANI_TITLE_MENU_REVEAL (the animation before the title main menu) also loads FDOTHER.DAT[0x4E] as`（第 37、38 行不動）。
   - 第 43 行 `void fd2_play_ani_file_animation_sequence(uint32 anim_idx,` 改成 `void fd2_play_ani_file_animation_sequence(uint32 /* enum ani_animation */ anim_idx,`。
   - 第 59 行 `    if (anim_idx == 1) {` 改成 `    if (anim_idx == ANI_TITLE_MENU_REVEAL) {`。
   - 第 69 行 `    fseek(fp, (long)(anim_idx * 4 + 6), SEEK_SET);` 改成 `    fseek(fp, (long)(anim_idx * 4 + DAT_OFFSET_TABLE_POS), SEEK_SET);`。
   - 第 81 行 `        if (anim_idx == 1 && frame_iter == 0) {` 改成 `        if (anim_idx == ANI_TITLE_MENU_REVEAL && frame_iter == 0) {`。
4. `src/anim/aniend.c`：
   - 第 110 行 `    fd2_play_ani_file_animation_sequence(3, 0x5A, 1);` 改成 `    fd2_play_ani_file_animation_sequence(ANI_TITLE_ATTRACT, 0x5A, 1);`。
   - 第 248 行 `    fd2_play_ani_file_animation_sequence(1, 0xF, 1);` 改成 `    fd2_play_ani_file_animation_sequence(ANI_TITLE_MENU_REVEAL, 0xF, 1);`。
   - 第 422 行 `    fd2_play_ani_file_animation_sequence(0, 0xF, 0);` 改成 `    fd2_play_ani_file_animation_sequence(ANI_HIDDEN_STAGE_UNLOCK, 0xF, 0);`。
   - 第 535 行 `    fd2_play_ani_file_animation_sequence(2, 100, 0);` 改成 `    fd2_play_ani_file_animation_sequence(ANI_GAME_ENDING, 100, 0);`。
5. src/anim/anispell.c 中 fd2_play_spell_cast_sequence 的法術編號不動（退回 consts_spell_id）。

### 手動

無。`enum ani_animation` 由 ghidra_apply.py 依 header 建立在 `/fd2/anim`。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_play_spell_cast_sequence#1 | 0x9 | 6 | - | 0002a6d1, 0002ab4b, 0002ad1d, 0002adcc, 0002afe8, 0002b245, 0002b271 | → consts_spell_id：`CMP EBP,0x9`，EBP 是第 2 個參數（法術編號），法術編號 9 咒殺術 |
| param:fd2_play_ani_file_animation_sequence#0 | 0x1 | 3 | ANI_TITLE_MENU_REVEAL | 0001fd12, 0001fd14, 0002043f, 0002053b | |
| param:fd2_play_spell_cast_sequence#1 | 0x3 | 2 | - | 0002a6d1, 0002a81f, 0002afdf | → consts_spell_id：`CMP EBP,0x3`，法術編號 3 天火術 |
| param:fd2_play_ani_file_animation_sequence#0 | 0x0 | 1 | ANI_HIDDEN_STAGE_UNLOCK | 00024402, 00024404 | |
| param:fd2_play_ani_file_animation_sequence#0 | 0x2 | 1 | ANI_GAME_ENDING | 0002bdcc, 0002bdce | |
| param:fd2_play_ani_file_animation_sequence#0 | 0x3 | 1 | ANI_TITLE_ATTRACT | 0001f9b0, 0001f9b2 | |
| param:fd2_play_ani_file_animation_sequence#0 | 0x6 | 1 | DAT_OFFSET_TABLE_POS | 000204ae, 000204b1, 000204b6 | 不是動畫編號：加在編號 ×4 之後，是 LLLLLL 封裝檔位移表的起點 |
| param:fd2_play_spell_cast_sequence#1 | 0x7 | 1 | - | 0002a6d1, 0002afd6 | → consts_spell_id：`CMP EBP,0x7`，法術編號 7 神雷術 |
| param:fd2_play_spell_cast_sequence#1 | 0x8 | 1 | - | 0002a6d1, 0002a802 | → consts_spell_id：`CMP EBP,0x8`，法術編號 8 聖光彈 |
| param:fd2_play_spell_cast_sequence#1 | 0x18 | 1 | - | 0002a6d1, 0002a7db | → consts_spell_id：`CMP EBP,0x18`，法術編號 0x18 破龍擊 |
| param:fd2_play_spell_cast_sequence#1 | 0x1b | 1 | - | 0002a6d1, 0002a7e0 | → consts_spell_id：`CMP EBP,0x1b`，法術編號 0x1B 麻庳術，一般法術的最後一個 |
| param:fd2_play_spell_cast_sequence#1 | 0x20 | 1 | - | 0002a6d1, 0002a7b3 | → consts_spell_id：`CMP EBP,0x20`，法術編號 0x20 熾天使，召喚法術的起點 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001f9b0:0 | ANI_TITLE_ATTRACT |  |
| I:0001fd12:0 | ANI_TITLE_MENU_REVEAL |  |
| I:0002043f:1 | ANI_TITLE_MENU_REVEAL |  |
| I:000204b1:1 | DAT_OFFSET_TABLE_POS | 不是動畫編號：加在編號 ×4 之後，是 LLLLLL 封裝檔位移表的起點 |
| I:0002053b:1 | ANI_TITLE_MENU_REVEAL |  |
| I:00024402:0 | ANI_HIDDEN_STAGE_UNLOCK |  |
| I:0002a7b3:1 | - | → consts_spell_id：`CMP EBP,0x20`，法術編號 0x20 熾天使，召喚法術的起點 |
| I:0002a7db:1 | - | → consts_spell_id：`CMP EBP,0x18`，法術編號 0x18 破龍擊 |
| I:0002a7e0:1 | - | → consts_spell_id：`CMP EBP,0x1b`，法術編號 0x1B 麻庳術，一般法術的最後一個 |
| I:0002a802:1 | - | → consts_spell_id：`CMP EBP,0x8`，法術編號 8 聖光彈 |
| I:0002a81f:1 | - | → consts_spell_id：`CMP EBP,0x3`，法術編號 3 天火術 |
| I:0002ab4b:1 | - | → consts_spell_id：`CMP EBP,0x9`，EBP 是第 2 個參數（法術編號），法術編號 9 咒殺術 |
| I:0002ad1d:1 | - | → consts_spell_id：`CMP EBP,0x9`，EBP 是第 2 個參數（法術編號），法術編號 9 咒殺術 |
| I:0002adcc:1 | - | → consts_spell_id：`CMP EBP,0x9`，EBP 是第 2 個參數（法術編號），法術編號 9 咒殺術 |
| I:0002afd6:1 | - | → consts_spell_id：`CMP EBP,0x7`，法術編號 7 神雷術 |
| I:0002afdf:1 | - | → consts_spell_id：`CMP EBP,0x3`，法術編號 3 天火術 |
| I:0002afe8:1 | - | → consts_spell_id：`CMP EBP,0x9`，EBP 是第 2 個參數（法術編號），法術編號 9 咒殺術 |
| I:0002b245:1 | - | → consts_spell_id：`CMP EBP,0x9`，EBP 是第 2 個參數（法術編號），法術編號 9 咒殺術 |
| I:0002b271:1 | - | → consts_spell_id：`CMP EBP,0x9`，EBP 是第 2 個參數（法術編號），法術編號 9 咒殺術 |
| I:0002bdcc:0 | ANI_GAME_ENDING |  |
