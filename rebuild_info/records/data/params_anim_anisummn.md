# params_anim_anisummn
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 63 筆候選全部是 src/anim/anisummn.c 九個法術演出處理函式（`data_fd2_battle_spell_cast_cinematic_phase_handler_table` 0x523B9 的第 0、2～9 項；第 1 項 `fd2_render_summon_aura_sprite_ring` 屬於 params_gfx_rndscene）內部拿第 5 個參數與立即數比較的 `CMP EAX,imm`。九個函式都在開頭把第 5 個堆疊參數（入口 +0x14）以 `MOVZX EAX,byte ptr [ESP+..]` 讀進 EAX，再依序與 0（`TEST EAX,EAX`）、3、6、1／7、2／5／8、4、5 比較分派：

| 函式 | 讀參數 | 比較指令 |
| --- | --- | --- |
| `fd2_tick_summon_spell_setup_pre_animation_8slot` 0x26152 | 0x261C9 `[ESP+0x68]` | 0x261CE（3）、0x261F4（4）、0x26271（5） |
| `fd2_tick_summon_spell_animation_state` 0x26528 | 0x2656C、0x265F0、0x26618、0x2665D、0x266C3 `[ESP+0x28]` | 0x26594（3）、0x265AA（6）、0x265D2（1）、0x265D7（7）、0x265F5（1）、0x2661D（2）、0x26622（8）、0x26662（2）、0x266AB（4）、0x266C8（5） |
| `fd2_tick_summon_spell_main_animation_state` 0x26795 | 0x26801 `[ESP+0x70]` | 0x26846（3）、0x26855（6）、0x2686B（2）、0x26870（5）、0x26875（8） |
| `fd2_tick_summon_anim_variant_a_6slot` 0x269D3 | 0x26A2C `[ESP+0x50]` | 0x26A9C（3）、0x26AAB（6）、0x26AC1（2）、0x26AC6（5）、0x26ACB（8） |
| `fd2_tick_summon_anim_variant_b_6slot` 0x26BFD | 0x26C56 `[ESP+0x50]` | 0x26CC2（3）、0x26CD1（6）、0x26CE7（2）、0x26CEC（5）、0x26CF1（8） |
| `fd2_tick_summon_anim_variant_c_5slot_radial` 0x26E39 | 0x26EB4、0x2705A、0x2706E、0x270B8、0x270E6、0x27145、0x27154、0x271C1、0x271CD `[ESP+0x68]` | 0x26EE7（3）、0x26F50（6）、0x26F73／0x26F78／0x26F7D／0x26F82（1、2、7、8）、0x2705F／0x27064（1、7）、0x27073／0x27078（2、8）、0x270BD／0x270C2（2、8）、0x270EB（2）、0x27101（8）、0x2710F／0x27114（4、5）、0x2714A（4）、0x27159（5）、0x271C6（5）、0x271D2（5） |
| `fd2_tick_summon_anim_variant_d_3slot` 0x272B8 | 0x27307 `[ESP+0x4C]` | 0x27351（3）、0x27360（6）、0x27376（2）、0x2737B（5）、0x27380（8） |
| `fd2_tick_summon_anim_variant_e_16slot` 0x274B0 | 0x274D5 `[ESP+0x34]` | 0x274FF（3）、0x2750E（6）、0x2751D（2）、0x27522（5） |
| `fd2_tick_summon_spell_minor_animation_state` 0x275D6 | 0x275E0 `[ESP+0x14]` | 0x275FD（3）、0x27608（6）、0x2760D（1）、0x27612（7）、0x27648（4）、0x27668（5） |

每個 `[ESP+..]` 都是入口 +0x14：例如 0x26152 的函式推入 4 個暫存器並 `SUB ESP,0x44`，0x54+0x14 = 0x68；0x275D6 的函式沒有推入也沒有開堆疊，直接是 0x14。所以這些比較值就是呼叫端推入的階段代碼，也就是 `src/include/anim.h` 已有的 `enum spell_cast_phase`（object2_000521b3 定義、已審核通過，依呼叫端 fd2_play_spell_cast_sequence 的 0x2AC0F、0x2AC78、0x2ACFD、0x2ADA3、0x2AE97、0x2AF77、0x2B0A3、0x2B150、0x2B1A0、0x2B225 逐處決定）。本單位不新增任何定義，63 筆全部沿用這個 enum：

| 值 | 常數 | 處理函式內的對應行為（asm） |
| --- | --- | --- |
| 1 | `CAST_PHASE_OPEN_BACK` | 開場段的下層：c 只畫槽 0、1（0x2705F-0x2706C），minor 隔畫格繪製（0x27617-0x2763E），animation_state 推進精靈動畫（0x265DC-0x2660E） |
| 2 | `CAST_PHASE_OPEN_FRONT` | 開場段的上層：與 5、8 共用每畫格繪製（例如 0x26AC1-0x26ACE），c 畫完半徑加 6（0x270EB-0x270F0） |
| 3 | `CAST_PHASE_HIT_BEGIN` | 命中段開始：回傳命中段畫格數（例如 0x26AA1 回傳 0xC、0x274FF-0x27504 回傳 0x22、0x261EA 回傳 0x1C） |
| 4 | `CAST_PHASE_HIT_BACK` | 命中段的下層：setup 畫可見度為 1 的槽（0x261F4-0x2626F），c 只畫槽 0、1（0x2714A-0x27152） |
| 5 | `CAST_PHASE_HIT_FRONT` | 命中段的上層：回傳 1 表示傷害畫格（例如 0x262DC、0x276E3、0x2721E） |
| 6 | `CAST_PHASE_CLOSE_BEGIN` | 收尾段開始：回傳收尾段畫格數，部分函式設結束旗標或播音效（0x26AB0、0x26F55-0x26F67） |
| 7 | `CAST_PHASE_CLOSE_BACK` | 收尾段的下層：與 1 走同一路徑（0x265D7、0x26F7D、0x27064、0x27612） |
| 8 | `CAST_PHASE_CLOSE_FRONT` | 收尾段的上層：與 2 走同一路徑，c 畫完半徑減 6（0x27101-0x27106） |

各組成員的第 1 階段說明（「動畫階段碼」「狀態碼」「動畫階段代碼」）意義一致，沒有與多數不同義的成員；每一筆都讀過上表的比較指令，確認比較的是第 5 個參數、值即階段代碼，因此沒有個別決定。

同一個參數與 0 的比較（0x26571、0x26806、0x26A31、0x26C5B、0x26EB9、0x2730C、0x274DA、0x275E5，都是 `TEST EAX,EAX`，沒有立即數，不是候選紀錄）在 src/ 寫成與 `CAST_PHASE_OPEN_BEGIN` 的相等比較：同一個參數同一個 enum，避免同一函式中一半具名一半字面。`fd2_tick_summon_spell_setup_pre_animation_8slot` 不處理 0（0x261CE 直接比 3）。

第 5 個參數依 object2_000521b3 的交出事項與 `rebuild_info/src_conventions.md`「`/* enum X */` 的位置」在 src/ 定義與 header 原型註明 `/* enum spell_cast_phase */`；宣告成 `uint8 phase` 的六個函式不註明（見下一節）。

## 型別、長度、邊界與依據

- 第 5 個參數的寬度依 asm 有兩面：呼叫端的堆疊槽是 4 byte，callee 只讀其中的低 byte。
  - 呼叫端：fd2_play_spell_cast_sequence 的十處呼叫都以 `PUSH imm`（0x2AC0F `PUSH 0x0`、0x2AC78 `PUSH 0x2`、0x2ACFD `PUSH 0x1`、0x2ADA3 `PUSH 0x4`、0x2AE97／0x2AF77 `PUSH 0x5`、0x2B0A3 `PUSH 0x3`、0x2B150 `PUSH 0x6`、0x2B1A0 `PUSH 0x8`、0x2B225 `PUSH 0x7`）推入一個 dword，經 `CALL dword ptr [EAX*0x4 + 0x523b9]` 呼叫後以 `ADD ESP,0x14` 清掉五個 dword（例如 0x2AC2C、0x2B0BF），所以參數占入口 +0x14 起的 4 byte 槽。
  - callee：九個函式讀這個參數的 21 處全是 `MOVZX EAX,byte ptr [ESP+..]`（「設計」第一張表的讀參數欄，逐處讀過：0x261C9、0x2656C、0x265F0、0x26618、0x2665D、0x266C3、0x26801、0x26A2C、0x26C56、0x26EB4、0x2705A、0x2706E、0x270B8、0x270E6、0x27145、0x27154、0x271C1、0x271CD、0x27307、0x274D5、0x275E0），沒有任何 dword 讀取，也沒有寫入。
- src/ 的型別維持 `uint32`（4 byte）：處理函式表的元素型別是五個 `uint32` 參數（`src/include/anim.h` 的 `data_fd2_battle_spell_cast_cinematic_phase_handler_table`），與呼叫端推入的 dword 槽一致；值域 0～8，`uint32` 與只讀低 byte 的比較結果相同。改成 `uint8` 會改變 src/ 的 codegen，不在本設計範圍（見「## 交出的事項」）。例外：`fd2_tick_summon_spell_setup_pre_animation_8slot`（0x261C9 `MOVZX EAX,byte ptr [ESP+0x68]`）、`fd2_tick_summon_spell_animation_state`（0x2656C、0x265F0、0x26618、0x2665D、0x266C3 `MOVZX EAX,byte ptr [ESP+0x28]`）、`fd2_tick_summon_spell_main_animation_state`（0x26801 `MOVZX EAX,byte ptr [ESP+0x70]`）、`fd2_tick_summon_anim_variant_a_6slot`（0x26A2C `MOVZX EAX,byte ptr [ESP+0x50]`）、`fd2_tick_summon_anim_variant_e_16slot`（0x274D5 `MOVZX EAX,byte ptr [ESP+0x34]`）、`fd2_tick_summon_spell_minor_animation_state`（0x275E0 `MOVZX EAX,byte ptr [ESP+0x14]`）六個函式的第 5 個參數宣告成 `uint8 phase`（定義與原型），不加 `/* enum spell_cast_phase */`（寬度與這個 enum 註明的 `uint32` 不同，依 `src_conventions.md` 改在函式標頭說明）。其中 `fd2_tick_summon_anim_variant_e_16slot` 以 `uint32` 加 `(uint8)` 轉型比較時行為相同，但重建版把第 3 個參數而不是第 4 個參數放進 EBP，宣告成 `uint8` 後與原版 0x274C1、0x27550-0x27553 的暫存器配置相同、全函式指令逐條相同。比較值仍寫 `CAST_PHASE_*`。
- enum 大小與 Ghidra 的參數：依 ADR 0002，Ghidra 的參數宣告成與 src/ 整數同大小的 enum，所以 `/fd2/anim/spell_cast_phase` 是 4 byte，src/ 宣告成 `uint32` 的三個函式的第 5 個參數是這個 4 byte 的 enum，storage `Stack[0x14]:4`，正是呼叫端推入的 dword 槽，不與其他參數重疊（第 4 個參數是 `Stack[0x10]:4`）：`fd2_tick_summon_anim_variant_b_6slot`、`fd2_tick_summon_anim_variant_c_5slot_radial`、`fd2_tick_summon_anim_variant_d_3slot` 是 `spell_cast_phase phase`。宣告成 `uint8 phase` 的六個函式在 Ghidra 是 `uchar phase`、storage `Stack[0x14]:1`。
- `ghidra_apply.py` 不做的兩件事都列在「### 手動」：enum 的定義在 header 中沒有變動，腳本不會改它的大小；腳本也不把參數改成不同大小的型別（1 byte → 4 byte 會以「parameter #4 state_code: char/byte is 1 bytes, enum:spell_cast_phase:4 is 4」拒絕）。手動做完後腳本的 signature 操作比對到型別已相同，是空操作。
- 常數值不變（enum 常數的值與原字面值相同），比較指令仍是 `CMP EAX,imm8`；`TEST EAX,EAX` 對應的 `== 0` 換成值 0 的常數也不變。FD2.EXE 應逐 byte 不變。
- 邊界：值域 0～8；各函式對 9 以上或沒有處理的值回傳 0（例如 0x26ACE 跳 0x26BF3、0x27117 跳 0x270F7、0x2766B 跳 0x276E9）。

## 後續事項

followups.tsv 沒有分派給本單位的後續事項。已 commit 的設計紀錄中指名本單位的交出事項有一項：

1. 來源 object2_000521b3「交出的事項」第 1 項（0x261CE 的 3、0x261F4 的 4、0x26271 的 5 等 fd2_tick_summon_* 九個函式第 5 個參數的比較，以及第 5 個參數註明 `/* enum spell_cast_phase */`，0x261C9 `MOVZX EAX,byte ptr [ESP+0x68]`）。結論：成立，照做。九個函式逐一讀 asm（「設計」第一張表），每個比較的 EAX 都來自入口 +0x14 的 byte，值與呼叫端協定一致；63 筆全部寫 `CAST_PHASE_*`，不另訂同義常數，參數加註。

## 重大翻案

無

## 交出的事項

- 給 params_gfx_rndscene 與編排者（`enum spell_cast_phase` 的儲存寬度）：本單位以 `uint32` 註明五個處理函式的第 5 個參數（另四個是不註明的 `uint8 phase`），並把 Ghidra 的 `/fd2/anim/spell_cast_phase` 改成 4 byte。處理函式表第 1 項 `fd2_render_summon_aura_sprite_ring`（0x262EF，第 5 個參數在 0x2635D、0x26383 與 3、4 比較）在 src/ 的參數型別是 `uint8 phase`（`src/include/gfx.h`、src/gfx/rndscene.c；0x26358 `MOVZX EAX,byte ptr [ESP+0x68]` 只讀低 byte）；若該單位以 `uint8` 註明同一個 enum，ghidra_apply.py 會報「annotated on integers of [1, 4] bytes」。請該單位沿用 4 byte 的寬度（例如只換常數、不註明，或由函式單位把參數改成與處理函式表一致的 `uint32`），或交編排者定案；本單位的套用不依賴該單位。
- 給編排者（第 3 階段函式改寫，`.scratch/src-ghidra-refine-run/issues/36-phase3-rewrite-all-functions.md`）：九個函式在原版以 `MOVZX EAX,byte ptr [ESP+..]` 讀第 5 個參數（0x261C9、0x2656C、0x26801、0x26A2C、0x26C56、0x26EB4、0x27307、0x274D5、0x275E0 等 21 處），src/ 中 `fd2_tick_summon_spell_setup_pre_animation_8slot`、`fd2_tick_summon_spell_animation_state`、`fd2_tick_summon_anim_variant_a_6slot`、`fd2_tick_summon_anim_variant_e_16slot` 宣告成 `uint8 phase`，其餘五個（`fd2_tick_summon_spell_minor_animation_state`、`fd2_tick_summon_anim_variant_d_3slot`、`fd2_tick_summon_anim_variant_b_6slot`、`fd2_tick_summon_spell_main_animation_state`、`fd2_tick_summon_anim_variant_c_5slot_radial`）是 `uint32 /* enum spell_cast_phase */`。推論（沒有對照重建版的指令）：原版原始碼的這個參數是 8 位元無號整數。處理函式表元素型別與 Ghidra 的 enum 大小要與參數寬度一起決定；第 1 項 `fd2_render_summon_aura_sprite_ring` 在 src/ 是 `uint8 phase`（0x26358）。本單位不改 codegen。

## 套用

src/ 修改（只換常數名與加註解，FD2.EXE 應逐 byte 不變）。行號是寫紀錄時的位置，若已移動，依函式與內容找到同一處。

1. `src/include/anim.h` 的 `/* ---- src/anim/anisummn.c ---- */` 一段，九個原型的最後一個參數 `uint32 sc` 改成 `uint32 /* enum spell_cast_phase */ sc`（只改這九行的最後一個參數，其他參數不動）：
   - `fd2_tick_summon_spell_minor_animation_state`、`fd2_tick_summon_anim_variant_d_3slot`、`fd2_tick_summon_anim_variant_e_16slot`、`fd2_tick_summon_anim_variant_a_6slot`、`fd2_tick_summon_anim_variant_b_6slot`、`fd2_tick_summon_spell_animation_state`、`fd2_tick_summon_spell_main_animation_state`、`fd2_tick_summon_spell_setup_pre_animation_8slot`、`fd2_tick_summon_anim_variant_c_5slot_radial`。
   - 其中 `fd2_tick_summon_spell_setup_pre_animation_8slot`、`fd2_tick_summon_spell_animation_state`、`fd2_tick_summon_anim_variant_a_6slot`、`fd2_tick_summon_anim_variant_e_16slot` 的最後一個參數是 `uint8 phase`，不加註明（第 2 步的定義同；依據見「型別、長度、邊界與依據」）。
2. `src/anim/anisummn.c` 九個函式定義的最後一個參數 `uint32 state_code)` 改成 `uint32 /* enum spell_cast_phase */ state_code)`：第 73、232、356、442、579、743、942、1085、1231 行。
3. `src/anim/anisummn.c` 九個函式本體中，`state_code` 與整數字面值的每個比較（`state_code == N` 與第 1355 行的 `state_code != 5`），把字面值 N 依下表換成常數；比較以外的程式碼與註解不動。函式中只有這些 `state_code` 的使用，全部都要換（共 71 處：63 處 1～8、8 處 0）：

   | 值 | 常數 |
   | --- | --- |
   | 0 | `CAST_PHASE_OPEN_BEGIN` |
   | 1 | `CAST_PHASE_OPEN_BACK` |
   | 2 | `CAST_PHASE_OPEN_FRONT` |
   | 3 | `CAST_PHASE_HIT_BEGIN` |
   | 4 | `CAST_PHASE_HIT_BACK` |
   | 5 | `CAST_PHASE_HIT_FRONT` |
   | 6 | `CAST_PHASE_CLOSE_BEGIN` |
   | 7 | `CAST_PHASE_CLOSE_BACK` |
   | 8 | `CAST_PHASE_CLOSE_FRONT` |

   逐行清單（行號：寫紀錄時的比較值）：
   - fd2_tick_summon_spell_minor_animation_state：77（0）、82（3）、83（6）、85（1、7）、96（4）、103（5）。
   - fd2_tick_summon_anim_variant_d_3slot：253（0）、267（3）、268（6）、273（2、5、8）。
   - fd2_tick_summon_anim_variant_e_16slot：369（0）、375（3）、376（6）、378（2、5）。
   - fd2_tick_summon_anim_variant_a_6slot：465（0）、481（3）、482（6）、487（2、5、8）。
   - fd2_tick_summon_anim_variant_b_6slot：601（0）、616（3）、617（6）、622（2、5、8）。
   - fd2_tick_summon_spell_animation_state：754（0）、760（3）、764（6）、771（1、7）、773（1）、782（2、8）、789（2）、804（4）、812（5）。
   - fd2_tick_summon_spell_main_animation_state：971（0）、983（3）、984（6）、989（2、5、8）。
   - fd2_tick_summon_spell_setup_pre_animation_8slot：1109（3）、1116（4）、1139（5）。
   - fd2_tick_summon_anim_variant_c_5slot_radial：1262（0）、1270（3）、1292（6）、1299-1300（1、2、7、8）、1316（2、8）、1323-1324（1、7、2、8）、1333（2）、1335（8）、1341（4、5）、1355（`!= 5`）、1357-1358（4、5）、1373（5）。
   - 換完後這九個函式本體中不能再有 `state_code` 與數字字面值的比較。
4. src/anim/anisummn.c 已經 `#include "fd2.h"`（含 anim.h），不需新增 include。tests/ 沒有引用這些函式的階段字面值，不需改動。

Ghidra：本單位的 Ghidra 修改全部是下面「### 手動」的 6 項（enum 改大小 1 項、src/ 宣告成 `uint32 /* enum spell_cast_phase */` 的五個函式的第 5 個參數各 1 項；宣告成 `uint8 phase` 的四個函式不改），`ghidra_apply.py` 做不到這兩種修改。順序：改完 src/、過關卡後，**先**依序做「### 手動」的 6 項，**再**執行 `ghidra_apply.py --unit params_anim_anisummn`；這時五個 signature 操作比對到參數已是 4 byte 的 `spell_cast_phase`，是空操作，腳本應以 exit 0 結束。若已先執行 `ghidra_apply.py` 而被拒絕（exit 2，什麼都沒改），做完手動項目後重跑即可；仍有做不到的項目就以 `--hand-done` 重跑（手動 6 項 ≥ 被略過的 5 項）。

### 手動

- 第 1 項（必須在五個參數之前做）：把 Ghidra 的 `/fd2/anim/spell_cast_phase` 從 1 byte 改成 4 byte，成員名與值（0～8 的 9 個 `CAST_PHASE_*`）與成員註解、描述都不變。做法：以 run_script_inline 在一個 transaction 內取得 `currentProgram.getDataTypeManager().getDataType(new CategoryPath("/fd2/anim"), "spell_cast_phase")`，建立同名、同 category、長度 4 的 `EnumDataType`，逐一 `add(name, value, comment)` 複製原成員並複製描述，再以 `原型別.replaceWith(新型別)` 取代；完成後以 get_type_size 確認是 4 byte、get_enum_values 確認 9 個成員與值不變。

下面五項各改一個函式的第 5 個參數（ordinal 4，名稱與 src/ 相同）：型別是 `/fd2/anim/spell_cast_phase`（第 1 項之後是 4 byte），storage 是 `Stack[0x14]:4`。做法：set_parameter_type（函式位址、第 5 個參數的名稱、型別 `spell_cast_phase`；名稱有重複時用完整路徑 `/fd2/anim/spell_cast_phase`）；改完以 get_function_variables 確認第 5 個參數是 `spell_cast_phase`、storage `Stack[0x14]:4`，前四個參數的名稱、型別與 storage（`Stack[0x4]:4`～`Stack[0x10]:4`）不變，並以 get_function_by_address 確認呼叫慣例仍是 `__cdecl`、回傳 `int`。若 storage 沒有跟著變成 `Stack[0x14]:4`（函式使用自訂 storage），以 set_variable_storage 把它設成 `Stack[0x14]:4`。

- `fd2_tick_summon_spell_main_animation_state`（0x26795）：第 5 個參數是 `spell_cast_phase state_code` `Stack[0x14]:4`。
- `fd2_tick_summon_anim_variant_b_6slot`（0x26BFD）：第 5 個參數是 `spell_cast_phase phase` `Stack[0x14]:4`。
- `fd2_tick_summon_anim_variant_c_5slot_radial`（0x26E39）：第 5 個參數是 `spell_cast_phase state_code` `Stack[0x14]:4`。
- `fd2_tick_summon_anim_variant_d_3slot`（0x272B8）：第 5 個參數是 `spell_cast_phase phase` `Stack[0x14]:4`。
- `fd2_tick_summon_spell_minor_animation_state`（0x275D6）：第 5 個參數是 `spell_cast_phase state_code` `Stack[0x14]:4`。

宣告成 `uint8 phase` 的四個函式不改：第 5 個參數在 Ghidra 是 `uchar phase` `Stack[0x14]:1`，與 src/ 的 `uint8 phase` 同寬。

- `fd2_tick_summon_spell_setup_pre_animation_8slot`（0x26152）：0x261C9 `MOVZX EAX,byte ptr [ESP+0x68]`。
- `fd2_tick_summon_spell_animation_state`（0x26528）：0x2656C `MOVZX EAX,byte ptr [ESP+0x28]`。
- `fd2_tick_summon_anim_variant_a_6slot`（0x269D3）：0x26A2C `MOVZX EAX,byte ptr [ESP+0x50]`。
- `fd2_tick_summon_anim_variant_e_16slot`（0x274B0）：0x274D5 `MOVZX EAX,byte ptr [ESP+0x34]`。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_tick_summon_anim_variant_c_5slot_radial#4 | 0x2 | 4 | CAST_PHASE_OPEN_FRONT | 00026eb4, 00026f78, 00027073, 000270bd, 000270eb, 0002ac78 | 開場段上層：畫槽 2～4（敵方全部），畫完半徑加 6 |
| param:fd2_tick_summon_anim_variant_c_5slot_radial#4 | 0x5 | 4 | CAST_PHASE_HIT_FRONT | 00026eb4, 00027114, 00027159, 000271c6, 000271d2, 0002ae97 | 命中段上層：畫槽 2～4（敵方全部），推進畫格並回傳傷害畫格旗標 |
| param:fd2_tick_summon_anim_variant_c_5slot_radial#4 | 0x8 | 4 | CAST_PHASE_CLOSE_FRONT | 00026eb4, 00026f82, 00027078, 000270c2, 00027101, 0002b1a0 | 收尾段上層：與 2 同路徑，畫完半徑減 6 |
| param:fd2_tick_summon_anim_variant_c_5slot_radial#4 | 0x1 | 2 | CAST_PHASE_OPEN_BACK | 00026eb4, 00026f73, 0002705f, 0002acfd | 開場段下層：只畫槽 0、1 |
| param:fd2_tick_summon_anim_variant_c_5slot_radial#4 | 0x4 | 2 | CAST_PHASE_HIT_BACK | 00026eb4, 0002710f, 0002714a, 0002ada3 | 命中段下層：只畫槽 0、1 |
| param:fd2_tick_summon_anim_variant_c_5slot_radial#4 | 0x7 | 2 | CAST_PHASE_CLOSE_BACK | 00026eb4, 00026f7d, 00027064, 0002b225 | 收尾段下層：與 1 同路徑 |
| param:fd2_tick_summon_spell_animation_state#4 | 0x1 | 2 | CAST_PHASE_OPEN_BACK | 0002656c, 000265d2, 000265f5, 0002acfd | 開場段下層：推進精靈動畫；只有 1（不含 7）做 0xA→0xF 跳格 |
| param:fd2_tick_summon_spell_animation_state#4 | 0x2 | 2 | CAST_PHASE_OPEN_FRONT | 00026618, 0002661d, 00026662, 0002ac78 | 開場段上層；只有 2（不含 8）做 0xA→0xF 跳格 |
| param:fd2_tick_summon_anim_variant_a_6slot#4 | 0x2 | 1 | CAST_PHASE_OPEN_FRONT | 00026a2c, 00026ac1, 0002ac78 | 開場段上層，與 5、8 共用每畫格繪製 |
| param:fd2_tick_summon_anim_variant_a_6slot#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 00026a2c, 00026a9c, 00026aa1, 0002b0a3 | 命中段開始，回傳 0xC |
| param:fd2_tick_summon_anim_variant_a_6slot#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 00026a2c, 00026ac6, 0002ae97 | 命中段上層 |
| param:fd2_tick_summon_anim_variant_a_6slot#4 | 0x6 | 1 | CAST_PHASE_CLOSE_BEGIN | 00026a2c, 00026aab, 00026ab0, 0002b150 | 收尾段開始，設結束旗標並回傳 8 |
| param:fd2_tick_summon_anim_variant_a_6slot#4 | 0x8 | 1 | CAST_PHASE_CLOSE_FRONT | 00026a2c, 00026acb, 0002b1a0 | 收尾段上層 |
| param:fd2_tick_summon_anim_variant_b_6slot#4 | 0x2 | 1 | CAST_PHASE_OPEN_FRONT | 00026c56, 00026ce7, 0002ac78 | 開場段上層，與 5、8 共用每畫格繪製 |
| param:fd2_tick_summon_anim_variant_b_6slot#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 00026c56, 00026cc2, 00026cc7, 0002b0a3 | 命中段開始，回傳 0xC |
| param:fd2_tick_summon_anim_variant_b_6slot#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 00026c56, 00026cec, 0002ae97 | 命中段上層 |
| param:fd2_tick_summon_anim_variant_b_6slot#4 | 0x6 | 1 | CAST_PHASE_CLOSE_BEGIN | 00026c56, 00026cd1, 00026cd6, 0002b150 | 收尾段開始，設結束旗標並回傳 8 |
| param:fd2_tick_summon_anim_variant_b_6slot#4 | 0x8 | 1 | CAST_PHASE_CLOSE_FRONT | 00026c56, 00026cf1, 0002b1a0 | 收尾段上層 |
| param:fd2_tick_summon_anim_variant_c_5slot_radial#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 00026eb4, 00026ee7, 00026f46, 0002b0a3 | 命中段開始，錯開畫格計數、交換槽座標，回傳 0xC |
| param:fd2_tick_summon_anim_variant_c_5slot_radial#4 | 0x6 | 1 | CAST_PHASE_CLOSE_BEGIN | 00026eb4, 00026f50, 00026f55, 0002b150 | 收尾段開始，播放音效、半徑設成 0x2A |
| param:fd2_tick_summon_anim_variant_d_3slot#4 | 0x2 | 1 | CAST_PHASE_OPEN_FRONT | 00027307, 00027376, 0002ac78 | 開場段上層，與 5、8 共用每畫格繪製 |
| param:fd2_tick_summon_anim_variant_d_3slot#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 00027307, 00027351, 00027356, 0002b0a3 | 命中段開始，回傳 0x20 |
| param:fd2_tick_summon_anim_variant_d_3slot#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 00027307, 0002737b, 0002ae97 | 命中段上層 |
| param:fd2_tick_summon_anim_variant_d_3slot#4 | 0x6 | 1 | CAST_PHASE_CLOSE_BEGIN | 00027307, 00027360, 00027365, 0002b150 | 收尾段開始，設結束旗標並回傳 0x10 |
| param:fd2_tick_summon_anim_variant_d_3slot#4 | 0x8 | 1 | CAST_PHASE_CLOSE_FRONT | 00027307, 00027380, 0002b1a0 | 收尾段上層 |
| param:fd2_tick_summon_anim_variant_e_16slot#4 | 0x2 | 1 | CAST_PHASE_OPEN_FRONT | 000274d5, 0002751d, 0002ac78 | 開場段上層，與 5 共用每畫格繪製 |
| param:fd2_tick_summon_anim_variant_e_16slot#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 000274d5, 000274ff, 00027504, 0002b0a3 | 命中段開始，回傳 0x22 |
| param:fd2_tick_summon_anim_variant_e_16slot#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 000274d5, 00027522, 0002ae97 | 命中段上層 |
| param:fd2_tick_summon_anim_variant_e_16slot#4 | 0x6 | 1 | CAST_PHASE_CLOSE_BEGIN | 000274d5, 0002750e, 00027513, 0002b150 | 收尾段開始，回傳 2 |
| param:fd2_tick_summon_spell_animation_state#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 0002656c, 00026594, 00026599, 0002b0a3 | 命中段開始，設起始畫格 0x10 並回傳 0xC |
| param:fd2_tick_summon_spell_animation_state#4 | 0x4 | 1 | CAST_PHASE_HIT_BACK | 0002656c, 000266ab, 0002ada3 | 命中段下層，非敵方時畫畫格 0xF |
| param:fd2_tick_summon_spell_animation_state#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 000266c3, 000266c8, 00026725, 0002ae97 | 命中段上層，畫格 0x11 時回傳 1 |
| param:fd2_tick_summon_spell_animation_state#4 | 0x6 | 1 | CAST_PHASE_CLOSE_BEGIN | 0002656c, 000265aa, 000265af, 0002b150 | 收尾段開始，播放音效、設起始畫格並回傳 0xA |
| param:fd2_tick_summon_spell_animation_state#4 | 0x7 | 1 | CAST_PHASE_CLOSE_BACK | 0002656c, 000265d7, 0002b225 | 收尾段下層，與 1 同路徑 |
| param:fd2_tick_summon_spell_animation_state#4 | 0x8 | 1 | CAST_PHASE_CLOSE_FRONT | 00026618, 00026622, 0002b1a0 | 收尾段上層，與 2 同路徑 |
| param:fd2_tick_summon_spell_main_animation_state#4 | 0x2 | 1 | CAST_PHASE_OPEN_FRONT | 00026801, 0002686b, 0002ac78 | 開場段上層，與 5、8 共用每畫格繪製 |
| param:fd2_tick_summon_spell_main_animation_state#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 00026801, 00026846, 0002684b, 0002b0a3 | 命中段開始，回傳 0x28 |
| param:fd2_tick_summon_spell_main_animation_state#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 00026801, 00026870, 0002ae97 | 命中段上層 |
| param:fd2_tick_summon_spell_main_animation_state#4 | 0x6 | 1 | CAST_PHASE_CLOSE_BEGIN | 00026801, 00026855, 0002685a, 0002b150 | 收尾段開始，設結束旗標並回傳 0x14 |
| param:fd2_tick_summon_spell_main_animation_state#4 | 0x8 | 1 | CAST_PHASE_CLOSE_FRONT | 00026801, 00026875, 0002b1a0 | 收尾段上層 |
| param:fd2_tick_summon_spell_minor_animation_state#4 | 0x1 | 1 | CAST_PHASE_OPEN_BACK | 000275e0, 0002760d, 0002acfd | 開場段下層，與 7 共用隔畫格繪製 |
| param:fd2_tick_summon_spell_minor_animation_state#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 000275e0, 000275fd, 00027602, 0002b0a3 | 命中段開始，回傳 0x3C |
| param:fd2_tick_summon_spell_minor_animation_state#4 | 0x4 | 1 | CAST_PHASE_HIT_BACK | 000275e0, 00027648, 0002ada3 | 命中段下層，畫精靈 0 |
| param:fd2_tick_summon_spell_minor_animation_state#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 000275e0, 00027668, 000276e3, 0002ae97 | 命中段上層，0x10 < 計數 < 0x2C 時回傳 1 |
| param:fd2_tick_summon_spell_minor_animation_state#4 | 0x6 | 1 | CAST_PHASE_CLOSE_BEGIN | 000275e0, 00027608, 000275f7, 0002b150 | 收尾段開始，跳回 0x275F7 回傳 0x14 |
| param:fd2_tick_summon_spell_minor_animation_state#4 | 0x7 | 1 | CAST_PHASE_CLOSE_BACK | 000275e0, 00027612, 0002b225 | 收尾段下層，與 1 同路徑 |
| param:fd2_tick_summon_spell_setup_pre_animation_8slot#4 | 0x3 | 1 | CAST_PHASE_HIT_BEGIN | 000261c9, 000261ce, 000261ea, 0002b0a3 | 命中段開始，錯開畫格計數並回傳 0x1C |
| param:fd2_tick_summon_spell_setup_pre_animation_8slot#4 | 0x4 | 1 | CAST_PHASE_HIT_BACK | 000261c9, 000261f4, 0002623e, 0002ada3 | 命中段下層，畫可見度為 1 的槽 |
| param:fd2_tick_summon_spell_setup_pre_animation_8slot#4 | 0x5 | 1 | CAST_PHASE_HIT_FRONT | 000261c9, 00026271, 000262dc, 0002ae97 | 命中段上層，畫可見度為 0 的槽並回傳傷害畫格旗標 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000261ce:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，錯開畫格計數並回傳 0x1C |
| I:000261f4:1 | CAST_PHASE_HIT_BACK | 命中段下層，畫可見度為 1 的槽 |
| I:00026271:1 | CAST_PHASE_HIT_FRONT | 命中段上層，畫可見度為 0 的槽並回傳傷害畫格旗標 |
| I:00026594:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，設起始畫格 0x10 並回傳 0xC |
| I:000265aa:1 | CAST_PHASE_CLOSE_BEGIN | 收尾段開始，播放音效、設起始畫格並回傳 0xA |
| I:000265d2:1 | CAST_PHASE_OPEN_BACK | 開場段下層：推進精靈動畫；只有 1（不含 7）做 0xA→0xF 跳格 |
| I:000265d7:1 | CAST_PHASE_CLOSE_BACK | 收尾段下層，與 1 同路徑 |
| I:000265f5:1 | CAST_PHASE_OPEN_BACK | 開場段下層：推進精靈動畫；只有 1（不含 7）做 0xA→0xF 跳格 |
| I:0002661d:1 | CAST_PHASE_OPEN_FRONT | 開場段上層；只有 2（不含 8）做 0xA→0xF 跳格 |
| I:00026622:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層，與 2 同路徑 |
| I:00026662:1 | CAST_PHASE_OPEN_FRONT | 開場段上層；只有 2（不含 8）做 0xA→0xF 跳格 |
| I:000266ab:1 | CAST_PHASE_HIT_BACK | 命中段下層，非敵方時畫畫格 0xF |
| I:000266c8:1 | CAST_PHASE_HIT_FRONT | 命中段上層，畫格 0x11 時回傳 1 |
| I:00026846:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，回傳 0x28 |
| I:00026855:1 | CAST_PHASE_CLOSE_BEGIN | 收尾段開始，設結束旗標並回傳 0x14 |
| I:0002686b:1 | CAST_PHASE_OPEN_FRONT | 開場段上層，與 5、8 共用每畫格繪製 |
| I:00026870:1 | CAST_PHASE_HIT_FRONT | 命中段上層 |
| I:00026875:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層 |
| I:00026a9c:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，回傳 0xC |
| I:00026aab:1 | CAST_PHASE_CLOSE_BEGIN | 收尾段開始，設結束旗標並回傳 8 |
| I:00026ac1:1 | CAST_PHASE_OPEN_FRONT | 開場段上層，與 5、8 共用每畫格繪製 |
| I:00026ac6:1 | CAST_PHASE_HIT_FRONT | 命中段上層 |
| I:00026acb:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層 |
| I:00026cc2:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，回傳 0xC |
| I:00026cd1:1 | CAST_PHASE_CLOSE_BEGIN | 收尾段開始，設結束旗標並回傳 8 |
| I:00026ce7:1 | CAST_PHASE_OPEN_FRONT | 開場段上層，與 5、8 共用每畫格繪製 |
| I:00026cec:1 | CAST_PHASE_HIT_FRONT | 命中段上層 |
| I:00026cf1:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層 |
| I:00026ee7:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，錯開畫格計數、交換槽座標，回傳 0xC |
| I:00026f50:1 | CAST_PHASE_CLOSE_BEGIN | 收尾段開始，播放音效、半徑設成 0x2A |
| I:00026f73:1 | CAST_PHASE_OPEN_BACK | 開場段下層：只畫槽 0、1 |
| I:00026f78:1 | CAST_PHASE_OPEN_FRONT | 開場段上層：畫槽 2～4（敵方全部），畫完半徑加 6 |
| I:00026f7d:1 | CAST_PHASE_CLOSE_BACK | 收尾段下層：與 1 同路徑 |
| I:00026f82:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層：與 2 同路徑，畫完半徑減 6 |
| I:0002705f:1 | CAST_PHASE_OPEN_BACK | 開場段下層：只畫槽 0、1 |
| I:00027064:1 | CAST_PHASE_CLOSE_BACK | 收尾段下層：與 1 同路徑 |
| I:00027073:1 | CAST_PHASE_OPEN_FRONT | 開場段上層：畫槽 2～4（敵方全部），畫完半徑加 6 |
| I:00027078:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層：與 2 同路徑，畫完半徑減 6 |
| I:000270bd:1 | CAST_PHASE_OPEN_FRONT | 開場段上層：畫槽 2～4（敵方全部），畫完半徑加 6 |
| I:000270c2:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層：與 2 同路徑，畫完半徑減 6 |
| I:000270eb:1 | CAST_PHASE_OPEN_FRONT | 開場段上層：畫槽 2～4（敵方全部），畫完半徑加 6 |
| I:00027101:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層：與 2 同路徑，畫完半徑減 6 |
| I:0002710f:1 | CAST_PHASE_HIT_BACK | 命中段下層：只畫槽 0、1 |
| I:00027114:1 | CAST_PHASE_HIT_FRONT | 命中段上層：畫槽 2～4（敵方全部），推進畫格並回傳傷害畫格旗標 |
| I:0002714a:1 | CAST_PHASE_HIT_BACK | 命中段下層：只畫槽 0、1 |
| I:00027159:1 | CAST_PHASE_HIT_FRONT | 命中段上層：畫槽 2～4（敵方全部），推進畫格並回傳傷害畫格旗標 |
| I:000271c6:1 | CAST_PHASE_HIT_FRONT | 命中段上層：畫槽 2～4（敵方全部），推進畫格並回傳傷害畫格旗標 |
| I:000271d2:1 | CAST_PHASE_HIT_FRONT | 命中段上層：畫槽 2～4（敵方全部），推進畫格並回傳傷害畫格旗標 |
| I:00027351:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，回傳 0x20 |
| I:00027360:1 | CAST_PHASE_CLOSE_BEGIN | 收尾段開始，設結束旗標並回傳 0x10 |
| I:00027376:1 | CAST_PHASE_OPEN_FRONT | 開場段上層，與 5、8 共用每畫格繪製 |
| I:0002737b:1 | CAST_PHASE_HIT_FRONT | 命中段上層 |
| I:00027380:1 | CAST_PHASE_CLOSE_FRONT | 收尾段上層 |
| I:000274ff:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，回傳 0x22 |
| I:0002750e:1 | CAST_PHASE_CLOSE_BEGIN | 收尾段開始，回傳 2 |
| I:0002751d:1 | CAST_PHASE_OPEN_FRONT | 開場段上層，與 5 共用每畫格繪製 |
| I:00027522:1 | CAST_PHASE_HIT_FRONT | 命中段上層 |
| I:000275fd:1 | CAST_PHASE_HIT_BEGIN | 命中段開始，回傳 0x3C |
| I:00027608:1 | CAST_PHASE_CLOSE_BEGIN | 收尾段開始，跳回 0x275F7 回傳 0x14 |
| I:0002760d:1 | CAST_PHASE_OPEN_BACK | 開場段下層，與 7 共用隔畫格繪製 |
| I:00027612:1 | CAST_PHASE_CLOSE_BACK | 收尾段下層，與 1 同路徑 |
| I:00027648:1 | CAST_PHASE_HIT_BACK | 命中段下層，畫精靈 0 |
| I:00027668:1 | CAST_PHASE_HIT_FRONT | 命中段上層，0x10 < 計數 < 0x2C 時回傳 1 |
