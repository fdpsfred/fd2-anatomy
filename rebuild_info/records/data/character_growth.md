# character_growth
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`character_growth` 是成長表 `data_fd2_battle_character_growth_table`（0x620A1，68 筆；全域本身由 `object3_00060000` 定型為 `const character_growth[68]`）的一筆 11 byte 記錄。全部存取都經由 fd2_get_char_growth_entry（0x4E4D1：編號 × 0xB + 0x620A1，0x4E4D7-0x4E4E4）回傳的該筆位址；它有 4 個呼叫點（0x10E3A、0x112E2、0x1E2FD、0x3162A），每個呼叫點之後對回傳指標的使用都已逐條讀過，沒有任何寫入。

### 版面（定案）

記錄是 5 組「成長範圍」加 1 個 byte。成長範圍是 2 byte 的子記錄，另立 struct `stat_growth_range`：

| 位移 | 長度 | 欄位 | src/ 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0 | 1 | `min` | uint8 | 該能力每級成長的最小值。fd2_roll_stat_gain_and_show_message 零擴展讀出（0x1E53F），是增量的基底（0x1E558） |
| +1 | 1 | `max` | uint8 | 成長的上界，不含此值（最大成長 = `max` − 1）。零擴展讀出後減去 `min` 得範圍（0x1E542-0x1E546）；範圍為 0 時增量就是 `min`（0x1E548 JZ），否則是 `min` 加上亂數除以範圍的餘數（0x1E54A-0x1E558） |

`character_growth`：

| 位移 | 長度 | 欄位 | src/ 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0 | 2 | `ap` | stat_growth_range | AP 的成長範圍。建立角色時 `ap.min` × 等級加上基礎值（0x10E87-0x10E93、0x113D9-0x113E8）；升級與轉職時整組的位址傳給擲骰函式，結果加到 `runtime_char` +0x37（0x1E457-0x1E45F、0x31694-0x31699） |
| +2 | 2 | `dp` | stat_growth_range | DP 的成長範圍。`dp.min` × 等級（0x10E97-0x10EA3、0x113F0-0x11400）；位址 +2 傳給擲骰函式，結果加到 +0x39（0x1E46D-0x1E479、0x316A7-0x316AF） |
| +4 | 2 | `dx` | stat_growth_range | DX 的成長範圍。`dx.min` × 等級（0x10EAD-0x10EB9、0x11412-0x11422）；位址 +4 傳給擲骰函式，結果加到 +0x3E（0x1E487-0x1E493、0x316BD-0x316C5） |
| +6 | 2 | `hp` | stat_growth_range | HP 上限的成長範圍。`hp.min` ×（等級 − 1）加上基礎 HP（0x10E42-0x10E54、0x112F6-0x1130A）；位址 +6 傳給擲骰函式，結果加到 +0x42（0x1E4A1-0x1E4AD、0x316D3-0x316DB） |
| +8 | 2 | `mp` | stat_growth_range | MP 上限的成長範圍。`mp.min` ×（等級 − 1）加上基礎 MP（0x10E58-0x10E65、0x1130E-0x1131B）；位址 +8 傳給擲骰函式，結果加到 +0x46（0x1E4BB-0x1E4C7、0x316E9-0x316F1） |
| +10 | 1 | `spell_learning_idx` | uint8 | 法術學習表 `data_fd2_battle_spell_learning_table` 的索引；0xFF（`SPELL_LEARNING_IDX_NONE`）表示升級時不學法術（0x1E4D5-0x1E4DE），否則原樣傳給 fd2_get_spell_learning_entry（0x1E4E4-0x1E4E5） |

```c
typedef struct {
    uint8  min;                 /* +0  smallest gain */
    uint8  max;                 /* +1  exclusive upper bound of the gain (largest gain + 1); equal to min = the gain is always min */
} stat_growth_range;

typedef struct {
    stat_growth_range ap;       /* +0  AP */
    stat_growth_range dp;       /* +2  DP */
    stat_growth_range dx;       /* +4  DX */
    stat_growth_range hp;       /* +6  HP maximum */
    stat_growth_range mp;       /* +8  MP maximum */
    uint8  spell_learning_idx;  /* +10 index into data_fd2_battle_spell_learning_table; SPELL_LEARNING_IDX_NONE = learns no spell */
} character_growth;

enum spell_learning_idx_sentinel {
    SPELL_LEARNING_IDX_NONE = 0xFF  /* character_growth.spell_learning_idx: the form learns no spell on level-up */
};
```

### 裁決

- **5 組 (min, max) 拆成子記錄 struct，不攤平成 10 個 byte 欄位**：fd2_roll_stat_gain_and_show_message 的第 2 個參數是「一組成長範圍」的位址，函式內只以 +0、+1 讀它（0x1E537、0x1E53F、0x1E542），不知道是哪一項能力；兩個呼叫者各 5 次把記錄位址 +0、+2、+4、+6、+8 傳進去（0x1E457／0x1E471／0x1E48B／0x1E4A5／0x1E4BF、0x31694／0x316A7／0x316BD／0x316D3／0x316E9）。所以 2 byte 一組是程式實際使用的單位（src_conventions.md「元素是一筆多欄位記錄時，宣告成記錄 struct」）；原本的 `ap_min`／`ap_max` 等 10 個欄位改成 `ap`／`dp`／`dx`／`hp`／`mp` 五個 `stat_growth_range`。
- **五組不宣告成陣列**：沒有任何指令以索引存取這五組；兩個建立角色的函式以固定位移分別讀 +0、+2、+4（乘等級）與 +6、+8（乘等級 − 1），用法依能力而異，所以保留五個具名欄位。
- **`max` 的名稱**：沿用知識庫與原欄位的 `_max`，註解寫明是不含的上界。依據是 0x1E546 的 `SUB ESI,EBP` 與 0x1E554 的 `IDIV ESI`：餘數落在 0～（`max` − `min` − 1）。
- **`*.max` 只有擲骰函式讀**：四個呼叫者中沒有任何指令以固定位移讀 +1、+3、+5、+7、+9；建立角色（0x10E42-0x10EB9、0x112F6-0x11422）只用五個 `min`。
- **號性**：每一個讀取都是零擴展（`MOVZX`：0x10E42、0x10E58、0x10E87、0x10E97、0x10EAD、0x112F6、0x1130E、0x113D9、0x113F0、0x11412、0x1E4D5、0x1E53F、0x1E542），全部 `uint8`。
- **索引是角色編號（形態編號），範圍 0x00–0x43**：升級與轉職傳的是 `runtime_char` +0x07 `form_id`（0x1E2F8-0x1E2FD、0x31625-0x3162A）；fd2_init_runtime_char_from_base_growth 傳它的角色編號參數（0x112DE-0x112E2）；fd2_init_runtime_char_for_battle 只在出場紀錄的角色編號有號小於 0x44 時才走這條路（0x10D99-0x10D9E、0x10E36-0x10E3A）。表有 68 = 0x44 筆，正好涵蓋 0x00–0x1F 角色與 0x20–0x43 轉職後的形態（編號空間見 rebuild_info/records/data/consts_char_id.md）。header 註解改寫成「indexed by form id」。
- **哨兵值 0xFF 具名**：`spell_learning_idx` 與 0xFF 比較（0x1E4D9）是這個欄位專屬的哨兵，定為 `SPELL_LEARNING_IDX_NONE`，放在單一成員的 `enum spell_learning_idx_sentinel`。欄位不加 `/* enum */` 註明：欄位的值是表的索引（0～19），不是這個 enum 的值集合。
- **存取函式的回傳型別**：fd2_get_char_growth_entry 回傳的位址在全部 4 個呼叫點都只依這個版面使用，回傳型別改成 `const character_growth *`；fd2_roll_stat_gain_and_show_message 的第 2 個參數改成 `const stat_growth_range *`（參數名 `growth_pair` 不動），呼叫端改成以欄位名讀取與取址（見「套用」）。
- **0x44 不屬於本物件**：0x10D99 的 0x44 是角色編號與單位編號的分界，即 consts_char_id 已定義的 `UNIT_ID_BASE`；這筆（I:00010d99:1）已不在本單位候選中，src/battle/btl_init.c 也已寫成 `UNIT_ID_BASE`。

## 型別、長度、邊界與依據

- 記錄大小 11 byte：fd2_get_char_growth_entry 以 0xB 乘編號（0x4E4D7-0x4E4DC）後加上 0x620A1（0x4E4DE-0x4E4E4）。表共 748 byte = 68 筆。`ASSERT_SIZE(character_growth, 11)`、`ASSERT_SIZE(stat_growth_range, 2)` 與各 `ASSERT_OFFSET` 的值取自上表的 asm 存取位移。
- `stat_growth_range.min`（+0，byte）：`MOVZX EBP,byte ptr [EAX]`（0x1E53F）。
- `stat_growth_range.max`（+1，byte）：`MOVZX ESI,byte ptr [EAX+0x1]`（0x1E542）。
- `ap.min`（+0）：`MOVZX CX,byte ptr [EAX]`（0x10E87）、`MOVZX AX,byte ptr [EAX]`（0x113D9）。
- `dp.min`（+2）：`MOVZX CX,byte ptr [EAX+0x2]`（0x10E97）、`MOVZX AX,byte ptr [EAX+0x2]`（0x113F0）。
- `dx.min`（+4）：`MOVZX AX,byte ptr [EAX+0x4]`（0x10EAD、0x11412）。
- `hp.min`（+6）：`MOVZX EBP,byte ptr [EAX+0x6]`（0x10E42）、`MOVZX EBX,byte ptr [EAX+0x6]`（0x112F6）。
- `mp.min`（+8）：`MOVZX EBP,byte ptr [EAX+0x8]`（0x10E58）、`MOVZX EAX,byte ptr [EAX+0x8]`（0x1130E）。
- `spell_learning_idx`（+10，byte）：`MOVZX EAX,byte ptr [EAX+0xa]`（0x1E4D5），`CMP EAX,0xff`（0x1E4D9）。
- 五組的位址：`LEA EAX,[EDI+0x2]`／`[EDI+0x4]`／`[EDI+0x6]`（0x316A7、0x316BD、0x316D3）、`ADD EDI,0x8`（0x316E9）、`ADD EAX,0x2`／`0x4`／`0x6`／`0x8`（0x1E471、0x1E48B、0x1E4A5、0x1E4BF）；+0 那一組直接推入記錄位址（0x1E457、0x31694）。
- 表的前 4 筆讀自 FD2.LE 0x620A1 起的 44 byte（`06 08 04 06 02 03 08 0c 00 00 ff`、`07 0a 04 06 01 03 0a 0f 00 00 ff`、`06 09 04 06 02 03 07 0c 00 00 ff`、`06 08 05 07 01 01 0c 10 00 00 ff`），與 `src/table/btltab3.c` 的初始值相同；其中編號 3 那一筆（第 4 筆）的 DX 是 `01 01`（`max` 等於 `min`，固定成長 1），四筆的 MP 都是 `00 00`（固定 0）。

## 後續事項

- 本單位沒有第 1 階段留下的後續事項（followups.tsv 是空的）。
- 別的單位交來的事項（以單位名稱 `character_growth` 與本單位全部 22 筆候選的 key、位址搜尋已提交設計紀錄的「交出的事項」）：
  - 來源 `rebuild_info/records/data/consts_char_id.md`「src/ 中同值、尚未讀 asm 的寫法」點名的 src/battle/btl_init.c 的 `< 0x44`（即本單位候選 I:00010d99:1，0x10D99）：讀 asm 確認是同一個常數。0x10D7F 把出場紀錄 +0x01 的角色編號零擴展後存到 [ESP+8]（0x10D86），0x10D99 `CMP dword ptr [ESP+0x8],0x44`、0x10D9E `JL 0x10E28`：有號小於 0x44 走 `character_base`／`character_growth` 表，否則 0x10DA8 `SUB EAX,0x44` 後傳給 fd2_get_enemy_data_entry（0x10DAC）。這與 `UNIT_ID_BASE` 的定義（第一個單位編號；減去它是 `enemy_data` 表的索引）相同，所以不在本單位另立常數；這筆已改由別的單位認領，src/battle/btl_init.c 第 130、151 行已寫成 `UNIT_ID_BASE`，不必再處理。
  - 來源 `rebuild_info/records/data/consts_char_id.md`「第 39 張（知識庫翻新）」提到「成長表的索引就是形態編號」：確認，依據見「裁決」的「索引是角色編號」（0x1E2F8-0x1E2FD、0x31625-0x3162A）。
  - 來源 `rebuild_info/records/data/object3_00060000.md`「元素 struct 各自屬於同名的 struct 單位」與其「### 手動」的 Ghidra 型別改名（`/char_growth_entry` 改名 `character_growth`）：Ghidra 現在的型別是根 category 的 `character_growth`（11 byte，欄位名 `bAP_min`…`bSpell_learning_idx`），本單位的套用由此接續。

## 重大翻案

無

## 交出的事項

- 給 `rest_battle_btl_turn`：（1）I:0001e4d9:1（fd2_process_xp_and_level_up_for_char，0x1E4D9 `CMP EAX,0xff`）是 `character_growth.spell_learning_idx` 的哨兵，已由本單位認領為 `SPELL_LEARNING_IDX_NONE`（「個別決定」），該單位不必再處理。（2）fd2_roll_stat_gain_and_show_message 的函式標頭仍以 `growth_pair[0]`、`growth_pair[1]`、「2-byte char_growth_entry stat field」描述參數，改寫該函式時改成 `stat_growth_range` 的欄位名；本單位不動函式標頭。
- 給 `rest_battle_btl_turn`（續）：（3）fd2_process_xp_and_level_up_for_char（0x1E292）的 Ghidra plate 仍寫 `pGrowth = fd2_get_char_growth_entry(bPortrait_id)` 與 `pGrowth+6`、`pGrowth+8`（ghidra_snapshot/comments.txt 第 6294-6308 行），改寫該函式時改成以 `form_id`（runtime_char +0x07，0x1E2F8-0x1E2FD）查表，各組寫 `&pGrowth->ap`…`&pGrowth->mp`。
- 給 `rest_ui_menu_promote`：fd2_execute_class_promotion_with_dialog（0x31602）的函式標頭：（1）`src/ui_menu/promote.c` 第 313-315 行 `growth = fd2_get_char_growth_entry(rt_chars[idx].portrait_id) -> pointer to this (new) class's growth table row (5 (min,max) byte pairs: AP, DP, DX, HP, MP)`：查表用的是 runtime_char +0x07 的形態編號 `form_id`（0x31625-0x3162A，src/ 同函式第 364 行已寫 `form_id`），回傳的是新形態的 `character_growth` 記錄（`ap`、`dp`、`dx`、`hp`、`mp` 五個 `stat_growth_range`）；（2）第 326-330 行的 `growth+0`～`growth+8` 改成 `&growth->ap`、`&growth->dp`、`&growth->dx`、`&growth->hp`、`&growth->mp`（0x31694、0x316A7、0x316BD、0x316D3、0x316E9）；（3）同函式的 Ghidra plate（ghidra_snapshot/comments.txt 第 15466 行 `fd2_get_char_growth_entry(rt_chars[idx].bPortrait_id)`、第 15473-15474 行 `growth+6`、`growth+8`）一併改。
- 給編排者（沒有單位負責 `src/table/table.c` 的存取函式）：fd2_get_char_growth_entry（0x4E4D1）的函式標頭，`src/table/table.c` 第 66-67 行 `Returns pointer to character_growth_table[idx] (idx = character/portrait id)`：索引是形態編號 0x00–0x43（0x1E2F8-0x1E2FD、0x31625-0x3162A、0x112DE-0x112E2），回傳 `&data_fd2_battle_character_growth_table[idx]`（0x4E4D7-0x4E4E4）。同函式的 Ghidra plate（ghidra_snapshot/comments.txt 第 27700-27712 行）也以 `bAP_min`…`bMP_max`、「portrait_id, 0..0x43 = 68 portraits」、「Returns byte *」描述，要一併改成 `character_growth` 的欄位與形態編號。
- 給 `character_base`：0x61DA1 的 PRE 註解除了本單位在「### 手動」改的三處成長表引用以外，仍用舊型別名 `char_base_entry` 與舊欄位名 `bRA`（ghidra_snapshot/comments.txt 第 42633、42647 行），EOL 註解（第 42629 行）寫著 `char_base_entry[N] (N TBD)` 與已不存在的路徑；屬 character_base 的表註解。
- 給 `rest_battle_btl_init`：fd2_init_runtime_char_for_battle 與 fd2_init_runtime_char_from_base_growth 中 `pBase`、`pSlot` 仍是 `uint8 *` 加位移（屬於 `character_base`、`runtime_char`）；本單位只把 `pGrowth` 改成 `const character_growth *`。
- 給 `spell_learning_entry` 的擁有者 `object3_00060000`：`table.h` 中 `spell_learning_entry` 區塊註解的「indexed by character_growth.spell_learning_idx」仍然成立，欄位名沒有變，不必修改。
- 給編排者（知識庫與工具）：欄位改名（`ap_min`／`ap_max` 等 10 個欄位改成 `ap`／`dp`／`dx`／`hp`／`mp` 五個 `stat_growth_range`，子欄位 `min`／`max`）、新常數 `SPELL_LEARNING_IDX_NONE`、索引是形態編號（0x00–0x43）要反映到 `assets/tables/character_growth.md`（欄位表、Ghidra type 的名稱 `char_growth_entry[68]` 已是 `character_growth[68]`）、`assets/tables/_index.md` 中列出 `ap_min / ap_max / …` 欄名的一列，以及 `tools/src_refine/data/src_info.json` 中描述 `character_growth` 欄位的文字。套用者的提交範圍不含 `assets/`。

## 套用

src/ 的修改只有 struct 重切與欄位改名、新增一個 enum 常數、存取函式的回傳型別與擲骰函式的參數型別，以及呼叫端把位移索引換成欄位名；不改任何運算。FD2.EXE 預期不變，以 `apply.py gate` 判定。函式標頭註解一律不動（Ghidra 的 plate 因此不變）。

1. `src/include/table.h`：
   - `character_growth` 的區塊註解、定義與斷言整段替換。替換前：

```c
/* ========================================================================
 * character_growth  (11 bytes)
 *
 * .object3 table @ 0x620A1, 68 entries.
 * Layout from assets/tables/character_growth.md.
 * ======================================================================== */
typedef struct {
    uint8  ap_min;              /* +0  per-level AP growth min */
    uint8  ap_max;              /* +1  exclusive upper bound */
    uint8  dp_min;              /* +2  */
    uint8  dp_max;              /* +3  */
    uint8  dx_min;              /* +4  */
    uint8  dx_max;              /* +5  */
    uint8  hp_min;              /* +6  */
    uint8  hp_max;              /* +7  */
    uint8  mp_min;              /* +8  */
    uint8  mp_max;              /* +9  */
    uint8  spell_learning_idx;  /* +10 index into spell_learning_table; 0xFF=none */
} character_growth;

ASSERT_OFFSET(character_growth, ap_min,             0);
ASSERT_OFFSET(character_growth, ap_max,             1);
ASSERT_OFFSET(character_growth, dp_min,             2);
ASSERT_OFFSET(character_growth, dp_max,             3);
ASSERT_OFFSET(character_growth, dx_min,             4);
ASSERT_OFFSET(character_growth, dx_max,             5);
ASSERT_OFFSET(character_growth, hp_min,             6);
ASSERT_OFFSET(character_growth, hp_max,             7);
ASSERT_OFFSET(character_growth, mp_min,             8);
ASSERT_OFFSET(character_growth, mp_max,             9);
ASSERT_OFFSET(character_growth, spell_learning_idx, 10);
ASSERT_SIZE(character_growth, 11);
```

     替換後：

```c
/* ========================================================================
 * stat_growth_range  (2 bytes)
 *
 * Per-level growth bounds of one stat. fd2_roll_stat_gain_and_show_message
 * rolls the gain of a level-up or a promotion as min + rng % (max - min),
 * or exactly min when max equals min.
 * ======================================================================== */
typedef struct {
    uint8  min;                 /* +0  smallest gain */
    uint8  max;                 /* +1  exclusive upper bound of the gain (largest gain + 1); equal to min = the gain is always min */
} stat_growth_range;

ASSERT_OFFSET(stat_growth_range, min, 0);
ASSERT_OFFSET(stat_growth_range, max, 1);
ASSERT_SIZE(stat_growth_range, 2);

/* ========================================================================
 * character_growth  (11 bytes)
 *
 * .object3 table @ 0x620A1, 68 entries, indexed by form id (0x00-0x43:
 * characters and promoted forms); read only through
 * fd2_get_char_growth_entry.
 *
 * A newly built character starts with base + min * level for AP, DP and DX
 * and base + min * (level - 1) for HP and MP; each later level-up or
 * promotion rolls one gain per stat from its range.
 * ======================================================================== */
typedef struct {
    stat_growth_range ap;       /* +0  AP */
    stat_growth_range dp;       /* +2  DP */
    stat_growth_range dx;       /* +4  DX */
    stat_growth_range hp;       /* +6  HP maximum */
    stat_growth_range mp;       /* +8  MP maximum */
    uint8  spell_learning_idx;  /* +10 index into data_fd2_battle_spell_learning_table; SPELL_LEARNING_IDX_NONE = learns no spell */
} character_growth;

ASSERT_OFFSET(character_growth, ap,                 0);
ASSERT_OFFSET(character_growth, dp,                 2);
ASSERT_OFFSET(character_growth, dx,                 4);
ASSERT_OFFSET(character_growth, hp,                 6);
ASSERT_OFFSET(character_growth, mp,                 8);
ASSERT_OFFSET(character_growth, spell_learning_idx, 10);
ASSERT_SIZE(character_growth, 11);

/* Sentinel of character_growth.spell_learning_idx. */
enum spell_learning_idx_sentinel {
    SPELL_LEARNING_IDX_NONE = 0xFF  /* the form learns no spell on level-up */
};
```

   - 原型 `uint8 *fd2_get_char_growth_entry(int idx);` 改成 `const character_growth *fd2_get_char_growth_entry(int idx);`。
2. `src/include/battle.h`：
   - 在 `#include "common.h"` 的下一行加入 `#include "table.h"`（第 2 個參數的型別定義在 table.h）。
   - 原型 `int fd2_roll_stat_gain_and_show_message(short *stat_ptr, uint8 *growth_pair, uint32 dialog_text_id, int row_idx);` 改成 `int fd2_roll_stat_gain_and_show_message(short *stat_ptr, const stat_growth_range *growth_pair, uint32 dialog_text_id, int row_idx);`。
3. `src/table/table.c` fd2_get_char_growth_entry：`uint8 *fd2_get_char_growth_entry(int idx)` 改成 `const character_growth *fd2_get_char_growth_entry(int idx)`；`return (uint8 *)&data_fd2_battle_character_growth_table[idx];` 改成 `return &data_fd2_battle_character_growth_table[idx];`。
4. `src/table/btltab3.c`（只改註解，初始值不動）：
   - `data_fd2_battle_character_base_table` 定義前的註解中，` * on recruit/spawn HP=hp+(level-1)*growth.hp_min, AP=ap+level*growth.ap_min,` 改成 ` * on recruit/spawn HP=hp+(level-1)*growth.hp.min, AP=ap+level*growth.ap.min,`（依據 0x10E42-0x10E54、0x10E87-0x10E93、0x112F6-0x1130A、0x113D9-0x113E8；同一段註解的其他行屬 character_base，不在本項）。
   - 以下各項在 `data_fd2_battle_character_growth_table` 定義前的註解中。
   - ` * Read-only per-portrait stat-growth table; 68 entries of struct` 改成 ` * Read-only per-form stat-growth table; 68 entries of struct`（依據 0x1E2F8-0x1E2FD、0x31625-0x3162A：索引是 runtime_char +0x07 form_id）。
   - ` * character_growth (11 bytes: ap_min/ap_max, dp_min/dp_max, dx_min/dx_max,` 與下一行 ` * hp_min/hp_max, mp_min/mp_max per-level random-roll bounds, and` 兩行改成 ` * character_growth (11 bytes: ap, dp, dx, hp, mp -- one stat_growth_range` 與 ` * (min, max) pair of per-level random-roll bounds each -- and`。
   - ` * Indexed by portrait id (0..67) via fd2_get_char_growth_entry @ 0x4E4D1` 改成 ` * Indexed by form id (0..67) via fd2_get_char_growth_entry @ 0x4E4D1`。
   - ` * (base + idx*0xB, returns &entry.ap_min). All consumer accesses are single` 改成 ` * (base + idx*0xB, returns the entry). All consumer accesses are single`。
   - ` * byte reads off the returned pointer: +0/+2/+4/+6/+8 (the *_min growth floors,` 改成 ` * byte reads off the returned pointer: +0/+2/+4/+6/+8 (the min growth floors,`。
5. `src/battle/btl_init.c`（只改函式本體）：
   - fd2_init_runtime_char_for_battle：`uint8  *pGrowth;` 改成 `const character_growth *pGrowth;`；`+ (uint16)pGrowth[6] * (level - 1));` 改成 `+ (uint16)pGrowth->hp.min * (level - 1));`；`+ (level - 1) * (uint16)pGrowth[8]);` 改成 `+ (level - 1) * (uint16)pGrowth->mp.min);`；`(uint16)((uint16)pGrowth[0] * (uint16)level` 改成 `(uint16)((uint16)pGrowth->ap.min * (uint16)level`；`(uint16)((uint16)pGrowth[2] * (uint16)level` 改成 `(uint16)((uint16)pGrowth->dp.min * (uint16)level`；`(uint16)((uint16)pGrowth[4] * (uint16)level` 改成 `(uint16)((uint16)pGrowth->dx.min * (uint16)level`。同函式的 `< UNIT_ID_BASE` 不動（不是本單位的紀錄）。
   - fd2_init_runtime_char_from_base_growth：`uint8  *pGrowth;` 改成 `const character_growth *pGrowth;`；`total_HP = (uint16)((uint16)pGrowth[6] * (level - 1)` 改成 `total_HP = (uint16)((uint16)pGrowth->hp.min * (level - 1)`；`+ (level - 1) * (uint16)pGrowth[8]);` 改成 `+ (level - 1) * (uint16)pGrowth->mp.min);`；`(uint16)(base_AP + (uint16)pGrowth[0] * (uint16)level);` 改成 `(uint16)(base_AP + (uint16)pGrowth->ap.min * (uint16)level);`；`(uint16)(base_DP + (uint16)pGrowth[2] * (uint16)level);` 改成 `(uint16)(base_DP + (uint16)pGrowth->dp.min * (uint16)level);`；`(uint16)(base_DX + (uint16)pGrowth[4] * (uint16)level);` 改成 `(uint16)(base_DX + (uint16)pGrowth->dx.min * (uint16)level);`。
6. `src/battle/btl_turn.c`（只改函式本體與定義的參數列）：
   - fd2_roll_stat_gain_and_show_message：定義的 `int fd2_roll_stat_gain_and_show_message(short *stat_ptr, uint8 *growth_pair,` 改成 `int fd2_roll_stat_gain_and_show_message(short *stat_ptr, const stat_growth_range *growth_pair,`；`min_gain = (int)growth_pair[0];` 改成 `min_gain = (int)growth_pair->min;`；`range = (int)growth_pair[1] - min_gain;` 改成 `range = (int)growth_pair->max - min_gain;`。
   - fd2_process_xp_and_level_up_for_char：`uint8 *pGrowth;` 改成 `const character_growth *pGrowth;`；`&pCharArray[char_idx].base_ap, pGrowth, 0x1EA, row);` 改成 `&pCharArray[char_idx].base_ap, &pGrowth->ap, 0x1EA, row);`；`&pCharArray[char_idx].base_dp, pGrowth + 2, 0x1EB, row);` 改成 `&pCharArray[char_idx].base_dp, &pGrowth->dp, 0x1EB, row);`；`&pCharArray[char_idx].base_dx, pGrowth + 4, 0x1EC, row);` 改成 `&pCharArray[char_idx].base_dx, &pGrowth->dx, 0x1EC, row);`；`(short *)&pCharArray[char_idx].hp_max, pGrowth + 6, 0x1ED, row);` 改成 `(short *)&pCharArray[char_idx].hp_max, &pGrowth->hp, 0x1ED, row);`；`(short *)&pCharArray[char_idx].mp_max, pGrowth + 8, 0x1EE, row);` 改成 `(short *)&pCharArray[char_idx].mp_max, &pGrowth->mp, 0x1EE, row);`；`if (pGrowth[10] != 0xFF) {` 改成 `if (pGrowth->spell_learning_idx != SPELL_LEARNING_IDX_NONE) {`；`pSpellLearn = fd2_get_spell_learning_entry((int)pGrowth[10]);` 改成 `pSpellLearn = fd2_get_spell_learning_entry((int)pGrowth->spell_learning_idx);`。
7. `src/ui_menu/promote.c` fd2_execute_class_promotion_with_dialog（只改函式本體）：`uint8 *growth;` 改成 `const character_growth *growth;`；`growth, 0x1ea, 1);` 改成 `&growth->ap, 0x1ea, 1);`；`growth + 2, 0x1eb, row);` 改成 `&growth->dp, 0x1eb, row);`；`growth + 4, 0x1ec, row);` 改成 `&growth->dx, 0x1ec, row);`；`(short *)&rt_chars[char_idx].hp_max, growth + 6, 0x1ed, row);` 改成 `(short *)&rt_chars[char_idx].hp_max, &growth->hp, 0x1ed, row);`；`(short *)&rt_chars[char_idx].mp_max, growth + 8, 0x1ee, row);` 改成 `(short *)&rt_chars[char_idx].mp_max, &growth->mp, 0x1ee, row);`。
8. `tests/table/table.c` test_char_growth_entry：`uint8 *result = fd2_get_char_growth_entry(10);` 改成 `const uint8 *result = (const uint8 *)fd2_get_char_growth_entry(10);`。
9. `tests/testglob.c` 的 fd2_roll_stat_gain_and_show_message 替身：`int fd2_roll_stat_gain_and_show_message(short *stat_ptr, uint8 *growth_pair_ptr,` 改成 `int fd2_roll_stat_gain_and_show_message(short *stat_ptr, const stat_growth_range *growth_pair_ptr,`；`g_roll_stat_last_growth_ptr = growth_pair_ptr;` 改成 `g_roll_stat_last_growth_ptr = (uint8 *)growth_pair_ptr;`。
10. 殘留檢查：照上列各項改完後，以舊欄位名 `ap_min`、`ap_max`、`dp_min`、`dp_max`、`dx_min`、`dx_max`、`hp_min`、`hp_max`、`mp_min`、`mp_max` 搜尋 src/ 與 tests/，成長表語境中應該零筆（本設計逐一搜尋過套用前的 src/ 與 tests/：成長表語境的舊欄位名只出現在第 1 項的 `src/include/table.h` 與第 4 項的 `src/table/btltab3.c` 第 759、803、804、807 行，tests/ 沒有；`hp_max`、`mp_max` 其餘出現處都是 `runtime_char` 的欄位，不屬本物件）。不動的函式標頭沒有舊欄位名，但仍以位移或「portrait id」描述成長表，見「交出的事項」：`src/table/table.c` fd2_get_char_growth_entry、`src/battle/btl_turn.c` fd2_roll_stat_gain_and_show_message、`src/ui_menu/promote.c` fd2_execute_class_promotion_with_dialog。
11. 關卡：`apply.py gate` 應為 identical。若判定 `changed`，照 workflow 的規定回報，不要自行改寫法。

Ghidra：struct `character_growth`（現在在根 category，欄位名 `bAP_min`、`bAP_max`、`bDP_min`、`bDP_max`、`bDX_min`、`bDX_max`、`bHP_min`、`bHP_max`、`bMP_min`、`bMP_max`、`bSpell_learning_idx`）由 `ghidra_apply.py` 依 header 移到 `/fd2/table` 並就地改成新的版面；新的 struct `stat_growth_range` 與 enum `spell_learning_idx_sentinel` 也由它建立在 `/fd2/table`。

### 手動

- fd2_get_char_growth_entry（0x4E4D1）的回傳型別改成 `character_growth *`（參數與呼叫慣例不動）。
- fd2_roll_stat_gain_and_show_message（0x1E529）的第 2 個參數型別改成 `stat_growth_range *`（參數名、其他參數與呼叫慣例不動）。
- 0x61DA1（`data_fd2_battle_character_base_table`）的 PLATE 註解：第 7 行 `On recruit/spawn: HP=hp+(level-1)*growth.hp_min, MP likewise; AP=ap+level*growth.ap_min, DP/DX likewise.` 改成 `On recruit/spawn: HP=hp+(level-1)*growth.hp.min, MP likewise; AP=ap+level*growth.ap.min, DP/DX likewise.`（依據 0x10E42-0x10E54、0x10E87-0x10E93、0x112F6-0x1130A、0x113D9-0x113E8）。其餘各行不動，改後全文：

```text
data_fd2_battle_character_base_table @ 0x61DA1  (const character_base[32], 768 bytes = 32 x 24)
Read-only player-character base-stat table; one entry per char_id 0..0x1F (32 playable chars).
struct character_base (24B, pack1 LE): race_id(+0) class_id(+1) level(+2) hp:u16(+3) mp:u16(+5)
mv(+7) initial_spells[4](+8, spell ids, 0=none) initial_items[6](+0xC, item ids, 0xFF=empty)
ap:u16(+0x12) dp:u16(+0x14) dx:u16(+0x16).
Accessor fd2_get_char_base_entry @ 0x4E4E8 returns base + idx*0x18 (= &entry.race_id).
On recruit/spawn: HP=hp+(level-1)*growth.hp.min, MP likewise; AP=ap+level*growth.ap.min, DP/DX likewise.
Readers (via accessor): fd2_init_runtime_char_for_battle (0x10C50),
fd2_init_runtime_char_from_base_growth (0x112A5). No writers -> const.
```

- 0x61DA1 的 PRE 註解中引用成長表欄位的三處：`(effective HP = HP + (LV-1)*HP_min)` 改成 `(effective HP = HP + (LV-1)*growth.hp.min)`、`(effective MP = MP + (LV-1)*MP_min)` 改成 `(effective MP = MP + (LV-1)*growth.mp.min)`、`(effective AP = AP + LV*AP_min)` 改成 `(effective AP = AP + LV*growth.ap.min)`（依據 0x10E42-0x10E54、0x10E58-0x10E65、0x10E87-0x10E93）。PRE 其他內容（`char_base_entry`、`bRA` 等）屬 character_base，見「交出的事項」。
- 0x620A1（`data_fd2_battle_character_growth_table`）的 PRE 註解整段替換。原文以舊欄位名 `AP_min`…`MP_max`、`char_growth_entry`、`bAP_min` 描述，說「per-portrait」，並說表後有 3 byte 對齊填充（0x6238D-0x6238F）；但 0x620A1 + 68 × 11 = 0x6238D 正是 `data_fd2_chapter_intro_metadata_table` 的起點（fd2_get_chapter_intro_metadata_entry 以 0x6238D 為基底，src/table/table.c 第 81 行），兩表之間沒有填充。改後全文：

```text
data_fd2_battle_character_growth_table — read-only per-form stat-growth table.
Layout: const character_growth[68] (748 B at 0x620A1..0x6238C; abuts data_fd2_chapter_intro_metadata_table at 0x6238D); entry stride 11 B:
  +0  ap  stat_growth_range  per-level AP gain
  +2  dp  stat_growth_range  per-level DP gain
  +4  dx  stat_growth_range  per-level DX gain
  +6  hp  stat_growth_range  per-level HP maximum gain
  +8  mp  stat_growth_range  per-level MP maximum gain
  +10 spell_learning_idx     index into data_fd2_battle_spell_learning_table @ 0x626B3 (SPELL_LEARNING_IDX_NONE = 0xFF: learns no spell)
stat_growth_range (2 B): min = smallest gain, max = exclusive upper bound; a roll gains min + rng % (max - min), or exactly min when max == min.
A newly built character starts with base + min * level for AP/DP/DX and base + min * (level - 1) for HP/MP.
Entry 0 bytes: 06 08 04 06 02 03 08 0C 00 00 FF -> ap 6/8, dp 4/6, dx 2/3, hp 8/12, mp 0/0, no spell learning.
Indexed by form id 0x00..0x43 (0x00-0x1F characters, 0x20-0x43 promoted forms).
Access: 1 direct xref from fd2_get_char_growth_entry @ 0x4E4DE (function entry 0x4E4D1; returns &table[idx] = 0x620A1 + idx*0xB).
Indirect callers (4 — via accessor):
  fd2_init_runtime_char_for_battle @ 0x10C50           (battle-state stat setup)
  fd2_init_runtime_char_from_base_growth @ 0x112A5     (initial char creation; pairs with data_fd2_battle_character_base_table)
  fd2_process_xp_and_level_up_for_char @ 0x1E292       (level-up stat roll)
  fd2_execute_class_promotion_with_dialog @ 0x31602    (class-promotion stat-gain dialog)
Access kind: read-only.  caller_pool = fd2.  subsystem = battle.
emit_action = emit_c_const (.object3 read-only const; preserves byte order; LE FIXUP at 0x4E4DE immediate only).
```

- 0x620A1 的 EOL 註解 `character_growth_table: char_growth_entry[N] (N TBD). Entry 0 matches 索爾 base job exactly. See notes/data/character_growth_table.md` 改成 `character_growth[68], indexed by form id; see assets/tables/character_growth.md`（原文的型別名、筆數與引用的路徑都已不存在）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_get_char_growth_entry | 0x8 | 2 | offsetof(character_growth, mp) | 0001e4bb, 0001e4bf, 0001e4c2, 000316e9, 000316ec | 記錄位址加 8 後當擲骰函式的第 2 個參數；src/ 寫成 &growth->mp |
| ret:fd2_get_char_growth_entry | 0x2 | 1 | offsetof(character_growth, dp) | 0001e46d, 0001e471, 0001e474 | 記錄位址加 2 後當擲骰函式的第 2 個參數；src/ 寫成 &pGrowth->dp |
| ret:fd2_get_char_growth_entry | 0x4 | 1 | offsetof(character_growth, dx) | 0001e487, 0001e48b, 0001e48e | 記錄位址加 4；src/ 寫成 &pGrowth->dx |
| ret:fd2_get_char_growth_entry | 0x6 | 1 | offsetof(character_growth, hp) | 0001e4a1, 0001e4a5, 0001e4a8 | 記錄位址加 6；src/ 寫成 &pGrowth->hp |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:000316a7:1 | offsetof(character_growth, dp) | LEA EAX,[EDI+0x2] 後當擲骰函式的第 2 個參數；src/ 寫成 &growth->dp |
| D:000316bd:1 | offsetof(character_growth, dx) | LEA EAX,[EDI+0x4]；src/ 寫成 &growth->dx |
| D:000316d3:1 | offsetof(character_growth, hp) | LEA EAX,[EDI+0x6]；src/ 寫成 &growth->hp |
| M:00010e42:R | character_growth.hp.min | 零擴展讀出，乘（等級 − 1）後加基礎 HP |
| M:00010e58:R | character_growth.mp.min | 零擴展讀出，乘（等級 − 1）後加基礎 MP |
| M:00010e87:R | character_growth.ap.min | 零擴展讀出，乘等級後加基礎 AP |
| M:00010e97:R | character_growth.dp.min | 零擴展讀出，乘等級後加基礎 DP |
| M:00010ead:R | character_growth.dx.min | 零擴展讀出，乘等級後加基礎 DX |
| M:000112f6:R | character_growth.hp.min | 零擴展讀出，乘（等級 − 1）後加基礎 HP |
| M:0001130e:R | character_growth.mp.min | 零擴展讀出，乘（等級 − 1）後加基礎 MP |
| M:000113d9:R | character_growth.ap.min | 零擴展讀出，乘等級後加基礎 AP |
| M:000113f0:R | character_growth.dp.min | 零擴展讀出，乘等級後加基礎 DP |
| M:00011412:R | character_growth.dx.min | 零擴展讀出，乘等級後加基礎 DX |
| M:0001e4d5:R | character_growth.spell_learning_idx | 與 SPELL_LEARNING_IDX_NONE 比較，否則傳給 fd2_get_spell_learning_entry |
| I:0001e4d9:1 | SPELL_LEARNING_IDX_NONE | 不在本單位候選中（rest_battle_btl_turn 的候選）；0x1E4D9 CMP EAX,0xff 比較的是 0x1E4D5 讀出的 spell_learning_idx，相等時不學法術 |
| M:0001e53f:R | stat_growth_range.min | 擲骰函式第 2 個參數指向的一組成長範圍 +0 |
| M:0001e542:R | stat_growth_range.max | 擲骰函式第 2 個參數指向的一組成長範圍 +1（不含的上界） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00010e42:R | character_growth.hp.min | 零擴展讀出，乘（等級 − 1）後加基礎 HP |
| M:00010e58:R | character_growth.mp.min | 零擴展讀出，乘（等級 − 1）後加基礎 MP |
| M:00010e87:R | character_growth.ap.min | 零擴展讀出，乘等級後加基礎 AP |
| M:00010e97:R | character_growth.dp.min | 零擴展讀出，乘等級後加基礎 DP |
| M:00010ead:R | character_growth.dx.min | 零擴展讀出，乘等級後加基礎 DX |
| M:000112f6:R | character_growth.hp.min | 零擴展讀出，乘（等級 − 1）後加基礎 HP |
| M:0001130e:R | character_growth.mp.min | 零擴展讀出，乘（等級 − 1）後加基礎 MP |
| M:000113d9:R | character_growth.ap.min | 零擴展讀出，乘等級後加基礎 AP |
| M:000113f0:R | character_growth.dp.min | 零擴展讀出，乘等級後加基礎 DP |
| M:00011412:R | character_growth.dx.min | 零擴展讀出，乘等級後加基礎 DX |
| I:0001e471:1 | offsetof(character_growth, dp) | 記錄位址加 2 後當擲骰函式的第 2 個參數；src/ 寫成 &pGrowth->dp |
| I:0001e48b:1 | offsetof(character_growth, dx) | 記錄位址加 4；src/ 寫成 &pGrowth->dx |
| I:0001e4a5:1 | offsetof(character_growth, hp) | 記錄位址加 6；src/ 寫成 &pGrowth->hp |
| I:0001e4bf:1 | offsetof(character_growth, mp) | 記錄位址加 8 後當擲骰函式的第 2 個參數；src/ 寫成 &growth->mp |
| M:0001e4d5:R | character_growth.spell_learning_idx | 與 SPELL_LEARNING_IDX_NONE 比較，否則傳給 fd2_get_spell_learning_entry |
| I:0001e4d9:1 | SPELL_LEARNING_IDX_NONE | 不在本單位候選中（rest_battle_btl_turn 的候選）；0x1E4D9 CMP EAX,0xff 比較的是 0x1E4D5 讀出的 spell_learning_idx，相等時不學法術 |
| M:0001e53f:R | stat_growth_range.min | 擲骰函式第 2 個參數指向的一組成長範圍 +0 |
| M:0001e542:R | stat_growth_range.max | 擲骰函式第 2 個參數指向的一組成長範圍 +1（不含的上界） |
| D:000316a7:1 | offsetof(character_growth, dp) | LEA EAX,[EDI+0x2] 後當擲骰函式的第 2 個參數；src/ 寫成 &growth->dp |
| D:000316bd:1 | offsetof(character_growth, dx) | LEA EAX,[EDI+0x4]；src/ 寫成 &growth->dx |
| D:000316d3:1 | offsetof(character_growth, hp) | LEA EAX,[EDI+0x6]；src/ 寫成 &growth->hp |
| I:000316e9:1 | offsetof(character_growth, mp) | 記錄位址加 8 後當擲骰函式的第 2 個參數；src/ 寫成 &growth->mp |
