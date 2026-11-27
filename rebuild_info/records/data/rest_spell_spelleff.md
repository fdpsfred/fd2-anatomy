# rest_spell_spelleff
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位只有 1 筆必要候選：fd2_cast_status_inflict_spell（0x22D1B）附加狀態的成功率門檻 0x32。沒有全域、沒有 Ghidra 資料項目，followups.tsv 沒有線索。

### 附加狀態的成功率：enum status_effect_rule 新增 STATUS_INFLICT_CHANCE_PERCENT

asm（0x22DB3-0x22DD6）：0x22DB3／0x22DB8 排除職業 0x19、0x1A 之後，0x22DBA `CALL 0x4E893`（fd2_advance_rng_state），0x22DBF `MOV EDX,EAX`、0x22DC1 `MOV EBX,0x64`、0x22DC6 `SAR EDX,0x1F`、0x22DC9 `IDIV EBX` 取亂數除以 100 的有號餘數，0x22DCB `CMP EDX,0x32`、0x22DCE `JGE 0x22D65`（有號）：餘數不小於 50 就跳去顯示未命中；小於 50 才往下 0x22DD0 `PUSH 0xa`、0x22DD6 `CALL 0x1C81F`（fd2_apply_damage_and_award_xp，基礎傷害 `STATUS_INFLICT_DAMAGE_BASE`）並寫入狀態回合數。所以 0x32 是附加狀態成功的百分比門檻，即 50% 的成功率。

這是遊戲規則數值，依 src_conventions「整數常數一律是 enum 常數」具名。同一個函式的另一個規則數值 `STATUS_INFLICT_DAMAGE_BASE` 已在 `src/include/common.h` 的 `enum status_effect_rule`（consts_status_effect_rule、params_battle_battle 已審核），所以新常數也放進這個 enum，名稱 `STATUS_INFLICT_CHANCE_PERCENT`，與 `enum combat_extra_hit_rule` 的 `EXTRA_HIT_CHANCE_PERCENT`（rest_anim_anicombt／rest_anim_anicine 定案的「亂數 %100 小於門檻」機率常數）同一種寫法。Ghidra category 沿用 `/fd2/common`。

## 型別、長度、邊界與依據

- 只新增一個 enum 常數，不改任何儲存型別、不加 `/* enum */` 註記。
- 比較是有號的（0x22DCE `JGE`）。src/ 左邊是 `(int)fd2_advance_rng_state() % 100`（int）；沒有負值成員的 enum 常數在 Watcom 9.5a 是無號的（rest_anim_anicombt 已審核的同一情形），直接比較會變成無號比較，所以寫成 `(int)STATUS_INFLICT_CHANCE_PERCENT`，與原本的字面 `0x32` 同為 int 常數，指令不變。fd2_advance_rng_state 回傳 16 位元種子零擴展的值（0..0xFFFF），有號餘數恆非負。
- Ghidra 的 `status_effect_rule` 現在是 1 byte（成員 0xA、0xA、0xA、0xF），新值 0x32 放得下；沒有參數、欄位或全域宣告成這個 enum，大小不涉及任何版面。

## 後續事項

- followups.tsv 沒有線索。
- rebuild_info/records/data/consts_item_use_effect.md「## 交出的事項」點名本單位：fd2_apply_use_effect_dispatch 的 15 筆效果代碼比較（I:00020cc8:1、I:00020ceb:1、I:00020cf6:1、I:00020d3f:1、I:00020db3:1、I:00020e51:1、I:00020e6f:1、I:00020e94:1、I:00020eb2:1、I:00020ed0:1、I:00020eed:1、I:00020f5f:1、I:00020ff6:1、I:00021015:1、I:0002102a:1）已由該單位認領。結論：成立，抽讀 asm 0x20CC8 `CMP EAX,0xd`（前一行 0x20CC3 `CMP EAX,0x5`）、0x2102A `CMP EAX,0x17` 都是效果代碼的比較，屬於 `enum item_use_effect`；這 15 筆已不在本單位的 records.tsv 候選中（已被 consts_item_use_effect 認領並 commit），本單位不再處理，也不寫進決定表。
- 其他已 commit 的設計紀錄中，以本單位名稱與 0x22DCB 搜尋，只有 params_battle_battle 在說明 `STATUS_INFLICT_DAMAGE_BASE` 時提到這個擲骰（0x22DCB-0x22DCE），沒有交給本單位的事項。

## 重大翻案

無。

## 交出的事項

無。

## 套用

src/ 的修改是在既有 enum 新增一個成員、把一個字面值換成值相同的 enum 常數並改一處註解，FD2.EXE 預期完全不變（`apply.py gate` 應判定 identical）。不依賴任何前置單位。tests/ 沒有使用這個字面值的 C 程式碼，不必改。

1. `src/include/common.h` 的 `enum status_effect_rule`：在 HEAD 已有的一行

```c
    STATUS_INFLICT_DAMAGE_BASE = 0xA, /* 10: base_damage fd2_cast_status_inflict_spell passes to fd2_apply_damage_and_award_xp when the status takes hold; the damage formula makes it 9 before HP is floored at 0 */
```

   的下一行插入下面一行（不改既有各行）；檔中已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
    STATUS_INFLICT_CHANCE_PERCENT = 0x32, /* 50: fd2_cast_status_inflict_spell lands the status only when (rng % 100) is below this */
```

2. `src/spell/spelleff.c` fd2_cast_status_inflict_spell 第 1104 行：`            (int)fd2_advance_rng_state() % 100 < 0x32) {` 改成 `            (int)fd2_advance_rng_state() % 100 < (int)STATUS_INFLICT_CHANCE_PERCENT) {`。行號已移動時以原文定位。
3. `src/spell/spelleff.c` 同一函式標頭註解第 1038 行（第 1037 行不動）： `roll succeeds. On a hit it deals a flat 10-HP bonus damage (drawn with` 改成 `roll (STATUS_INFLICT_CHANCE_PERCENT) succeeds. On a hit it deals a flat 10-HP bonus damage (drawn with`。

### 手動

無。新成員由 ghidra_apply.py 依 header 加進 Ghidra 既有的 `status_effect_rule`（1 byte，放得下 0x32）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_SREM | 0x32 | 1 | STATUS_INFLICT_CHANCE_PERCENT | 00022dba-00022dce | 附加狀態的成功率門檻：亂數 % 100 小於 50 才附加（50%）；有號比較（JGE），src/ 寫成 (int)STATUS_INFLICT_CHANCE_PERCENT |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00022dcb:1 | STATUS_INFLICT_CHANCE_PERCENT | 附加狀態的成功率門檻：亂數 % 100 小於 50 才附加（50%）；有號比較（JGE），src/ 寫成 (int)STATUS_INFLICT_CHANCE_PERCENT |
