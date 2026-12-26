# item_effect
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`item_effect` 是道具表 `data_fd2_battle_item_effect_table`（0x602AD，215 筆，全域本身由 `object3_00060000` 定型為 `const item_effect[215]`）的一筆 23 byte 記錄。全部存取都經由 fd2_get_item_effect_entry（0x4E56C：道具編號 × 0x17 + 0x602AD，0x4E572-0x4E57F），它回傳 `const item_effect *`，也就是 `&table[道具編號]`，所以 asm 中「回傳指標 +k」就是本 struct 的 +k。它有 23 個呼叫點（0x114B7、0x142AA、0x15091、0x15723、0x15897、0x1873D、0x18DF8、0x1B7BE、0x1BB64、0x1BD03、0x1C1F6、0x1DF3F、0x1E8A5、0x1E9BD、0x1ED6A、0x1F16E、0x20CAD、0x2A042、0x2DF1B、0x2EFCC、0x2F043、0x2F220、0x2F7B6），每個呼叫點之後對回傳指標的讀取都已逐條讀過，沒有任何寫入。

### 版面（定案）

| 位移 | 長度 | 欄位 | src/ 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0 | 1 | `type` | uint8，`enum item_type` | 道具類型。武器／防具／其他的分界：有號大於 0x14 是防具（0x2F052-0x2F06E）、有號小於 0x15 是武器（0x185C3-0x185C6、0x1874A-0x1874D、0x2DD65、0x2DF50）、有號小於 0x20 是裝備（0x184F4、0x185FD、0x2F10D-0x2F110 等）、等於 0x20 是消耗品（0x18650、0x2DDF2）；與職業可裝備類型表逐格比較（0x1C1FE-0x1C20F）；當武器攻擊動畫樣式表的索引（0x1E9C5-0x1E9C9） |
| +1 | 2 | `ap` | int16 | 裝備時的攻擊加成：有號擴展後加進 AP 合計（0x114BF、0x1B7C6、0x2EFF8、0x2F070），清單顯示（0x185E2、0x2DD84） |
| +3 | 2 | `ht` | int16 | 裝備時的命中加成（0x114CF、0x1B7D6、0x2F016、0x2F07E） |
| +5 | 2 | `dp` | int16 | 裝備時的防禦加成（0x114C7、0x1B7CE、0x2F009、0x2F078），清單顯示（0x1861C、0x2DDBE） |
| +7 | 2 | `ev` | int16 | 裝備時的迴避加成（0x114D6、0x1B7DD、0x2F021、0x2F086） |
| +9 | 1 | `special_type` | uint8，`enum item_special_type` | 武器的特殊效果：4 把 `special_chance` 加進暴擊率（0x2A0F0-0x2A0F9、0x1EE17-0x1EE20），2 以 `special_chance`% 的機率讓防守方中毒 2～5 回合（0x2A0FF-0x2A132、0x1EE29-0x1EE5D），3 是連擊（0x2A13B-0x2A140、0x1E8B1-0x1E8B6） |
| +10 | 1 | `special_chance` | uint8 | `special_type` 的百分比參數（0x2A04E-0x2A052、0x1ED76-0x1ED7A） |
| +11 | 1 | `range_min` | uint8 | 武器射程的最近距離：以 fd2_compute_aoe_targets 第 5 個參數（內圈排除半徑）傳出（0x18E00-0x18E15）；大於 1 不能預設攻擊相鄰目標（0x1DF47-0x1DF4E），等於 1 才能反擊（0x1F176-0x1F17D） |
| +12 | 1 | `range_max` | uint8 | 武器射程的最遠距離：以 fd2_compute_aoe_targets 第 4 個參數傳出（0x18E0B-0x18E16） |
| +13 | 1 | `use_effect` | uint8，`enum item_use_effect` | 使用效果代碼，0 是不能使用（0x1BB6C-0x1BB72、0x1573E-0x15744）；分派見 `consts_item_use_effect` |
| +14 | 2 | `use_param` | int16 | 使用效果的參數（數量或法術編號），一個 16 位元欄位：6 個讀取點全部是 word（0x20CB5、0x1589F、0x18647、0x18696、0x2DDE9、0x2DE40） |
| +16 | 1 | `cast_range` | uint8 | 從使用者起算的施放距離，範圍代碼（fd2_compute_aoe_targets 第 4 個參數的編碼，與 `spell_effect.cast_range` 相同）：玩家選單原樣傳出（0x1BD2D-0x1BD43）；AI 在代碼大於 0xF 時改用減 0x10 的步數做直線掃描（0x150C2-0x150F1、0x1578F-0x157B5） |
| +17 | 1 | `target_side` | uint8 | 使用效果作用對象的隊伍篩選值，只有 AI 讀：使用者陣營參數為 0 時反轉成 0／1，非 0 時原樣當 fd2_compute_aoe_targets 第 6 個參數（0x150A2-0x150B5、0x15854-0x15865、0x1578B） |
| +18 | 1 | `area` | uint8 | 以選定格為中心的效果範圍，範圍代碼（0x1BD7D、0x150FE、0x157C2）；加 2 寫進 `data_fd2_battle_anim_phase`（0x1BD0D-0x1BD14、0x15139-0x15140） |
| +19 | 2 | `price` | uint16 | 買價（0x2F22A-0x2F22E、0x2DEB7）；賣價是它乘 3 除以 4（0x2F7BE-0x2F7CE、0x2DEC4-0x2DED5） |
| +21 | 1 | `player_target_side` | uint8 | 同一個隊伍篩選值，只有玩家的道具指令讀：fd2_compute_aoe_targets 第 6 個參數（0x1BD24、0x1BD76）與 fd2_wait_for_action_target_input 第 1 個參數（0x1BD4F） |
| +22 | 1 | `unknown_16` | uint8 | 沒有任何指令讀它。215 筆都是 0（最後一筆的這個 byte 在 0x615FD） |

### 裁決

- **表的起點**：表從 0x602AD 開始，每筆記錄從 `type` 開始、最後 1 byte `unknown_16` 是沒人讀的 0（表尾 0x615FD 是 0）；0x602AC 的 byte（0x0B）是前一張表 `data_fd2_ui_password_answer_table` 的最後 1 byte（該表 0x60181 起 300 byte）。依據：存取函式的基底是 0x602AD（0x4E579 `LEA EDX,[0x602AD]`）；讀過全部 23 個呼叫點，沒有任何指令以負位移讀回傳指標；全程式沒有任何指令或資料指向 0x602AC、0x615FD（`object3_00060000` 設計第 5 部分）。全域的位址與 `data_fd2_ui_password_answer_table` 的長度寫在 `object3_00060000` 的「全域型別」。
- **存取函式與呼叫端**：fd2_get_item_effect_entry 回傳 `const item_effect *`（`&table[item_id]`：0x4E572 `MOV EDX,0x17`、0x4E577 `MUL`、0x4E579 `LEA EDX,[0x602AD]`、0x4E57F `ADD`），23 個呼叫點（22 個函式）都以欄位名讀取。
- **+1～+7 的號性**：四個欄位的 20 個讀取點全部是 `MOVSX`（0x114BF、0x114C7、0x114CF、0x114D6、0x1B7C6、0x1B7CE、0x1B7D6、0x1B7DD、0x2EFF8、0x2F009、0x2F016、0x2F021、0x2F070、0x2F078、0x2F07E、0x2F086、0x185E2、0x1861C、0x2DD84、0x2DDBE），沒有任何零擴展，宣告成 `int16`。表中的值都不是負的（最大 450）。
- **+14 是一個 word**：6 個讀取點都是 word 讀取，沒有任何 byte 讀取，`use_param_lo`／`use_param_hi` 合併成 `use_param`。號性：4 個是 `MOVSX`（清單顯示：0x18647、0x18696、0x2DDE9、0x2DE40），2 個是 `MOVZX`（0x20CB5 使用效果分派、0x1589F AI 計分）。表中的值最大 999，兩種讀法結果相同；依多數宣告成 `int16`（同一個函式裡 `price` 以 `MOVZX` 讀、`use_param` 以 `MOVSX` 讀，0x2DEB7 對 0x2DDE9，可見兩欄的號性本來就不同），兩個零擴展讀取處在 src/ 寫成轉型成 `uint16` 的欄位讀取。
- **`price` 的號性**：3 個讀取點都是 `MOVZX`（0x2DEB7、0x2F22A、0x2F7BE），表中有 60000（傳送法杖），維持 `uint16`。
- **+16 的名稱**：改名 `cast_range`（原名 `cast_range_flags`）。沒有任何一處把它當位元旗標測試：玩家選單把整個 byte 當範圍代碼傳出（0x1BD2D-0x1BD43），AI 的判斷是「大於 0xF」（0x150CC-0x150CF、0x15735-0x15738、0x15795-0x15798）後減 0x10（0x150D3、0x1579C）。它與 `spell_effect.cast_range` 是同一種編碼，用同一個名稱。表中的值：0～4，以及道具 0x4F 光束炮的 0x1F（0x609D6）。
- **+17 與 +21 是同一個值的兩份**：兩欄在 215 筆中逐筆相等（值只有 0、1、5）。AI 的三個函式只讀 +17（0x150A2、0x150B5、0x1578B、0x15854），玩家的道具指令只讀 +21（0x1BD24、0x1BD4F、0x1BD76），沒有任何函式兩個都讀。+17 保留 `target_side`（與 `spell_effect.target_side` 同名同義），+21 由 `trailing_22` 改名 `player_target_side`。值 5 不符合 fd2_compute_aoe_targets 的任何一種篩選（0x14992-0x149D2 只認 0～3），選不到任何單位；表中 `use_effect` 為 0 的 182 筆正好就是這個值為 5 的 182 筆。
- **`enum item_type`**：`table.h` 現有的 11 個 `#define ITEM_TYPE_*` 改成列舉（整數常數一律是 enum 常數）。成員的意義取自表的內容（每個類型有哪些道具，名稱依 FDTXT 名稱頁），不是 asm：asm 只區分「0x14 以下」「0x15～0x1F」「0x20」三段，其餘只做相等比較（職業可裝備類型表）。只為多件道具共用、意義明確的類型取名：0x01 劍與刀、0x03 矛、0x04 斧、0x05 弓、0x06 棍杖、0x07 爪、0x08 機械手臂、0x15 布衣、0x16 皮甲、0x17 鎖甲、0x18 鎧甲、0x19 長袍、0x1A 武道服、0x1B 裝甲、0x20 消耗品、0x21 寶石、0x22 特殊道具。刪除三個與表不符的舊名：`ITEM_TYPE_BLADE`（2：沒有任何道具是這個類型，小刀與匕首都是 1）、`ITEM_TYPE_ARMOR`（0x10：是道具 0x53 巨岩手臂一件）、`ITEM_TYPE_ACCESSORY`（0x18：是鎧甲類）。各只有一件道具的類型（0x09～0x14 光束武器、槍砲與魔物的天生武器，0x1C～0x1F 魔物的外皮）不取名，寫在註解。src/ 沒有任何地方使用舊的 `ITEM_TYPE_*`。
- **類型的分界常數**：另放 `enum item_type_range`（做法同 `consts_job_id` 的 `job_id_range`）：`ITEM_TYPE_WEAPON_LAST` = 0x14（asm 寫成「大於 0x14」的 4 處）、`ITEM_TYPE_ARMOR_FIRST` = 0x15（asm 寫成「小於 0x15」的 4 處）。兩個常數是同一條分界的兩種寫法，立即數不同所以各有名稱。0x20 不另訂分界名：0x185FD 的一次 `CMP ECX,0x20` 同時供「小於 0x20」（0x18600 JGE）與「等於 0x20」（0x18622 JNZ）使用（0x2DD9F／0x2DDC4 相同），同一個立即數就是消耗品的類型值，全部寫成 `ITEM_TYPE_CONSUMABLE`（它也是第一個非裝備的類型）。
- **`enum item_special_type`**：`ITEM_SPECIAL_POISON` = 2、`ITEM_SPECIAL_DOUBLE_ATTACK` = 3、`ITEM_SPECIAL_CRIT_BONUS` = 4，依據見版面表 +9 一列。表中的值只有 0、2、3、4（3 只有道具 0x47 魔龍爪）。
- **認領其他單位的同類常數**：`type` 與 `special_type` 的比較值有 18 筆是其他單位（`rest_ui_menu_status`、`rest_gfx_rndmenu`、`rest_ui_menu_shop`、`rest_battle_battle`）的候選；它們與本單位的 7 筆是同一組列舉值，有些還在同一個運算式裡（0x2F052 與 0x2F05C、0x2F061、0x2F06B），全部讀過 asm 後由本單位認領（「個別決定」），src/ 一次換完。

## 型別、長度、邊界與依據

- 記錄大小 23 byte：fd2_get_item_effect_entry 以 0x17 乘道具編號（0x4E572-0x4E577）。`ASSERT_SIZE(item_effect, 23)` 與各 `ASSERT_OFFSET` 的值就是 asm 中對回傳指標的存取位移（存取函式的基底 0x602AD 就是表的起點，0x4E579）。
- `type`（+0，byte）：`MOVZX`（0x1C1FE、0x1E9C5、0x2EFD4、0x2F059、0x2F068、0x1858F、0x1864D、0x18747、0x2DD2F、0x2DDEF、0x2DF4D、0x2F10A、0x2F12D、0x2F13F、0x2F30F、0x2F405）。值域 0x01～0x22。
- `ap`、`ht`、`dp`、`ev`（+1、+3、+5、+7，word）：全部 `MOVSX r32,word ptr`，位址見「裁決」。
- `special_type`（+9，byte）：`MOVZX`（0x1E8AD、0x2A04A、0x1ED72）；`special_chance`（+10，byte）：`MOVZX`（0x2A04E、0x1ED76）。
- `range_min`（+11，byte）：`MOVZX`（0x142B2、0x18E00、0x1DF47、0x1F176）；`range_max`（+12，byte）：`MOVZX`（0x142BA、0x18E0B）。表中 `range_min` 是 0～2、`range_max` 是 0～6。
- `use_effect`（+13，byte）：0x20CBD 以 `MOV BL` 讀 1 byte 後 0x20CC0 `MOVZX`，其餘 `MOVZX`（0x1573E、0x158A3、0x1BB6C、0x1BD1A、0x1BDAD、0x18624、0x18655、0x2DDC6、0x2DDF7）。
- `use_param`（+14，word）：見「裁決」。
- `cast_range`（+16，byte）：0x1572F、0x1578F、0x150C2 以 `MOV r8` 讀 1 byte 後 `MOVZX`（0x15732、0x15792、0x150C9），0x1BD2D 是 `MOVZX`。
- `target_side`（+17，byte）：`MOVZX`（0x150A2、0x150B5、0x1578B、0x15854）。
- `area`（+18，byte）：`MOVZX`（0x150FE、0x15139、0x157C2、0x1BD0D、0x1BD7D）。表中的值：0、1、2，以及道具 0x4F 光束炮的 4（0x609D8）。
- `price`（+19，word）：`MOVZX`（0x2DEB7、0x2F22A、0x2F7BE）。
- `player_target_side`（+21，byte）：`MOVZX`（0x1BD24、0x1BD4F、0x1BD76）。
- 表中各值讀自 `src/table/btltab3.c` 的初始值；重建版的表與原版 0x602AD 起 4945 byte 逐 byte 相同。
- 列舉常數的號性：`type` 的大小比較全部是有號跳躍（JGE／JL／JG／JLE，位址見版面表）。src/ 中左邊是 `uint8` 變數（整數提升後是 int）的大小比較寫成 `(int)ITEM_TYPE_ARMOR_FIRST`、`(int)ITEM_TYPE_CONSUMABLE`，這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）；相等比較直接寫常數名。fd2_compute_equipped_stats_with_item_preview 的四個比較是有號比較（0x2F052／0x2F061 `CMP dword ptr [ESP+0x4],0x14` 比 `int preview_type`，0x2F059／0x2F068 `MOVZX` 讀入 `type` 後 0x2F05C／0x2F06B `CMP EDX,0x14`，跳躍是 0x2F057 JG、0x2F05F JG、0x2F066 JLE、0x2F06E JG），src/ 寫成 `preview_type <= (int)ITEM_TYPE_WEAPON_LAST`、`(int)slot_effect->type > (int)ITEM_TYPE_WEAPON_LAST` 等。
- 儲存：`item_effect.type`（uint8）註明 `enum item_type`、`item_effect.special_type`（uint8）註明 `enum item_special_type`、`item_effect.use_effect`（uint8）註明 `enum item_use_effect`；Ghidra 端三個 enum 都是 1 byte。`item_type_range` 沒有被任何儲存註明。

## 後續事項

- 101：確認註解有誤，但這條規則不屬於本物件。fd2_equip_item_in_slot 在 0x1C18A-0x1C1B0 比較的是道具編號（要裝備的那格：0x1C169 fd2_get_inventory_slot_item_id 的回傳值；已裝備的每格：0x1C192、0x1C1A6 讀 `inventory` 記錄的 +1）是否有號小於 0x80，兩者同在一邊（都小於或都大於等於 0x80）就把已裝備那格的旗標清成 0（0x1C1B2），完全不讀道具表。道具編號 0x80 是布衣，0x80～0xBF 是防具（道具表的 `type` 0x15～0x1F），所以這條規則是「武器一件、防具一件」，不是註解說的「一件武器加一本法術書」，0x80 以上也不是法術書。編號 0x7B、0x7C、0x7F（巨岩鎧、魔神甲、魔岩鎧，`type` 0x15／0x18）與 0x58～0x66 中的非裝備在這裡算小於 0x80 那一邊——這是 asm 的事實；它與商店預覽以 `type` 大於 0x14 區分防具（0x2F052-0x2F06E）是兩套不同的分法。0x80 這個道具編號分界（I:0001c18a:1 等）已由 `inventory_slot` 認領為 `EQUIP_CLASS_ARMOR_FIRST_ITEM`，函式標頭的更正由該紀錄交給第 36 張（見「交出的事項」）。
- 444：確認，錯的是常數不是註解。fd2_render_shop_item_grid 在 0x2DD65-0x2DD68 以「`type` 有號小於 0x15」顯示 AP 圖示 0x40 與 `ap`（0x2DD84），0x2DD9F-0x2DDA2 以「小於 0x20」顯示 DP 圖示 0x41 與 `dp`（0x2DDBE）。道具表中 `type` 0x0D～0x14 是魔物的天生武器（拳頭、利爪、觸手、巨岩手臂、激水炮、風牙斬、魔燄波、空雷震，各一件），0x15 起才是防具，所以分界與註解都對；`ITEM_TYPE_ARMOR` 0x10、`ITEM_TYPE_ACCESSORY` 0x18 的值是錯的，本設計刪除並改成 `enum item_type`。
- 541：確認並改名。fd2_item_command_menu_dispatch 在 0x1BD24、0x1BD76 把回傳指標 +0x15（`player_target_side`）推成 fd2_compute_aoe_targets 的第 6 個參數，0x1BD4F 推成 fd2_wait_for_action_target_input 的第 1 個參數；欄位改名 `player_target_side`。表中的值是 0（10 筆）、1（23 筆）、5（182 筆），與 +17 逐筆相同。
- 別的單位交來的事項（以單位名稱 `item_effect` 與本單位候選的 key、位址搜尋已提交設計紀錄的「交出的事項」）：
  - `rebuild_info/records/data/object3_00060000.md`「給 `item_effect`」（1）表的起點是 0x602AD（0x4E572-0x4E57F）：同意，版面就是這個起點（見「裁決」的「表的起點」）。（2）`ITEM_TYPE_ARMOR`、`ITEM_TYPE_ACCESSORY` 與表不符及表中實際的類型值（0x1C1FE 讀的 byte）：逐類型對照道具表後確認，改成 `enum item_type`（見「裁決」）。（3）退回的 20 筆欄位紀錄（0x114BF、0x114C7、0x114CF、0x114D6、0x1B7C6、0x1B7CE、0x1B7D6、0x1B7DD、0x2EFD4、0x2EFF8、0x2F009、0x2F016、0x2F021、0x2F059、0x2F068、0x2F070、0x2F078、0x2F07E、0x2F086、0x1589F）：全部讀過 asm 並認領（「個別決定」）。
  - `rebuild_info/records/data/spell_effect.md`「給 `item_effect`」（`cast_range`、`target_side`、`area` 與法術表 +3、+6、+4 是否同一種編碼）：+16 與 +18 是同一種範圍代碼（0x1BD2D-0x1BD43、0x1BD7D-0x1BD93 原樣當 fd2_compute_aoe_targets 第 4 個參數），+16 改名 `cast_range`、+18 維持 `area`，註解引用同一段說明。+17 是同一種隊伍篩選值，維持 `target_side`；道具另有 +21 的第二份（玩家選單用），法術表沒有對應的欄位。
  - `rebuild_info/records/data/consts_item_use_effect.md`「item_effect」：（a）該單位認領的 9 筆效果代碼常數已不在本單位的候選中，不必再退回。（b）`item_effect.use_effect` 加上 `/* enum item_use_effect */`（0x20CBD 等 byte 讀取）：已列入「套用」。同一份紀錄留下不改的 `item_type == 0x20`（`src/gfx/rndstat.c`、`src/gfx/rndmenu.c`）由本設計換成 `ITEM_TYPE_CONSUMABLE`。
  - `rebuild_info/records/data/inventory_slot.md`「item_effect」（type 欄的分界 0x14／0x15、0x20 與道具編號分界 `EQUIP_CLASS_ARMOR_FIRST_ITEM` 0x80 是兩套判斷，編號 0x7B、0x7C、0x7F 的類型是防具）：同意，與後續事項 101 的結論相同（0x1C18A-0x1C1B2 只看編號；0x2F052-0x2F06E、0x1874A、0x185C3 看 type）。本設計的 `ITEM_TYPE_WEAPON_LAST`／`ITEM_TYPE_ARMOR_FIRST`／`ITEM_TYPE_CONSUMABLE` 只用於 type 欄的比較，0x80 的常數沿用該單位的 `EQUIP_CLASS_ARMOR_FIRST_ITEM`，兩者在 header 註解中不互相取代。
  - `rebuild_info/records/data/runtime_char.md` 提到的 0x1B7C6、0x1B7CE、0x1B7D6、0x1B7DD（`ap`、`dp`、`ht`、`ev`）：與本設計一致，四筆由本單位認領。

## 重大翻案

- 道具表的 +21 不是沒意義的「尾端 byte」：它是玩家使用道具時用來篩選可選目標的隊伍值，內容和 +17「作用對象」逐筆相同；敵方 AI 讀 +17，玩家的道具指令讀 +21。依據：0001bd24, 0001bd4f, 0001bd76, 000150a2-000150b5
- 道具表 +16「施放距離」不是「bit 4 是直線旗標、低 4 位是距離」：它和法術表一樣是一個範圍代碼，玩家選單把整個 byte 傳給目標篩選函式，AI 則在代碼大於 15 時減掉 16 當直線掃描的步數；表中光束炮的值是 0x1F。知識庫 `assets/tables/item_effect.md` 與 `table.h` 的註解都要改。依據：0001bd2d-0001bd43, 000150c2-000150f1
- 道具表 +17「作用對象」不只有 0（敵）和 1（己）：不能使用的 182 件道具這一欄是 5，這個值選不到任何單位。依據：00014992-000149d2, 0001573e-00015744
- 道具表 +18「影響範圍」的最大值不是 3：表中只有 0、1、2，以及光束炮的 4（表中 0x609D8）。依據：000150fe-00015114, 00015139-00015140
- 道具表 +14、+15 不是兩個各 1 byte 的「參數 low／high」，而是一個 16 位元的使用參數：六個讀取點全部一次讀 2 byte。依據：00020cb5, 0001589f, 00018647, 00018696, 0002dde9, 0002de40
- 道具表的攻擊、命中、防禦、迴避加成（+1～+7）是有號數：二十個讀取點全部以有號擴展讀出，知識庫寫的是無號 u16。依據：000114bf-000114d6, 0001b7c6-0001b7dd, 0002eff8-0002f021
- 「裝備道具時卸下同類裝備」的規則看的是道具編號是否小於 0x80（武器一件、防具一件），不是 src/ 註解說的「一件武器加一本法術書」；0x80 以上是防具，不是法術書。依據：0001c18a-0001c1b2
- `table.h` 的道具類型常數有三個與道具表不符：類型 2（原名 BLADE）沒有任何道具使用，小刀與匕首都是類型 1；武器與防具的分界是 0x14／0x15，不是原本寫的「0x10 是防具、0x18 是飾品」。依據：0002f052-0002f06e, 000185c3-000185c6, 0001c1fe

## 交出的事項

- 道具表從 0x602AD 開始的版面改正已完成（0x4E572-0x4E57F）：`data_fd2_ui_password_answer_table` 是 300 byte（0x60181～0x602AC）、`data_fd2_battle_item_effect_table` 在 0x602AD（0x615FD 是最後一筆的最後 1 byte）、`item_effect` 沒有 +0 的前綴欄而在最後有沒人讀的 `unknown_16`、fd2_get_item_effect_entry 回傳 `const item_effect *`（`&table[item_id]`）、23 個呼叫點（位址見「設計」第一段）都以欄位名讀取（`use_param` 在 0x20CB5、0x1589F 兩處以 `uint16` 讀、其餘依欄位型別）。重建版兩張表的內容與原版 0x60181 起 300 byte、0x602AD 起 4945 byte 逐 byte 相同；`object3_00060000` 的「全域型別」（0x60181、0x602AD 兩列）與「Ghidra 標籤」也是這個版面。
- 給 `rest_ui_menu_status`：（1）fd2_equip_item_in_slot 的函式標頭把道具編號 0x80 以上寫成 spellbooks/spells、規則寫成「one weapon + one spellbook」，與 asm 不符（0x1C18A-0x1C1B2，見「後續事項」101）：0x80 以上是防具，規則是武器一件、防具一件。0x80 的常數已由 `inventory_slot` 定為 `EQUIP_CLASS_ARMOR_FIRST_ITEM`，標頭的更正也已列入該紀錄交給第 36 張（逐函式改寫）的事項，本項與它是同一件事，不另做。（2）fd2_compute_equipped_stats_with_item_preview 的四個類型比較在原版是有號跳躍（0x2F057 JG、0x2F05F JG、0x2F066 JLE、0x2F06E JG），src/ 以 `int` 比較，常數寫成 `(int)ITEM_TYPE_WEAPON_LAST`。該函式的四筆常數（I:0002f052:1、I:0002f05c:1、I:0002f061:1、I:0002f06b:1）已由本單位認領。（3）fd2_item_command_menu_dispatch 的函式標頭把回傳指標 +0x15 寫成 `kind=item[0x15]`，它是 `item_effect.player_target_side`（隊伍篩選值，0x1BD24、0x1BD4F、0x1BD76）。
- 給 `rest_gfx_rndmenu`：fd2_render_shop_item_grid 的 5 筆類型常數（I:0002dc98:1、I:0002dd65:1、I:0002dd9f:1、I:0002ddf2:1、I:0002df50:1）已由本單位認領並換成常數名，該單位不必再處理。
- 給 `rest_ui_menu_shop`：fd2_run_buy_item_menu 的 5 筆類型常數（I:0002f10d:1、I:0002f130:1、I:0002f142:1、I:0002f312:1、I:0002f408:1）已由本單位認領。0x2F10D 與 0x2F130 在 asm 是兩次比較（職業檢查不通過後 0x2F12D 重讀 `type` 再比一次），src/ 現在只有一個 `*item_entry < 0x20`；指令序列是否對齊在改寫該函式時確認。
- 給 `rest_battle_battle`：（1）fd2_calculate_combat_hit_outcome 與 fd2_execute_attack_damage_calculation 的 5 筆 `special_type` 常數（I:0002a0f0:1、I:0002a0ff:1、I:0002a13b:1、I:0001ee17:1、I:0001ee29:1）已由本單位認領。（2）fd2_execute_attack_damage_calculation 的函式標頭寫「weapon_class = entry[9] (1 normal / 2 poison / 4 always-crit)」：4 不是必定暴擊，而是把 `special_chance` 加進暴擊率（0x1EE17-0x1EE20）；表中也沒有值 1。區域變數 `weapon_class`、`weapon_elem` 其實是 `special_type`、`special_chance`，改寫時改名。（3）I:0001df4b:1、I:0001f17a:1（與 `range_min` 比較的 1）是遊戲規則數值，留給該單位。
- 給 `params_battle_btl_aitg`、`rest_battle_btl_ai`、`rest_battle_btl_aisc`：`item_effect.cast_range` 的範圍代碼基底（I:000150cc:1、I:000150d3:1、I:0001514a:1、I:000151e7:1、I:00015735:1、I:00015795:1、I:0001579c:1 的 0xF／0x10）與 fd2_compute_aoe_targets 第 4 個參數的基底 0x10 是同一個常數（`spell_effect.md` 已交給 `params_battle_btl_aitg` 命名）；AI 對道具走的是直線掃描 fd2_scan_chars_along_line_with_team_filter（0x150F1、0x157B5），玩家選單走 fd2_compute_aoe_targets 的十字形（0x1BD43），同一個代碼在兩條路徑的形狀不同是 asm 的事實。隊伍篩選值若訂 enum：`item_effect.target_side`、`player_target_side` 存的就是它（表中 0、1、5，其中 5 不是合法的篩選值）。
- 給 `object2_000514ca`：I:0001513d:1、I:0001bd11:1（`area` 加 2 寫進 `data_fd2_battle_anim_phase`）的第 1 階段說明寫「範圍 0～3 對應模式 2～5」；道具表的 `area` 是 0、1、2 與光束炮（道具 0x4F）的 4，AI 路徑 0x15139-0x15140 在判斷 `cast_range` 之前就寫入，所以光束炮會寫入 6（之後走直線分支 0x15168，不呼叫 fd2_pan_cursor_to_tile_animated）。設計游標疊圖模式的值域時把 6 算進去。
- 給 `object3_00060000`（或編排者）：`job_allowed_items_entry.item_types` 的元素值就是 `enum item_type`（0x1C20B-0x1C20F 與道具的 `type` 相等比較），可以加上 `/* enum item_type */`；該表第 7 列（職業 7）列了類型 2，但沒有任何道具是類型 2，第 8、9、11、12、15、17、23 列列了本列舉沒有取名的 0x09～0x0D。`table.h` 剩下的 `#define ITEM_COUNT 215`、`ITEM_ID_MAX 0xD6` 等整數 `#define` 不屬於本單位的候選，仍待改成 enum 常數。
- 給編排者（知識庫與工具）：`assets/tables/item_effect.md` 與 `assets/tables/_index.md` 中道具表的欄名對照已依本紀錄與「重大翻案」更新（加成欄的號性、`use_param` 合併、`cast_range`／`target_side`／`area`／`player_target_side` 四列的欄名與意義、Ghidra 型別 `item_effect[215]`）；`tools/src_refine/data/src_info.json` 中描述 `item_effect` 欄位的文字要依本紀錄更新。套用者的提交範圍不含這些檔案。

## 套用

src/ 的修改只有 struct 宣告（欄位改名、型別、合併 +15／+16）、表的初始值寫法、列舉，以及把字面值換成常數名；不改任何運算。FD2.EXE 預期不變，以 `apply.py gate` 判定。函式標頭註解一律不動（Ghidra 的 plate 因此不變）。行號以本紀錄寫成時的 src/ 為準，已移動時以「函式名加原文」定位。

### 1. src/include/table.h

（a）`item_effect` 的區塊註解、定義與斷言整段替換。替換前（第 8-53 行）是以 `/* ====` 開頭、內含 `* item_effect  (23 bytes)` 的區塊註解，到 `ASSERT_SIZE(item_effect, 23);` 為止。替換後：

```c
/* ========================================================================
 * item_effect  (23 bytes)
 *
 * .object3 table @ 0x602AC, 215 entries, indexed by item id; read only
 * through fd2_get_item_effect_entry, which returns the address of the type
 * field (entry + 1), so the offsets in the code are one less than here.
 *
 * cast_range and area hold the range code that fd2_compute_aoe_targets takes
 * as its 4th argument (see spell_effect). target_side and player_target_side
 * hold its 6th argument, the team filter: 0 = team 0 (enemy) units, 1 = units
 * of any other team. The two fields are equal in every entry; an item without
 * a use effect has 5 in both, which matches no unit.
 * ======================================================================== */
typedef struct {
    uint8  unknown_00;          /* +0  read by no code; 0x0B in entry 0, 0 in every other entry */
    uint8  type;                /* +1  item type */ /* enum item_type */
    int16  ap;                  /* +2  attack bonus while equipped */
    int16  ht;                  /* +4  hit bonus while equipped */
    int16  dp;                  /* +6  defense bonus while equipped */
    int16  ev;                  /* +8  evasion bonus while equipped */
    uint8  special_type;        /* +10 weapon special effect (0 = none) */ /* enum item_special_type */
    uint8  special_chance;      /* +11 percent parameter of special_type */
    uint8  range_min;           /* +12 weapon attack range: nearest distance */
    uint8  range_max;           /* +13 weapon attack range: farthest distance */
    uint8  use_effect;          /* +14 use effect (0 = cannot be used) */ /* enum item_use_effect */
    int16  use_param;           /* +15 parameter of use_effect (an amount or a spell id); two readers zero-extend it */
    uint8  cast_range;          /* +17 reach from the user (range code); the enemy AI scans a straight line of (code - 0x10) steps for a code of 0x10 and above */
    uint8  target_side;         /* +18 team filter of the use effect, seen from a player user; read by the enemy AI only */
    uint8  area;                /* +19 effect area around the chosen tile (range code) */
    uint16 price;               /* +20 buying price; the selling price is price * 3 / 4 */
    uint8  player_target_side;  /* +22 the same team filter as target_side; read by the player's item command only */
} item_effect;

ASSERT_OFFSET(item_effect, unknown_00,         0);
ASSERT_OFFSET(item_effect, type,               1);
ASSERT_OFFSET(item_effect, ap,                 2);
ASSERT_OFFSET(item_effect, ht,                 4);
ASSERT_OFFSET(item_effect, dp,                 6);
ASSERT_OFFSET(item_effect, ev,                 8);
ASSERT_OFFSET(item_effect, special_type,       10);
ASSERT_OFFSET(item_effect, special_chance,     11);
ASSERT_OFFSET(item_effect, range_min,          12);
ASSERT_OFFSET(item_effect, range_max,          13);
ASSERT_OFFSET(item_effect, use_effect,         14);
ASSERT_OFFSET(item_effect, use_param,          15);
ASSERT_OFFSET(item_effect, cast_range,         17);
ASSERT_OFFSET(item_effect, target_side,        18);
ASSERT_OFFSET(item_effect, area,               19);
ASSERT_OFFSET(item_effect, price,              20);
ASSERT_OFFSET(item_effect, player_target_side, 22);
ASSERT_SIZE(item_effect, 23);

/* Item type codes: the values of item_effect.type, also listed per job in
 * job_allowed_items_entry.item_types. The names follow the items that carry
 * each type. Types without a name here belong to one item each: 0x09-0x0C the
 * beam weapons and guns (光束劍, 狙擊槍, 光束槍, 光束炮), 0x0D-0x14 the natural
 * weapons of monsters (拳頭 .. 空雷震), 0x1C-0x1F the hides of monsters
 * (硬皮 .. 虛無護甲). No item has type 0x02. */
enum item_type {
    ITEM_TYPE_SWORD         = 0x01, /* swords and knives (短劍 .. 地獄刀), 雷神鞭, the breath attacks of monsters (火燄, 冰燄, 黑暗波) and the blank and placeholder entries */
    ITEM_TYPE_SPEAR         = 0x03, /* spears, lances and halberds (刺矛 .. 巨神戟) */
    ITEM_TYPE_AXE           = 0x04, /* axes and war hammers (手斧 .. 魔神斧) */
    ITEM_TYPE_BOW           = 0x05, /* bows (短弓 .. 風神弓, 十字弓, 水晶弓, 火神弓) */
    ITEM_TYPE_STAFF         = 0x06, /* staves, maces and rods (長棍 .. 光之杖, 傳送法杖) */
    ITEM_TYPE_CLAW          = 0x07, /* claws, knuckles and rings (鐵指套 .. 魔龍爪, 鬥神指環) */
    ITEM_TYPE_MECH_ARM      = 0x08, /* 威力手臂 .. 衝擊手臂 */
    ITEM_TYPE_CLOTHES       = 0x15, /* 布衣 .. 元素護體, 王袍, 巨岩鎧, 魔岩鎧 */
    ITEM_TYPE_LEATHER_ARMOR = 0x16, /* 皮甲 .. 雷神服 */
    ITEM_TYPE_MAIL_ARMOR    = 0x17, /* 環狀甲 .. 龍鱗甲 */
    ITEM_TYPE_PLATE_ARMOR   = 0x18, /* 鎧甲 .. 龍神鎧甲, 魔神甲 */
    ITEM_TYPE_ROBE          = 0x19, /* 長袍 .. 天之袍, 地之袍, 水之袍 */
    ITEM_TYPE_MARTIAL_WEAR  = 0x1A, /* 武道服 .. 武神護甲, 鬥士護甲 */
    ITEM_TYPE_MECH_ARMOR    = 0x1B, /* 戰鬥裝甲 .. 特殊裝甲, 大地裝甲 */
    ITEM_TYPE_CONSUMABLE    = 0x20, /* consumables (藥草 .. 速度藥水, 魔法水, 水晶粒, 生命之實, 魔力水晶, 風精之羽, 修理套件); also the first type that is not equipment: every type below it is a weapon or an armor */
    ITEM_TYPE_GEM           = 0x21, /* 綠寶石, 紅寶石, 藍寶石, 鑽石 */
    ITEM_TYPE_SPECIAL       = 0x22  /* promotion items, plot items and the usable 眼 items (聖者之戒 .. 白金徽章, 天空之鑰, 飛龍卵, 控制中樞 .. 火之眼) */
};

/* The boundary between weapon types and armor types of enum item_type. */
enum item_type_range {
    ITEM_TYPE_WEAPON_LAST = 0x14, /* last weapon type: a type above it (and below ITEM_TYPE_CONSUMABLE) is an armor */
    ITEM_TYPE_ARMOR_FIRST = 0x15  /* first armor type: a type below it is a weapon */
};

/* Weapon special effects: the values of item_effect.special_type. */
enum item_special_type {
    ITEM_SPECIAL_POISON        = 0x02, /* special_chance percent chance to poison the defender for 2 to 5 turns */
    ITEM_SPECIAL_DOUBLE_ATTACK = 0x03, /* the attack hits twice */
    ITEM_SPECIAL_CRIT_BONUS    = 0x04  /* special_chance is added to the critical hit chance */
};
```

（b）緊接其後的 `enum item_use_effect` 前的註解中，`entry (use_param_lo / use_param_hi as one word). 0 means the item cannot be` 改成 `entry (item_effect.use_param). 0 means the item cannot be`。其餘不動。

（c）刪除 `#pragma pack()` 之後的這 12 行與其後的一個空行（`/* Item count */` 之前）：

```c
/* Item type codes (item_effect.type) */
#define ITEM_TYPE_SWORD         0x01
#define ITEM_TYPE_BLADE         0x02
#define ITEM_TYPE_SPEAR         0x03
#define ITEM_TYPE_AXE           0x04
#define ITEM_TYPE_BOW           0x05
#define ITEM_TYPE_STAFF         0x06
#define ITEM_TYPE_CLAW          0x07
#define ITEM_TYPE_MECH_ARM      0x08
#define ITEM_TYPE_ARMOR         0x10
#define ITEM_TYPE_ACCESSORY     0x18
#define ITEM_TYPE_CONSUMABLE    0x20
```

（d）`spell_effect` 的宣告、`fd2_get_item_effect_entry` 的原型與其他內容不動。

### 2. src/table/btltab3.c

（a）`data_fd2_battle_item_effect_table` 定義前的區塊註解中，從 ` * the returned pointer P aims at field +1, the type byte). The 22 callers` 那一行到 ` * Bytes are byte-exact from FD2.LE .object3 @ 0x602AC.` 的前一行為止，替換成：

```c
 * the returned pointer P aims at field +1, the type byte). The callers
 * (combat / AI / inventory / shop paths) index later fields by byte/word
 * offset off P, so P-relative +k maps to struct offset (k+1):
 *   P[+0x0D]=use_effect, P[+0x0E]=use_param (word), P[+0x10]=cast_range,
 *   P[+0x11]=target_side, P[+0x12]=area, P[+0x13]=price (word),
 *   P[+0x15]=player_target_side. No writer exists; const data table.
 *
 * Field order (pack(1), little-endian) per struct item_effect in table.h:
 *   unknown_00, type, ap, ht, dp, ev, special_type, special_chance,
 *   range_min, range_max, use_effect, use_param, cast_range, target_side,
 *   area, price, player_target_side.
```

（b）初始值：215 列現在每列 18 個值，第 12、13 個值（從 1 算起）是 `use_param_lo`、`use_param_hi`。每列改成 17 個值：把第 12、13 個值合併成一個值（第 12 個值 + 256 × 第 13 個值），其餘的值與順序不動。第 13 個值不是 0 的只有下面 5 列（列號是道具編號，從 0 算起），合併後的值如下；其餘 210 列的第 13 個值是 0，直接刪掉它：

| 道具編號 | 原第 12、13 個值 | 合併後 |
| --- | --- | --- |
| 0x3A | 44, 1 | 300 |
| 0x3D | 244, 1 | 500 |
| 0x66 | 244, 1 | 500 |
| 0xC2 | 44, 1 | 300 |
| 0xC3 | 231, 3 | 999 |

例：第 0 列 `{ 11,1,10,95,0,0,0,0,1,1,0,0,0,0,5,0,50,5 },` 改成 `{ 11,1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5 },`。改完後確認 215 列都是 17 個值。

（c）同檔 `data_fd2_battle_job_allowed_items_table` 與 `spell_effect` 表的註解不動。

### 3. src/gfx/rndstat.c（fd2_render_inventory_item_grid，只改函式本體）

- `if (item_type < 0x15) {`（2 處：選背景圖示、選數值欄）都改成 `if (item_type < (int)ITEM_TYPE_ARMOR_FIRST) {`。
- `} else if (item_type < 0x20) {`（2 處）都改成 `} else if (item_type < (int)ITEM_TYPE_CONSUMABLE) {`。
- `} else if (item_type == 0x20 && item[0xd] == USE_EFFECT_HEAL_HP) {` 改成 `} else if (item_type == ITEM_TYPE_CONSUMABLE && item[0xd] == USE_EFFECT_HEAL_HP) {`。
- `} else if (item_type == 0x20 && item[0xd] == USE_EFFECT_RESTORE_MP) {` 改成 `} else if (item_type == ITEM_TYPE_CONSUMABLE && item[0xd] == USE_EFFECT_RESTORE_MP) {`。

### 4. src/gfx/rndmenu.c（fd2_render_shop_item_grid，只改函式本體）

- `if (kind < 0x15) {`（2 處）都改成 `if (kind < (int)ITEM_TYPE_ARMOR_FIRST) {`。
- `} else if (kind < 0x20) {`（2 處）都改成 `} else if (kind < (int)ITEM_TYPE_CONSUMABLE) {`。
- `} else if (kind == 0x20 && item_entry[0xd] == USE_EFFECT_HEAL_HP) {` 改成 `} else if (kind == ITEM_TYPE_CONSUMABLE && item_entry[0xd] == USE_EFFECT_HEAL_HP) {`。
- `} else if (*item_entry == 0x20 && item_entry[0xd] == USE_EFFECT_RESTORE_MP) {` 改成 `} else if (*item_entry == ITEM_TYPE_CONSUMABLE && item_entry[0xd] == USE_EFFECT_RESTORE_MP) {`。

### 5. src/ui_menu/shop.c（fd2_run_buy_item_menu，只改函式本體）

函式本體中 4 處 `*item_entry < 0x20`（`if (*item_entry < 0x20) {` 3 處、`if (*item_entry < 0x20 && candidate_count == 0) {` 1 處）都把 `0x20` 改成 `(int)ITEM_TYPE_CONSUMABLE`。函式標頭註解中的 `< 0x20` 不動。

### 6. src/ui_menu/status.c（fd2_compute_equipped_stats_with_item_preview，只改函式本體）

- `&& ((preview_cat <= 0x14` 改成 `&& ((preview_cat <= ITEM_TYPE_WEAPON_LAST`。
- `&& (uint32)cur_entry[0] > 0x14)` 改成 `&& (uint32)cur_entry[0] > ITEM_TYPE_WEAPON_LAST)`。
- `|| (preview_cat > 0x14` 改成 `|| (preview_cat > ITEM_TYPE_WEAPON_LAST`。
- `&& (uint32)cur_entry[0] <= 0x14))) {` 改成 `&& (uint32)cur_entry[0] <= ITEM_TYPE_WEAPON_LAST))) {`。

### 7. src/battle/battle.c（只改函式本體）

- fd2_calculate_combat_hit_outcome：`if (weapon_class == 4) {` 改成 `if (weapon_class == ITEM_SPECIAL_CRIT_BONUS) {`；`} else if (weapon_class == 2) {` 改成 `} else if (weapon_class == ITEM_SPECIAL_POISON) {`；`} else if (weapon_class == 3) {` 改成 `} else if (weapon_class == ITEM_SPECIAL_DOUBLE_ATTACK) {`。
- fd2_execute_attack_damage_calculation：`if (weapon_class == 4) {` 改成 `if (weapon_class == ITEM_SPECIAL_CRIT_BONUS) {`；`else if (weapon_class == 2) {` 改成 `else if (weapon_class == ITEM_SPECIAL_POISON) {`。

### 8. src/anim/anicombt.c（fd2_animate_combat_hit_with_hp_drain，只改函式本體）

`if (weapon_class == 3) {` 改成 `if (weapon_class == ITEM_SPECIAL_DOUBLE_ATTACK) {`。下面 `% 100 < 3` 的 3 是另一個數（機率），不動。

### 9. 關卡

`apply.py gate` 應為 identical。若判定 `changed`，照 workflow 的規定回報，不要自行改寫法。

Ghidra：struct `item_effect`（現在在根 category，欄位名 `bUnknown_00`、`bTY`、`wAP`、`wHT`、`wDP`、`wEV`、`bS1`、`bS2`、`bR1`、`bR2`、`bK1`～`bK6`、`wMM`、`bTrailing_22`）由 `ghidra_apply.py` 依 header 移到 `/fd2/table` 並就地改成新的版面與欄位名（`bK2`、`bK3` 合併成 `use_param`）；三個新 enum `item_type`、`item_type_range`、`item_special_type` 建在 `/fd2/table`，`type`、`special_type`、`use_effect` 三個欄位改成同名的 1 byte enum。struct 大小不變（23 byte），`data_fd2_battle_item_effect_table` 的 `item_effect[215]` 不受影響。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:b:ret:fd2_get_item_effect_entry+0x0 | 0x20 | 3 | ITEM_TYPE_CONSUMABLE | 000184f4, 000184f7, 000185fd, 00018600, 00018622, 00018650, 00018653 | 與 type 比較的 0x20：0x184F4、0x185FD 是「有號小於 0x20 是裝備」的分界（src/ 寫成 (int)ITEM_TYPE_CONSUMABLE），0x185FD 的同一次比較與 0x18650 也判斷「等於 0x20」；三筆都是消耗品的類型值 |
| m:b:ret:fd2_get_item_effect_entry+0x0 | 0x15 | 2 | ITEM_TYPE_ARMOR_FIRST | 000185c3, 000185c6, 0001874a, 0001874d | type 有號小於 0x15 是武器（src/ 寫成 (int)ITEM_TYPE_ARMOR_FIRST） |
| m:b:ret:fd2_get_item_effect_entry+0x0 | 0x14 | 1 | ITEM_TYPE_WEAPON_LAST | 0002f052, 0002f057 | 預覽道具的 type 有號大於 0x14 是防具 |
| m:b:ret:fd2_get_item_effect_entry+0x9 | 0x3 | 1 | ITEM_SPECIAL_DOUBLE_ATTACK | 0001e8ad, 0001e8b1, 0001e8b4, 0001e8b6 | special_type 等於 3 時剩餘攻擊次數設為 2 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:000114bf:R | item_effect.ap | 回傳指標 +1，有號擴展後加進 AP 合計 |
| M:000114c7:R | item_effect.dp | 回傳指標 +5，有號擴展後加進 DP 合計 |
| M:000114cf:R | item_effect.ht | 回傳指標 +3，有號擴展後加進命中合計 |
| M:000114d6:R | item_effect.ev | 回傳指標 +7，有號擴展後加進迴避合計 |
| M:000142b2:R | item_effect.range_min | 回傳指標 +0xB |
| M:000142ba:R | item_effect.range_max | 回傳指標 +0xC |
| M:000150a2:R | item_effect.target_side | 回傳指標 +0x11；使用者陣營參數為 0 時反轉成 0／1 |
| M:000150b5:R | item_effect.target_side | 使用者陣營參數非 0 時原樣當隊伍篩選值 |
| M:000150c2:R | item_effect.cast_range | 回傳指標 +0x10；大於 0xF 時減 0x10 當直線掃描的步數 |
| M:000150fe:R | item_effect.area | 回傳指標 +0x12；fd2_compute_aoe_targets 的範圍代碼 |
| M:00015139:R | item_effect.area | 加 2 寫進游標疊圖模式 |
| M:0001572f:R | item_effect.cast_range | 大於 0xF 時第一次目標收集改用範圍 1、排除半徑 1 |
| M:0001573e:R | item_effect.use_effect | 回傳指標 +0xD；為 0 時跳過這個道具 |
| M:0001578b:R | item_effect.target_side | 使用者陣營參數非 0 時原樣當隊伍篩選值 |
| M:0001578f:R | item_effect.cast_range | 大於 0xF 時減 0x10 當直線掃描的步數 |
| M:000157c2:R | item_effect.area | fd2_compute_aoe_targets 的範圍代碼 |
| M:00015854:R | item_effect.target_side | 使用者陣營參數為 0 時反轉成 0／1 |
| M:0001589f:R | item_effect.use_param | 回傳指標 +0xE 的 word，零擴展讀出；法術編號或 HP 門檻 |
| M:000158a3:R | item_effect.use_effect | 依效果代碼分派計分方式 |
| M:0001858f:R | item_effect.type | 回傳指標 +0；決定數值欄顯示什麼 |
| M:000185e2:R | item_effect.ap | 有號擴展後顯示 |
| M:0001861c:R | item_effect.dp | 有號擴展後顯示 |
| M:00018624:R | item_effect.use_effect | 與回復 HP 的效果代碼比較 |
| M:00018647:R | item_effect.use_param | word，有號擴展後顯示 |
| M:0001864d:R | item_effect.type | 重讀後與 0x20 比較 |
| M:00018655:R | item_effect.use_effect | 與回復 MP 的效果代碼比較 |
| M:00018696:R | item_effect.use_param | word，有號擴展後顯示 |
| M:00018747:R | item_effect.type | 選背景圖示 |
| M:00018e00:R | item_effect.range_min | fd2_compute_aoe_targets 第 5 個參數（內圈排除半徑） |
| M:00018e0b:R | item_effect.range_max | fd2_compute_aoe_targets 第 4 個參數 |
| M:0001b7c6:R | item_effect.ap | 有號擴展後加進 AP 合計 |
| M:0001b7ce:R | item_effect.dp | 有號擴展後加進 DP 合計 |
| M:0001b7d6:R | item_effect.ht | 有號擴展後加進命中合計 |
| M:0001b7dd:R | item_effect.ev | 有號擴展後加進迴避合計 |
| M:0001bb6c:R | item_effect.use_effect | 非 0 才能使用 |
| M:0001bd0d:R | item_effect.area | 加 2 寫進游標疊圖模式 |
| M:0001bd1a:R | item_effect.use_effect | 與傳送的效果代碼比較，結果當內圈排除半徑 |
| M:0001bd24:R | item_effect.player_target_side | 回傳指標 +0x15；fd2_compute_aoe_targets 第 6 個參數 |
| M:0001bd2d:R | item_effect.cast_range | fd2_compute_aoe_targets 第 4 個參數（範圍代碼） |
| M:0001bd4f:R | item_effect.player_target_side | fd2_wait_for_action_target_input 第 1 個參數 |
| M:0001bd76:R | item_effect.player_target_side | 第二次 fd2_compute_aoe_targets 的第 6 個參數 |
| M:0001bd7d:R | item_effect.area | 第二次 fd2_compute_aoe_targets 的第 4 個參數 |
| M:0001bdad:R | item_effect.use_effect | 與傳送的效果代碼比較 |
| M:0001c1fe:R | item_effect.type | 與職業可裝備類型表逐格比較 |
| M:0001df47:R | item_effect.range_min | 有號大於 1 就不能預設攻擊 |
| M:0001e8ad:R | item_effect.special_type | 回傳指標 +9 |
| M:0001e9c5:R | item_effect.type | 武器攻擊動畫樣式表的索引 |
| M:0001ed72:R | item_effect.special_type | 與 4、2 比較 |
| M:0001ed76:R | item_effect.special_chance | 回傳指標 +0xA |
| M:0001f176:R | item_effect.range_min | 等於 1 才能反擊 |
| M:00020cb5:R | item_effect.use_param | word，零擴展讀出 |
| M:00020cbd:R | item_effect.use_effect | 依效果代碼分派 |
| M:0002a04a:R | item_effect.special_type | 與 4、2、3 比較 |
| M:0002a04e:R | item_effect.special_chance | 回傳指標 +0xA |
| M:0002dd2f:R | item_effect.type | 決定主屬性圖示與數值 |
| M:0002dd84:R | item_effect.ap | 有號擴展後顯示 |
| M:0002ddbe:R | item_effect.dp | 有號擴展後顯示 |
| M:0002ddc6:R | item_effect.use_effect | 與回復 HP 的效果代碼比較 |
| M:0002dde9:R | item_effect.use_param | word，有號擴展後顯示 |
| M:0002ddef:R | item_effect.type | 重讀後與 0x20 比較 |
| M:0002ddf7:R | item_effect.use_effect | 與回復 MP 的效果代碼比較 |
| M:0002de40:R | item_effect.use_param | word，有號擴展後顯示 |
| M:0002deb7:R | item_effect.price | 回傳指標 +0x13 的 word，零擴展；賣出時乘 3 除以 4 |
| M:0002df4d:R | item_effect.type | 選類別圖示 |
| M:0002efd4:R | item_effect.type | 預覽道具的類型 |
| M:0002eff8:R | item_effect.ap | 有號擴展後加到 AP 基值 |
| M:0002f009:R | item_effect.dp | 有號擴展後加到 DP 基值 |
| M:0002f016:R | item_effect.ht | 有號擴展後加到命中基值 |
| M:0002f021:R | item_effect.ev | 有號擴展後加到迴避基值 |
| M:0002f059:R | item_effect.type | 已裝備道具的類型，預覽是武器類時讀 |
| M:0002f068:R | item_effect.type | 已裝備道具的類型，預覽是防具類時讀 |
| M:0002f070:R | item_effect.ap | 有號擴展後加進 AP 合計 |
| M:0002f078:R | item_effect.dp | 有號擴展後加進 DP 合計 |
| M:0002f07e:R | item_effect.ht | 有號擴展後加進命中合計 |
| M:0002f086:R | item_effect.ev | 有號擴展後加進迴避合計 |
| M:0002f10a:R | item_effect.type | 小於 0x20 才檢查職業能否裝備 |
| M:0002f12d:R | item_effect.type | 職業檢查不通過後重讀 |
| M:0002f13f:R | item_effect.type | 掃描結束後再讀一次 |
| M:0002f22a:R | item_effect.price | 零擴展後當買價 |
| M:0002f30f:R | item_effect.type | 決定用哪一種名單選收件人 |
| M:0002f405:R | item_effect.type | 裝備才詢問是否立即裝備 |
| M:0002f7be:R | item_effect.price | 零擴展後乘 3 除以 4 得賣價 |
| I:0002f05c:1 | ITEM_TYPE_WEAPON_LAST | 不在本單位候選中（`rest_ui_menu_status` 的候選）；0x2F059 讀已裝備道具的 type，有號大於 0x14 是防具（0x2F05F JG），與 I:0002f052:1 同一個運算式 |
| I:0002f061:1 | ITEM_TYPE_WEAPON_LAST | 不在本單位候選中（`rest_ui_menu_status` 的候選）；預覽道具的 type 再與 0x14 比較一次（0x2F066 JLE） |
| I:0002f06b:1 | ITEM_TYPE_WEAPON_LAST | 不在本單位候選中（`rest_ui_menu_status` 的候選）；0x2F068 讀已裝備道具的 type，有號大於 0x14 就略過（0x2F06E JG） |
| I:0002dc98:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；type 有號小於 0x20 用類別圖示 0x3C，否則 0x3D（0x2DC9B JGE）；src/ 寫成 (int)ITEM_TYPE_CONSUMABLE |
| I:0002dd65:1 | ITEM_TYPE_ARMOR_FIRST | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；type 有號小於 0x15 顯示 AP（0x2DD68 JGE）；src/ 寫成 (int)ITEM_TYPE_ARMOR_FIRST |
| I:0002dd9f:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；type 有號小於 0x20 顯示 DP（0x2DDA2 JGE），同一次比較在 0x2DDC4 JNZ 判斷等於 0x20 |
| I:0002ddf2:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；重讀 type 後判斷等於 0x20（0x2DDF5 JNZ） |
| I:0002df50:1 | ITEM_TYPE_ARMOR_FIRST | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；type 有號小於 0x15 用類別圖示 0x3B（0x2DF53 JGE）；src/ 寫成 (int)ITEM_TYPE_ARMOR_FIRST |
| I:0002f10d:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；type 有號小於 0x20 才檢查職業能否裝備（0x2F110 JGE）；src/ 寫成 (int)ITEM_TYPE_CONSUMABLE |
| I:0002f130:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；職業檢查不通過後重讀 type，有號小於 0x20 就不加入候選（0x2F133 JL） |
| I:0002f142:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；type 有號小於 0x20 而且沒有候選時顯示沒有人能裝備（0x2F145 JGE） |
| I:0002f312:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；type 有號小於 0x20 時用帶裝備預覽的名單（0x2F315 JGE） |
| I:0002f408:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；type 有號小於 0x20 才詢問是否立即裝備（0x2F40B JGE） |
| I:0001ee17:1 | ITEM_SPECIAL_CRIT_BONUS | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 4 時把 special_chance 加進暴擊率（0x1EE1C-0x1EE20） |
| I:0001ee29:1 | ITEM_SPECIAL_POISON | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 2 時以 special_chance% 的機率寫入中毒回合數（0x1EE32-0x1EE5D） |
| I:0002a0f0:1 | ITEM_SPECIAL_CRIT_BONUS | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 4 時把 special_chance 加進暴擊率（0x2A0F5-0x2A0F9） |
| I:0002a0ff:1 | ITEM_SPECIAL_POISON | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 2 時以 special_chance% 的機率寫入中毒回合數（0x2A104-0x2A12F） |
| I:0002a13b:1 | ITEM_SPECIAL_DOUBLE_ATTACK | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 3 時設定連擊旗標（0x2A140） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:000114bf:R | item_effect.ap | 回傳指標 +1，有號擴展後加進 AP 合計 |
| M:000114c7:R | item_effect.dp | 回傳指標 +5，有號擴展後加進 DP 合計 |
| M:000114cf:R | item_effect.ht | 回傳指標 +3，有號擴展後加進命中合計 |
| M:000114d6:R | item_effect.ev | 回傳指標 +7，有號擴展後加進迴避合計 |
| M:000142b2:R | item_effect.range_min | 回傳指標 +0xB |
| M:000142ba:R | item_effect.range_max | 回傳指標 +0xC |
| M:000150a2:R | item_effect.target_side | 回傳指標 +0x11；使用者陣營參數為 0 時反轉成 0／1 |
| M:000150b5:R | item_effect.target_side | 使用者陣營參數非 0 時原樣當隊伍篩選值 |
| M:000150c2:R | item_effect.cast_range | 回傳指標 +0x10；大於 0xF 時減 0x10 當直線掃描的步數 |
| M:000150fe:R | item_effect.area | 回傳指標 +0x12；fd2_compute_aoe_targets 的範圍代碼 |
| M:00015139:R | item_effect.area | 加 2 寫進游標疊圖模式 |
| M:0001572f:R | item_effect.cast_range | 大於 0xF 時第一次目標收集改用範圍 1、排除半徑 1 |
| M:0001573e:R | item_effect.use_effect | 回傳指標 +0xD；為 0 時跳過這個道具 |
| M:0001578b:R | item_effect.target_side | 使用者陣營參數非 0 時原樣當隊伍篩選值 |
| M:0001578f:R | item_effect.cast_range | 大於 0xF 時減 0x10 當直線掃描的步數 |
| M:000157c2:R | item_effect.area | fd2_compute_aoe_targets 的範圍代碼 |
| M:00015854:R | item_effect.target_side | 使用者陣營參數為 0 時反轉成 0／1 |
| M:0001589f:R | item_effect.use_param | 回傳指標 +0xE 的 word，零擴展讀出；法術編號或 HP 門檻 |
| M:000158a3:R | item_effect.use_effect | 依效果代碼分派計分方式 |
| I:000184f4:1 | ITEM_TYPE_CONSUMABLE | 與 type 比較的 0x20：0x184F4、0x185FD 是「有號小於 0x20 是裝備」的分界（src/ 寫成 (int)ITEM_TYPE_CONSUMABLE），0x185FD 的同一次比較與 0x18650 也判斷「等於 0x20」；三筆都是消耗品的類型值 |
| M:0001858f:R | item_effect.type | 回傳指標 +0；決定數值欄顯示什麼 |
| I:000185c3:1 | ITEM_TYPE_ARMOR_FIRST | type 有號小於 0x15 是武器（src/ 寫成 (int)ITEM_TYPE_ARMOR_FIRST） |
| M:000185e2:R | item_effect.ap | 有號擴展後顯示 |
| I:000185fd:1 | ITEM_TYPE_CONSUMABLE | 與 type 比較的 0x20：0x184F4、0x185FD 是「有號小於 0x20 是裝備」的分界（src/ 寫成 (int)ITEM_TYPE_CONSUMABLE），0x185FD 的同一次比較與 0x18650 也判斷「等於 0x20」；三筆都是消耗品的類型值 |
| M:0001861c:R | item_effect.dp | 有號擴展後顯示 |
| M:00018624:R | item_effect.use_effect | 與回復 HP 的效果代碼比較 |
| M:00018647:R | item_effect.use_param | word，有號擴展後顯示 |
| M:0001864d:R | item_effect.type | 重讀後與 0x20 比較 |
| I:00018650:1 | ITEM_TYPE_CONSUMABLE | 與 type 比較的 0x20：0x184F4、0x185FD 是「有號小於 0x20 是裝備」的分界（src/ 寫成 (int)ITEM_TYPE_CONSUMABLE），0x185FD 的同一次比較與 0x18650 也判斷「等於 0x20」；三筆都是消耗品的類型值 |
| M:00018655:R | item_effect.use_effect | 與回復 MP 的效果代碼比較 |
| M:00018696:R | item_effect.use_param | word，有號擴展後顯示 |
| M:00018747:R | item_effect.type | 選背景圖示 |
| I:0001874a:1 | ITEM_TYPE_ARMOR_FIRST | type 有號小於 0x15 是武器（src/ 寫成 (int)ITEM_TYPE_ARMOR_FIRST） |
| M:00018e00:R | item_effect.range_min | fd2_compute_aoe_targets 第 5 個參數（內圈排除半徑） |
| M:00018e0b:R | item_effect.range_max | fd2_compute_aoe_targets 第 4 個參數 |
| M:0001b7c6:R | item_effect.ap | 有號擴展後加進 AP 合計 |
| M:0001b7ce:R | item_effect.dp | 有號擴展後加進 DP 合計 |
| M:0001b7d6:R | item_effect.ht | 有號擴展後加進命中合計 |
| M:0001b7dd:R | item_effect.ev | 有號擴展後加進迴避合計 |
| M:0001bb6c:R | item_effect.use_effect | 非 0 才能使用 |
| M:0001bd0d:R | item_effect.area | 加 2 寫進游標疊圖模式 |
| M:0001bd1a:R | item_effect.use_effect | 與傳送的效果代碼比較，結果當內圈排除半徑 |
| M:0001bd24:R | item_effect.player_target_side | 回傳指標 +0x15；fd2_compute_aoe_targets 第 6 個參數 |
| M:0001bd2d:R | item_effect.cast_range | fd2_compute_aoe_targets 第 4 個參數（範圍代碼） |
| M:0001bd4f:R | item_effect.player_target_side | fd2_wait_for_action_target_input 第 1 個參數 |
| M:0001bd76:R | item_effect.player_target_side | 第二次 fd2_compute_aoe_targets 的第 6 個參數 |
| M:0001bd7d:R | item_effect.area | 第二次 fd2_compute_aoe_targets 的第 4 個參數 |
| M:0001bdad:R | item_effect.use_effect | 與傳送的效果代碼比較 |
| M:0001c1fe:R | item_effect.type | 與職業可裝備類型表逐格比較 |
| M:0001df47:R | item_effect.range_min | 有號大於 1 就不能預設攻擊 |
| M:0001e8ad:R | item_effect.special_type | 回傳指標 +9 |
| I:0001e8b1:1 | ITEM_SPECIAL_DOUBLE_ATTACK | special_type 等於 3 時剩餘攻擊次數設為 2 |
| M:0001e9c5:R | item_effect.type | 武器攻擊動畫樣式表的索引 |
| M:0001ed72:R | item_effect.special_type | 與 4、2 比較 |
| M:0001ed76:R | item_effect.special_chance | 回傳指標 +0xA |
| I:0001ee17:1 | ITEM_SPECIAL_CRIT_BONUS | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 4 時把 special_chance 加進暴擊率（0x1EE1C-0x1EE20） |
| I:0001ee29:1 | ITEM_SPECIAL_POISON | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 2 時以 special_chance% 的機率寫入中毒回合數（0x1EE32-0x1EE5D） |
| M:0001f176:R | item_effect.range_min | 等於 1 才能反擊 |
| M:00020cb5:R | item_effect.use_param | word，零擴展讀出 |
| M:00020cbd:R | item_effect.use_effect | 依效果代碼分派 |
| M:0002a04a:R | item_effect.special_type | 與 4、2、3 比較 |
| M:0002a04e:R | item_effect.special_chance | 回傳指標 +0xA |
| I:0002a0f0:1 | ITEM_SPECIAL_CRIT_BONUS | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 4 時把 special_chance 加進暴擊率（0x2A0F5-0x2A0F9） |
| I:0002a0ff:1 | ITEM_SPECIAL_POISON | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 2 時以 special_chance% 的機率寫入中毒回合數（0x2A104-0x2A12F） |
| I:0002a13b:1 | ITEM_SPECIAL_DOUBLE_ATTACK | 不在本單位候選中（`rest_battle_battle` 的候選）；special_type 等於 3 時設定連擊旗標（0x2A140） |
| I:0002dc98:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；type 有號小於 0x20 用類別圖示 0x3C，否則 0x3D（0x2DC9B JGE）；src/ 寫成 (int)ITEM_TYPE_CONSUMABLE |
| M:0002dd2f:R | item_effect.type | 決定主屬性圖示與數值 |
| I:0002dd65:1 | ITEM_TYPE_ARMOR_FIRST | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；type 有號小於 0x15 顯示 AP（0x2DD68 JGE）；src/ 寫成 (int)ITEM_TYPE_ARMOR_FIRST |
| M:0002dd84:R | item_effect.ap | 有號擴展後顯示 |
| I:0002dd9f:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；type 有號小於 0x20 顯示 DP（0x2DDA2 JGE），同一次比較在 0x2DDC4 JNZ 判斷等於 0x20 |
| M:0002ddbe:R | item_effect.dp | 有號擴展後顯示 |
| M:0002ddc6:R | item_effect.use_effect | 與回復 HP 的效果代碼比較 |
| M:0002dde9:R | item_effect.use_param | word，有號擴展後顯示 |
| M:0002ddef:R | item_effect.type | 重讀後與 0x20 比較 |
| I:0002ddf2:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；重讀 type 後判斷等於 0x20（0x2DDF5 JNZ） |
| M:0002ddf7:R | item_effect.use_effect | 與回復 MP 的效果代碼比較 |
| M:0002de40:R | item_effect.use_param | word，有號擴展後顯示 |
| M:0002deb7:R | item_effect.price | 回傳指標 +0x13 的 word，零擴展；賣出時乘 3 除以 4 |
| M:0002df4d:R | item_effect.type | 選類別圖示 |
| I:0002df50:1 | ITEM_TYPE_ARMOR_FIRST | 不在本單位候選中（`rest_gfx_rndmenu` 的候選）；type 有號小於 0x15 用類別圖示 0x3B（0x2DF53 JGE）；src/ 寫成 (int)ITEM_TYPE_ARMOR_FIRST |
| M:0002efd4:R | item_effect.type | 預覽道具的類型 |
| M:0002eff8:R | item_effect.ap | 有號擴展後加到 AP 基值 |
| M:0002f009:R | item_effect.dp | 有號擴展後加到 DP 基值 |
| M:0002f016:R | item_effect.ht | 有號擴展後加到命中基值 |
| M:0002f021:R | item_effect.ev | 有號擴展後加到迴避基值 |
| I:0002f052:1 | ITEM_TYPE_WEAPON_LAST | 預覽道具的 type 有號大於 0x14 是防具 |
| M:0002f059:R | item_effect.type | 已裝備道具的類型，預覽是武器類時讀 |
| I:0002f05c:1 | ITEM_TYPE_WEAPON_LAST | 不在本單位候選中（`rest_ui_menu_status` 的候選）；0x2F059 讀已裝備道具的 type，有號大於 0x14 是防具（0x2F05F JG），與 I:0002f052:1 同一個運算式 |
| I:0002f061:1 | ITEM_TYPE_WEAPON_LAST | 不在本單位候選中（`rest_ui_menu_status` 的候選）；預覽道具的 type 再與 0x14 比較一次（0x2F066 JLE） |
| M:0002f068:R | item_effect.type | 已裝備道具的類型，預覽是防具類時讀 |
| I:0002f06b:1 | ITEM_TYPE_WEAPON_LAST | 不在本單位候選中（`rest_ui_menu_status` 的候選）；0x2F068 讀已裝備道具的 type，有號大於 0x14 就略過（0x2F06E JG） |
| M:0002f070:R | item_effect.ap | 有號擴展後加進 AP 合計 |
| M:0002f078:R | item_effect.dp | 有號擴展後加進 DP 合計 |
| M:0002f07e:R | item_effect.ht | 有號擴展後加進命中合計 |
| M:0002f086:R | item_effect.ev | 有號擴展後加進迴避合計 |
| M:0002f10a:R | item_effect.type | 小於 0x20 才檢查職業能否裝備 |
| I:0002f10d:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；type 有號小於 0x20 才檢查職業能否裝備（0x2F110 JGE）；src/ 寫成 (int)ITEM_TYPE_CONSUMABLE |
| M:0002f12d:R | item_effect.type | 職業檢查不通過後重讀 |
| I:0002f130:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；職業檢查不通過後重讀 type，有號小於 0x20 就不加入候選（0x2F133 JL） |
| M:0002f13f:R | item_effect.type | 掃描結束後再讀一次 |
| I:0002f142:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；type 有號小於 0x20 而且沒有候選時顯示沒有人能裝備（0x2F145 JGE） |
| M:0002f22a:R | item_effect.price | 零擴展後當買價 |
| M:0002f30f:R | item_effect.type | 決定用哪一種名單選收件人 |
| I:0002f312:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；type 有號小於 0x20 時用帶裝備預覽的名單（0x2F315 JGE） |
| M:0002f405:R | item_effect.type | 裝備才詢問是否立即裝備 |
| I:0002f408:1 | ITEM_TYPE_CONSUMABLE | 不在本單位候選中（`rest_ui_menu_shop` 的候選）；type 有號小於 0x20 才詢問是否立即裝備（0x2F40B JGE） |
| M:0002f7be:R | item_effect.price | 零擴展後乘 3 除以 4 得賣價 |
