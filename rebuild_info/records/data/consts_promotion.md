# consts_promotion
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

轉職規則的數值。本單位沒有資料項目，只有立即數：轉職候選函式 fd2_build_promotion_candidates_with_targets（0x31793）篩選與計算轉職目標用的四個數，以及轉職選單主流程（0x31385）與轉職表存取函式（0x4E48D）中同一個數的另外兩處使用。寫成一個列舉 `enum promotion_rule`，放在 `src/include/common.h`（`runtime_char` 與 `enum char_id` 所在的共用 header；用到這些值的程式分屬 src/ui_menu/ 與 src/table/ 兩個子系統），Ghidra category `/fd2/common`。

「形態」沿用 rebuild_info/records/data/runtime_char.md 與 consts_char_id.md 的說法：`runtime_char` +0x07 `form_id` 的值，與 +0x08 `char_id` 同一個編號空間（0x00–0x1F 角色、0x20–0x43 轉職後的形態、0x44 起是單位）。

### enum promotion_rule

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `PROMOTABLE_FORM_COUNT` | 0x12（18） | 可以轉職的基本形態個數：`form_id` 有號大於等於它就不是候選（0x317DE `MOVZX EBX,byte ptr [ESI+0x7]`、0x317EB `CMP EBX,0x12`、0x317EE `JGE 0x317ba`）。通過的 `form_id` 在 0x3180A 直接當 0x526A7 `data_fd2_ui_per_basic_portrait_class_change_key_item_id_table`（18 byte）的索引，所以它也是這張表的長度 |
| `PROMOTION_MIN_LEVEL` | 0x14（20） | 可以轉職的最低等級：+0x21 `level` 有號小於它就不是候選（0x317E2 `MOVZX EAX,byte ptr [ESI+0x21]`、0x317E6 `CMP EAX,0x14`、0x317E9 `JL 0x317ba`） |
| `PROMOTED_FORM_BASE` | 0x20 | 第一個轉職後的形態。基本形態 b 預設的轉職目標是 b + 0x20（0x31800 `MOV DL,BL`、0x31802 `ADD DL,0x20`、0x31805-0x31808 寫進第 2 個參數的緩衝區）；轉職表 0x615FE `data_fd2_battle_class_promotion_data_table` 以「形態 − 0x20」為索引（0x4E490 讀參數、0x4E493 `SUB EAX,0x20`、0x4E496 `SHL EAX,0x1`、0x4E498-0x4E49E 加表基底） |
| `PROMOTED_FORM_KEY_ITEM_BASE` | 0x32 | 持有該形態的轉職道具時，基本形態 b 的轉職目標改成 b + 0x32（0x3180A-0x31816 以表中的道具編號呼叫 0x31860 fd2_find_inventory_slot_with_item、0x3181E `CMP EAX,-0x1`、0x31821 `JZ` 沒有就跳過、0x31823 `MOV AL,BL`、0x31825 `ADD AL,0x32`、0x31827 覆寫同一格）。轉職選單主流程以同一個數判斷要不要消耗道具：選定的目標形態有號小於 0x32 就不消耗（0x3151A `CMP dword ptr [ESP+0x40],0x32`、0x3151F `JL 0x31540`），否則以角色的 `form_id` 查同一張道具表、找出並移除該道具（0x31521-0x31538） |

- 0x20 的兩處（0x31802 的加法、0x4E493 的減法）是同一個數的兩個方向：候選函式用「基本形態 + 0x20」算出目標形態，存取函式用「目標形態 − 0x20」找回表中的項目（0x31565-0x31569 把候選函式給的目標形態原樣傳進 0x4E48D），用同一個名稱。
- 0x32 的兩處（0x31825 的加法、0x3151A 的比較）也是同一個數：候選函式用它算出持道具的目標形態，主流程用它認出「這個目標是持道具才有的」。0x3151A 與 0x4E493 不在本單位的候選中（分別是 rest_ui_menu_promote、params_table_table 的候選），由本單位認領，寫在「個別決定」，讓同一個數只有一個名稱。
- 四個值互不相同，放在同一個列舉不會有 Ghidra 同值名稱只顯示一個的問題。0x12、0x20、0x32 不放進 consts_char_id 的 `enum char_id` 或 `char_id_range`：它們不是某個形態的編號，而是轉職規則用來算形態編號的數（個數與兩段的起點）；0x32 同時也是 `enum char_id` 中某個形態的值域內的數（0x32 = 索爾持道具的轉職形態），放進 `char_id` 會與形態常數混淆。
- 轉職後的形態分成兩段各 18 個（0x20–0x31 預設轉職、0x32–0x43 持道具轉職），0x32 = 0x20 + 0x12、轉職表 36 筆 = 2 × 18、下一個數 0x44 正好是 `UNIT_ID_BASE`（consts_char_id.md）。「原作者把 0x32 寫成 0x20 + 0x12」是推論：asm 中 0x32 是獨立的立即數（0x31825、0x3151A），沒有由兩個數相加的指令，所以 `PROMOTED_FORM_KEY_ITEM_BASE` 的值寫成字面 0x32，不寫成運算式。
- 候選函式的其他立即數不屬於本單位：排除的形態 7（0x317F0，`CHAR_LANCELOT`）、另查道具的形態 9（0x31829，`CHAR_YUNI`）、悠妮持有道具 0x5A 時固定的目標形態 0x34（0x31846，`CHAR_YUNI_SUMMONER`）由 consts_char_id 定名；道具編號 0x5A（0x3182E、0x31516）是道具 ID。
- 0x34 落在持道具那一段（0x32 + 2，也就是鐵諾的位置；道具表第 2 項是 0xFF，read_memory 0x526A7），所以主流程必須先比 0x34（0x3150F-0x31516 改推道具 0x5A）、再比 0x32；這是讀 asm 與表內容的結論，「鐵諾沒有持道具的轉職，所以這一格讓給悠妮」是推論。

## 型別、長度、邊界與依據

- 四個常數都是整數常數，依 src_conventions.md 寫成 enum 常數。沒有任何儲存宣告成這個 enum：`runtime_char.level` 是數值，`runtime_char.form_id` 的 enum 是 `char_id`（consts_char_id.md），所以不加 `/* enum promotion_rule */` 註明，版面不受影響。Ghidra 端由腳本取放得下的最小大小。
- 號性：
  - 0x317E9 是有號 `JL`（等級由 MOVZX 讀成 32 bit 後比較）。9.5a 把沒有負值成員的 enum 常數當無號（src_conventions.md「enum 常數用在有號比較時要轉型」），所以 src/ 寫成 `level >= (int)PROMOTION_MIN_LEVEL`。
  - 0x317EE 是有號 `JGE`，但 src/ 現在寫成 `(uint32)portrait_id < 0x12`（左邊已是 uint32，比較本來就是無號）。本次只把字面值換成常數名、不改比較的型別：uint32 與 enum 常數比較仍是無號，指令應與套用前相同。把它改成與原版相同的有號比較是逐函式改寫的事（見「交出的事項」）。
  - 0x3151F 是有號 `JL`（`CMP dword ptr [ESP+0x40],0x32`），src/ 現在寫成 `class_id > 0x31`（`class_id` 是 uint32）。本次寫成 `class_id > PROMOTED_FORM_KEY_ITEM_BASE - 1`（編譯期摺成 0x31，比較的型別不變），與 consts_char_id.md 對 `> (int)UNIT_ID_BASE - 1` 的處理相同；改成 `>=` 的有號比較交給逐函式改寫。
  - 0x31802、0x31825 是 8 bit 的加法（`ADD DL,0x20`、`ADD AL,0x32`），0x4E493 是 32 bit 的減法；加減的指令不受常數號性影響。
- 邊界：
  - 候選條件是 `level >= 20` 且 `form_id < 0x12` 且 `form_id != 7`（0x317E6-0x317F3），三個都不成立就跳回 0x317BA 換下一個角色。
  - 目標形態的值域：預設 0x20–0x31（b = 0–0x11 加 0x20），持道具 0x32–0x43，加上悠妮的 0x34；最大 0x43，轉職表索引最大 0x23，在 36 筆之內（表長見 rebuild_info/records/data/object3_00060000.md）。
  - 主流程的 0x3151A 比較的是 32 bit 的區域變數（0x31495 `MOVZX EAX,byte ptr [ESP+EAX*1]` 讀出目標形態、0x31499 存進 [ESP+0x40]），值域同上，有號與無號比較的結果相同。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

- 511：成立。fd2_run_class_promotion_menu_main 的框架 −0x54 陣列（0x31396-0x3139E 以位址傳給候選函式當第 2 個參數）與 [ESP+0x40]（0x31495-0x31499 從該陣列讀出）存的是轉職的目標形態，不是職業編號：0x31576 `MOV AL,byte ptr [ESP+0x40]`、0x3157A `MOV byte ptr [ESI+0x7],AL` 把它寫進 `runtime_char` +0x07 `form_id`；真正的職業編號是另外從轉職表讀出來的（0x31565-0x31573：以它查表、第 0 byte 寫進 +0x20 `job_id`）。統一的說法是「目標形態」，識別字用 `target_form`：
  - promote.c fd2_run_class_promotion_menu_main 的 `target_classes` → `target_forms`、`class_id` → `target_form`；
  - fd2_build_promotion_candidates_with_targets 的參數 `out_targets` → `out_target_forms`、區域變數 `portrait_id` → `form_id`（後者 consts_char_id.md 已交出）；
  - fd2_promote_member_select_loop 的參數 `target_class_list_ptr` → `target_form_list`；
  - fd2_render_promote_candidates_grid 的參數 `promotion_target_list` → `target_form_list`；
  - fd2_get_class_promotion_data_entry 的參數 `class_id` → `form_id`；
  - fd2_play_class_promotion_cinematic 的參數 `target_class_id` → `target_form`（0x3154C-0x31551 傳入的是同一個 [ESP+0x40]）。
  
  本單位只定名稱；參數與區域變數的改名連同各函式標頭註解的改寫交給第 36 張（這則後續事項同時分派給第 32、36 張），見「交出的事項」。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「交出的事項」（轉職候選 0x317EB-0x31829 一項）與「決定」退回的四組（`m:f:runtime_char.form_id` 值 0x12、0x20、0x32 各 1 筆，`m:f:runtime_char.level` 值 0x14 共 1 筆）：四筆都讀過 asm，全部認領，見「決定」。
- rebuild_info/records/data/consts_char_id.md「交出的事項」（consts_promotion 一項，位址 0x31802、0x31825、0x317EB、0x615FE）：形態位移 0x20／0x32 與基本形態上限 0x12 已定名；本單位沒有為其他轉職形態取 `CHAR_<角色>_<職業>` 的名稱（程式碼沒有以字面值使用其他形態）。形態→職業的表 0x615FE 的索引基底（0x4E493）由本單位認領成 `PROMOTED_FORM_BASE`。

## 重大翻案

- src/ 的註解把目標形態 0x34 叫「劍士／Lord」、把道具 0x5A 叫「Sword」（promote.c 主流程標頭第 6 步、src/table/uitab.c 道具表註解、src/table/btltab3.c 轉職表註解），其實 0x34 是悠妮轉職成召喚師的形態，0x5A 是道具精靈契印：只有形態 9（悠妮）持有道具 0x5A 時才會得到目標 0x34（0x31829-0x31846），轉職表中 0x34 那一筆的職業是 0x15 召喚師（read_memory 0x615FE 第 20 筆，0x4E493-0x4E49E）。
- src/ 把轉職目標叫「目標職業」（`target_classes`、`class_id`、`target_class_id`），其實它是轉職後的角色形態編號，轉職時直接寫進角色的 +0x07（0x31576-0x3157A）；職業是另外查表得到的（0x31565-0x31573）。
- 第 1 階段紀錄把 0x31802 與 0x4E493 的 0x20 寫成兩種東西（「頭像 ID 的位移」與「轉職類別表的第一個類別編號」），其實是同一個數：第一個轉職後形態的編號（0x31802 加上去、0x4E493 減回來，中間由 0x31565-0x31569 原樣傳遞）。

## 交出的事項

- **rest_ui_menu_promote**：I:0003151a:1（fd2_run_class_promotion_menu_main 0x3151A `CMP dword ptr [ESP+0x40],0x32`）已由本單位認領成 `PROMOTED_FORM_KEY_ITEM_BASE`，該單位的決定把這一筆寫成 `-`、說明以 `→ consts_promotion` 開頭。同函式 0x3150F 的 0x34 依 consts_char_id.md 是 `CHAR_YUNI_SUMMONER`，0x31516 與候選函式 0x3182E 的 0x5A 是道具精靈契印（assets/proper_nouns.md 的 `SPIRIT_PACT_SEAL`），本單位沒有認領。
- **params_table_table**：I:0004e493:1（fd2_get_class_promotion_data_entry 0x4E493 `SUB EAX,0x20`）已由本單位認領成 `PROMOTED_FORM_BASE`，該單位的決定把這一筆寫成 `-`、說明以 `→ consts_promotion` 開頭。
- **object2_00052539**：0x526A7 `data_fd2_ui_per_basic_portrait_class_change_key_item_id_table` 的長度 18 就是 `PROMOTABLE_FORM_COUNT`（0x317EB-0x317EE 擋住索引、0x3180A 與 0x31525 讀表），宣告可以寫成 `[PROMOTABLE_FORM_COUNT]`；表名中的 `basic_portrait` 指的是基本形態（索引是 `form_id`，0x317DE、0x31521），要不要改名由該單位決定。該表的註解把 0x5A 叫 Sword、把 0x34 叫 class，見「重大翻案」。
- **第 36 張（逐函式改寫）**：
  - 後續事項 511 的改名（名稱見「後續事項」）：promote.c 的 `target_classes`／`class_id`／`out_targets`／`target_class_list_ptr`、src/gfx/rndmenu.c 的 `promotion_target_list`、src/table/table.c 的 `class_id`、src/anim/anispell.c 的 `target_class_id`，以及對應的 header 原型與 Ghidra 的參數、區域變數（0x31385 的 `target_class`、`target_classes`）。
  - src/ui_menu/promote.c fd2_build_promotion_candidates_with_targets 的 `(uint32)portrait_id < 0x12` 在原版是有號比較（0x317EB `CMP EBX,0x12`、0x317EE `JGE`）；fd2_run_class_promotion_menu_main 的 `class_id > 0x31` 在原版是 `CMP dword ptr [ESP+0x40],0x32`／`JL`（0x3151A-0x3151F），應寫成有號的 `>= (int)PROMOTED_FORM_KEY_ITEM_BASE`。
  - 「重大翻案」列出的註解：promote.c 主流程標頭第 6 步的「class_id==0x34 (劍士/Lord direct path) consumes Sword(0x5A)」、候選函式標頭的「default tier-1 upgrade」「alt advanced-tier branch」，src/table/uitab.c 道具表註解的「carrying Sword 0x5A also unlocks class 0x34」，src/table/btltab3.c 轉職表註解的「0x34 (Lord)」「target_class_id」，src/table/table.c 存取函式標頭的「class_id >= 0x20」，改用形態的說法與常數名。
- **第 39 張（知識庫翻新）**：知識庫中把轉職目標寫成職業或頭像編號、把 0x34／0x5A 寫成劍士／Sword 的說法，依「重大翻案」核對（0x31829-0x31846、0x31565-0x3157A）。

## 套用

只把字面值換成常數名，FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；已移動或同一行已被其他單位改過時，以「函式名加原文」定位，只換本紀錄指明的那個字面值，同一行的其他字面值不動。

### 1. src/include/common.h

在 `/* Chapter count */` 那一行之前插入（前後各空一行；其他單位已在同一個位置插入的 enum 保留，本段接在它們之後）：

```c
/* Class-promotion rules. A form is a value of runtime_char.form_id (enum
 * char_id): forms 0x00-0x11 are the basic forms that can promote, 0x20-0x31
 * their default promoted forms and 0x32-0x43 the promoted forms reached with a
 * key item. */
enum promotion_rule {
    PROMOTABLE_FORM_COUNT       = 0x12, /* 18 basic forms; entries of data_fd2_ui_per_basic_portrait_class_change_key_item_id_table */
    PROMOTION_MIN_LEVEL         = 0x14, /* 20: lowest runtime_char.level that can promote */
    PROMOTED_FORM_BASE          = 0x20, /* first promoted form: basic form + this is the default promotion; index base of data_fd2_battle_class_promotion_data_table */
    PROMOTED_FORM_KEY_ITEM_BASE = 0x32  /* basic form + this is the promotion of a unit that holds its key item; a promotion to a form from here on consumes the item */
};
```

### 2. src/ui_menu/promote.c，fd2_build_promotion_candidates_with_targets

- 第 461 行：`if (rt_chars[char_idx].level >= 0x14 &&` → `if (rt_chars[char_idx].level >= (int)PROMOTION_MIN_LEVEL &&`
- 第 462 行：`(uint32)portrait_id < 0x12 &&` 中的 `0x12` → `PROMOTABLE_FORM_COUNT`（同一行的 `portrait_id != 7`，或已被 consts_char_id 改成的 `CHAR_LANCELOT`，不動）
- 第 464 行：`out_targets[count] = portrait_id + 0x20;` → `out_targets[count] = portrait_id + PROMOTED_FORM_BASE;`
- 第 468 行：`out_targets[count] = portrait_id + 0x32;` → `out_targets[count] = portrait_id + PROMOTED_FORM_KEY_ITEM_BASE;`
- 不改：同函式的 `portrait_id == 9`、`0x5a`、`0x34`、`0xffffffff`、`-1`，以及標頭註解。
- 第 461 行換成常數後若 FD2.EXE 改變（比較的號性變了），確認 `(int)` 轉型有寫上；第 464、468 行若使 FD2.EXE 改變，把右邊寫成 `(uint8)(portrait_id + <常數>)` 再試，仍不相同就還原該行並回報。

### 3. src/ui_menu/promote.c，fd2_run_class_promotion_menu_main

- 第 606 行：`else if (class_id > 0x31) {` → `else if (class_id > PROMOTED_FORM_KEY_ITEM_BASE - 1) {`
- 不改：第 602 行的 `class_id == 0x34`、第 603 行的 `0x5a`，以及標頭註解。

### 4. src/table/table.c，fd2_get_class_promotion_data_entry

- 第 112 行：`+ (class_id - 0x20) * 2;` → `+ (class_id - PROMOTED_FORM_BASE) * 2;`
- 若 FD2.EXE 改變，寫成 `(class_id - (int)PROMOTED_FORM_BASE) * 2` 再試，仍不相同就還原並回報。
- 不改：標頭註解與 `* 2`。

### 5. 其他

- 兩個 .c 檔都 include `fd2.h`，由它帶入 `common.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 不改的地方：src/table/uitab.c 的 `[18]`、src/table/btltab3.c 與 src/include/table.h 的 `[36]`（屬其他單位的資料物件，見「交出的事項」）；各檔註解中的 0x12、0x14、0x20、0x32；其他函式中同值而無關的字面值（例如 `fd2_display_dialog_scene` 的參數 0x13、0x4c，章節編號 0x12、0x14）。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `promotion_rule`（`/fd2/common`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.form_id | 0x12 | 1 | PROMOTABLE_FORM_COUNT | 000317de, 000317eb, 000317ee, 0003180a | 可以轉職的基本形態個數 18：form_id 大於等於它就不是候選；也是轉職道具表的長度 |
| m:f:runtime_char.form_id | 0x20 | 1 | PROMOTED_FORM_BASE | 00031800-00031808 | 第一個轉職後形態的編號：基本形態加上它是預設的轉職目標 |
| m:f:runtime_char.form_id | 0x32 | 1 | PROMOTED_FORM_KEY_ITEM_BASE | 0003180a-00031827 | 持有轉職道具時，基本形態加上它是轉職目標 |
| m:f:runtime_char.level | 0x14 | 1 | PROMOTION_MIN_LEVEL | 000317e2, 000317e6, 000317e9 | 可以轉職的最低等級 20 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0003151a:1 | PROMOTED_FORM_KEY_ITEM_BASE | 不在候選中：轉職選單主流程以同一個數判斷目標形態是不是持道具才有的，小於它就不消耗道具（0x31495-0x31499、0x3151A、0x3151F、0x31521-0x31538） |
| I:0004e493:1 | PROMOTED_FORM_BASE | 不在候選中：轉職表的索引是「形態 − 第一個轉職後形態」（0x4E490-0x4E49E；形態由 0x31565-0x31569 原樣傳入） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0003151a:1 | PROMOTED_FORM_KEY_ITEM_BASE | 不在候選中：轉職選單主流程以同一個數判斷目標形態是不是持道具才有的，小於它就不消耗道具（0x31495-0x31499、0x3151A、0x3151F、0x31521-0x31538） |
| I:000317e6:1 | PROMOTION_MIN_LEVEL | 可以轉職的最低等級 20 |
| I:000317eb:1 | PROMOTABLE_FORM_COUNT | 可以轉職的基本形態個數 18：form_id 大於等於它就不是候選；也是轉職道具表的長度 |
| I:00031802:1 | PROMOTED_FORM_BASE | 第一個轉職後形態的編號：基本形態加上它是預設的轉職目標 |
| I:00031825:1 | PROMOTED_FORM_KEY_ITEM_BASE | 持有轉職道具時，基本形態加上它是轉職目標 |
| I:0004e493:1 | PROMOTED_FORM_BASE | 不在候選中：轉職表的索引是「形態 − 第一個轉職後形態」（0x4E490-0x4E49E；形態由 0x31565-0x31569 原樣傳入） |
