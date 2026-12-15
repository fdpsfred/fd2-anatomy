# params_anim_anicombt
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 src/anim/anicombt.c 中五個函式（`fd2_animate_phase_banner_slide_in`、`fd2_animate_phase_banner_slide_out`、`fd2_animate_spell_impact_per_target`、`fd2_animate_status_effect_overlay_flicker`、`fd2_show_damage_number`）的參數常數，以及 `fd2_animate_spell_impact_per_target` 內與它的法術編號參數比較的常數，共 40 筆必要候選。讀過全部 40 筆的 asm 後，這些值分屬兩套已有專屬單位的編號空間，本單位不新增定義，全部退回：

1. **法術編號（24 筆）→ consts_spell_id。**
   - `fd2_animate_spell_impact_per_target`（0x1C4CC）的第 2 個參數：0x1C4DD `MOV EBP,[ESP+0x8C]` 取出（入口 PUSH 0xA0 的 __CHK 之後 4 個 PUSH 與 `SUB ESP,0x74`，0x8C 是第 2 個參數），當 0x1C4F2-0x1C514 複製的三張 33 byte 每法術表的索引（0x1C66F、0x1C67B、0x1C647/0x1C650），再於 0x1C6B0、0x1C6C0、0x1C6D5、0x1C6E8、0x1C704、0x1C720 以 `CMP EBP,0x16／0x19／0x12／0x13／8／9` 選出額外音效的畫格。值依 assets/proper_nouns.md 是封咒術、行動術、魔鎧術、風行術、聖光彈、咒殺術。
   - 呼叫端推入的第 2 個參數（PUSH 順序：第 4 個參數陣列、第 3 個個數、第 2 個法術、第 1 個施法者）：0x20DC4（治療術 0x0D）、0x211BC（0x0D）、0x214CB（咒殺術 9）、0x2273A（魔刃術 0x11）、0x2287F（魔鎧術 0x12）、0x229B0（風行術 0x13）、0x22C33（行動術 0x19），CALL 0x1C4CC 都緊接在後。
   - `fd2_animate_status_effect_overlay_flicker`（0x1C2DA）的第 2 個參數：0x20DDD、0x211CC（0x0D）、0x22750（0x11）、0x22895（0x12）、0x229C6、0x253F6（0x13）、0x22C43（0x19）。callee 以它索引 30 byte 的每法術表 `data_fd2_animation_status_overlay_flicker_color_template`（0x1C2EB、0x1C34B；object2_00051ee5 的結論：每個法術編號一個 byte），各呼叫端傳的都和同函式傳給 impact 動畫的法術編號相同（0x20DC4/0x20DDD、0x211BC/0x211CC、0x2273A/0x22750、0x2287F/0x22895、0x229B0/0x229C6、0x22C33/0x22C43）；0x253F6 是 CH27 結尾的風行術演出。所以值是法術編號，不是狀態種類。
   - 單位清單有專屬的 consts_spell_id（法術編號的常數），object2_000514ca、object2_00053a81 也把法術編號退回該單位；同一套 `SPELL_` 常數由它統一訂，本單位不另訂。

2. **UI 精靈表 [0x53A81] 的精靈索引（16 + 4 筆）→ consts_ui_sprite_index。**
   - `fd2_show_damage_number`（0x1E0DB）的第 2 個參數（[ESP+0x20]）：0x1E1BD-0x1E1C7 把它加上數字字元減 0x30，寫進浮動數字佇列 0x53C6C；唯一讀這個佇列的 `fd2_animate_spell_projectile_paths` 在 0x1E012 讀出、0x1E03F-0x1E049 以 `[0x53A81] + [[0x53A81] + idx*4 + 6]` 取精靈。所以 0x5E、0x69 是 UI 精靈表中「數字 0」精靈的索引，分別是傷害用與回復／增益用的兩組數字。函式內沒有任何比較第 2 個參數的指令（0x1E0DB-0x1E1D7 全部讀過）。16 個呼叫端都是 `PUSH 目標`、`PUSH 0x5E／0x69`、`PUSH 數值` 後 CALL 0x1E0DB（0x20E03、0x20FAB、0x210DF、0x2115C、0x211F4、0x21280、0x21312、0x21410、0x2150B、0x2180E、0x21B84、0x227F5、0x2293A、0x22A55、0x22B9E、0x22DE2）。
   - `fd2_animate_phase_banner_slide_in`（0x1F1CC）與 `fd2_animate_phase_banner_slide_out`（0x1F30A）的第 1 個參數：slide_in 在 0x1F274 推入、0x1F282 推 `[0x53A81]` 後 CALL 0x15F0E（`fd2_alloc_and_blit_indexed_sprite_chunk`），並傳給 0x1F42D（`fd2_render_phase_banner_frame`），後者 0x1F439-0x1F461 同樣以 `[0x53A81]` 畫它。呼叫端 `fd2_run_full_turn_cycle` 0x1A525/0x1A539 推 0x52（敵方回合）、0x1A5CF/0x1A5E6 推 0x50（我方回合）。所以是 UI 精靈表中兩張回合旗幟的索引。
   - param_fd2_blit_sheet_sprite_at_offset 與 object2_00053f42 已把 UI 精靈表 [0x53A81] 的索引退回 consts_ui_sprite_index，「同一張表的索引由該單位統一命名」；本單位沿用。

本單位沒有 struct、陣列、全域，也不新增 enum 或常數。

## 型別、長度、邊界與依據

- 不新增型別。各參數在 src/include/anim.h 的原型都是 `uint32`，asm 以 32 位元 PUSH 傳入（例如 0x20DC4、0x20E03、0x1A525）；callee 讀法：spell_id 以 32 位元載入 EBP、只做相等比較（0x1C6B0-0x1C723）與當 byte 表索引；數字精靈基底以 byte 加法（0x1E1BD-0x1E1C4）截成 8 位元寫入佇列；旗幟索引原樣推給 0x15F0E。這些值的儲存型別與號性由接手的單位決定。

## 後續事項

followups.tsv 沒有後續事項。其他單位交給本單位的事項：

- consts_status_effect_rule「## 交出的事項」第 55 行，I:00022a57:0（0x22A57 `PUSH 0xf`）：讀 0x22A47-0x22A59，0x22A55 推 0x69、0x22A57 推 0xF 後 CALL 0x1E0DB，0xF 是 `fd2_show_damage_number` 的第 1 個參數（顯示的增益量），同時是 0x22A47、0x22A4C 加到命中、迴避的量；同意由該單位認領成 `STATUS_DX_UP_BONUS`。這筆不在本單位的候選中（records.tsv 沒有它），本單位不寫紀錄。

## 重大翻案

- `fd2_show_damage_number` 的第 2 個參數不是字元，而是 UI 精靈表中「數字 0」精靈的索引（src/ 叫 `digit_zero_sprite`），每位數的精靈是它加上該位數字；0x5E、0x69 不是「'^'」、「'i'」，函式內也沒有任何會讓 '_' 抑制顯示的判斷（0x1E1BD-0x1E1C7、0x1E03F-0x1E049）。
- `fd2_animate_status_effect_overlay_flicker` 的第 2 個參數是法術編號，不是狀態種類；src/ 宣告成 `uint32 /* enum spell_id */ spell_id`（0x1C2EB `MOV EBP,dword ptr [ESP+0x40]` 讀入，0x1C34B 以它索引每法術一 byte 的顏色表）。每個呼叫端傳的都是同時傳給法術命中動畫的法術編號（0x20DC4/0x20DDD、0x2273A/0x22750、0x229B0/0x229C6、0x22C33/0x22C43）。

## 交出的事項

- 給 consts_spell_id：本單位的 24 筆法術編號（「## 決定」中位置為 `param:fd2_animate_spell_impact_per_target#1` 與 `param:fd2_animate_status_effect_overlay_flicker#1` 的 13 列）。其中 6 筆在 `fd2_animate_spell_impact_per_target` 內與法術編號參數比較（0x1C6B0、0x1C6C0、0x1C6D5、0x1C6E8、0x1C704、0x1C720，`src/anim/anicombt.c` 第 209-225 行的 `spell_id == ...`），其餘是呼叫端的 PUSH。
- 給 consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組的「數字 0」索引 0x5E（9 筆）、回復／增益數字組的「數字 0」索引 0x69（7 筆），佇列讀取與取精靈在 0x1E012、0x1E03F-0x1E049；敵方回合旗幟 0x52（0x1A525、0x1A539）與我方回合旗幟 0x50（0x1A5CF、0x1A5E6），以 [0x53A81] 繪製在 0x1F274-0x1F288、0x1F439-0x1F461。旗幟旁另一張精靈 0x51（0x1F299、0x1F46B，`fd2_alloc_and_blit_indexed_sprite_chunk` 的第 6 個參數，與旗幟索引同一個位置）不在本單位候選中，請該單位一併核對；`fd2_render_phase_banner_frame` 內的 0x52（0x1F43D、0x1F46D）是同一函式的第 5 個參數（y 座標，對應滑入、滑出的 0x56），與敵方回合旗幟只是同值，不要合併。
- 給第 36 張（逐函式改寫），`src/anim/anicombt.c`：`fd2_show_damage_number` 的參數 `marker_char` 改名（例如 `digit_zero_sprite_id`），函式標頭第 678-679 行「sprite-id base for the digits: '^' (0x5E ...), 'i' (0x69 ...), '_' suppress」改成「UI 精靈表中數字 0 精靈的索引」的說法，src/include/anim.h 原型的參數名 `type` 一併改；呼叫端（src/spell/spelleff.c、spellcin.c、battle.c 第 107 行註解）若有 glyph 的說法也一併改（依據 0x1E1BD-0x1E1C7、0x1E03F-0x1E049）。`fd2_animate_status_effect_overlay_flicker` 的 `status_kind` 改名 `spell_id`，與 object2_00051ee5 交給同一張票的事項（後續事項 160）是同一處。
- 給第 42 張（未用與痕跡調查）：`fd2_animate_spell_impact_per_target` 與 `fd2_animate_status_effect_overlay_flicker` 的第 1 個參數（施法者）在本體中不被讀（0x1C4DD 只讀 [ESP+0x8C] 起的參數；src/ 已寫 `(void)caster_idx`），記錄供痕跡調查參考。

## 套用

本單位不修改 src/：所有候選都退回其他單位，不新增定義，也不改名。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_show_damage_number#1 | 0x5e | 9 | - | 0001e1bd-0001e1c7, 0001e012, 0001e03f-0001e049 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| param:fd2_show_damage_number#1 | 0x69 | 7 | - | 0001e1bd-0001e1c7, 0001e012, 0001e03f-0001e049 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中回復／增益數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| param:fd2_animate_spell_impact_per_target#1 | 0x9 | 2 | - | 0001c4dd, 0001c720, 000214cb, 000214d1 | → consts_spell_id：法術編號 0x09 咒殺術（DEATH_CURSE） |
| param:fd2_animate_spell_impact_per_target#1 | 0xd | 2 | - | 0001c4dd, 00020dc4, 00020dcd, 000211bc, 000211c2 | → consts_spell_id：法術編號 0x0D 治療術（HEAL） |
| param:fd2_animate_spell_impact_per_target#1 | 0x12 | 2 | - | 0001c4dd, 0001c6d5, 0002287f, 00022885 | → consts_spell_id：法術編號 0x12 魔鎧術（MAGIC_ARMOR） |
| param:fd2_animate_spell_impact_per_target#1 | 0x13 | 2 | - | 0001c4dd, 0001c6e8, 000229b0, 000229b6 | → consts_spell_id：法術編號 0x13 風行術（HASTE） |
| param:fd2_animate_spell_impact_per_target#1 | 0x19 | 2 | - | 0001c4dd, 0001c6c0, 00022c33, 00022c39 | → consts_spell_id：法術編號 0x19 行動術（REACTIVATE） |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0xd | 2 | - | 00020ddd, 00020de6, 000211cc, 000211d2 | → consts_spell_id：法術編號 0x0D 治療術（HEAL），與同函式傳給 impact 動畫的相同；callee 以它索引每法術一個 byte 的表 |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0x13 | 2 | - | 000229c6, 000229cc, 000253f6, 000253fa | → consts_spell_id：法術編號 0x13 風行術（HASTE）；callee 以它索引每法術一個 byte 的表 |
| param:fd2_animate_phase_banner_slide_in#0 | 0x50 | 1 | - | 0001a5cf, 0001a5d1, 0001f274-0001f288 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中我方回合旗幟的精靈索引 |
| param:fd2_animate_phase_banner_slide_in#0 | 0x52 | 1 | - | 0001a525, 0001a527, 0001f274-0001f288 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中敵方回合旗幟的精靈索引 |
| param:fd2_animate_phase_banner_slide_out#0 | 0x50 | 1 | - | 0001a5e6, 0001a5e8 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中我方回合旗幟的精靈索引（與滑入同值同義） |
| param:fd2_animate_phase_banner_slide_out#0 | 0x52 | 1 | - | 0001a539, 0001a53b | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中敵方回合旗幟的精靈索引（與滑入同值同義） |
| param:fd2_animate_spell_impact_per_target#1 | 0x8 | 1 | - | 0001c4dd, 0001c704 | → consts_spell_id：法術編號 0x08 聖光彈（HOLY_BOLT），與法術編號參數比較 |
| param:fd2_animate_spell_impact_per_target#1 | 0x11 | 1 | - | 0002273a, 00022740 | → consts_spell_id：法術編號 0x11 魔刃術（MAGIC_BLADE） |
| param:fd2_animate_spell_impact_per_target#1 | 0x16 | 1 | - | 0001c4dd, 0001c6b0 | → consts_spell_id：法術編號 0x16 封咒術（SILENCE），與法術編號參數比較 |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0x11 | 1 | - | 00022750, 00022756 | → consts_spell_id：法術編號 0x11 魔刃術（MAGIC_BLADE） |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0x12 | 1 | - | 00022895, 0002289b | → consts_spell_id：法術編號 0x12 魔鎧術（MAGIC_ARMOR） |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0x19 | 1 | - | 00022c43, 00022c49 | → consts_spell_id：法術編號 0x19 行動術（REACTIVATE） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001a525:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中敵方回合旗幟的精靈索引 |
| I:0001a539:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中敵方回合旗幟的精靈索引（與滑入同值同義） |
| I:0001a5cf:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中我方回合旗幟的精靈索引 |
| I:0001a5e6:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中我方回合旗幟的精靈索引（與滑入同值同義） |
| I:0001c6b0:1 | - | → consts_spell_id：法術編號 0x16 封咒術（SILENCE），與法術編號參數比較 |
| I:0001c6c0:1 | - | → consts_spell_id：法術編號 0x19 行動術（REACTIVATE） |
| I:0001c6d5:1 | - | → consts_spell_id：法術編號 0x12 魔鎧術（MAGIC_ARMOR） |
| I:0001c6e8:1 | - | → consts_spell_id：法術編號 0x13 風行術（HASTE） |
| I:0001c704:1 | - | → consts_spell_id：法術編號 0x08 聖光彈（HOLY_BOLT），與法術編號參數比較 |
| I:0001c720:1 | - | → consts_spell_id：法術編號 0x09 咒殺術（DEATH_CURSE） |
| I:00020dc4:0 | - | → consts_spell_id：法術編號 0x0D 治療術（HEAL） |
| I:00020ddd:0 | - | → consts_spell_id：法術編號 0x0D 治療術（HEAL），與同函式傳給 impact 動畫的相同；callee 以它索引每法術一個 byte 的表 |
| I:00020e03:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中回復／增益數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:00020fab:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:000210df:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:0002115c:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:000211bc:0 | - | → consts_spell_id：法術編號 0x0D 治療術（HEAL） |
| I:000211cc:0 | - | → consts_spell_id：法術編號 0x0D 治療術（HEAL），與同函式傳給 impact 動畫的相同；callee 以它索引每法術一個 byte 的表 |
| I:000211f4:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中回復／增益數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:00021280:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:00021312:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:00021410:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:000214cb:0 | - | → consts_spell_id：法術編號 0x09 咒殺術（DEATH_CURSE） |
| I:0002150b:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:0002180e:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:00021b84:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中回復／增益數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:0002273a:0 | - | → consts_spell_id：法術編號 0x11 魔刃術（MAGIC_BLADE） |
| I:00022750:0 | - | → consts_spell_id：法術編號 0x11 魔刃術（MAGIC_BLADE） |
| I:000227f5:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中回復／增益數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:0002287f:0 | - | → consts_spell_id：法術編號 0x12 魔鎧術（MAGIC_ARMOR） |
| I:00022895:0 | - | → consts_spell_id：法術編號 0x12 魔鎧術（MAGIC_ARMOR） |
| I:0002293a:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中回復／增益數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:000229b0:0 | - | → consts_spell_id：法術編號 0x13 風行術（HASTE） |
| I:000229c6:0 | - | → consts_spell_id：法術編號 0x13 風行術（HASTE）；callee 以它索引每法術一個 byte 的表 |
| I:00022a55:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中回復／增益數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:00022b9e:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中回復／增益數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:00022c33:0 | - | → consts_spell_id：法術編號 0x19 行動術（REACTIVATE） |
| I:00022c43:0 | - | → consts_spell_id：法術編號 0x19 行動術（REACTIVATE） |
| I:00022de2:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中傷害數字組「數字 0」的精靈索引；同一張表的索引由該單位統一命名 |
| I:000253f6:0 | - | → consts_spell_id：法術編號 0x13 風行術（HASTE）；callee 以它索引每法術一個 byte 的表 |
