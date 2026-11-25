# consts_fdtxt_page
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

FDTXT.DAT 的文字以「頁」為單位：`fd2_display_dialog_scene`（0x15F84）的第 1 個參數是某一個 FDTXT entry 載入後的基底，第 2 個參數是頁編號。程式用兩個基底：`data_fd2_all_game_text_ptr`（0x53A7D，FDTXT.DAT entry 0，全遊戲共用文字）與 `data_fd2_current_chapter_text_ptr`（0x53A79，目前章節的 entry）。同一個數字在不同 entry 是不同的頁，所以頁編號依 entry 分成不同的列舉，都放在 `src/include/dialog.h`（`fd2_display_dialog_scene` 與 `data_fd2_all_game_text_ptr` 所在的 header；繪製、選單、過場多個子系統都用），Ghidra category `/fd2/dialog`。

本單位定下兩個列舉與命名方式，之後其他單位退回的頁編號加進同一個列舉：

- `enum game_text_page`：entry 0（`data_fd2_all_game_text_ptr`）的頁。常數名 `GAME_TEXT_<內容>`；名稱表的起始頁（頁 = 編號 + 基底）以 `_BASE` 結尾。
- `enum ending_text_page`：entry 31（第 30 章通關後 `fd2_play_final_chapter_30_ending` 以 0x2C435 `PUSH 0x1E`、0x2C437 `CALL 0x1088D` 載入的章節文字）的頁。常數名 `ENDING_TEXT_<內容>`。

| 常數 | 值 | 列舉 | 意義與依據 |
| --- | --- | --- | --- |
| `GAME_TEXT_RACE_NAME_BASE` | 0x8C | game_text_page | 種族名稱頁 = `race_id` + 0x8C。0x181FB 以 MOVZX 讀 `runtime_char` +0x1F、0x181FF `ADD EAX,0x8C`、0x18204 推入當第 2 個參數、0x18205 推入 0x53A7D、0x1820B 呼叫 0x15F84；0x30ADA-0x30AEA 相同。種族編號 0x01–0x0A 對到頁 0x8D–0x96（人類…龍），頁 0x8C 本身是空頁 |
| `GAME_TEXT_JOB_NAME_BASE` | 0x96 | game_text_page | 職業名稱頁 = `job_id` + 0x96。0x1822C-0x1823C、0x2C8CF-0x2C8DF、0x30B07-0x30B17、0x310B5-0x310C5 都是 MOVZX 讀 +0x20、`ADD EAX,0x96`、推入當第 2 個參數、推入 0x53A7D、呼叫 0x15F84；0x31128-0x31137 的被加數是轉職表記錄的第 1 個 byte（0x31107 呼叫 0x4E48D 取得的記錄，即轉職後的職業）；0x31646-0x3164F 把和存進 0x53AD9（`data_fd2_dialog_last_action_text_id_param`），供 0x3166B-0x31676 顯示的頁 0x253 內嵌職業名稱。職業編號 0x00–0x1A 對到頁 0x96–0xB0（龍…？？？） |
| `GAME_TEXT_PROMOTE_INTO` | 0x251 | game_text_page | 固定頁，內容是「轉職成」三個字。0x310E5 `PUSH 0x251`、0x310EA 推入 0x53A7D、0x310F0 呼叫 0x15F84，畫在目前職業名（位置 +0x82，0x310AF）與轉職後職業名（位置 +0xEF，0x31121）之間（位置 +0xAF，0x310DF） |
| `ENDING_TEXT_CHAR_EPILOGUE_BASE` | 0x0C | ending_text_page | 角色結局段落頁 = `char_id` + 0x0C。0x2C8EF `MOV BL,[EBP+0x8]` 讀 +0x08、0x2C8F2 `ADD BL,0xC`（byte 相加）、0x2C912 `MOVZX EAX,BL`、0x2C915 推入當第 2 個參數、0x2C916 推入 0x53A79、0x2C91C 呼叫 0x15F84 |

頁的內容以 tools/decoders/fdtxt_dialog_decoder.py 對 fd2_game_files/FDTXT.DAT 實際解出的字模編號核對：

- entry 0 頁 0x8C（140）只有結束碼；頁 0x8D（141）是 2 個字模、頁 0x96（150）是 1 個字模、頁 0x97（151）是 2 個字模，與 assets/text/global_text.md 的「人類」「龍」「劍士」一致。
- entry 0 頁 0x251（593）是字模 0x021C、0x021D、0x021E 三個；頁 0x253（595）是 0x021D、0x021F、0x021C、0x021E 加內嵌頁加一個字模；entry 31 頁 0x0B 是 0x021D、0x021F、0x0390。三頁互相印證 0x021D＝職、0x021F＝業、0x021C＝轉、0x021E＝成，所以頁 0x251 是「轉職成」（與 assets/text/global_text.md 的頁 593 相同），不是 src/gfx/rndmenu.c 註解寫的「-> 轉職」。
- entry 31 頁 0x0C（12）起是每個角色一頁的長段落（頁 12 是 5 行），頁 0x0A、0x0B 是 3 個字模的短標籤，與 assets/text/endgame_text.md 一致（頁 12 起是索爾、哈諾…的結局敘述）。字模對應中文字的表 assets/text/glyph_table.md 本身沒有重新核對。

兩張名稱表共用一頁：頁 0x96 同時是種族 0x0A（`RACE_DRAGON`，0x8C + 0x0A）與職業 0x00（`JOB_DRAGON`，0x96 + 0）的名稱「龍」。這是兩個基底相差 10 的結果，兩個常數各自獨立，不以一個推導另一個（asm 中兩個都是獨立的立即數）。

`fd2_display_dialog_scene` 的參數 `page_idx` 不加 `/* enum game_text_page */`：它也接受章節 entry 的頁編號，不是單一列舉的取值。

不在本單位候選中、但讀 asm 時確認的同類頁編號（entry 0 的 `char_id + 1` 角色名稱頁 0x181CE-0x181D2 是 `INC`，沒有立即數；頁 0x253；entry 31 的頁 0x0A、0x0B、0x2C、0x2D）屬於 param_fd2_display_dialog_scene_1 的候選，見「交出的事項」。

## 型別、長度、邊界與依據

- 兩個列舉都沒有被任何儲存註明，不影響版面；Ghidra 端由腳本取放得下的最小大小。
- 寬度與號性：`GAME_TEXT_RACE_NAME_BASE`、`GAME_TEXT_JOB_NAME_BASE` 的 8 處都是 MOVZX 零擴展後的 32 bit 加法（`ADD EAX,imm32`；種族基底 2 處：0x181FF、0x30ADE，`05 8c 00 00 00`；職業基底 6 處：0x18230、0x2C8D3、0x30B0B、0x310B9、0x3112B、0x3164A，`05 96 00 00 00`），和以 uint32 傳入或存進 uint32 全域；沒有比較，常數的號性不影響指令。`ENDING_TEXT_CHAR_EPILOGUE_BASE` 是 8 bit 加法（0x2C8F2 `ADD BL,0xC`）後零擴展（0x2C912），src/ 維持 `(uint8)(... + 常數)` 的寫法。
- `GAME_TEXT_PROMOTE_INTO` 以 `PUSH imm32` 傳入（0x310E5）。
- 邊界：程式不檢查種族、職業、角色編號的範圍就直接加上基底當頁編號；不定義頁數或上下界常數（沒有 asm 依據）。結局段落頁只在計時小於 0xDC 時使用（0x2C8E7 `CMP EDI,0xDC`、0x2C8ED `JGE` 改用頁 0x2D，0x2C8F7）。

## 後續事項

- 453：頁 0x251 的內容是「轉職成」，不是 src/gfx/rndmenu.c 註解寫的「-> 轉職」（核對方式見「設計」：FDTXT.DAT entry 0 頁 593 的字模 0x021C、0x021D、0x021E）。0x310E5 `PUSH 0x251` 以第 2 個參數傳給 0x310F0 的 `fd2_display_dialog_scene`，文字基底是 0x310EA 推入的 `data_fd2_all_game_text_ptr`。命名為 `GAME_TEXT_PROMOTE_INTO`，由本單位在「個別決定」認領 I:000310e5:0。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「決定」退回的三組（位置 m:f:runtime_char.job_id 值 0x96 共 5 筆、m:f:runtime_char.race_id 值 0x8c 共 2 筆、m:f:runtime_char.char_id 值 0xc 共 1 筆；0x18230、0x2C8D3、0x30B0B、0x310B9、0x3164A、0x181FF、0x30ADE、0x2C8F2）：8 筆逐筆讀過 asm，都是文字頁的基底，寫成 `GAME_TEXT_JOB_NAME_BASE`、`GAME_TEXT_RACE_NAME_BASE`、`ENDING_TEXT_CHAR_EPILOGUE_BASE`。
- 其他已 commit 的設計紀錄的「交出的事項」沒有點名本單位或本單位候選位址的項目。

## 重大翻案

- src/gfx/rndmenu.c 註解把轉職候選清單中間那一頁文字（頁 0x251）寫成「-> 轉職」，實際內容是「轉職成」三個字，整列讀起來是「〈目前職業〉轉職成〈新職業〉」（0x310E5-0x310F0）。
- src/gfx/rndstat.c 與 src/gfx/rndmenu.c 註解把角色面板第二個名稱寫成 archetype（頁 = archetype_flag + 0x8C），那一欄其實是種族名稱：頁 0x8D–0x96 的內容是人類、精靈…龍（0x181FB-0x1820B、0x30ADA-0x30AEA）。
- src/ui_menu/promote.c 註解把 `job_id + 0x96` 說成「becomes [class] portrait」的圖像編號，它其實是職業名稱的文字頁編號，存起來讓「職業轉成〈職業名〉！」那一頁內嵌顯示（0x31646-0x3164F、0x3166B-0x31676）。

## 交出的事項

- **param_fd2_display_dialog_scene_1**：I:000310e5:0（0x310E5 的頁 0x251）已由本紀錄認領為 `GAME_TEXT_PROMOTE_INTO`，該單位設計時以「→ consts_fdtxt_page」退回。該單位候選中其他以字面值傳入的頁編號，要具名時加進本紀錄定的列舉並沿用命名方式（entry 0 的頁進 `enum game_text_page`、名稱 `GAME_TEXT_<內容>`；entry 31 的頁進 `enum ending_text_page`、名稱 `ENDING_TEXT_<內容>`；都在 src/include/dialog.h），或退回本單位。本單位讀 asm 時看到的有：0x3166B 的頁 0x253（entry 0，「職業轉成〈內嵌頁〉！」）、0x2C8A6 的頁 0x0B（entry 31，「職業﹕」）、0x2C8F7 的頁 0x2D（entry 31，計時到 0xDC 以後取代角色結局段落的頁）。
- **rest_gfx_rndmenu**：I:0003112b:1（0x3112B `ADD EAX,0x96`，轉職後職業的名稱頁）已由本紀錄認領為 `GAME_TEXT_JOB_NAME_BASE`，該單位設計時以「→ consts_fdtxt_page」退回。
- **其他名稱表的基底**（推論是同類常數，本單位沒有讀這些位置的 asm；assets/text/global_text.md 列出的公式有道具名 item_id + 0xB5、法術名 spell_id + 0x1B9、章號標題 chapter_id + 0x202、場景副標 chapter_id + 0x226、勝敗條件 chapter_id × 2 + 0x255）：擁有這些紀錄的單位讀 asm 後以「→ consts_fdtxt_page」退回，或沿用命名方式（`GAME_TEXT_ITEM_NAME_BASE` 這一類）加進 `enum game_text_page`。
- **第 36 張（逐函式改寫）**：
  - src/gfx/rndmenu.c fd2_render_promote_candidates_grid 標頭註解的「"-> 轉職" : page = 0x251」改成「轉職成」與常數名；同檔 fd2_render_promote_members_grid 標頭註解與 src/gfx/rndstat.c fd2_render_full_char_stat_panel 標頭註解的「archetype : page = char.archetype_flag + 0x8C」改成種族名稱與常數名（rndstat.c 的部分 consts_race_id.md 也已交出）。
  - src/ui_menu/promote.c fd2_execute_class_promotion_with_dialog 標頭註解的「dialog substitution sprite id = rt_chars[idx].job_id + 0x96 ("becomes [class]" portrait)」改成「內嵌的職業名稱頁編號」。
- **第 39 張（知識庫翻新）**：assets/text/global_text.md「Page 語意分區」的種族列把索引公式的 archetype_flag 改成 race_id；頁 0x96 同時是種族 0x0A 與職業 0x00 的名稱（兩張表重疊一頁）可以補上。

## 套用

只把字面值換成常數名；FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準，已移動時以「函式名加原文」定位。

### 1. src/include/dialog.h

在 `/* Types, constants, globals and prototypes of the src/dialog/ subsystem. */` 之後、`/* ---- globals ---- */` 之前插入（前後各留一個空行）：

```c
/* Page numbers of FDTXT.DAT entry 0, the game-wide text bank at
 * data_fd2_all_game_text_ptr (page_idx of fd2_display_dialog_scene).
 * A *_BASE constant is the first page of a name table: page = id + base. */
enum game_text_page {
    GAME_TEXT_RACE_NAME_BASE = 0x8C,  /* race name page = race_id + base (0x8D-0x96) */
    GAME_TEXT_JOB_NAME_BASE  = 0x96,  /* job name page = job_id + base (0x96-0xB0) */
    GAME_TEXT_PROMOTE_INTO   = 0x251  /* "promotes into" label drawn between the current and the promoted job name */
};

/* Page numbers of FDTXT.DAT entry 31, the ending text that
 * fd2_play_final_chapter_30_ending loads into data_fd2_current_chapter_text_ptr. */
enum ending_text_page {
    ENDING_TEXT_CHAR_EPILOGUE_BASE = 0x0C  /* a character's epilogue page = char_id + base */
};
```

### 2. src/gfx/rndstat.c

fd2_render_full_char_stat_panel（第 285、289 行）：

- `(uint32)rc->race_id + 0x8c,` → `(uint32)rc->race_id + GAME_TEXT_RACE_NAME_BASE,`
- `(uint32)rc->job_id + 0x96, overlay_buffer + 0x113b,` → `(uint32)rc->job_id + GAME_TEXT_JOB_NAME_BASE, overlay_buffer + 0x113b,`

### 3. src/gfx/rndmenu.c

fd2_render_promote_members_grid（第 795、799 行）：

- `rt_chars[char_idx].race_id + 0x8c,` → `rt_chars[char_idx].race_id + GAME_TEXT_RACE_NAME_BASE,`
- `rt_chars[char_idx].job_id + 0x96,` → `rt_chars[char_idx].job_id + GAME_TEXT_JOB_NAME_BASE,`

fd2_render_promote_candidates_grid（第 907、911、918 行）：

- `rt_chars[char_idx].job_id + 0x96,` → `rt_chars[char_idx].job_id + GAME_TEXT_JOB_NAME_BASE,`
- 獨立一行的引數 `0x251,` → `GAME_TEXT_PROMOTE_INTO,`
- `promo_entry[0] + 0x96,` → `promo_entry[0] + GAME_TEXT_JOB_NAME_BASE,`

### 4. src/ui_menu/promote.c

fd2_execute_class_promotion_with_dialog（第 368 行）：`(uint32)rt_chars[char_idx].job_id + 0x96;` → `(uint32)rt_chars[char_idx].job_id + GAME_TEXT_JOB_NAME_BASE;`。下一行的 `0x253` 不動。

### 5. src/anim/aniend.c

fd2_play_final_chapter_30_ending（第 921、925 行）：

- `(uint32)(party[swap_idx].job_id + 0x96),` → `(uint32)(party[swap_idx].job_id + GAME_TEXT_JOB_NAME_BASE),`
- `i = (uint8)(party[swap_idx].char_id + 0xC);` → `i = (uint8)(party[swap_idx].char_id + ENDING_TEXT_CHAR_EPILOGUE_BASE);`

同一函式的其他頁編號（`10`、`0xB`、`0x2C`、`0x2D`、`char_id + 1`）不動。

### 6. 其他

- src/ 其他檔案的 `0x96`、`0x8C`、`0xC`（延遲毫秒、座標、資料表的值、指標位移等）都不是文字頁，不動。
- tests/ 沒有引用這些字面值的原始碼，不需修改。
- 建置後 FD2.EXE 應與套用前逐 byte 相同；若 0x2C8F2 的 `ADD BL,0xC` 或任何一處 `ADD EAX,imm32` 的編碼有變，回報 blocked，不自行改寫法。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.job_id | 0x96 | 5 | GAME_TEXT_JOB_NAME_BASE | 00018230,0002c8d3,00030b0b,000310b9,0003164a | 職業名稱頁的基底；5 處都是 +0x20 零擴展後加 0x96 當 entry 0 的頁編號 |
| m:f:runtime_char.race_id | 0x8c | 2 | GAME_TEXT_RACE_NAME_BASE | 000181ff,00030ade | 種族名稱頁的基底；2 處都是 +0x1F 零擴展後加 0x8C 當 entry 0 的頁編號 |
| m:f:runtime_char.char_id | 0xc | 1 | ENDING_TEXT_CHAR_EPILOGUE_BASE | 0002c8ef,0002c8f2,0002c912-0002c91c | 結局文字（entry 31）中角色結局段落頁的基底 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000310e5:0 | GAME_TEXT_PROMOTE_INTO | 第 453 則後續事項點名的頁 0x251「轉職成」；不在本單位候選中（param_fd2_display_dialog_scene_1 的候選） |
| I:0003112b:1 | GAME_TEXT_JOB_NAME_BASE | 轉職後職業（轉職表記錄第 1 個 byte）加 0x96，同一個職業名稱頁基底；不在本單位候選中（rest_gfx_rndmenu 的候選） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000181ff:1 | GAME_TEXT_RACE_NAME_BASE | 種族名稱頁的基底；2 處都是 +0x1F 零擴展後加 0x8C 當 entry 0 的頁編號 |
| I:00018230:1 | GAME_TEXT_JOB_NAME_BASE | 職業名稱頁的基底；5 處都是 +0x20 零擴展後加 0x96 當 entry 0 的頁編號 |
| I:0002c8d3:1 | GAME_TEXT_JOB_NAME_BASE | 職業名稱頁的基底；5 處都是 +0x20 零擴展後加 0x96 當 entry 0 的頁編號 |
| I:0002c8f2:1 | ENDING_TEXT_CHAR_EPILOGUE_BASE | 結局文字（entry 31）中角色結局段落頁的基底 |
| I:00030ade:1 | GAME_TEXT_RACE_NAME_BASE | 種族名稱頁的基底；2 處都是 +0x1F 零擴展後加 0x8C 當 entry 0 的頁編號 |
| I:00030b0b:1 | GAME_TEXT_JOB_NAME_BASE | 職業名稱頁的基底；5 處都是 +0x20 零擴展後加 0x96 當 entry 0 的頁編號 |
| I:000310b9:1 | GAME_TEXT_JOB_NAME_BASE | 職業名稱頁的基底；5 處都是 +0x20 零擴展後加 0x96 當 entry 0 的頁編號 |
| I:000310e5:0 | GAME_TEXT_PROMOTE_INTO | 第 453 則後續事項點名的頁 0x251「轉職成」；不在本單位候選中（param_fd2_display_dialog_scene_1 的候選） |
| I:0003112b:1 | GAME_TEXT_JOB_NAME_BASE | 轉職後職業（轉職表記錄第 1 個 byte）加 0x96，同一個職業名稱頁基底；不在本單位候選中（rest_gfx_rndmenu 的候選） |
| I:0003164a:1 | GAME_TEXT_JOB_NAME_BASE | 職業名稱頁的基底；5 處都是 +0x20 零擴展後加 0x96 當 entry 0 的頁編號 |
