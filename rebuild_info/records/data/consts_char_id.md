# consts_char_id
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

角色編號是 `runtime_char` 的 +0x07 `form_id` 與 +0x08 `char_id` 共用的一個編號空間（兩欄出場時寫同值：0x11343／0x11346；轉職只改 +0x07，見 rebuild_info/records/data/runtime_char.md）。本單位把這個空間的值寫成兩個列舉，放在 `src/include/common.h`（`runtime_char` 所在的共用 header，戰鬥、選單、劇情、過場多個子系統都比較這些值），Ghidra category `/fd2/common`。

### enum char_id：編號本身

| 範圍 | 內容 | 常數名 |
| --- | --- | --- |
| 0x00–0x1F | 32 個角色 | `CHAR_` + assets/proper_nouns.md「角色」的識別字，32 個全部列出 |
| 0x20–0x43 | 轉職後的形態（只會出現在 `form_id`） | `CHAR_<角色識別字>_<職業識別字>`，只列程式碼以字面值使用的 4 個 |
| 0x44–0x87 | 68 個敵我軍單位 | `UNIT_` + assets/proper_nouns.md「敵我軍單位」的識別字，68 個全部列出 |

- 角色與單位兩段全部列出：名稱是對照表的封閉事實（FDTXT.DAT 名稱頁），不需要逐個判斷；其他單位之後退回的同類常數可以直接取用，不必再改 header。
- 轉職形態的命名依據：轉職候選函式對基本形態 b（b < 0x12，0x317EB）給出 b + 0x20（0x31800-0x31808），持有轉職道具時改成 b + 0x32（0x31823-0x31827），悠妮（b = 9）持有道具 0x5A 時固定 0x34（0x31829-0x31846）；轉職時以新形態查 0x615FE 起每個形態 2 byte 的表（0x4E48D-0x4E49E：(形態 − 0x20) × 2 + 0x615FE），第 1 個 byte 寫進 +0x20 `job_id`（0x31569-0x31573），形態本身寫進 +0x07（0x31576-0x3157A）。該表的內容（read_memory 0x615FE）：形態 0x22 的職業是 9（劍聖）、0x34 是 0x15（召喚師）、0x36 與 0x37 是 0x13（龍騎士）。所以：
  - 0x22 = 鐵諾（2）+ 0x20，職業劍聖 → `CHAR_TINO_SWORD_MASTER`。
  - 0x34 = 悠妮持有道具 0x5A 的轉職目標，職業召喚師 → `CHAR_YUNI_SUMMONER`。
  - 0x36 = 亞雷斯（4）+ 0x32，職業龍騎士 → `CHAR_ARES_DRAGON_KNIGHT`。
  - 0x37 = 洛娜（5）+ 0x32，職業龍騎士 → `CHAR_LORNA_DRAGON_KNIGHT`。
  - 0x34 與 0x37 不在本單位的候選中（I:00031846:1 屬 rest_ui_menu_promote、I:00028c35:1 屬 rest_anim_anicine），先定名讓那兩個單位沿用，見「交出的事項」。其餘轉職形態程式碼沒有以字面值使用，不列；形態位移 0x20／0x32 與基本形態上限 0x12 屬 consts_promotion。
- `runtime_char.form_id` 與 `runtime_char.char_id`（都是 uint8）加上 `/* enum char_id */`。`runtime_char.ai_param1` 不加：它在 AI 類別 3、9 是角色編號，在類別 4、7、10 是目的格 x（見 runtime_char.md）。以 uint32 傳角色編號的函式參數（`fd2_check_party_has_char_id`、`fd2_find_template_char_by_id`、`fd2_init_runtime_char_from_base_growth` 等）也不加：Ghidra 的一個 enum 只有一種大小，`char_id` 依欄位是 1 byte，4 byte 的參數無法對應（與 consts_bgm_track.md 對 1 byte 全域的處理相同）。callee 只以 byte 讀取、因此宣告成 uint8 的參數加上 `/* enum char_id */`：`fd2_pin_required_char_to_party_slot1` 的 char_id（0x321D7 `MOV CL,byte ptr [ESP+0x14]`）與 `fd2_require_char_id_in_active_party` 的 `uint8 /* enum char_id */ req_char_id`（0x31DF4、0x31E15 `MOVZX EAX,byte ptr [ESP+0x10]`）。

### enum char_id_range：編號空間的分界

分界值另放一個列舉，不與 `char_id` 的成員同值並列（Ghidra 的 enum 中同值的兩個名稱只會顯示其中一個）。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `UNIT_ID_BASE` | 0x44 | 第一個單位編號。`form_id` 有號小於它的是角色或轉職形態；從它起是單位，減去它就是 `enemy_data` 表的索引（0x1C8A3-0x1C8AA 的 CMP／JL、0x1C8B0-0x1C8B4 的 SUB 後傳給 0x4E4FF） |
| `UNIT_ALLY_END` | 0x4B | 被回復 HP／MP 的對象 `form_id` 有號小於它時，才把經驗值累加到 0x53EC8（0x1C9B1-0x1C9B8、0x1CA66-0x1CA6D 的 CMP／JGE）。名稱的依據是對照表：0x44–0x4A 七個單位只以友軍出場（或沒出場），0x4B 的名稱頁空白，0x4C 起才是敵軍；「原作者以它區分友軍與敵軍單位」是推論，asm 只有這個比較 |

### 各常數在候選紀錄中的用途（全部讀過 asm）

| 常數 | 值 | 用途與位址 |
| --- | --- | --- |
| `CHAR_SOL` | 0x00 | 第 15 章事件把角色槽 0x40～0x49 的 +0x35 `ai_param1` 寫成 0（0x34ED9），接著把同一批設成 AI 類別 3（0x34EE4-0x34EEA）；類別 3 把 +0x35 當角色編號傳給 0x12C60（0x13B66、0x13B7D-0x13B81），所以這個 0 是要追的角色索爾，不是清零 |
| `CHAR_LAITEN` | 0x06 | 第 9 章事件把角色槽 0xB（基底 + 0x370）的 +0x07 與 +0x08 都寫成 6（0x34ADA、0x34ADE），把敵方的萊汀改成我方角色萊汀 |
| `CHAR_LANCELOT` | 0x07 | 轉職候選排除 `form_id` 7（0x317F0-0x317F3） |
| `CHAR_YUNI` | 0x09 | 轉職候選對 `form_id` 9 另查道具 0x5A（0x31829-0x3182E）；第 29 章事件只有 `char_id` 9 踩到才啟動終局（0x35CB2-0x35CB9） |
| `CHAR_MITTI` | 0x12 | 傳給 0x33499（與名冊每筆 +0x08 比較：0x334C5-0x334CC）：0x20881、0x23B91；傳給 0x24BDE（同樣比較 +0x08：0x24C0A-0x24C11）：0x24836；移動後仍可用法術的三個形態之一（0x18A5F-0x18A66） |
| `CHAR_RODMAN` | 0x13 | 移動後仍可用法術的三個形態之二（0x18A68-0x18A6B） |
| `CHAR_TINO_SWORD_MASTER` | 0x22 | 移動後仍可用法術的三個形態之三（0x18A6D-0x18A72）。推論：三者是有劍技的形態（對照表的音速刃、淒煌斬、熾炎刀分別註明屬蜜蒂、羅德曼、鐵諾），asm 只有三個相等比較 |
| `CHAR_SYLPHA` | 0x18 | 道具資料 +0xD 是 0x17 的道具（0x1BDAD-0x1BDB4）只有 `char_id` 是 0x18 且 +0x46 MP 上限不小於 0x14 才能用，否則取消（0x1BDCC-0x1BDDE）；第 21 章結尾以 0x18 呼叫 0x112A5 建立名冊紀錄（0x24310-0x24312，callee 把參數寫進 +0x07 與 +0x08：0x1133F-0x11346）；第 22、23 章出戰名單的必要角色（0x31CA9、0x31D1B，callee 與 +0x08 比較：0x31DEF-0x31DF9、0x32204-0x3220C） |
| `CHAR_SAINT_KOLAS` | 0x1A | 戰鬥過場中攻擊方 `form_id` 是 0x1A 時 TAI.DAT 資源編號改成 3（0x28C27-0x28C3C；[ESP+0xC] 是攻擊方的 `form_id`，見第 1 階段紀錄 S:00028c27:R） |
| `CHAR_ARES_DRAGON_KNIGHT` | 0x36 | 同上的另一個攻擊方形態（0x28C2E-0x28C33） |
| `CHAR_DAKSE` | 0x1C | 不適用「職業 0x13 或種族 4／5」的特例：免疫判定回 0（0x1F1A3-0x1F1AA）、戰鬥過場的背景選擇（0x28B90-0x28B97、0x28BF1-0x28BF8）；移動消耗改用別的職業列（0x188F9-0x18902 用 0x10、0x116BA-0x116C4 用 1）；經驗值計算中不論職業都加等級 0x1E（0x2A235-0x2A23E，比較的是 +0x08） |
| `CHAR_GAIA`、`CHAR_WARD` | 0x1E、0x1F | 等級上限 0x63 的兩個形態（0x1E2C2 讀 +0x07，0x1E2E0-0x1E2EA、0x1E3F3-0x1E403）；第 26 章結尾把 `form_id` 0x1F 的角色移到 (0x10, 6)（0x24EE0-0x24EEC） |
| `UNIT_SWAMP_MONSTER` | 0x79 | `form_id` 是 0x79 的單位不能當游標平移的目標（0x1160D-0x11615）、不能選取與查看（0x118F8-0x118FF、0x119FC-0x11A03）、地形資訊面板不顯示（0x1AE2A-0x1AE31）、不計入人數（0x1B62B-0x1B632）、戰場總覽不畫（0x2023D-0x20244） |
| `UNIT_SKY_FIEND` | 0x7E | 第 29 章結尾把角色槽 0x14（基底 + 0x640）的 +0x07 與 +0x08 都寫成 0x7E（0x254D4、0x254D8） |

## 型別、長度、邊界與依據

- 值域 0x00–0x87，1 byte 放得下；兩個欄位的讀取都是 MOVZX（例如 0x1C8A3、0x1F1A3、0x1BDCC、0x35CB2），維持 uint8。
- Watcom 9.5a 依值域決定 enum 的大小，但本設計沒有任何宣告成 enum 型別的儲存，版面不受影響。Ghidra 端 `char_id` 依兩個 uint8 欄位的註解建立成 1 byte；`char_id_range` 沒有被任何儲存註明，由腳本取放得下的最小大小。
- 號性：相等比較（JZ／JNZ）與寫入、傳參不受常數號性影響，直接寫常數名。大小比較三處都是有號跳躍（0x1C8AA JL、0x1C9B8 JGE、0x1CA6D JGE），src/ 在這三處寫成 `(int)UNIT_ID_BASE`、`(int)UNIT_ALLY_END`；這個 `(int)` 不影響指令（src_conventions.md「enum 常數在兩種用法要寫成 `(int)常數`」）。
- 0x1C8A7 的原版指令是 `CMP EAX,0x44`／`JL`（即 `form_id >= 0x44` 才計算經驗值），src/battle/battle.c 現在寫 `> 0x43`。兩者行為相同；為了讓 FD2.EXE 逐 byte 不變，本次套用保留 `>`，寫成 `> (int)UNIT_ID_BASE - 1`（編譯期摺成 0x43），改成 `>= (int)UNIT_ID_BASE` 的事交給逐函式改寫（見「交出的事項」）。
- `CHAR_SOL` 的值是 0：`ai_param1 = CHAR_SOL` 產生的指令與寫 0 相同（0x34ED9 `MOV byte ptr [..+0x35],0x0`）。

## 後續事項

- 145：兩個 0x1C 是同一個角色達克塞，都寫成 `CHAR_DAKSE`。fd2_calculate_combat_hit_outcome 在 0x2A235 以 MOVZX 讀攻擊方 +0x08 `char_id`、0x2A239 與 0x1C 比較、0x2A23C 不相等時跳過 0x2A23E 的等級加 0x1E；fd2_check_char_is_flying 在 0x1F1A3 讀 +0x07 `form_id`、0x1F1A7 與 0x1C 比較。兩欄屬同一個編號空間，出場時寫同值（0x1133F-0x11346），只有轉職會讓 +0x07 與 +0x08 不同（0x3157A），而轉職候選只收 `form_id` 小於 0x12 的基本形態（0x317EB-0x317EE），0x1C 不會轉職，所以這個角色的兩欄恆等，比較哪一欄結果相同。I:0002a239:1 不在本單位的候選中（它是 rest_battle_battle 的候選），由本紀錄在「個別決定」認領。

別的單位交給本單位的事項：

- rebuild_info/records/data/base_work_area_geometry.md「交出的事項」：角色編號 0x18 希爾法的 4 筆。0x1BDD0（`char_id` 與 0x18 比較）在候選中，由「決定」的組涵蓋；0x24310（PUSH 0x18 後 CALL 0x112A5）、0x31CA9（PUSH 0x18，經 0x31CC9-0x31CCA 傳給 0x31DBE 當第 2 個參數）、0x31D1B（PUSH 0x18，經 0x31D34 傳給 0x321C8）三筆不在候選中，讀 asm 確認都是角色編號後在「個別決定」認領，寫成 `CHAR_SYLPHA`。
- rebuild_info/records/data/runtime_char.md「交出的事項」：轉職候選中排除的 7（蘭斯洛特，0x317F0）與另查道具的 9（悠妮，0x31829）退給本單位，兩筆都在候選中，寫成 `CHAR_LANCELOT`、`CHAR_YUNI`。

## 重大翻案

- 第 1 階段紀錄把與 +0x07 比較的 0x12、0x13、0x1A、0x1C、0x1E、0x1F、0x22、0x36、0x79 寫成「頭像編號這個 ID 空間中的特定值」，其實它們是角色編號：蜜蒂、羅德曼、聖寇拉斯、達克塞、蓋亞、渥德、轉職成劍聖的鐵諾、轉職成龍騎士的亞雷斯、沼澤怪物（+0x07 與 +0x08 出場時寫同值：0x11343／0x11346；轉職形態的職業查 0x615FE 的表：0x4E48D-0x4E49E、0x31569-0x31573）。
- src/battle/btl_turn.c 註解把 0x79 說成「hidden/quest portrait」，它其實是單位編號 0x79 沼澤怪物：程式只是把這個單位排除在選取、計數、面板與總覽之外（0x1B62B-0x1B632、0x118F8-0x118FF、0x1AE2A-0x1AE31、0x2023D-0x20244）。
- src/battle/btl_turn.c 註解把等級上限 99 的 0x1E／0x1F 說成「hero」，它們是角色蓋亞與渥德，與職業英雄無關（0x1E2C2、0x1E2E0-0x1E2EA）。
- src/battle/battle.c 註解說回復的經驗值「只給 player side（portrait_id < 0x4B）」，asm 沒有檢查隊伍：條件只是被回復對象的 `form_id` 小於 0x4B，所以回復編號 0x44～0x4A 的友軍單位也算（0x1C9B1-0x1C9B8、0x1CA66-0x1CA6D）。

## 交出的事項

- **consts_promotion**：轉職形態的常數名採 `CHAR_<角色識別字>_<職業識別字>`，放在 `enum char_id`；本紀錄已定 0x22、0x34、0x36、0x37 四個。形態→職業的表在 0x615FE（每個形態 2 byte，0x4E48D-0x4E49E 取址，0x31569-0x31573 讀第 1 個 byte 當職業）。形態位移 0x20／0x32（0x31802、0x31825）與基本形態上限 0x12（0x317EB）仍屬 consts_promotion；要為其他形態命名時沿用同一個寫法並加進 `enum char_id`。
- **rest_ui_menu_promote**：I:00031846:1（0x31846 `MOV byte ptr [EDI+EBX],0x34`）與呼叫者 0x3150F 的 `CMP dword ptr [ESP+0x40],0x34` 是形態 0x34，寫 `CHAR_YUNI_SUMMONER`（本紀錄已放進 `enum char_id`），或以「→ consts_char_id」退回。
- **rest_anim_anicine**：I:00028c35:1（0x28C35 `CMP dword ptr [ESP+0x10],0x37`，防守方的 `form_id`）是形態 0x37，寫 `CHAR_LORNA_DRAGON_KNIGHT`（已放進 `enum char_id`），或退回本單位。
- **rest_battle_battle**：I:0002a239:1（0x2A239）已由本紀錄認領為 `CHAR_DAKSE`（第 145 則後續事項），該單位設計時以「→ consts_char_id」退回。同一函式 0x2A216 的 `CMP EAX,0x44`／0x2A219 JL 與 0x2A21B 的 `SUB EAX,0x44` 是 `UNIT_ID_BASE`（與 0x1C8A7／0x1C8B0 相同的寫法），不在本單位的候選中，請沿用或退回。
- **params_battle_btl_init、params_util_misc**：I:00024310:0（params_battle_btl_init 的候選）、I:00031ca9:0 與 I:00031d1b:0（params_util_misc 的候選）已由本紀錄認領為 `CHAR_SYLPHA`，那兩個單位設計時以「→ consts_char_id」退回。
- **其他單位候選中的角色編號**（讀本單位的 asm 時看到、不在本單位候選中；`enum char_id` 已有名稱，請沿用或退回本單位）：fd2_run_recruitment_or_branch_screen 的 0x31C93、0x31D05（PUSH 0x15，`CHAR_JONAH`）、0x31CB6、0x31D28（PUSH 0x9，`CHAR_YUNI`）、0x31CC7、0x31D32（PUSH 0x1D，`CHAR_AZIMEGI`）；fd2_chapter_21_end 的 0x2431A（PUSH 0x17 後 CALL 0x112A5，`CHAR_ROLAND`）。
- **src/ 中同值、尚未讀 asm 的寫法**（推論是同類常數，由擁有該紀錄的單位讀 asm 後決定）：src/battle/battle.c fd2_execute_attack_damage_calculation 的 `pAttacker[8] == 0x1c` 與 `pDefender[7] > 0x43`／`- 0x44`；src/battle/btl_aitg.c 兩處 `pChar[8] == 0x1C`；src/battle/btl_init.c 的 `< 0x44`／`- 0x44`；`fd2_check_party_has_char_id(0x12)` 在 src/field/chinit.c、src/gfx/rndstat.c、src/ui_menu/promote.c 的呼叫；src/field/chevt1.c 的 `ai_param1 = 0x1A`。
- **enemy_data**：`enemy_data` 表的索引 = 角色編號 − `UNIT_ID_BASE`（0x1C8B0-0x1C8B4）；I:0001c8a7:1、I:0001c8b0:1 也是 enemy_data 的候選，已由本紀錄認領。
- **第 36 張（逐函式改寫）**：
  - src/battle/battle.c fd2_apply_damage_and_award_xp 的條件改成與 asm 相同的 `form_id >= (int)UNIT_ID_BASE`（0x1C8A7 `CMP EAX,0x44`、0x1C8AA JL）；本次為了 FD2.EXE 不變寫成 `> (int)UNIT_ID_BASE - 1`。
  - 「重大翻案」列出的三處 src/ 註解（btl_turn.c 的 hidden/quest portrait 與 hero、battle.c 兩個回復函式的 player side），以及各函式標頭註解中把 +0x07 叫 portrait／portrait_id 的說法（battle.c、anicine.c、menu.c、rndstat.c、menufld.c、promote.c、btl_turn.c），改成角色編號與常數名。
  - src/ui_menu/promote.c fd2_build_promotion_candidates_with_targets 與 src/battle/btl_turn.c fd2_process_xp_and_level_up_for_char 的區域變數 `portrait_id`、src/anim/anicine.c 的 `attacker_portrait`／`defender_portrait` 存的是 `form_id`，改名。
- **第 39 張（知識庫翻新）**：program_info/ui_menu.md 的「portrait_id == 0x79」改成單位編號 0x79 沼澤怪物；assets/characters.md「轉職後 growth」一節可註明成長表的索引就是形態編號（0x22 鐵諾劍聖、0x34 悠妮召喚師、0x36 亞雷斯龍騎士、0x37 洛娜龍騎士與 0x615FE 的職業表相符）。

## 套用

只把字面值換成常數名並加註解；FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準，已移動時以「函式名加原文」定位。

### 1. src/include/common.h

在 `enum ai_class { ... };` 之後、`#pragma pack(1)` 之前加入：

```c
/* Character ids: the number space shared by runtime_char.form_id and
 * runtime_char.char_id. 0x00-0x1F are the characters, 0x20-0x43 their promoted
 * forms (form_id only: basic form + 0x20, or + 0x32 with the class-change item),
 * 0x44-0x87 the units built from enemy_data. */
enum char_id {
    CHAR_SOL                     = 0x00, /* 索爾 */
    CHAR_HANNO                   = 0x01, /* 哈諾 */
    CHAR_TINO                    = 0x02, /* 鐵諾 */
    CHAR_HAWAT                   = 0x03, /* 哈瓦特 */
    CHAR_ARES                    = 0x04, /* 亞雷斯 */
    CHAR_LORNA                   = 0x05, /* 洛娜 */
    CHAR_LAITEN                  = 0x06, /* 萊汀 */
    CHAR_LANCELOT                = 0x07, /* 蘭斯洛特 */
    CHAR_CELIA                   = 0x08, /* 希莉亞 */
    CHAR_YUNI                    = 0x09, /* 悠妮 */
    CHAR_MARIN                   = 0x0A, /* 瑪琳 */
    CHAR_SOPHIA                  = 0x0B, /* 索菲亞 */
    CHAR_KELLY                   = 0x0C, /* 凱麗 */
    CHAR_BECKWITH                = 0x0D, /* 貝克威 */
    CHAR_SHAN                    = 0x0E, /* 珊 */
    CHAR_SECOBANLE               = 0x0F, /* 塞可邦勒 */
    CHAR_KAILAS                  = 0x10, /* 凱拉斯 */
    CHAR_MIASTOD                 = 0x11, /* 米亞斯多德 */
    CHAR_MITTI                   = 0x12, /* 蜜蒂 */
    CHAR_RODMAN                  = 0x13, /* 羅德曼 */
    CHAR_SARA                    = 0x14, /* 莎拉 */
    CHAR_JONAH                   = 0x15, /* 約拿 */
    CHAR_KARIS                   = 0x16, /* 卡里斯 */
    CHAR_ROLAND                  = 0x17, /* 羅蘭 */
    CHAR_SYLPHA                  = 0x18, /* 希爾法 */
    CHAR_SHEDO                   = 0x19, /* 謝多 */
    CHAR_SAINT_KOLAS             = 0x1A, /* 聖寇拉斯 */
    CHAR_BANAROSIA               = 0x1B, /* 巴拿羅西亞 */
    CHAR_DAKSE                   = 0x1C, /* 達克塞 */
    CHAR_AZIMEGI                 = 0x1D, /* 亞齊梅吉 */
    CHAR_GAIA                    = 0x1E, /* 蓋亞 */
    CHAR_WARD                    = 0x1F, /* 渥德 */
    /* promoted forms 0x20-0x43: only the ones the code names by literal */
    CHAR_TINO_SWORD_MASTER       = 0x22, /* 鐵諾 promoted to 劍聖 */
    CHAR_YUNI_SUMMONER           = 0x34, /* 悠妮 promoted to 召喚師 */
    CHAR_ARES_DRAGON_KNIGHT      = 0x36, /* 亞雷斯 promoted to 龍騎士 */
    CHAR_LORNA_DRAGON_KNIGHT     = 0x37, /* 洛娜 promoted to 龍騎士 */
    /* units 0x44-0x87 */
    UNIT_SOLDIER_ALLY            = 0x44, /* 士兵 */
    UNIT_CAVALRY_ALLY            = 0x45, /* 騎兵 */
    UNIT_MERCENARY_ALLY          = 0x46, /* 傭兵 */
    UNIT_LEOPARDFOLK_ALLY        = 0x47, /* 豹人 */
    UNIT_ELF_ALLY                = 0x48, /* 精靈 */
    UNIT_DRAGONKIN_ALLY          = 0x49, /* 龍人 */
    UNIT_DEMON_UNUSED            = 0x4A, /* 惡魔 */
    UNIT_UNUSED_4B               = 0x4B, /* blank name page */
    UNIT_SOLDIER                 = 0x4C, /* 士兵 */
    UNIT_ELITE_WARRIOR           = 0x4D, /* 精英戰士 */
    UNIT_ARMORED_WARRIOR         = 0x4E, /* 鎧甲武士 */
    UNIT_MERCENARY               = 0x4F, /* 傭兵 */
    UNIT_DARK_WARRIOR            = 0x50, /* 黑暗戰士 */
    UNIT_BERSERKER               = 0x51, /* 狂戰士 */
    UNIT_CAVALRY                 = 0x52, /* 騎兵 */
    UNIT_ASSAULT_CAVALRY         = 0x53, /* 突擊騎兵 */
    UNIT_HELL_KNIGHT             = 0x54, /* 地獄騎士 */
    UNIT_DARK_KNIGHT             = 0x55, /* 黑暗騎士 */
    UNIT_DRAGON_KNIGHT           = 0x56, /* 龍騎士 */
    UNIT_ARCHER                  = 0x57, /* 弓箭手 */
    UNIT_DARK_ARCHER             = 0x58, /* 黑暗射手 */
    UNIT_SNIPER                  = 0x59, /* 狙擊手 */
    UNIT_MAGICIAN                = 0x5A, /* 魔法師 */
    UNIT_DARK_MAGE               = 0x5B, /* 黑暗法師 */
    UNIT_SORCERER                = 0x5C, /* 巫師 */
    UNIT_CLERIC                  = 0x5D, /* 僧侶 */
    UNIT_DARK_CLERIC             = 0x5E, /* 黑暗僧侶 */
    UNIT_HIGH_PRIEST             = 0x5F, /* 大祭師 */
    UNIT_THIEF                   = 0x60, /* 盜賊 */
    UNIT_THIEF_BOSS              = 0x61, /* 盜賊頭目 */
    UNIT_SHADOW_NINJA            = 0x62, /* 影之忍者 */
    UNIT_DARK_ASSASSIN           = 0x63, /* 黑暗殺手 */
    UNIT_MARTIAL_ARTIST          = 0x64, /* 武術家 */
    UNIT_DARK_GLADIATOR          = 0x65, /* 黑暗鬥士 */
    UNIT_ORC                     = 0x66, /* 獸人 */
    UNIT_ORC_CAPTAIN             = 0x67, /* 獸人隊長 */
    UNIT_FIRE_DRAGON             = 0x68, /* 火龍 */
    UNIT_THUNDER_DRAGON          = 0x69, /* 雷龍 */
    UNIT_DRAGONKIN_WARRIOR       = 0x6A, /* 龍人戰士 */
    UNIT_DRAGONKIN_MAGE          = 0x6B, /* 龍人法師 */
    UNIT_DEVIL                   = 0x6C, /* 魔鬼 */
    UNIT_DEMON                   = 0x6D, /* 惡魔 */
    UNIT_ARCHDEMON               = 0x6E, /* 大惡魔 */
    UNIT_MECH_SOLDIER            = 0x6F, /* 機甲兵 */
    UNIT_MECH_ASSAULT_TROOPER    = 0x70, /* 機甲突擊兵 */
    UNIT_BEAM_TURRET             = 0x71, /* 光束砲座 */
    UNIT_MECH_GUNNER             = 0x72, /* 機甲射手 */
    UNIT_MECH_GUARD              = 0x73, /* 機甲守衛 */
    UNIT_MECH_CAPTAIN            = 0x74, /* 機甲隊長 */
    UNIT_KATNA                   = 0x75, /* 卡特那 */
    UNIT_LAITEN_ENEMY            = 0x76, /* 萊汀 */
    UNIT_SAKA                    = 0x77, /* 薩卡 */
    UNIT_MARL                    = 0x78, /* 瑪爾 */
    UNIT_SWAMP_MONSTER           = 0x79, /* 沼澤怪物 */
    UNIT_EARTH_FIEND             = 0x7A, /* 地魔神 */
    UNIT_WATER_FIEND             = 0x7B, /* 水魔神 */
    UNIT_WIND_FIEND              = 0x7C, /* 風魔神 */
    UNIT_FIRE_FIEND              = 0x7D, /* 火魔神 */
    UNIT_SKY_FIEND               = 0x7E, /* 空魔神 */
    UNIT_DARK_DRAGON             = 0x7F, /* 暗黑龍 */
    UNIT_UNUSED_80               = 0x80, /* blank name page */
    UNIT_UNUSED_81               = 0x81, /* blank name page */
    UNIT_UNUSED_82               = 0x82, /* blank name page */
    UNIT_UNUSED_83               = 0x83, /* blank name page */
    UNIT_UNUSED_84               = 0x84, /* blank name page */
    UNIT_VILLAGER_FEMALE         = 0x85, /* 女村民 */
    UNIT_VILLAGER_MALE           = 0x86, /* 男村民 */
    UNIT_CANAAN_III              = 0x87  /* 卡納恩三世 */
};

/* Boundaries inside the char_id number space. */
enum char_id_range {
    UNIT_ID_BASE  = 0x44,   /* first unit id; enemy_data index = id - UNIT_ID_BASE */
    UNIT_ALLY_END = 0x4B    /* healing a target whose form_id is below this awards EXP */
};
```

`runtime_char` 的兩個欄位行尾加上註明（其餘不動）：

```c
    uint8  form_id;             /* +0x07  char_id of the current form (changes on class change) */ /* enum char_id */
    uint8  char_id;             /* +0x08  character identity (name page = char_id + 1) */ /* enum char_id */
```

### 2. src/battle/battle.c

- fd2_apply_hp_heal_and_award_xp（第 91 行）：`if (rc[target_idx].form_id < 0x4b) {` → `if (rc[target_idx].form_id < (int)UNIT_ALLY_END) {`
- fd2_apply_mp_heal_and_award_xp（第 539 行）：同一行原文，同樣改成 `if (rc[target_idx].form_id < (int)UNIT_ALLY_END) {`
- fd2_apply_damage_and_award_xp（第 152 行）：`if (rc[target_idx].form_id > 0x43) {` → `if (rc[target_idx].form_id > (int)UNIT_ID_BASE - 1) {`
- fd2_apply_damage_and_award_xp（第 154 行）：`rc[target_idx].form_id - 0x44);` → `rc[target_idx].form_id - (int)UNIT_ID_BASE);`
- fd2_check_char_is_flying（第 244 行）：`if (rc->form_id != 0x1C` → `if (rc->form_id != CHAR_DAKSE`
- fd2_calculate_combat_hit_outcome（第 397 行）：`|| pAttacker[8] == 0x1C) {` → `|| pAttacker[8] == CHAR_DAKSE) {`。同函式第 394、395 行的 `0x43`、`0x44` 不動（不是本單位的紀錄）；fd2_execute_attack_damage_calculation（第 966-969 行）不動。

### 3. src/battle/btl_turn.c

- fd2_count_active_chars_for_team_filter（第 816 行）：`pc->form_id != 0x79 &&` → `pc->form_id != UNIT_SWAMP_MONSTER &&`
- fd2_process_xp_and_level_up_for_char（第 923 行）：`if (portrait_id == 0x1E || portrait_id == 0x1F) {` → `if (portrait_id == CHAR_GAIA || portrait_id == CHAR_WARD) {`
- 同函式（第 981 行）：`if (((portrait_id == 0x1E || portrait_id == 0x1F) &&` → `if (((portrait_id == CHAR_GAIA || portrait_id == CHAR_WARD) &&`（同一個條件式後面的 `level == 0x1E` 是等級，不動）

### 4. src/anim/anicine.c（fd2_play_full_combat_cinematic）

- 第 400 行：`(p_spotlight->form_id == 0x1C))) {` → `(p_spotlight->form_id == CHAR_DAKSE))) {`
- 第 424 行：`(p_terrain->form_id != 0x1C)) {` → `(p_terrain->form_id != CHAR_DAKSE)) {`
- 第 440 行：`if (((attacker_portrait == 0x1A) || (attacker_portrait == 0x36)) ||` → `if (((attacker_portrait == CHAR_SAINT_KOLAS) || (attacker_portrait == CHAR_ARES_DRAGON_KNIGHT)) ||`（下一行的 `defender_portrait == 0x37` 不動，屬 rest_anim_anicine）

### 5. src/ui_menu/menu.c

- fd2_game_main_loop（第 225 行）：`.form_id != 0x79)` → `.form_id != UNIT_SWAMP_MONSTER)`
- fd2_game_main_loop（第 273 行）：`.form_id != 0x79)` → `.form_id != UNIT_SWAMP_MONSTER)`
- fd2_player_action_menu_loop（第 361 行）：`else if (pchar->form_id == 0x1c) {` → `else if (pchar->form_id == CHAR_DAKSE) {`
- fd2_player_action_menu_loop（第 419-420 行）：`if ((pchar->form_id != 0x12) && (pchar->form_id != 0x13)` 與 `&& (pchar->form_id != 0x22)) {` → `if ((pchar->form_id != CHAR_MITTI) && (pchar->form_id != CHAR_RODMAN)` 與 `&& (pchar->form_id != CHAR_TINO_SWORD_MASTER)) {`

### 6. src/ui_menu/menufld.c、status.c、promote.c

- menufld.c fd2_open_tactical_overview_zoom（第 528 行）：`rt->form_id != 0x79 &&` → `rt->form_id != UNIT_SWAMP_MONSTER &&`
- status.c fd2_item_command_menu_dispatch（第 739 行）：`if (rc[char_idx].char_id != 0x18` → `if (rc[char_idx].char_id != CHAR_SYLPHA`
- promote.c fd2_build_promotion_candidates_with_targets（第 462 行）：`(uint32)portrait_id < 0x12 && portrait_id != 7) {` → `(uint32)portrait_id < 0x12 && portrait_id != CHAR_LANCELOT) {`（0x12 屬 consts_promotion，不動）
- 同函式（第 470 行）：`if (portrait_id == 9) {` → `if (portrait_id == CHAR_YUNI) {`
- promote.c fd2_run_recruitment_or_branch_screen：兩處 `required_id = 0x18;`（第 907 行，在 `chapter_id == 0x15 || chapter_id == 0x16` 的分支、其後呼叫 fd2_require_char_id_in_active_party；第 939 行，在第二段同樣條件的分支、其後落到 fd2_pin_required_char_to_party_slot1）都改成 `required_id = CHAR_SYLPHA;`。同函式其他 `required_id = ...` 與 `9` 不動。

### 7. src/input/input.c（fd2_wait_for_action_target_input）

- 第 582 行：`(uint32)current_char_idx].form_id != 0x79) {` → `(uint32)current_char_idx].form_id != UNIT_SWAMP_MONSTER) {`
- 第 616 行：`self_idx_in_mode6].form_id == 0x1c) {` → `self_idx_in_mode6].form_id == CHAR_DAKSE) {`

### 8. src/gfx/rndstat.c（fd2_render_terrain_info_hud_panel）

- 第 847 行：`if (rc->form_id == 0x79) {` → `if (rc->form_id == UNIT_SWAMP_MONSTER) {`

### 9. src/field/

- chend1.c fd2_chapter_17_end（第 749 行）：`if (fd2_check_party_has_char_id(0x12) == 0) {` → `if (fd2_check_party_has_char_id(CHAR_MITTI) == 0) {`
- chpost.c fd2_chapter_17_post_action（第 225 行）：同一行原文，同樣把 `0x12` 改成 `CHAR_MITTI`
- chend2.c fd2_chapter_21_end（第 251 行）：`fd2_init_runtime_char_from_base_growth(0x18);` → `fd2_init_runtime_char_from_base_growth(CHAR_SYLPHA);`
- chend2.c fd2_chapter_23_end（第 417 行）：`if (fd2_find_template_char_by_id(0x12) != 0) {` → `if (fd2_find_template_char_by_id(CHAR_MITTI) != 0) {`
- chend2.c fd2_chapter_26_end（第 624 行）：`if (pChar->form_id == 0x1F) {` → `if (pChar->form_id == CHAR_WARD) {`
- chend2.c fd2_chapter_29_end（第 866、867 行）：`.form_id = 0x7E;` → `.form_id = UNIT_SKY_FIEND;`，`.char_id = 0x7E;` → `.char_id = UNIT_SKY_FIEND;`
- chevt1.c fd2_chapter_event_handler_0d__ch15_dialog_with_state（第 594 行）：`data_fd2_battle_runtime_char_array_ptr[i].ai_param1 = 0;` → `data_fd2_battle_runtime_char_array_ptr[i].ai_param1 = CHAR_SOL;`
- chevt1.c fd2_chapter_event_handler_1e__ch9_laiting_defeat（第 1323、1324 行）：`p[0xB].form_id = 6;` → `p[0xB].form_id = CHAR_LAITEN;`，`p[0xB].char_id = 6;` → `p[0xB].char_id = CHAR_LAITEN;`
- chevt2.c fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger（第 1236 行）：`.char_id != 9) {` → `.char_id != CHAR_YUNI) {`

### 10. tests/ 與驗證

沒有任何識別字改名，tests/ 不需修改。建置後以 `tools/data_design/apply.py gate` 判定，預期 `identical`。任何一處改寫後 codegen 不同，套用者把該處恢復原狀並回報受阻，不自行換寫法。

Ghidra：`enum char_id`（1 byte）、`enum char_id_range` 的建立，以及 `runtime_char` +0x07、+0x08 兩個欄位改成 `char_id` 型別，都由 ghidra_apply.py 依 header 套用；沒有手動項目。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.form_id | 0x79 | 5 | UNIT_SWAMP_MONSTER | 00011612, 000118fc, 00011a00, 0001ae2e, 0001b62f | 五筆都是 form_id 與 0x79 的相等比較（JZ），相等就略過該單位 |
| m:b:ptr:f:runtime_char[]+0x7 | 0x1c | 3 | CHAR_DAKSE | 000188fd, 00028b94, 00028bf5 | form_id 與 0x1C 的相等比較：移動消耗列（0x18902）、戰鬥過場背景（0x28B97、0x28BF8） |
| m:f:runtime_char.form_id | 0x1f | 3 | CHAR_WARD | 0001e2e5, 0001e3f9, 00024ee4 | 等級上限 99 的判定兩處與第 26 章結尾的座標改寫，都是 form_id 等於 0x1F |
| m:f:runtime_char.form_id | 0x1c | 2 | CHAR_DAKSE | 000116bf, 0001f1a7 | 移動消耗的職業改成 1（0x116C4）、免疫判定回 0（0x1F1C9） |
| m:f:runtime_char.form_id | 0x1e | 2 | CHAR_GAIA | 0001e2e0, 0001e3f3 | 等級上限 99 的判定兩處 |
| m:f:runtime_char.form_id | 0x44 | 2 | UNIT_ID_BASE | 0001c8a7, 0001c8aa, 0001c8b0, 0001c8b4 | 有號比較處在 src/ 寫 (int)UNIT_ID_BASE；0x1C8B0 是減去它得到 enemy_data 索引 |
| m:f:runtime_char.form_id | 0x4b | 2 | UNIT_ALLY_END | 0001c9b5, 0001c9b8, 0001ca6a, 0001ca6d | 兩處都是有號 JGE，src/ 寫 (int)UNIT_ALLY_END |
| param:fd2_check_party_has_char_id#0 | 0x12 | 2 | CHAR_MITTI | 00020881, 00023b91, 000334c5, 000334ca | callee 與名冊每筆 +0x08 比較 |
| m:b:ptr:f:runtime_char[]+0x7 | 0x12 | 1 | CHAR_MITTI | 00018a5f, 00018a63, 00018a66 | |
| m:b:ptr:f:runtime_char[]+0x7 | 0x13 | 1 | CHAR_RODMAN | 00018a68, 00018a6b | |
| m:b:ptr:f:runtime_char[]+0x7 | 0x22 | 1 | CHAR_TINO_SWORD_MASTER | 00018a6d, 00018a70, 00031802, 0004e493 | 形態 0x22 = 鐵諾 + 0x20，職業表 0x615FE 的第 (0x22 − 0x20) 筆是劍聖 |
| m:b:ptr:f:runtime_char[]+0x7 | 0x79 | 1 | UNIT_SWAMP_MONSTER | 0002023d, 00020241, 00020244 | |
| m:f:runtime_char.ai_param1 | 0x0 | 1 | CHAR_SOL | 00034ed9, 00034ee4, 00013b66, 00013b7d, 00013b81 | 類別 3 把 +0x35 當角色編號，0 是索爾 |
| m:f:runtime_char.char_id | 0x6 | 1 | CHAR_LAITEN | 00034ade | |
| m:f:runtime_char.char_id | 0x9 | 1 | CHAR_YUNI | 00035cb2, 00035cb6, 00035cb9 | |
| m:f:runtime_char.char_id | 0x18 | 1 | CHAR_SYLPHA | 0001bdcc, 0001bdd0, 0001bdd3 | |
| m:f:runtime_char.char_id | 0x7e | 1 | UNIT_SKY_FIEND | 000254d8 | |
| m:f:runtime_char.form_id | 0x6 | 1 | CHAR_LAITEN | 00034ada | |
| m:f:runtime_char.form_id | 0x7 | 1 | CHAR_LANCELOT | 000317f0, 000317f3 | |
| m:f:runtime_char.form_id | 0x9 | 1 | CHAR_YUNI | 00031829, 0003182c | |
| m:f:runtime_char.form_id | 0x1a | 1 | CHAR_SAINT_KOLAS | 00028c27, 00028c2c | |
| m:f:runtime_char.form_id | 0x36 | 1 | CHAR_ARES_DRAGON_KNIGHT | 00028c2e, 00028c33, 00031825, 0004e493 | 形態 0x36 = 亞雷斯 + 0x32，職業表 0x615FE 的第 (0x36 − 0x20) 筆是龍騎士 |
| m:f:runtime_char.form_id | 0x7e | 1 | UNIT_SKY_FIEND | 000254d4 | |
| param:fd2_find_template_char_by_id#0 | 0x12 | 1 | CHAR_MITTI | 00024836, 00024838, 00024c0a, 00024c0f | callee 與名冊每筆 +0x08 比較 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002a239:1 | CHAR_DAKSE | 不在候選中：第 145 則後續事項點名；0x2A235 讀攻擊方 +0x08、0x2A239 與 0x1C 比較 |
| I:00024310:0 | CHAR_SYLPHA | 不在候選中：base_work_area_geometry 交來；0x24310 PUSH 0x18 後 0x24312 CALL 0x112A5，callee 把參數寫進 +0x07 與 +0x08（0x1133F-0x11346） |
| I:00031ca9:0 | CHAR_SYLPHA | 不在候選中：base_work_area_geometry 交來；0x31CA9 PUSH 0x18 經 0x31CCA 傳給 0x31DBE，callee 與 +0x08 比較（0x31DEF-0x31DF9） |
| I:00031d1b:0 | CHAR_SYLPHA | 不在候選中：base_work_area_geometry 交來；0x31D1B PUSH 0x18 經 0x31D34 傳給 0x321C8，callee 與 +0x08 比較（0x32204-0x3220C） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00011612:1 | UNIT_SWAMP_MONSTER | 五筆都是 form_id 與 0x79 的相等比較（JZ），相等就略過該單位 |
| I:000116bf:1 | CHAR_DAKSE | 移動消耗的職業改成 1（0x116C4）、免疫判定回 0（0x1F1C9） |
| I:000118fc:1 | UNIT_SWAMP_MONSTER | 五筆都是 form_id 與 0x79 的相等比較（JZ），相等就略過該單位 |
| I:00011a00:1 | UNIT_SWAMP_MONSTER | 五筆都是 form_id 與 0x79 的相等比較（JZ），相等就略過該單位 |
| I:000188fd:1 | CHAR_DAKSE | form_id 與 0x1C 的相等比較：移動消耗列（0x18902）、戰鬥過場背景（0x28B97、0x28BF8） |
| I:00018a63:1 | CHAR_MITTI |  |
| I:00018a68:1 | CHAR_RODMAN |  |
| I:00018a6d:1 | CHAR_TINO_SWORD_MASTER | 形態 0x22 = 鐵諾 + 0x20，職業表 0x615FE 的第 (0x22 − 0x20) 筆是劍聖 |
| I:0001ae2e:1 | UNIT_SWAMP_MONSTER | 五筆都是 form_id 與 0x79 的相等比較（JZ），相等就略過該單位 |
| I:0001b62f:1 | UNIT_SWAMP_MONSTER | 五筆都是 form_id 與 0x79 的相等比較（JZ），相等就略過該單位 |
| I:0001bdd0:1 | CHAR_SYLPHA |  |
| I:0001c8a7:1 | UNIT_ID_BASE | 有號比較處在 src/ 寫 (int)UNIT_ID_BASE；0x1C8B0 是減去它得到 enemy_data 索引 |
| I:0001c8b0:1 | UNIT_ID_BASE | 有號比較處在 src/ 寫 (int)UNIT_ID_BASE；0x1C8B0 是減去它得到 enemy_data 索引 |
| I:0001c9b5:1 | UNIT_ALLY_END | 兩處都是有號 JGE，src/ 寫 (int)UNIT_ALLY_END |
| I:0001ca6a:1 | UNIT_ALLY_END | 兩處都是有號 JGE，src/ 寫 (int)UNIT_ALLY_END |
| I:0001e2e0:1 | CHAR_GAIA | 等級上限 99 的判定兩處 |
| I:0001e2e5:1 | CHAR_WARD | 等級上限 99 的判定兩處與第 26 章結尾的座標改寫，都是 form_id 等於 0x1F |
| I:0001e3f3:1 | CHAR_GAIA | 等級上限 99 的判定兩處 |
| I:0001e3f9:1 | CHAR_WARD | 等級上限 99 的判定兩處與第 26 章結尾的座標改寫，都是 form_id 等於 0x1F |
| I:0001f1a7:1 | CHAR_DAKSE | 移動消耗的職業改成 1（0x116C4）、免疫判定回 0（0x1F1C9） |
| I:00020241:1 | UNIT_SWAMP_MONSTER |  |
| I:00020881:0 | CHAR_MITTI | callee 與名冊每筆 +0x08 比較 |
| I:00023b91:0 | CHAR_MITTI | callee 與名冊每筆 +0x08 比較 |
| I:00024310:0 | CHAR_SYLPHA | 不在候選中：base_work_area_geometry 交來；0x24310 PUSH 0x18 後 0x24312 CALL 0x112A5，callee 把參數寫進 +0x07 與 +0x08（0x1133F-0x11346） |
| I:00024836:0 | CHAR_MITTI | callee 與名冊每筆 +0x08 比較 |
| I:00024ee4:1 | CHAR_WARD | 等級上限 99 的判定兩處與第 26 章結尾的座標改寫，都是 form_id 等於 0x1F |
| I:000254d4:1 | UNIT_SKY_FIEND |  |
| I:000254d8:1 | UNIT_SKY_FIEND |  |
| I:00028b94:1 | CHAR_DAKSE | form_id 與 0x1C 的相等比較：移動消耗列（0x18902）、戰鬥過場背景（0x28B97、0x28BF8） |
| I:00028bf5:1 | CHAR_DAKSE | form_id 與 0x1C 的相等比較：移動消耗列（0x18902）、戰鬥過場背景（0x28B97、0x28BF8） |
| I:00028c27:1 | CHAR_SAINT_KOLAS |  |
| I:00028c2e:1 | CHAR_ARES_DRAGON_KNIGHT | 形態 0x36 = 亞雷斯 + 0x32，職業表 0x615FE 的第 (0x36 − 0x20) 筆是龍騎士 |
| I:0002a239:1 | CHAR_DAKSE | 不在候選中：第 145 則後續事項點名；0x2A235 讀攻擊方 +0x08、0x2A239 與 0x1C 比較 |
| I:000317f0:1 | CHAR_LANCELOT |  |
| I:00031829:1 | CHAR_YUNI |  |
| I:00031ca9:0 | CHAR_SYLPHA | 不在候選中：base_work_area_geometry 交來；0x31CA9 PUSH 0x18 經 0x31CCA 傳給 0x31DBE，callee 與 +0x08 比較（0x31DEF-0x31DF9） |
| I:00031d1b:0 | CHAR_SYLPHA | 不在候選中：base_work_area_geometry 交來；0x31D1B PUSH 0x18 經 0x31D34 傳給 0x321C8，callee 與 +0x08 比較（0x32204-0x3220C） |
| I:00034ada:1 | CHAR_LAITEN |  |
| I:00034ade:1 | CHAR_LAITEN |  |
| I:00034ed9:1 | CHAR_SOL | 類別 3 把 +0x35 當角色編號，0 是索爾 |
| I:00035cb6:1 | CHAR_YUNI |  |
