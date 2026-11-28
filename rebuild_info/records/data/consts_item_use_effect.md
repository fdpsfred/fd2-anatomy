# consts_item_use_effect
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

道具使用效果代碼：道具表 0x602AD `data_fd2_battle_item_effect_table` 每筆 +0xD 的 byte（`item_effect` 的 `use_effect`；存取函式 0x4E56C fd2_get_item_effect_entry 回傳的指標指向每筆的起點，所以程式碼讀的是回傳指標 +0xD）的值。本單位沒有資料項目，只有立即數：使用道具時依代碼分派的 fd2_apply_use_effect_dispatch（0x20C6F）、敵方 AI 為道具候選計分的 fd2_score_item_candidate（0x15880）、道具指令選單 fd2_item_command_menu_dispatch（0x1BBDC），以及兩個道具清單繪製函式（0x184C0 fd2_render_inventory_item_grid、0x2DC55 fd2_render_shop_item_grid）拿這個 byte 比較的數。寫成一個列舉 `enum item_use_effect`，放在 `src/include/table.h`（`item_effect` 所在的 header），Ghidra category `/fd2/table`。

常數名用 `USE_EFFECT_` 前綴；不用 `ITEM_`，因為 `ITEM_` 是道具 ID 的類別前綴（src_conventions.md「命名」）。

### enum item_use_effect

「參數」是同一筆道具的使用參數（回傳指標 +0xE 的 word，0x20CB5 `MOVZX EDX,word ptr [EAX+0xe]`）。「持有的道具」取自原版執行檔中道具表的內容（read_memory 0x602AD 起 4945 byte），是表的事實，不是程式碼的分支條件。

| 常數 | 值 | 分派函式的處理與依據 | 持有的道具 |
| --- | --- | --- | --- |
| `USE_EFFECT_HEAL_HP` | 0x05 | 以參數呼叫 0x211A4（src/ 的 fd2_cast_group_hp_heal_spell）後移除道具：0x20CC3 `CMP EAX,0x5`、0x20CC6 `JZ 0x20ccd`、0x20CCD-0x20CE0，再比一次（0x20CEB `CMP EAX,0x5`、0x20CEE `JNZ 0x21046`、0x20CF4 `JMP 0x20d24`），0x20D24-0x20D32 呼叫 0x1B8E7 fd2_remove_inventory_slot_at | 藥草、回復劑、再生藥、神聖之水、修理套件 |
| `USE_EFFECT_CURE_POISON` | 0x06 | 0x20CF6 `CMP EAX,0x6`；推入 0x25（`runtime_char` 中毒回合數的位移）與 0x14 後呼叫 0x22AF6（0x20CFB-0x20D0E），再移除道具（0x20D24） | 解毒劑 |
| `USE_EFFECT_CURE_PARALYSIS` | 0x07 | 0x20D3F `CMP EAX,0x7`；推入 0x26（麻痺回合數的位移）與 0x15 後與 0x06 共用 0x20D07 起的呼叫與移除 | 退麻劑 |
| `USE_EFFECT_RAISE_AP` | 0x08 | 0x20D52 `CMP EAX,0x8`；推入動畫 0x11 與欄位位移 0x37（`runtime_char.base_ap`）後呼叫 0x21082 fd2_apply_item_stat_modifier_with_anim（0x20D57-0x20D72），由它把參數加進該欄位的 word（0x210D0-0x210D8）並移除道具（0x21108-0x21110） | 力量藥水 |
| `USE_EFFECT_RAISE_DP` | 0x09 | 0x20D7F `CMP EAX,0x9`；動畫 0x12、位移 0x39（`base_dp`），0x20D97 `JMP 0x20d6a` 共用同一個呼叫 | 耐力藥水 |
| `USE_EFFECT_RAISE_DX` | 0x0A | 0x20D99 `CMP EAX,0xa`；動畫 0x13、位移 0x3E（`base_dx`），0x20DB1 `JMP 0x20d6a` | 速度藥水 |
| `USE_EFFECT_RESTORE_MP` | 0x0B | 0x20DB3 `CMP EAX,0xb`；對每個目標：MP 上限（+0x46）為 0 就顯示未命中（0x20E2E-0x20E38），否則以參數呼叫 0x1C9DD 並顯示數字（0x20DF2-0x20E06）；最後 0x20E4C `JMP 0x20d1f` 移除道具 | 魔法水、水晶粒 |
| `USE_EFFECT_DX_UP` | 0x0C | 0x20E51 `CMP EAX,0xc`；呼叫 0x22997（src/ 的 fd2_cast_speed_boost_spell，0x20E56-0x20E65），它以動畫編號 0x13 播放兩段動畫（0x229B0-0x229B6 呼叫 0x1C4CC、0x229C6-0x229CC 呼叫 0x1C2DA），對每個目標：+0x24（`status_turns[STATUS_DX_UP]`）非 0 就顯示未命中（0x22A22-0x22A2E、0x229D8-0x229DC 呼叫 0x1E1DC），否則把 +0x24 設成亂數除以 4 的餘數加 2（0x22A30-0x22A44），並把 +0x4C（hit）與 +0x4E（evade）的 word 各加 0xF（0x22A47、0x22A4C）；不移除道具（0x20E6A `JMP 0x21043`） | 星之眼 |
| `USE_EFFECT_HEAL_HP_KEEP_ITEM` | 0x0D | 0x20CC8 `CMP EAX,0xd`；與 0x05 共用 0x211A4 的呼叫，但 0x20CEB-0x20CEE 的第二次比較不等於 5，直接跳到 0x21046，不移除道具 | 光之斧、力之杖、光之杖、光之眼 |
| `USE_EFFECT_PARALYZE` | 0x0E | 0x20E6F `CMP EAX,0xe`；推入 0x26（麻痺回合數的位移）與 0x1B 後呼叫 0x22D1B（src/ 的 fd2_cast_status_inflict_spell）（0x20E74-0x20E87） | 暗之眼 |
| `USE_EFFECT_DP_UP` | 0x0F | 0x20E94 `CMP EAX,0xf`；呼叫 0x22866，它設定 +0x23（`status_turns[STATUS_DP_UP]`，0x22915）並增加 +0x4A（0x2294B） | 冰之眼 |
| `USE_EFFECT_AP_UP` | 0x10 | 0x20EB2 `CMP EAX,0x10`；呼叫 0x22721，它設定 +0x22（`status_turns[STATUS_AP_UP]`，0x227D0）並增加 +0x48（0x22806） | 火之眼 |
| `USE_EFFECT_RAISE_HP_MAX` | 0x11 | 0x20ED0 `CMP EAX,0x11`；動畫 0xD、位移 0x42（`hp_max`），0x20EE8 `JMP 0x20d6a` | 生命之實 |
| `USE_EFFECT_RAISE_MP_MAX` | 0x12 | 0x20EED `CMP EAX,0x12`；動畫 0xD、位移 0x46（`mp_max`），0x20F05 `JMP 0x20d6a` | 魔力水晶 |
| `USE_EFFECT_RAISE_MOVE_RANGE` | 0x13 | 0x20F0A `CMP EAX,0x13`；先讀出第一個目標 +0x3C 的 byte（0x20F0F-0x20F29），以動畫 0x13、位移 0x3B（`move_range`）呼叫 0x21082（0x20F2D-0x20F4B），再把 +0x3C 寫回（0x20F53-0x20F57）：0x21082 的加法是 16 bit，會動到 +0x3C（`exp`） | 風精之羽 |
| `USE_EFFECT_SPELL_DAMAGE` | 0x14 | 0x20F5F `CMP EAX,0x14`、0x20F62 `JZ 0x20f6d`；以參數當法術編號播放命中與疊色動畫（0x20F6D-0x20F9B 呼叫 0x1C4CC、0x1CD17），對每個目標呼叫 0x1C75E fd2_calc_magic_damage 並顯示數字或未命中（0x20FC0-0x20FE3）；不移除道具 | 炎龍劍、魔法杖、龍之杖 |
| `USE_EFFECT_FLASH_SPELL_DAMAGE` | 0x15 | 0x20FF6 `CMP EAX,0x15`；以參數當法術編號呼叫 0x2111A fd2_apply_attack_spell_damage（0x20FFB-0x2100B）。它做的事與 0x14 的分支相同（0x2113A 呼叫 0x1C4CC、0x2116E-0x21176 對每個目標呼叫 0x1C75E fd2_calc_magic_damage、0x21158-0x2115F 顯示數字或 0x21182-0x21186 顯示未命中、0x21190-0x2119A 呼叫 0x11CAC 與 0x1DF58 收尾），只有第二段動畫不同：0x2114C 呼叫 0x1CAC7（兩張畫面交替的閃爍），不是 0x14 的 0x1CD17（見下）；不移除道具 | 戰神戟、閃電鎚、風神弓、雷神鞭 |
| `USE_EFFECT_SILENCE` | 0x16 | 0x21015 `CMP EAX,0x16`；推入 0x27（封咒回合數的位移）與 EAX 本身（值 0x16，0x21024 `PUSH EAX`）後 0x21025 `JMP 0x20e80` 共用 0x22D1B 的呼叫 | 封咒杖 |
| `USE_EFFECT_TELEPORT` | 0x17 | 0x2102A `CMP EAX,0x17`；呼叫 0x2218A（src/ 的 fd2_cast_spell_17_teleport）。道具指令選單也比它：0x1BD1A-0x1BD21 的比較結果（1／0）是 0x14818 fd2_compute_aoe_targets 的第 5 個參數（0x1BD29-0x1BD43）；0x1BDAD-0x1BDB4 相等時才檢查使用者並再選一格（0x1BDBA-0x1BDFA） | 傳送法杖 |
| `USE_EFFECT_BEAM_SPELL_DAMAGE` | 0x18 | 0x20F64 `CMP EAX,0x18`、0x20F67 `JNZ 0x20ff6`：落入 0x20F6D，分派函式中與 0x14 完全相同。只有 AI 計分不同（見下） | 光束炮 |

- **代碼 0x05 與 0x0D**：兩者都是回復 HP（同一個 callee、同樣以參數當回復量），差別只在用完移不移除道具（0x20CE8-0x20CF4）。表中持有 0x05 的全是 type 0x20 的道具；持有 0x0D 的是 type 4 與 6 的武器（0x28 光之斧、0x3A 力之杖、0x3D 光之杖）與 type 0x22 的光之眼（0xD3）。AI 計分函式把兩者當同一類：0x158A7 `CMP ESI,0x5`、0x158AA `JZ 0x158b5`、0x158AC `CMP ESI,0xd`、0x158AF `JNZ 0x15929`，相等就走第一段迴圈，依每個目標「目前 HP 對 HP 上限」的比例計分（0x15905-0x15927：HP ≤ 上限/3 得 8、≤ 上限/2 得 3、否則 0；0x158D1-0x158DC 目標 +0x34 的 bit 7 設定時 ×3）。
- **代碼 0x14、0x15、0x18**：三者都以參數當法術編號造成法術傷害。AI 計分函式把三者當同一類（0x15929 `CMP ESI,0x14`、0x1592E `CMP ESI,0x15`、0x15933 `CMP ESI,0x18`、0x15936 `JNZ 0x15983`），以參數查法術表（0x15938-0x15939 呼叫 0x4E516 fd2_get_spell_effect_entry）；0x15941 `CMP ESI,0x18`、0x15944 `JZ 0x15949` 是三者唯一的差別：代碼不是 0x18 時把門檻換成法術表該筆的 damage（0x15946 `MOVZX EBP,word ptr [EAX]`），是 0x18 時門檻保留參數本身（也就是法術編號）。之後每個目標的 HP 不大於門檻得 0x12、否則得 8（0x15973-0x15981）。
  - 0x18 的名稱 `USE_EFFECT_BEAM_SPELL_DAMAGE` 取自唯一持有它的道具光束炮（表的內容），程式碼中它與 0x14 的差別只有上述 AI 門檻。「原作者為光束炮另開一個代碼是為了讓 AI 不以法術傷害估算」是推論。
  - 0x14 與 0x15 造成的傷害相同（都是 0x1C75E，參數相同），差別只在第二段動畫：
    - 0x14／0x18 的 0x1CD17（src/ 的 fd2_animate_spell_overlay_blink）：把 0x52006 的 30 byte 表複製到堆疊（0x1CD2C-0x1CD3A），備份工作區（0x1CD3C-0x1CD59），跑 10 格（0x1CD9C `CMP ESI,0xa`）；每格先還原工作區（0x1CDA5-0x1CDB4），再對每個在視窗內的目標以 0x4DC34 重畫該單位自己的圖（0x1CDC0-0x1CDF9），參數是表中以法術編號為索引的 byte（0x1CDE9 `MOVZX EAX,byte ptr [ESP+EBP*1+0x4]`，EBP 是第 2 個參數）與 7 減去「格數除以 8 的餘數」（0x1CDD3-0x1CDE8），然後送上畫面並等 1 個 tick（0x1CD65-0x1CD93）。所以它是「目標單位依法術編號著色、逐格變化」的動畫，顏色隨法術而定。
    - 0x15 的 0x1CAC7（src/ 的 fd2_animate_spell_full_screen_flash）：不讀法術編號（函式只取第 3、4 個參數：0x1CAD5-0x1CAD9、0x1CAFC-0x1CB00）。以 0x1CB94 合成兩張完整的戰場畫面，一張在工作區、種類 0x4A（0x1CAD3-0x1CAE3），一張在新配置的緩衝區、種類 0x4B（0x1CAEB-0x1CB05）；0x1CB94 重畫地圖（0x1CBAD-0x1CBCC）與全部單位，在目標清單中的單位（0x1CBEC-0x1CBFA）不畫自己的圖，改畫 0x53AD1 資源中該種類的那一張圖（0x1CBD4-0x1CBE4、0x1CC07-0x1CC14 呼叫 0x4E85B），其他單位照常畫（0x1CCE1-0x1CD0D 呼叫 0x4DEDA）。之後兩張畫面交替送上畫面 4 輪，每張停 0x5A（0x1CB11-0x1CB7D）。所以它是「目標所在格以兩張固定的圖交替閃爍」的動畫，與法術編號無關。
    - 名稱：0x14 是基本形，叫 `USE_EFFECT_SPELL_DAMAGE`；0x15 依它的動畫叫 `USE_EFFECT_FLASH_SPELL_DAMAGE`（沿用 src/ 函式名 fd2_animate_spell_full_screen_flash 的 flash；與 `USE_EFFECT_BEAM_SPELL_DAMAGE` 同一個構詞：修飾詞加 `SPELL_DAMAGE`）。兩張圖（種類 0x4A、0x4B）的內容本單位沒有看，src/ 註解說的「白色與彩色」沒有核對。
- **代碼 0x05 與 0x0B 在清單繪製中**：道具類別（回傳指標 +0）等於 0x20 且代碼等於 5 時畫圖示 0x42 與參數（0x18622-0x1864B、0x2DDC4-0x2DDED），等於 0xB 時畫圖示 0x43 與參數（0x1864D-0x186AA、0x2DDEF-0x2DE56），其他畫佔位圖 0x29。兩個函式是同一段程式的兩份（道具欄與商店）。
- **0x16 與 0x17 等於同名法術的編號**（封咒術 0x16、傳送術 0x17，assets/proper_nouns.md）：0x21024 把比較過的 EAX（0x16）直接當 0x22D1B 的第 2 個參數推入，0x0E 的同一個參數是立即數 0x1B（麻庳術的編號）。所以該參數是法術編號，0x16 這個代碼被原版程式碼兼當法術編號用；`USE_EFFECT_SILENCE` 與法術的 `SILENCE` 仍是兩個列舉的兩個常數。「0x0C–0x10 不等於對應法術的編號（風行術 0x13、魔鎧術 0x12、魔刃術 0x11），所以代碼不是從法術編號來的」是由值得出的結論。
- **0 與 1–4**：0 是沒有使用效果（表中不可使用的道具都是 0；程式碼以 `== 0`／`!= 0` 判斷，屬於 0 的比較，第 1 階段歸為單純數值，保留字面，不定常數）。1–4 沒有任何道具使用，分派函式也沒有對應的分支（0x20CC3-0x2102D 的比較涵蓋 5–0x18 全部 20 個值，都不符就落到 0x21046），所以列舉從 5 開始。
- 分派函式中同值而不是效果代碼的立即數不屬於本單位：動畫編號 0x11、0x12、0x13、0xD（0x20D57、0x20D84、0x20D9E、0x20DC4、0x20ED5、0x20EF2、0x20F2D），0x22AF6／0x22D1B 的第 2 個參數 0x14、0x15、0x1B（0x20D05、0x20D4E、0x20E7E），欄位位移 0x25、0x26、0x27、0x37、0x39、0x3B、0x3E、0x42、0x46（由 runtime_char 認領）。道具指令選單 0x1BDD0 的 0x18 是角色編號、0x1BDD9 的 0x14 是 MP 上限的門檻，也不是效果代碼。

## 型別、長度、邊界與依據

- 20 個常數都是整數常數，依 src_conventions.md 寫成 enum 常數；值互不相同，Ghidra 不會有同值名稱只顯示一個的問題。
- 儲存：取這個列舉的儲存只有 `item_effect.use_effect`（uint8，`table.h` 的 `item_effect`；全部讀取都是 byte：0x20CBD `MOV BL,byte ptr [EAX+0xd]`、0x158A3、0x1BD1A、0x1BDAD、0x18624、0x18655、0x2DDC6、0x2DDF7 的 `MOVZX ...,byte ptr [..+0xd]`）。這個欄位屬於 item_effect 單位，`/* enum item_use_effect */` 的註明交給它（見「交出的事項」）；本單位不改 struct。
- 號性：每一處都是相等比較（`CMP` 後接 `JZ`／`JNZ`／`SETZ`：0x20CC6、0x20CCB、0x20CEE、0x20CF9、0x20D42、0x20D55、0x20D82、0x20D9C、0x20DB6、0x20E54、0x20E72、0x20E97、0x20EB5、0x20ED3、0x20EF0、0x20F0D、0x20F62、0x20F67、0x20FF9、0x21018、0x2102D、0x158AA、0x158AF、0x1592C、0x15931、0x15936、0x15944、0x1BD21、0x1BDB4、0x1862B、0x1865C、0x2DDCD、0x2DDFE），沒有大小比較，enum 常數的號性不影響條件跳躍，src/ 不需要 `(int)` 轉型。
- 邊界：值域 5–0x18，連續 20 個；表中出現的值正好是這 20 個加上 0。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「決定」退回的四組（位置 `m:b:ret:fd2_get_item_effect_entry+0xd`，值 0x8、0x9、0xa、0x13 各 1 筆；0x20D52、0x20D7F、0x20D99、0x20F0A）：四筆都讀過 asm，是效果代碼，全部認領，見「決定」。
- rebuild_info/records/data/base_work_area_geometry.md「交出的事項」（consts_item_use_effect 一項）與「決定」退回的一組（同一個位置，值 0x18，3 筆：0x15933、0x15941、0x20F64）：三筆都讀過 asm，是效果代碼 0x18，不是圖塊邊長；全部認領成 `USE_EFFECT_BEAM_SPELL_DAMAGE`，見「個別決定」。

## 重大翻案

- src/ 把 AI 計分函式中的代碼 0x05／0x0D 叫「HP-damage item」、把整個函式叫「offensive-item scorer」（src/battle/btl_aisc.c fd2_score_item_candidate 的標頭），其實 0x05／0x0D 是回復 HP 的道具（藥草、光之杖等）：分派函式對這兩個代碼呼叫的是回復 HP 的函式（0x20CC3-0x20CE0），計分迴圈是目標的 HP 越低分數越高（0x15905-0x15927），算的是補血的優先度，不是傷害。
- src/ 把道具指令選單中 `use_effect == 0x17` 的道具叫「spellbook」、把比較結果叫「is_spell」（src/ui_menu/status.c fd2_item_command_menu_dispatch 的標頭），其實 0x17 是傳送效果，只有傳送法杖持有（0x1BD1E、0x1BDB1；分派函式 0x2102A-0x2103E 呼叫傳送的函式）。
- src/ 把 `use_effect` 叫「offensive flag」（src/table/btltab3.c 道具表的註解），其實它是 20 種使用效果的代碼，其中一半是回復與強化（0x20CC3-0x2102D）。

## 交出的事項

- **item_effect**：本單位認領了它的 9 筆候選（位置 `m:b:ret:fd2_get_item_effect_entry+0xd`）：I:000158a7:1、I:00018628:1、I:00020cc3:1（值 5）、I:00018659:1（0xB）、I:000158ac:1（0xD）、I:00015929:1（0x14）、I:0001592e:1（0x15）、I:00015933:1、I:00015941:1（0x18，後兩筆同時由 base_work_area_geometry 退回給本單位）。該單位的決定把這些寫成 `-`、說明以 `→ consts_item_use_effect` 開頭。另外 `item_effect.use_effect`（+13）的值域是 `enum item_use_effect`，欄位宣告加上 `/* enum item_use_effect */`（Ghidra 欄位改成同名 enum）由該單位決定；存取函式回傳的指標指向每筆的起點，程式碼的 +0xD 就是 struct 的 +13（0x4E56C；0x20CBD）。
- **rest_spell_spelleff**：本單位認領了它的 15 筆候選（fd2_apply_use_effect_dispatch 的效果代碼比較）：I:00020cc8:1、I:00020ceb:1、I:00020cf6:1、I:00020d3f:1、I:00020db3:1、I:00020e51:1、I:00020e6f:1、I:00020e94:1、I:00020eb2:1、I:00020ed0:1、I:00020eed:1、I:00020f5f:1、I:00020ff6:1、I:00021015:1、I:0002102a:1。該單位的決定把這些寫成 `-`、說明以 `→ consts_item_use_effect` 開頭。
- **rest_gfx_rndmenu**：本單位認領了 I:0002ddca:1（值 5）、I:0002ddfb:1（值 0xB）（fd2_render_shop_item_grid），該單位同樣寫成 `-`。
- **rest_ui_menu_status**：本單位認領了 I:0001bd1e:1、I:0001bdb1:1（值 0x17，fd2_item_command_menu_dispatch），該單位同樣寫成 `-`。
- **第 36 張（逐函式改寫）**：
  - src/spell/spelleff.c fd2_apply_use_effect_dispatch 的 `fd2_cast_status_inflict_spell(caster_idx, 0x16, ...)`：原版在 0x21024 推入的是比較過的 EAX（效果代碼本身，值 0x16），不是立即數；改寫該函式時依 asm 決定這個參數的寫法。
  - 「重大翻案」列出的註解：src/battle/btl_aisc.c fd2_score_item_candidate 標頭的「offensive-item scorer」「HP-damage item」「spell-wrapper item」，src/ui_menu/status.c fd2_item_command_menu_dispatch 標頭的「is_spell」「spellbook」，src/table/btltab3.c 道具表註解的「use_effect (offensive flag)」，src/gfx/rndstat.c 與 src/gfx/rndmenu.c 兩個清單繪製函式標頭中的 `item[0xD]==5`／`0xB`，改用效果代碼的常數名。
  - src/spell/spelleff.c 分派函式的區域變數 `effect_code`、`effect_param` 與標頭的「effect_code」沿用即可；標頭的「item/spell USE effects」應改成只有道具（兩個呼叫者 0x1BE45、src/battle/btl_ai.c 的 AI 用道具都傳入道具欄位置）。
- **第 39 張（知識庫翻新）**：assets/tables/item_effect.md 的 `use_effect` 只寫「使用效果碼」，沒有列出 20 個代碼的意義；依本紀錄的表補上，並依「重大翻案」核對知識庫中把 0x05／0x0D 寫成傷害、把 0x17 寫成法術書的說法（0x20CC3-0x2102D、0x158A7-0x15946）。

## 套用

只新增列舉並把字面值換成常數名，FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；已移動或同一行已被其他單位改過時，以「函式名加原文」定位，只換本紀錄指明的那個字面值，同一行的其他字面值不動。

### 1. src/include/table.h

在 `ASSERT_SIZE(item_effect, 23);`（第 53 行）之後、`spell_effect` 的區塊註解之前插入（前後各空一行）：

```c
/* Item use-effect codes: the values of item_effect.use_effect, dispatched by
 * fd2_apply_use_effect_dispatch. "param" is the use parameter of the same
 * entry (use_param_lo / use_param_hi as one word). 0 means the item cannot be
 * used; 1-4 are not used by any item. */
enum item_use_effect {
    USE_EFFECT_HEAL_HP            = 0x05, /* heal param HP, then remove the item */
    USE_EFFECT_CURE_POISON        = 0x06, /* clear the poison status, then remove the item */
    USE_EFFECT_CURE_PARALYSIS     = 0x07, /* clear the paralysis status, then remove the item */
    USE_EFFECT_RAISE_AP           = 0x08, /* runtime_char.base_ap += param, then remove the item */
    USE_EFFECT_RAISE_DP           = 0x09, /* runtime_char.base_dp += param, then remove the item */
    USE_EFFECT_RAISE_DX           = 0x0A, /* runtime_char.base_dx += param, then remove the item */
    USE_EFFECT_RESTORE_MP         = 0x0B, /* restore param MP, then remove the item */
    USE_EFFECT_DX_UP              = 0x0C, /* DX boost (STATUS_DX_UP): hit and evade += STATUS_DX_UP_BONUS */
    USE_EFFECT_HEAL_HP_KEEP_ITEM  = 0x0D, /* heal param HP; the item stays */
    USE_EFFECT_PARALYZE           = 0x0E, /* inflict paralysis */
    USE_EFFECT_DP_UP              = 0x0F, /* DP boost (STATUS_DP_UP) */
    USE_EFFECT_AP_UP              = 0x10, /* AP boost (STATUS_AP_UP) */
    USE_EFFECT_RAISE_HP_MAX       = 0x11, /* runtime_char.hp_max += param, then remove the item */
    USE_EFFECT_RAISE_MP_MAX       = 0x12, /* runtime_char.mp_max += param, then remove the item */
    USE_EFFECT_RAISE_MOVE_RANGE   = 0x13, /* runtime_char.move_range += param, then remove the item */
    USE_EFFECT_SPELL_DAMAGE       = 0x14, /* magic damage of spell id param; the targets blink in the spell's tint (fd2_animate_spell_overlay_blink) */
    USE_EFFECT_FLASH_SPELL_DAMAGE = 0x15, /* same damage as USE_EFFECT_SPELL_DAMAGE, with the two-frame flash animation instead (fd2_animate_spell_full_screen_flash) */
    USE_EFFECT_SILENCE            = 0x16, /* inflict silence */
    USE_EFFECT_TELEPORT           = 0x17, /* teleport a unit */
    USE_EFFECT_BEAM_SPELL_DAMAGE  = 0x18  /* same as USE_EFFECT_SPELL_DAMAGE when used; the enemy AI scores it by param itself instead of the spell's damage */
};
```

`item_effect` struct 本身不改（`use_effect` 的 enum 註明交給 item_effect 單位）。

### 2. src/spell/spelleff.c，fd2_apply_use_effect_dispatch

每行只把與 `effect_code` 比較的字面值換成常數名：

- 第 34 行：`if (effect_code == 0x05 || effect_code == 0x0D) {` → `if (effect_code == USE_EFFECT_HEAL_HP || effect_code == USE_EFFECT_HEAL_HP_KEEP_ITEM) {`
- 第 37 行：`if (effect_code == 0x05) goto consume_item;` → `if (effect_code == USE_EFFECT_HEAL_HP) goto consume_item;`
- 第 38 行：`effect_code == 0x06` → `effect_code == USE_EFFECT_CURE_POISON`
- 第 46 行：`effect_code == 0x07` → `effect_code == USE_EFFECT_CURE_PARALYSIS`
- 第 53 行：`effect_code == 0x08` → `effect_code == USE_EFFECT_RAISE_AP`
- 第 57 行：`effect_code == 0x09` → `effect_code == USE_EFFECT_RAISE_DP`
- 第 61 行：`effect_code == 0x0A` → `effect_code == USE_EFFECT_RAISE_DX`
- 第 65 行：`effect_code == 0x0B` → `effect_code == USE_EFFECT_RESTORE_MP`
- 第 88 行：`effect_code == 0x0C` → `effect_code == USE_EFFECT_DX_UP`
- 第 91 行：`effect_code == 0x0E` → `effect_code == USE_EFFECT_PARALYZE`
- 第 94 行：`effect_code == 0x0F` → `effect_code == USE_EFFECT_DP_UP`
- 第 97 行：`effect_code == 0x10` → `effect_code == USE_EFFECT_AP_UP`
- 第 100 行：`effect_code == 0x11` → `effect_code == USE_EFFECT_RAISE_HP_MAX`
- 第 104 行：`effect_code == 0x12` → `effect_code == USE_EFFECT_RAISE_MP_MAX`
- 第 108 行：`effect_code == 0x13` → `effect_code == USE_EFFECT_RAISE_MOVE_RANGE`
- 第 120 行：`effect_code == 0x14 || effect_code == 0x18` → `effect_code == USE_EFFECT_SPELL_DAMAGE || effect_code == USE_EFFECT_BEAM_SPELL_DAMAGE`
- 第 140 行：`effect_code == 0x15` → `effect_code == USE_EFFECT_FLASH_SPELL_DAMAGE`
- 第 143 行：`effect_code == 0x16` → `effect_code == USE_EFFECT_SILENCE`
- 第 146 行：`effect_code == 0x17` → `effect_code == USE_EFFECT_TELEPORT`
- 不改：各個呼叫的引數（動畫編號 0x11、0x12、0x13、0x0D，`fd2_cast_status_cure_spell`／`fd2_cast_status_inflict_spell` 的第 2 個引數 0x14、0x15、0x1B、0x16，`fd2_show_damage_number` 的 0x69、0x5E），`item_entry + 0xE`、`item_entry[0xD]`，以及標頭與函式內的註解。

### 3. src/battle/btl_aisc.c，fd2_score_item_candidate

- 第 163 行：`if (effect_code == 5 || effect_code == 0xD) {` → `if (effect_code == USE_EFFECT_HEAL_HP || effect_code == USE_EFFECT_HEAL_HP_KEEP_ITEM) {`
- 第 182–183 行：`effect_code == 0x14 || effect_code == 0x15 ||` 與下一行的 `effect_code == 0x18) {` → `effect_code == USE_EFFECT_SPELL_DAMAGE || effect_code == USE_EFFECT_FLASH_SPELL_DAMAGE ||` 與 `effect_code == USE_EFFECT_BEAM_SPELL_DAMAGE) {`
- 第 185 行：`if (effect_code != 0x18) {` → `if (effect_code != USE_EFFECT_BEAM_SPELL_DAMAGE) {`
- 不改：計分的 8、3、0x12，`pItem + 0xE`、`pItem[0xD]`，以及標頭註解。

### 4. src/gfx/rndstat.c，fd2_render_inventory_item_grid

- 第 519 行：`item[0xd] == 0x05` → `item[0xd] == USE_EFFECT_HEAL_HP`
- 第 526 行：`item[0xd] == 0x0b` → `item[0xd] == USE_EFFECT_RESTORE_MP`
- 不改：同一行的 `item_type == 0x20`，以及圖示編號。

### 5. src/gfx/rndmenu.c，fd2_render_shop_item_grid

- 第 323 行：`item_entry[0xd] == 0x05` → `item_entry[0xd] == USE_EFFECT_HEAL_HP`
- 第 329 行：`item_entry[0xd] == 0x0b` → `item_entry[0xd] == USE_EFFECT_RESTORE_MP`
- 不改：同一行的 `kind == 0x20`、`*item_entry == 0x20`。

### 6. src/ui_menu/status.c，fd2_item_command_menu_dispatch

- 第 725 行：`(uint32)(item_entry[0xd] == 0x17),` → `(uint32)(item_entry[0xd] == USE_EFFECT_TELEPORT),`
- 第 737 行：`if (item_entry[0xd] == 0x17) {` → `if (item_entry[0xd] == USE_EFFECT_TELEPORT) {`
- 不改：同函式的其他字面值與標頭註解。

### 7. 其他

- 五個 .c 檔都 include `fd2.h`，由它帶入 `table.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 不改的地方：各檔註解中的效果代碼數字（交給第 36 張）；`pItem[0xD] == 0`／`item_entry[0xd] == 0`（src/battle/btl_aisc.c 第 377 行、src/ui_menu/status.c 第 916 行）這類與 0 的比較；其他函式中同值而無關的字面值。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `item_use_effect`（`/fd2/table`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0x8 | 1 | USE_EFFECT_RAISE_AP | 00020cbd-00020cc0, 00020d52-00020d72, 000210d0-000210d8 | 效果代碼 8：把使用參數加進目標的 base_ap（+0x37），用完移除道具 |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0x9 | 1 | USE_EFFECT_RAISE_DP | 00020d7f-00020d97, 00020d6a-00020d72 | 效果代碼 9：把使用參數加進目標的 base_dp（+0x39），用完移除道具 |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0xa | 1 | USE_EFFECT_RAISE_DX | 00020d99-00020db1, 00020d6a-00020d72 | 效果代碼 0xA：把使用參數加進目標的 base_dx（+0x3E），用完移除道具 |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0x13 | 1 | USE_EFFECT_RAISE_MOVE_RANGE | 00020f0a-00020f57 | 效果代碼 0x13：把使用參數加進目標的 move_range（+0x3B），前後保存並寫回 +0x3C，用完移除道具 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000158a7:1 | USE_EFFECT_HEAL_HP | 不在候選中：AI 計分函式把代碼 5 與 0xD 當同一類，依目標 HP 比例計分（0x158A3-0x158AF、0x15905-0x15927） |
| I:000158ac:1 | USE_EFFECT_HEAL_HP_KEEP_ITEM | 不在候選中：同上，代碼 0xD（0x158AC-0x158AF） |
| I:00015929:1 | USE_EFFECT_SPELL_DAMAGE | 不在候選中：AI 計分函式的法術傷害類代碼 0x14（0x15929-0x1592C、0x15938-0x15946） |
| I:0001592e:1 | USE_EFFECT_FLASH_SPELL_DAMAGE | 不在候選中：同上，代碼 0x15（0x1592E-0x15931） |
| I:00015933:1 | USE_EFFECT_BEAM_SPELL_DAMAGE | 不在候選中（base_work_area_geometry 退回給本單位）：同上，代碼 0x18（0x15933-0x15936） |
| I:00015941:1 | USE_EFFECT_BEAM_SPELL_DAMAGE | 不在候選中（base_work_area_geometry 退回給本單位）：代碼是 0x18 時門檻保留使用參數本身，否則換成法術表的 damage（0x15941-0x15946） |
| I:00018628:1 | USE_EFFECT_HEAL_HP | 不在候選中：道具欄清單，類別 0x20 且代碼 5 時畫圖示 0x42 與使用參數（0x18622-0x1864B） |
| I:00018659:1 | USE_EFFECT_RESTORE_MP | 不在候選中：道具欄清單，類別 0x20 且代碼 0xB 時畫圖示 0x43 與使用參數（0x1864D-0x186AA） |
| I:0001bd1e:1 | USE_EFFECT_TELEPORT | 不在候選中：道具指令選單，代碼等於 0x17 的結果是 fd2_compute_aoe_targets 的第 5 個參數（0x1BD1A-0x1BD43） |
| I:0001bdb1:1 | USE_EFFECT_TELEPORT | 不在候選中：道具指令選單，代碼等於 0x17 時檢查使用者並再選一格（0x1BDAD-0x1BDFA） |
| I:00020cc3:1 | USE_EFFECT_HEAL_HP | 不在候選中：分派函式，代碼 5 與 0xD 共用回復 HP 的呼叫（0x20CC3-0x20CE0） |
| I:00020cc8:1 | USE_EFFECT_HEAL_HP_KEEP_ITEM | 不在候選中：分派函式，代碼 0xD（0x20CC8-0x20CCB） |
| I:00020ceb:1 | USE_EFFECT_HEAL_HP | 不在候選中：分派函式，回復之後只有代碼 5 移除道具（0x20CE8-0x20CF4、0x20D24-0x20D32） |
| I:00020cf6:1 | USE_EFFECT_CURE_POISON | 不在候選中：分派函式，代碼 6（0x20CF6-0x20D0E） |
| I:00020d3f:1 | USE_EFFECT_CURE_PARALYSIS | 不在候選中：分派函式，代碼 7（0x20D3F-0x20D50） |
| I:00020db3:1 | USE_EFFECT_RESTORE_MP | 不在候選中：分派函式，代碼 0xB（0x20DB3-0x20E4C） |
| I:00020e51:1 | USE_EFFECT_DX_UP | 不在候選中：分派函式，代碼 0xC（0x20E51-0x20E65；callee 0x22A22-0x22A2E、0x22A44、0x22A47、0x22A4C） |
| I:00020e6f:1 | USE_EFFECT_PARALYZE | 不在候選中：分派函式，代碼 0xE（0x20E6F-0x20E87） |
| I:00020e94:1 | USE_EFFECT_DP_UP | 不在候選中：分派函式，代碼 0xF（0x20E94-0x20EA8；callee 0x22915、0x2294B） |
| I:00020eb2:1 | USE_EFFECT_AP_UP | 不在候選中：分派函式，代碼 0x10（0x20EB2-0x20EC6；callee 0x227D0、0x22806） |
| I:00020ed0:1 | USE_EFFECT_RAISE_HP_MAX | 不在候選中：分派函式，代碼 0x11，欄位位移 0x42（0x20ED0-0x20EE8） |
| I:00020eed:1 | USE_EFFECT_RAISE_MP_MAX | 不在候選中：分派函式，代碼 0x12，欄位位移 0x46（0x20EED-0x20F05） |
| I:00020f5f:1 | USE_EFFECT_SPELL_DAMAGE | 不在候選中：分派函式，代碼 0x14（0x20F5F-0x20FF4） |
| I:00020f64:1 | USE_EFFECT_BEAM_SPELL_DAMAGE | 不在候選中（base_work_area_geometry 退回給本單位）：分派函式，代碼 0x18 與 0x14 共用整段（0x20F64-0x20F6D） |
| I:00020ff6:1 | USE_EFFECT_FLASH_SPELL_DAMAGE | 不在候選中：分派函式，代碼 0x15，與 0x14 同樣的法術傷害、第二段動畫是 0x1CAC7 的兩張畫面交替閃爍（0x20FF6-0x2100B；callee 0x2114C、0x21176；0x1CB11-0x1CB7D） |
| I:00021015:1 | USE_EFFECT_SILENCE | 不在候選中：分派函式，代碼 0x16（0x21015-0x21025） |
| I:0002102a:1 | USE_EFFECT_TELEPORT | 不在候選中：分派函式，代碼 0x17（0x2102A-0x2103E） |
| I:0002ddca:1 | USE_EFFECT_HEAL_HP | 不在候選中：商店清單，類別 0x20 且代碼 5 時畫圖示 0x42 與使用參數（0x2DDC4-0x2DDED） |
| I:0002ddfb:1 | USE_EFFECT_RESTORE_MP | 不在候選中：商店清單，類別 0x20 且代碼 0xB 時畫圖示 0x43 與使用參數（0x2DDEF-0x2DE56） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000158a7:1 | USE_EFFECT_HEAL_HP | 不在候選中：AI 計分函式把代碼 5 與 0xD 當同一類，依目標 HP 比例計分（0x158A3-0x158AF、0x15905-0x15927） |
| I:000158ac:1 | USE_EFFECT_HEAL_HP_KEEP_ITEM | 不在候選中：同上，代碼 0xD（0x158AC-0x158AF） |
| I:00015929:1 | USE_EFFECT_SPELL_DAMAGE | 不在候選中：AI 計分函式的法術傷害類代碼 0x14（0x15929-0x1592C、0x15938-0x15946） |
| I:0001592e:1 | USE_EFFECT_FLASH_SPELL_DAMAGE | 不在候選中：同上，代碼 0x15（0x1592E-0x15931） |
| I:00015933:1 | USE_EFFECT_BEAM_SPELL_DAMAGE | 不在候選中（base_work_area_geometry 退回給本單位）：同上，代碼 0x18（0x15933-0x15936） |
| I:00015941:1 | USE_EFFECT_BEAM_SPELL_DAMAGE | 不在候選中（base_work_area_geometry 退回給本單位）：代碼是 0x18 時門檻保留使用參數本身，否則換成法術表的 damage（0x15941-0x15946） |
| I:00018628:1 | USE_EFFECT_HEAL_HP | 不在候選中：道具欄清單，類別 0x20 且代碼 5 時畫圖示 0x42 與使用參數（0x18622-0x1864B） |
| I:00018659:1 | USE_EFFECT_RESTORE_MP | 不在候選中：道具欄清單，類別 0x20 且代碼 0xB 時畫圖示 0x43 與使用參數（0x1864D-0x186AA） |
| I:0001bd1e:1 | USE_EFFECT_TELEPORT | 不在候選中：道具指令選單，代碼等於 0x17 的結果是 fd2_compute_aoe_targets 的第 5 個參數（0x1BD1A-0x1BD43） |
| I:0001bdb1:1 | USE_EFFECT_TELEPORT | 不在候選中：道具指令選單，代碼等於 0x17 時檢查使用者並再選一格（0x1BDAD-0x1BDFA） |
| I:00020cc3:1 | USE_EFFECT_HEAL_HP | 不在候選中：分派函式，代碼 5 與 0xD 共用回復 HP 的呼叫（0x20CC3-0x20CE0） |
| I:00020cc8:1 | USE_EFFECT_HEAL_HP_KEEP_ITEM | 不在候選中：分派函式，代碼 0xD（0x20CC8-0x20CCB） |
| I:00020ceb:1 | USE_EFFECT_HEAL_HP | 不在候選中：分派函式，回復之後只有代碼 5 移除道具（0x20CE8-0x20CF4、0x20D24-0x20D32） |
| I:00020cf6:1 | USE_EFFECT_CURE_POISON | 不在候選中：分派函式，代碼 6（0x20CF6-0x20D0E） |
| I:00020d3f:1 | USE_EFFECT_CURE_PARALYSIS | 不在候選中：分派函式，代碼 7（0x20D3F-0x20D50） |
| I:00020d52:1 | USE_EFFECT_RAISE_AP | 效果代碼 8：把使用參數加進目標的 base_ap（+0x37），用完移除道具 |
| I:00020d7f:1 | USE_EFFECT_RAISE_DP | 效果代碼 9：把使用參數加進目標的 base_dp（+0x39），用完移除道具 |
| I:00020d99:1 | USE_EFFECT_RAISE_DX | 效果代碼 0xA：把使用參數加進目標的 base_dx（+0x3E），用完移除道具 |
| I:00020db3:1 | USE_EFFECT_RESTORE_MP | 不在候選中：分派函式，代碼 0xB（0x20DB3-0x20E4C） |
| I:00020e51:1 | USE_EFFECT_DX_UP | 不在候選中：分派函式，代碼 0xC（0x20E51-0x20E65；callee 0x22A22-0x22A2E、0x22A44、0x22A47、0x22A4C） |
| I:00020e6f:1 | USE_EFFECT_PARALYZE | 不在候選中：分派函式，代碼 0xE（0x20E6F-0x20E87） |
| I:00020e94:1 | USE_EFFECT_DP_UP | 不在候選中：分派函式，代碼 0xF（0x20E94-0x20EA8；callee 0x22915、0x2294B） |
| I:00020eb2:1 | USE_EFFECT_AP_UP | 不在候選中：分派函式，代碼 0x10（0x20EB2-0x20EC6；callee 0x227D0、0x22806） |
| I:00020ed0:1 | USE_EFFECT_RAISE_HP_MAX | 不在候選中：分派函式，代碼 0x11，欄位位移 0x42（0x20ED0-0x20EE8） |
| I:00020eed:1 | USE_EFFECT_RAISE_MP_MAX | 不在候選中：分派函式，代碼 0x12，欄位位移 0x46（0x20EED-0x20F05） |
| I:00020f0a:1 | USE_EFFECT_RAISE_MOVE_RANGE | 效果代碼 0x13：把使用參數加進目標的 move_range（+0x3B），前後保存並寫回 +0x3C，用完移除道具 |
| I:00020f5f:1 | USE_EFFECT_SPELL_DAMAGE | 不在候選中：分派函式，代碼 0x14（0x20F5F-0x20FF4） |
| I:00020f64:1 | USE_EFFECT_BEAM_SPELL_DAMAGE | 不在候選中（base_work_area_geometry 退回給本單位）：分派函式，代碼 0x18 與 0x14 共用整段（0x20F64-0x20F6D） |
| I:00020ff6:1 | USE_EFFECT_FLASH_SPELL_DAMAGE | 不在候選中：分派函式，代碼 0x15，與 0x14 同樣的法術傷害、第二段動畫是 0x1CAC7 的兩張畫面交替閃爍（0x20FF6-0x2100B；callee 0x2114C、0x21176；0x1CB11-0x1CB7D） |
| I:00021015:1 | USE_EFFECT_SILENCE | 不在候選中：分派函式，代碼 0x16（0x21015-0x21025） |
| I:0002102a:1 | USE_EFFECT_TELEPORT | 不在候選中：分派函式，代碼 0x17（0x2102A-0x2103E） |
| I:0002ddca:1 | USE_EFFECT_HEAL_HP | 不在候選中：商店清單，類別 0x20 且代碼 5 時畫圖示 0x42 與使用參數（0x2DDC4-0x2DDED） |
| I:0002ddfb:1 | USE_EFFECT_RESTORE_MP | 不在候選中：商店清單，類別 0x20 且代碼 0xB 時畫圖示 0x43 與使用參數（0x2DDEF-0x2DE56） |
