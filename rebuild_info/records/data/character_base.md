# character_base
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`character_base` 是角色基礎資料表 `data_fd2_battle_character_base_table`（0x61DA1，32 筆，全域本身由 `object3_00060000` 定型為 `const character_base[32]`）的一筆 24 byte 記錄，以角色編號為索引。全部存取都經由 fd2_get_char_base_entry（0x4E4E8：角色編號 × 0x18 + 0x61DA1，0x4E4EE-0x4E4FB）回傳的該筆位址；它只有 2 個呼叫點（0x10E2C、0x112D2），兩個呼叫點之後對回傳指標的讀取都已逐條讀過，沒有任何寫入。

- fd2_init_runtime_char_from_base_growth（0x112D2 呼叫，回傳值同時放在 EBP 與 EDI：0x112D7、0x112DC）：角色加入隊伍時建立名冊記錄，讀遍全部欄位。
- fd2_init_runtime_char_for_battle（0x10E2C 呼叫，回傳值放在 EDI：0x10E31）：戰場出場紀錄的角色編號小於 0x44 時建立戰場記錄，只讀 +0、+1、+3、+5、+7、+0x12、+0x14、+0x16；等級、道具與法術位元圖在這條路徑取自出場紀錄（0x10D8A、0x10F06-0x10F8D），不讀本表的 +2、+8～+0x11。

### 版面（定案）

| 位移 | 長度 | 欄位 | src/ 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0x00 | 1 | `race_id` | uint8（enum race_id） | 種族編號，原樣寫進 `runtime_char` +0x1F `race_id`（0x10E78-0x10E7E、0x113AF-0x113B1）。名稱與註明已由 consts_race_id 定案，不改 |
| +0x01 | 1 | `job_id` | uint8（enum job_id） | 職業編號，原樣寫進 `runtime_char` +0x20 `job_id`（0x10E81-0x10E84、0x113B4-0x113B7）。原名 `class_id` |
| +0x02 | 1 | `level` | uint8 | 加入隊伍時的等級：零擴展讀出（0x112EE），寫進 `runtime_char` +0x21 `level`（0x113BA-0x113BE），並當各項成長值的倍數（0x112FA-0x112FB、0x113DD、0x113F5、0x11417） |
| +0x03 | 2 | `hp` | uint16 | 等級 1 的 HP：加上「成長表 +6 × (等級 − 1)」後寫進 +0x40、+0x42（0x11301-0x1130A、0x11426-0x1142E；戰場路徑 0x10E42-0x10E54） |
| +0x05 | 2 | `mp` | uint16 | 等級 1 的 MP：加上「成長表 +8 × (等級 − 1)」後寫進 +0x44、+0x46（0x1130E-0x1131B、0x11432-0x1143A；戰場路徑 0x10E58-0x10E65） |
| +0x07 | 1 | `move_range` | uint8 | 移動力，原樣寫進 `runtime_char` +0x3B `move_range`（0x11404-0x11407、0x10EA7-0x10EAA）。原名 `mv` |
| +0x08 | 4 | `initial_spell_bitmap` | uint8[CHARACTER_BASE_SPELL_BITMAP_SIZE] | 加入隊伍時已學會的法術位元圖：以 memmove 把 4 byte 原樣複製到 `runtime_char` +0x1A `spells_known_bitmap` 的前 4 byte（0x11399-0x113A3），第 5 個 byte 另外清 0（0x113AB）。原名 `initial_spells` |
| +0x0C | 2 | `equipped_items` | uint8[CHARACTER_BASE_EQUIPPED_SLOTS] | 加入隊伍時已裝備的兩件道具的編號：各以固定位移讀出，寫進背包第 0、1 格的道具編號，兩格的旗標固定寫 0x40（`SLOT_EQUIPPED`），不檢查 0xFF（0x1134D-0x1135E）。原為 `initial_items` 的 [0]、[1] |
| +0x0E | 4 | `carried_items` | uint8[CHARACTER_BASE_CARRIED_SLOTS] | 加入隊伍時攜帶的道具編號：以索引 i（0～3）讀 [base + i + 0xE]，寫進背包第 2 + i 格；值是 0xFF 時該格旗標寫 0x80（`SLOT_EMPTY`），否則寫 0（0x11361-0x1138F）。原為 `initial_items` 的 [2]～[5] |
| +0x12 | 2 | `ap` | uint16 | 等級 0 的 AP：加上「成長表 +0 × 等級」後寫進 +0x37 `base_ap`（0x1131F-0x11323、0x113D5-0x113E8；戰場路徑 0x10E69-0x10E6D、0x10E87-0x10E93） |
| +0x14 | 2 | `dp` | uint16 | 等級 0 的 DP：加上「成長表 +2 × 等級」後寫進 +0x39（0x11327-0x1132B、0x113EC-0x11400；戰場路徑 0x10E70、0x10E97-0x10EA3） |
| +0x16 | 2 | `dx` | uint16 | 等級 0 的 DX：加上「成長表 +4 × 等級」後寫進 +0x3E `base_dx`（0x1132F-0x11333、0x1140E-0x11422；戰場路徑 0x10E74、0x10EAD-0x10EB9） |

```c
typedef struct {
    uint8  race_id;             /* +0  copied to runtime_char.race_id */ /* enum race_id */
    uint8  job_id;              /* +1  copied to runtime_char.job_id */ /* enum job_id */
    uint8  level;               /* +2  level on joining the party; fd2_init_runtime_char_for_battle takes the level from the spawn record instead */
    uint16 hp;                  /* +3  HP at level 1; the growth table adds its per-level HP times (level - 1) */
    uint16 mp;                  /* +5  MP at level 1; the growth table adds its per-level MP times (level - 1) */
    uint8  move_range;          /* +7  copied to runtime_char.move_range */
    uint8  initial_spell_bitmap[CHARACTER_BASE_SPELL_BITMAP_SIZE];  /* +8  spells known on joining: the first 4 bytes of runtime_char.spells_known_bitmap */
    uint8  equipped_items[CHARACTER_BASE_EQUIPPED_SLOTS];           /* +12 item ids put into inventory slots 0 and 1 as SLOT_EQUIPPED on joining */
    uint8  carried_items[CHARACTER_BASE_CARRIED_SLOTS];             /* +14 item ids put into inventory slots 2-5 on joining (0xFF = empty slot) */
    uint16 ap;                  /* +18 AP at level 0; the growth table adds its per-level AP times level */
    uint16 dp;                  /* +20 DP at level 0; the growth table adds its per-level DP times level */
    uint16 dx;                  /* +22 DX at level 0; the growth table adds its per-level DX times level */
} character_base;
```

### 常數

三個陣列長度加進 table.h 既有的 `enum table_record_dim`（表格記錄內的陣列長度）：

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `CHARACTER_BASE_SPELL_BITMAP_SIZE` | 4 | `initial_spell_bitmap` 的 byte 數，也是 0x11399 傳給 memmove 的長度（0x11399-0x113A3）。比 `runtime_char.spells_known_bitmap` 的 5 byte（`SPELLS_KNOWN_BITMAP_SIZE`）少 1，少的那個 byte 由 0x113AB 清 0 |
| `CHARACTER_BASE_EQUIPPED_SLOTS` | 2 | `equipped_items` 的格數：+0x0C、+0x0D 兩個固定位移的讀取（0x11351、0x1135B）。沒有任何指令以它當立即數，只用在宣告 |
| `CHARACTER_BASE_CARRIED_SLOTS` | 4 | `carried_items` 的格數，也是複製迴圈的上限（0x11374 `CMP EAX,0x4`、0x11377 JGE） |

戰場路徑的分界 0x44（0x10D99 `CMP dword ptr [ESP+0x8],0x44`、0x10D9E JL）是 consts_char_id 定義的 `UNIT_ID_BASE`：角色編號有號小於它才查本表與成長表，從它起改查 `enemy_data` 表。這筆紀錄（I:00010d99:1）由 `enemy_data` 認領（該紀錄「## 決定」的 m:b:expr:INT_ADD+0x84 組），src/battle/btl_init.c 的 `< UNIT_ID_BASE` 已由它套用，本單位不再認領也不改那一行。

### 裁決

- **+1 的名稱**：改名 `job_id`。兩個讀取點都把它原樣寫進 `runtime_char` +0x20（0x10E81-0x10E84、0x113B4-0x113B7），那個欄位已由 runtime_char 與 consts_job_id 定名 `job_id`、註明 `enum job_id`；來源欄位用同一個名稱與註明。表中的值有一個不在 `enum job_id` 的 0x00–0x1A 之內：第 0x1C 筆（達克塞）是 0x1C（表中 0x62042），見「交出的事項」。
- **+8 是位元圖、不是法術編號**：4 byte 整段複製進 `spells_known_bitmap`（0x11399-0x113A3），沒有任何一處把個別 byte 當法術編號。表中第 0x0B 筆是 `00 40 40 00`、第 0x15 筆是 `00 C1 7C 00`（0x61EB1、0x61FA1 起的 4 byte），都是多個位元同時設定的位元圖。改名 `initial_spell_bitmap`。
- **+0x0C 的 6 個 byte 拆成兩個欄位**：前 2 個與後 4 個的存取方式與意義都不同。前 2 個各以固定位移讀（0x11351、0x1135B），對應的背包格旗標固定寫 0x40（已裝備），不檢查空值；後 4 個以索引讀（0x1136B、0x11379），是 0xFF 時把該格標成空格（0x11383-0x11389、0x11365）。依「意義各異的 byte 區塊拆成具名欄位、同質元素保留成陣列」拆成 `equipped_items[2]` 與 `carried_items[4]`。表中 32 筆的 +0x0C、+0x0D 都不是 0xFF（read_memory 0x61DA1 起 768 byte 逐筆看過）。+0x0C 與 +0x0D 各是哪一類道具（武器、防具）asm 沒有區分，兩格都只是「已裝備」，所以不再細分成兩個具名欄位；「+0x0C 是武器、+0x0D 是防具」只是由表中的值推論（+0x0C 的值都小於 0x80、+0x0D 的值都在 0x80 以上），沒有 asm 依據，不寫進名稱與註解。
- **`hp`、`mp`、`ap`、`dp`、`dx` 的號性**：十個讀取點全部是 `MOVZX r32,word ptr`（0x10E4E、0x10E5F、0x10E69、0x10E70、0x10E74、0x11301、0x11315、0x1131F、0x11327、0x1132F），維持 `uint16`。src/battle/btl_init.c 現在以 `*(int16 *)(pBase + 3)`、`*(int16 *)(pBase + 5)` 讀 `hp`、`mp`，與 asm 的零擴展不符，套用時改成直接讀 `uint16` 欄位；若關卡迫使套用者保留有號讀法（「套用」第 6 項的替代寫法（a）），這個不符交給 rest_battle_btl_init（見「交出的事項」）。
- **`level` 的號性**：`MOVZX EDX,byte ptr [EBP+0x2]`（0x112EE），維持 `uint8`。
- **`hp`／`mp` 與 `ap`／`dp`／`dx` 的基準等級不同**：HP、MP 乘的是「等級 − 1」（0x112FA `DEC EDX`、0x10E4A `DEC EBX`），AP、DP、DX 乘的是等級本身（0x113DD、0x113F5、0x11417 的 `IMUL EAX,[ESP+0x14]`；0x10E8B、0x10E9C、0x10EB2）。註解因此分別寫「等級 1 的值」與「等級 0 的值」。成長表各欄位的名稱屬 character_growth 單位，本紀錄的註解不引用它的欄位名。
- **存取函式的回傳型別**：fd2_get_char_base_entry 回傳的位址在 2 個呼叫點都只依這個版面讀取，回傳型別改成 `const character_base *`，呼叫端改成以欄位名讀取（見「套用」）。
- **+7 的名稱**：改名 `move_range`。兩個讀取點都把它原樣寫進 `runtime_char` +0x3B `move_range`（0x10EA7 `MOV DL,byte ptr [EDI+0x7]`／0x10EAA 寫入、0x11404 `MOV AL,byte ptr [EDI+0x7]`／0x11407 寫入），理由與 +1 改名 `job_id` 相同（來源欄位與目的欄位同名）；`enemy_data` +8 也依同一理由由 `mv` 改名 `move_range`（該紀錄的 0x10E1D-0x10E20）。
- **欄位名 `hp`、`mp`、`ap`、`dp`、`dx`、`level`、`race_id` 不改**：它們是直接相加的基礎值或原樣複製的值，名稱已描述內容；`enemy_data` 的同類欄位因為是「乘以等級」的值才改成 `*_per_level`（enemy_data 紀錄的裁決），本表不是。

## 型別、長度、邊界與依據

- 記錄大小 0x18：fd2_get_char_base_entry 以 0x18 乘角色編號（0x4E4EE-0x4E4F3），加上 0x61DA1（0x4E4F5-0x4E4FB），沒有任何範圍檢查。
- 表長 32 筆（768 byte，0x61DA1～0x620A0）：緊接在後的 0x620A1 是成長表的起點（fd2_get_char_growth_entry 的 0x4E4DE `LEA EDX,[0x620a1]`），0x61DA1 的唯一引用是 0x4E4F5。`ASSERT_SIZE(character_base, 24)` 與各 `ASSERT_OFFSET` 的值取自上表的 asm 存取位移。
- `race_id`（+0，byte）：`MOV CL,byte ptr [EDI]`（0x10E78）、`MOV AL,byte ptr [EDI]`（0x113AF）。表中的值 1～6。
- `job_id`（+1，byte）：`MOV CL,byte ptr [EDI+0x1]`（0x10E81）、`MOV AL,byte ptr [EDI+0x1]`（0x113B4）。表中的值 1～0x19，以及第 0x1C 筆的 0x1C。
- `level`（+2，byte）：`MOVZX EDX,byte ptr [EBP+0x2]`（0x112EE）。表中的值 1～25。
- `hp`（+3，word）：`MOVZX`（0x10E4E、0x11301）。表中最大 380（第 0x19 筆）。
- `mp`（+5，word）：`MOVZX`（0x10E5F、0x11315）。表中最大 150。
- `move_range`（+7，byte）：`MOV DL,byte ptr [EDI+0x7]`（0x10EA7）、`MOV AL,byte ptr [EDI+0x7]`（0x11404）。表中的值 3～9。
- `initial_spell_bitmap`（+8，4 byte）：`LEA EAX,[EDI+0x8]` 當 memmove 的來源（0x1139B-0x1139E），長度 `PUSH 0x4`（0x11399）。
- `equipped_items`（+0x0C，2 byte）：`MOV AL,byte ptr [EBP+0xc]`（0x11351）、`MOV AL,byte ptr [EBP+0xd]`（0x1135B）。
- `carried_items`（+0x0E，4 byte）：`MOV BL,byte ptr [EDI+EAX*0x1+0xe]`（0x1136B）、`MOVZX EBX,byte ptr [EDI+EAX*0x1+0xe]`（0x11379），索引上限 4（0x11374-0x11377，有號 JGE）；空值 0xFF（0x11383 `CMP EBX,0xff`）。
- `ap`、`dp`、`dx`（+0x12、+0x14、+0x16，word）：`MOVZX`（0x10E69、0x10E70、0x10E74、0x1131F、0x11327、0x1132F）。表中最大 210、160、60。
- 表中各值讀自 FD2.LE 0x61DA1 起的 768 byte，與 `src/table/btltab3.c` 的初始值逐筆相同。

## 後續事項

- 133：表的長度確定是 32 筆，`CHARACTER_BASE_COUNT` 的 32 是對的；0x20～0x43 的編號若傳進來會越界讀到成長表，但遊戲資料中不會出現。依據與範圍：
  - asm 的事實：fd2_init_runtime_char_for_battle 在 0x10D99-0x10D9E 只檢查編號有號小於 0x44，就在 0x10E28-0x10E2C 把它傳給 fd2_get_char_base_entry；該函式沒有範圍檢查（0x4E4EB-0x4E4FB）。表只有 32 筆（0x61DA1～0x620A0，後面緊接 0x620A1 的成長表，0x4E4DE），所以編號 0x20～0x43 會把成長表（以及其後）的 byte 當成 `character_base` 讀出。成長表有 68 筆（編號 0～0x43 都有），兩張表的筆數不同是原版資料的事實。
  - 資料的事實：以 `tools/decoders/fdfield_char_spawn_decoder.py` 的解析函式掃過 fd2_game_files/FDFIELD.DAT 全部 30 章的出場紀錄（各章筆數取檔頭 +2，共 1826 筆），編號小於 0x44 的紀錄最大是 0x1F，沒有任何一筆落在 0x20～0x43。這與 consts_char_id 的結論「0x20–0x43 是轉職後的形態，只會出現在 `form_id`」一致。
  - 另一個呼叫者 fd2_init_runtime_char_from_base_growth 的編號來自它的參數（0x112CE-0x112D2）；它的各個呼叫點（src/ 標頭記為 20 個）傳入的角色編號常數屬 consts_char_id 與各呼叫函式的單位，本單位沒有逐一核對，「都小於 0x20」是依 consts_char_id 的編號空間所作的推論。
  - 結論：不改表長、不加範圍檢查（原版沒有）。
- 別的單位交來的事項（以單位名稱 `character_base`、本單位全部候選的 key 與位址搜尋已提交設計紀錄）：
  - 來源 `rebuild_info/records/data/consts_char_id.md`「交出的事項」的「src/ 中同值、尚未讀 asm 的寫法」點名 src/battle/btl_init.c 的 `< 0x44`（即本單位候選 I:00010d99:1，0x10D99）：確認是 `UNIT_ID_BASE`，由 enemy_data 認領。0x10D99 `CMP dword ptr [ESP+0x8],0x44`、0x10D9E JL：出場紀錄的角色編號有號小於 0x44 走本表與成長表的分支（0x10E28），否則 0x10DA4-0x10DAC 把編號減 0x44 傳給 fd2_get_enemy_data_entry，與 consts_char_id 對 `UNIT_ID_BASE` 的定義（第一個單位編號，減去它是 `enemy_data` 的索引）相同。這一筆與同一句的 `- 0x44`（I:00010da8:1，0x10DA8）都已在 `enemy_data.md`「## 決定」的 m:b:expr:INT_ADD+0x84 組認領並套用，已不在本單位的候選中，本紀錄不再為它寫決定。
  - 來源 `rebuild_info/records/data/enemy_data.md`「交出的事項」給 character_base 的一則（`character_base` +1 `class_id` 與 +7 `mv` 請採 `job_id`、`move_range`；依據 0x10E81-0x10E84、0x10EA7-0x10EAA）：讀過 0x10E81 `MOV CL,byte ptr [EDI+0x1]`／0x10E84 寫進 `runtime_char` +0x20、0x10EA7 `MOV DL,byte ptr [EDI+0x7]`／0x10EAA 寫進 +0x3B，以及另一條路徑的 0x113B4-0x113B7、0x11404-0x11407，確認無誤：兩欄改名 `job_id`、`move_range`（見「裁決」）。
  - 來源 `rebuild_info/records/data/object3_00060000.md`「設計」：五張表的元素 struct 各自屬於同名的 struct 單位，該單位只確認 `data_fd2_battle_character_base_table` 是 `const character_base[32]`（0x4E4EE-0x4E4FB）。本紀錄的版面不改記錄大小與筆數，全域的型別不必變動。
  - 來源 `rebuild_info/records/data/consts_race_id.md`：`character_base.race_id` 已註明 `/* enum race_id */`。本紀錄沿用，不改。
  - 來源 `rebuild_info/records/data/character_growth.md`（尚未提交）「交出的事項」給 character_base 的一則：0x61DA1 的 PRE 註解仍用舊型別名 `char_base_entry` 與舊欄位名 `bRA`，EOL 註解寫著 `char_base_entry[N] (N TBD)` 與不存在的路徑。以 get_comment 0x61DA1 核對屬實（PLATE 另有 `class_id`、`mv`、`initial_spells[4](+8, spell ids, 0=none)`、`initial_items[6](+0xC, item ids, 0xFF=empty)`；PRE 另有 `+8 MG[4] initial known-spell slots`、`+12 IT[6] initial equipment item IDs (0xFF = empty)`），內容與本紀錄依 0x11351-0x1135B、0x1136B-0x1138F、0x11399-0x113AB 定案的版面不符。結論：三個註解由本單位擁有並在「### 手動」整段改寫（含該單位的成長表欄位引用），該單位針對 0x61DA1 的兩項手動應刪除，見「交出的事項」。

## 重大翻案

- 角色基礎表 +8 的 4 個 byte 不是「4 個初始法術編號（0 表示沒有）」，而是一張 4 byte 的法術位元圖：角色加入時整段複製成「已學會的法術」位元圖的前 4 個 byte。table.h 的欄位註解、知識庫 `assets/tables/character_base.md`，以及 Ghidra 0x61DA1 的 PLATE 與 PRE 註解（`initial_spells[4](+8, spell ids, 0=none)`、`+8 MG[4] initial known-spell slots (0 = empty, non-zero = spell_id)`）都要改；Ghidra 的部分由本紀錄「### 手動」整段改寫。依據：00011399-000113a3, 000113ab
- 角色基礎表 +0x0C 的 6 個道具編號不是同一種東西：前 2 個一定是「已裝備」的道具（程式不檢查是否為空），後 4 個才是可以為空（0xFF）的攜帶道具。知識庫與 Ghidra 0x61DA1 的 PLATE、PRE 註解（`initial_items[6](+0xC, item ids, 0xFF=empty)`、`+12 IT[6] initial equipment item IDs (0xFF = empty)`）把 6 個都寫成「初始裝備（0xFF = 空）」；Ghidra 的部分由本紀錄「### 手動」整段改寫。依據：0001134d-0001135e, 00011361-0001138f

## 交出的事項

- 給 `consts_job_id`：`enum job_id` 只到 0x1A（`JOB_COUNT` 27），但 `character_base` 第 0x1C 筆（達克塞）的 `job_id` 是 0x1C（表中 0x62042），它會被原樣寫進 `runtime_char.job_id`（0x113B4-0x113B7、0x10E81-0x10E84）；`enemy_data` 表的初始值中也有職業 0x1B（src/table/btltab3.c 第 0x41～0x43 筆）。以職業編號為索引的表有 29 列（`data_fd2_battle_job_allowed_items_table[29]`、`data_fd2_battle_movement_cost_table` 29 列）。請決定是否為 0x1B、0x1C 命名並修正 `JOB_COUNT` 的說明；本紀錄仍把 +1 註明為 `enum job_id`。
- 給 `character_growth`（0x61DA1 的註解由本單位擁有）：0x61DA1 的 PLATE、PRE、EOL 三個註解全部由本紀錄「### 手動」整段改寫，改後全文已含該單位要改的成長表欄位引用（`growth.hp.min`、`growth.mp.min`、`growth.ap.min`，以及 DP／DX 的 `growth.dp.min`、`growth.dx.min`；依據 0x112F6-0x1131B、0x113D9-0x11422、0x10E42-0x10E93）。該單位 `character_growth.md`「### 手動」中針對 0x61DA1 的兩項（PLATE 第 7 行的替換與其改後全文、PRE 的三處成長表引用）請刪除：PLATE 那一項的改後全文保留舊欄位名 `class_id`、`mv`、`initial_spells`、`initial_items`，若在本單位之後套用會把本單位改好的 PLATE 蓋回已推翻的說法。該單位對 0x61DA1 的「交出的事項」（`char_base_entry`、`bRA`、EOL 的舊路徑）已由本紀錄的改寫處理。
- 給 `character_growth`：本表與成長表的配合方式（0x112F6-0x1131B、0x113D5-0x11422；戰場路徑 0x10E42-0x10EB9）：HP = `character_base.hp` + 成長表 +6 × (等級 − 1)、MP = `mp` + 成長表 +8 × (等級 − 1)、AP／DP／DX = `ap`／`dp`／`dx` + 成長表 +0／+2／+4 × 等級。table.h 中 `character_base` 的註解只寫「the growth table adds its per-level …」，沒有引用成長表的欄位名；該單位定名後可以補上。I:00010d99:1 也列在該單位的候選中，已由 enemy_data 認領為 `UNIT_ID_BASE`（0x10D99-0x10D9E）。
- 給 `rest_battle_btl_init`：（1）I:00011374:1（0x11374 `CMP EAX,0x4`，`carried_items` 複製迴圈的上限）是本物件的陣列長度，已由本紀錄認領為 `CHARACTER_BASE_CARRIED_SLOTS`（「個別決定」），該單位不必再處理。（2）同一個迴圈的空值 0xFF（0x11383）與旗標 0x80／0（0x11365、0x1138B）、兩格已裝備旗標 0x40（0x1134D、0x11357）不在本單位的候選中，是 `inventory_slot` 的旗標與道具編號的空值，由擁有該紀錄的單位決定。（3）fd2_init_runtime_char_for_battle 與 fd2_init_runtime_char_from_base_growth 的函式標頭、src/battle/btl_init.c 中 `pSlot[...]` 的位移寫法本單位不動，逐函式改寫時改成 `runtime_char` 的欄位名。（4）若套用本紀錄時用了「套用」第 6 項的替代寫法（a），src/battle/btl_init.c 會留下四處有號讀取 `*(const int16 *)&pBase->hp`、`*(const int16 *)&pBase->mp`，與 asm 的零擴展讀取不符：fd2_init_runtime_char_for_battle 的 0x10E4E（hp）、0x10E5F（mp），fd2_init_runtime_char_from_base_growth 的 0x11301（hp）、0x11315（mp），全部是 `MOVZX r32,word ptr`。逐函式改寫時改成依欄位型別的無號讀取 `pBase->hp`、`pBase->mp`。沒用（a）時這一項不必處理。
- 給 `param_memmove`：I:00011399:0（0x11399 的 4）已由本紀錄認領為 `CHARACTER_BASE_SPELL_BITMAP_SIZE`。同類的 I:00010f7f:0（0x10F7F，出場紀錄 +0x0D 法術位元圖的長度 4）是出場紀錄的欄位長度，不是本物件的，由該單位或出場紀錄的單位決定。
- 給編排者（知識庫與工具）：（1）欄位改名與拆分（`class_id`→`job_id`、`mv`→`move_range`、`initial_spells`→`initial_spell_bitmap`、`initial_items`→`equipped_items`＋`carried_items`）與上面三項翻案要反映到 `assets/tables/character_base.md`（欄位表與 entry sample）、`assets/tables/_index.md` 第 44 行的欄位對照，以及 `tools/src_refine/data/src_info.json` 中描述 `character_base` 欄位的文字（其中 fd2_init_runtime_char_for_battle 的 logic_summary 還把 +7 寫成 magic_resist，實際是移動力，寫進 `runtime_char.move_range`：0x10EA7-0x10EAA）。套用者的提交範圍不含這些檔案。（2）table.h 的 `#define CHARACTER_BASE_COUNT 32` 與 `#define ADDR_CHARACTER_BASE_TABLE 0x61DA1uL` 在 src/、tests/ 都沒有使用處，而且是 object-like 的整數 `#define`（src_conventions.md 規定整數常數一律是 enum 常數）；它們描述的是全域 `data_fd2_battle_character_base_table`（`object3_00060000` 的物件），本單位不動，請連同同一段的其他表格筆數與位址巨集一併決定去留。

## 套用

src/ 的修改只有欄位改名與拆分、註解、三個陣列長度常數、存取函式的回傳型別，以及呼叫端把位移索引換成欄位名；不改任何運算。FD2.EXE 預期不變，以 `apply.py gate` 判定。函式標頭註解一律不動（Ghidra 函式的 plate 因此不變；資料 0x61DA1 的註解見「### 手動」）。

1. `src/include/table.h`：
   - 把 `enum table_record_dim` 整段（現在位於 `character_growth` 的斷言之後、`class_promotion_data_entry` 的區塊註解之前，含它前面的一行註解 `/* Array lengths inside the table records below. */`）搬到 `#pragma pack(1)` 之後、`item_effect` 的區塊註解之前，並加上三個成員。搬移後的內容：

```c
/* Array lengths inside the table records below. */
enum table_record_dim {
    CHARACTER_BASE_SPELL_BITMAP_SIZE = 4,  /* character_base.initial_spell_bitmap: one byte short of SPELLS_KNOWN_BITMAP_SIZE */
    CHARACTER_BASE_EQUIPPED_SLOTS    = 2,  /* character_base.equipped_items */
    CHARACTER_BASE_CARRIED_SLOTS     = 4,  /* character_base.carried_items */
    JOB_ALLOWED_ITEM_TYPE_SLOTS = 6,   /* item types one job may equip */
    SPELL_LEARNING_PAIR_COUNT   = 6,   /* (level, spell) pairs of one spell_learning_entry */
    CHAPTER_SHOP_WEAPON_SLOTS   = 12,  /* chapter_intro_metadata_entry.weapon_shop_items */
    CHAPTER_SHOP_ITEM_SLOTS     = 8    /* item_shop_items and mystery_shop_items */
};
```

   - `character_base` 的區塊註解、定義與斷言整段替換。替換前：

```c
/* ========================================================================
 * character_base  (24 bytes)
 *
 * .object3 table @ 0x61DA1, 32 entries.
 * Layout from assets/tables/character_base.md.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0  */ /* enum race_id */
    uint8  class_id;            /* +1  */
    uint8  level;               /* +2  starting level */
    uint16 hp;                  /* +3  base HP */
    uint16 mp;                  /* +5  base MP */
    uint8  mv;                  /* +7  movement */
    uint8  initial_spells[4];   /* +8  spell IDs (0=none) */
    uint8  initial_items[6];    /* +12 item IDs (0xFF=empty) */
    uint16 ap;                  /* +18 base attack */
    uint16 dp;                  /* +20 base defense */
    uint16 dx;                  /* +22 base evasion */
} character_base;

ASSERT_OFFSET(character_base, race_id,        0);
ASSERT_OFFSET(character_base, class_id,       1);
ASSERT_OFFSET(character_base, level,          2);
ASSERT_OFFSET(character_base, hp,             3);
ASSERT_OFFSET(character_base, mp,             5);
ASSERT_OFFSET(character_base, mv,             7);
ASSERT_OFFSET(character_base, initial_spells, 8);
ASSERT_OFFSET(character_base, initial_items,  12);
ASSERT_OFFSET(character_base, ap,             18);
ASSERT_OFFSET(character_base, dp,             20);
ASSERT_OFFSET(character_base, dx,             22);
ASSERT_SIZE(character_base, 24);
```

     替換後：

```c
/* ========================================================================
 * character_base  (24 bytes)
 *
 * .object3 table @ 0x61DA1, 32 entries, indexed by character id (0x00-0x1F);
 * read only through fd2_get_char_base_entry.
 *
 * fd2_init_runtime_char_from_base_growth (a character joins the party) reads
 * every field. fd2_init_runtime_char_for_battle (a spawn record with a
 * character id) reads race_id, job_id, hp, mp, move_range, ap, dp and dx
 * only; level, items and spells come from the spawn record there.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0  copied to runtime_char.race_id */ /* enum race_id */
    uint8  job_id;              /* +1  copied to runtime_char.job_id */ /* enum job_id */
    uint8  level;               /* +2  level on joining the party; fd2_init_runtime_char_for_battle takes the level from the spawn record instead */
    uint16 hp;                  /* +3  HP at level 1; the growth table adds its per-level HP times (level - 1) */
    uint16 mp;                  /* +5  MP at level 1; the growth table adds its per-level MP times (level - 1) */
    uint8  move_range;          /* +7  copied to runtime_char.move_range */
    uint8  initial_spell_bitmap[CHARACTER_BASE_SPELL_BITMAP_SIZE];  /* +8  spells known on joining: the first 4 bytes of runtime_char.spells_known_bitmap */
    uint8  equipped_items[CHARACTER_BASE_EQUIPPED_SLOTS];           /* +12 item ids put into inventory slots 0 and 1 as SLOT_EQUIPPED on joining */
    uint8  carried_items[CHARACTER_BASE_CARRIED_SLOTS];             /* +14 item ids put into inventory slots 2-5 on joining (0xFF = empty slot) */
    uint16 ap;                  /* +18 AP at level 0; the growth table adds its per-level AP times level */
    uint16 dp;                  /* +20 DP at level 0; the growth table adds its per-level DP times level */
    uint16 dx;                  /* +22 DX at level 0; the growth table adds its per-level DX times level */
} character_base;

ASSERT_OFFSET(character_base, race_id,              0);
ASSERT_OFFSET(character_base, job_id,               1);
ASSERT_OFFSET(character_base, level,                2);
ASSERT_OFFSET(character_base, hp,                   3);
ASSERT_OFFSET(character_base, mp,                   5);
ASSERT_OFFSET(character_base, move_range,           7);
ASSERT_OFFSET(character_base, initial_spell_bitmap, 8);
ASSERT_OFFSET(character_base, equipped_items,       12);
ASSERT_OFFSET(character_base, carried_items,        14);
ASSERT_OFFSET(character_base, ap,                   18);
ASSERT_OFFSET(character_base, dp,                   20);
ASSERT_OFFSET(character_base, dx,                   22);
ASSERT_SIZE(character_base, 24);
```

   - 原型 `uint8 *fd2_get_char_base_entry(uint32 idx);` 改成 `const character_base *fd2_get_char_base_entry(uint32 idx);`。
   - `enemy_data` 的定義、`#define CHARACTER_BASE_COUNT`、`#define ADDR_CHARACTER_BASE_TABLE` 與 `extern const character_base data_fd2_battle_character_base_table[32];` 不動。
2. `src/table/table.c` fd2_get_char_base_entry：`uint8 *fd2_get_char_base_entry(uint32 idx)` 改成 `const character_base *fd2_get_char_base_entry(uint32 idx)`；`return (uint8 *)&data_fd2_battle_character_base_table[idx];` 改成 `return &data_fd2_battle_character_base_table[idx];`。函式標頭不動。
3. `src/table/btltab3.c`：
   - `data_fd2_battle_character_base_table` 定義前的註解中，`character_base (24 bytes: race_id, class_id, level, hp(uint16),` 改成 `character_base (24 bytes: race_id, job_id, level, hp(uint16),`；`mp(uint16), mv, initial_spells[4], initial_items[6](0xFF=empty),` 改成 `mp(uint16), move_range, initial_spell_bitmap[4], equipped_items[2], carried_items[4](0xFF=empty),`；`ap/dp/dx (MOV ushort), +0/+1/+2/+7 and the spell/item arrays as bytes;` 這一行不動。
   - 表的 32 列初始值：每列第二組大括號（原 `initial_items` 的 6 個值）拆成前 2 個與後 4 個兩組，數值與順序不變。整段替換後：

```c
const character_base data_fd2_battle_character_base_table[32] = {
    { 1, 1, 1, 42, 0, 4, { 0, 0, 0, 0 }, { 0, 132 }, { 192, 255, 255, 255 }, 0, 0, 0 },  /* 00 */
    { 1, 2, 3, 36, 0, 4, { 0, 0, 0, 0 }, { 0, 128 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 01 */
    { 1, 1, 4, 40, 0, 4, { 0, 0, 0, 0 }, { 0, 128 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 02 */
    { 1, 2, 23, 30, 0, 4, { 0, 0, 0, 0 }, { 36, 147 }, { 255, 255, 255, 255 }, 12, 0, 8 },  /* 03 */
    { 1, 3, 1, 48, 0, 7, { 0, 0, 0, 0 }, { 20, 128 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 04 */
    { 1, 3, 8, 72, 0, 7, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 05 */
    { 1, 3, 18, 70, 0, 6, { 0, 0, 0, 0 }, { 23, 135 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 06 */
    { 1, 11, 4, 281, 0, 8, { 0, 0, 0, 0 }, { 30, 150 }, { 255, 255, 255, 255 }, 185, 110, 48 },  /* 07 */
    { 1, 4, 3, 32, 0, 4, { 0, 0, 0, 0 }, { 44, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 08 */
    { 1, 5, 1, 28, 8, 4, { 1, 0, 0, 0 }, { 52, 164 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 09 */
    { 1, 6, 8, 38, 12, 3, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 0A */
    { 1, 6, 16, 30, 24, 3, { 0, 64, 64, 0 }, { 54, 167 }, { 209, 255, 255, 255 }, 0, 0, 0 },  /* 0B */
    { 1, 8, 10, 52, 0, 5, { 0, 0, 0, 0 }, { 62, 172 }, { 255, 255, 255, 255 }, 0, 19, 0 },  /* 0C */
    { 2, 4, 8, 40, 0, 4, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 0D */
    { 2, 5, 16, 66, 40, 4, { 50, 0, 0, 0 }, { 55, 168 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 0E */
    { 3, 8, 23, 100, 0, 5, { 0, 0, 0, 0 }, { 63, 174 }, { 255, 255, 255, 255 }, 40, 40, 10 },  /* 0F */
    { 4, 15, 2, 330, 0, 7, { 0, 0, 0, 0 }, { 16, 138 }, { 255, 255, 255, 255 }, 210, 160, 40 },  /* 10 */
    { 4, 1, 21, 65, 0, 6, { 0, 0, 0, 0 }, { 4, 136 }, { 255, 255, 255, 255 }, 0, 0, 14 },  /* 11 */
    { 1, 9, 1, 280, 8, 5, { 0, 0, 0, 0 }, { 7, 138 }, { 255, 255, 255, 255 }, 170, 130, 45 },  /* 12 */
    { 1, 9, 10, 272, 0, 5, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 160, 110, 40 },  /* 13 */
    { 1, 19, 8, 290, 0, 9, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 180, 110, 45 },  /* 14 */
    { 1, 22, 5, 220, 140, 4, { 0, 193, 124, 0 }, { 57, 169 }, { 255, 255, 255, 255 }, 80, 77, 35 },  /* 15 */
    { 1, 24, 12, 316, 0, 5, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 200, 140, 60 },  /* 16 */
    { 2, 20, 5, 235, 0, 5, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 170, 70, 55 },  /* 17 */
    { 2, 14, 8, 190, 150, 4, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 50, 60, 36 },  /* 18 */
    { 3, 23, 5, 380, 20, 7, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 180, 110, 50 },  /* 19 */
    { 4, 15, 15, 294, 0, 7, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 114, 122, 60 },  /* 1A */
    { 4, 15, 5, 300, 0, 7, { 0, 0, 0, 0 }, { 17, 139 }, { 255, 255, 255, 255 }, 210, 130, 45 },  /* 1B */
    { 5, 28, 10, 300, 10, 5, { 0, 64, 2, 4 }, { 65, 176 }, { 255, 255, 255, 255 }, 135, 100, 42 },  /* 1C */
    { 5, 13, 20, 150, 60, 6, { 0, 28, 2, 12 }, { 59, 170 }, { 255, 255, 255, 255 }, 100, 70, 0 },  /* 1D */
    { 6, 25, 1, 50, 0, 4, { 0, 0, 0, 0 }, { 72, 178 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 1E */
    { 6, 25, 25, 12, 0, 4, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 1F */
};
```

4. `src/battle/btl_init.c`（只改函式本體）：
   - fd2_init_runtime_char_for_battle：
     - `uint8  *pBase;` 改成 `const character_base *pBase;`。
     - `total_HP = (uint16)(*(int16 *)(pBase + 3)` 改成 `total_HP = (uint16)(pBase->hp`。
     - `total_MP = (uint16)(*(int16 *)(pBase + 5)` 改成 `total_MP = (uint16)(pBase->mp`。
     - `pSlot[0x1f] = pBase[0];` 改成 `pSlot[0x1f] = pBase->race_id;`；`pSlot[0x20] = pBase[1];` 改成 `pSlot[0x20] = pBase->job_id;`。
     - `+ *(uint16 *)(pBase + 0x12));` 改成 `+ pBase->ap);`；`+ *(uint16 *)(pBase + 0x14));` 改成 `+ pBase->dp);`；`+ *(uint16 *)(pBase + 0x16));` 改成 `+ pBase->dx);`。
     - `pSlot[0x3b] = pBase[7];` 改成 `pSlot[0x3b] = pBase->move_range;`。
     - 同函式的 `if ((uint32)record_char_id < UNIT_ID_BASE) {` 與 `fd2_get_enemy_data_entry((int)((uint32)record_char_id - UNIT_ID_BASE))` 不動（enemy_data 單位的紀錄，已套用）。
   - fd2_init_runtime_char_from_base_growth：
     - `uint8  *pBase;` 改成 `const character_base *pBase;`。
     - `level = pBase[2];` 改成 `level = pBase->level;`。
     - `+ *(int16 *)(pBase + 3));` 改成 `+ pBase->hp);`。
     - `total_MP = (uint16)(*(int16 *)(pBase + 5)` 改成 `total_MP = (uint16)(pBase->mp`。
     - `base_AP = *(uint16 *)(pBase + 0x12);` 改成 `base_AP = pBase->ap;`；`base_DP = *(uint16 *)(pBase + 0x14);` 改成 `base_DP = pBase->dp;`；`base_DX = *(uint16 *)(pBase + 0x16);` 改成 `base_DX = pBase->dx;`。
     - `pSlot[0xb] = pBase[0xc];` 改成 `pSlot[0xb] = pBase->equipped_items[0];`；`pSlot[0xd] = pBase[0xd];` 改成 `pSlot[0xd] = pBase->equipped_items[1];`。
     - `for (i = 0; i < 4; i = i + 1) {` 改成 `for (i = 0; i < (int)CHARACTER_BASE_CARRIED_SLOTS; i = i + 1) {`（0x11377 是有號的 JGE，所以加 `(int)`）。
     - `if ((int8)pBase[0xe + i] == -1)` 改成 `if ((int8)pBase->carried_items[i] == -1)`；`pSlot[i * 2 + 0xf] = pBase[0xe + i];` 改成 `pSlot[i * 2 + 0xf] = pBase->carried_items[i];`。
     - `memmove(pSlot + offsetof(runtime_char, spells_known_bitmap), pBase + 8, 4);` 改成 `memmove(pSlot + offsetof(runtime_char, spells_known_bitmap), pBase->initial_spell_bitmap, CHARACTER_BASE_SPELL_BITMAP_SIZE);`。
     - `pSlot[0x1f] = pBase[0];` 改成 `pSlot[0x1f] = pBase->race_id;`；`pSlot[0x20] = pBase[1];` 改成 `pSlot[0x20] = pBase->job_id;`；`pSlot[0x3b] = pBase[7];` 改成 `pSlot[0x3b] = pBase->move_range;`。
5. `tests/table/table.c` test_char_base_entry：`uint8 *result = fd2_get_char_base_entry(3);` 改成 `const uint8 *result = (const uint8 *)fd2_get_char_base_entry(3);`；`uint8 *expected = (uint8 *)data_fd2_battle_character_base_table + 3 * 0x18;` 改成 `const uint8 *expected = (const uint8 *)data_fd2_battle_character_base_table + 3 * 0x18;`。
6. 關卡：`apply.py gate` 應為 identical。若判定 `changed`，依序只試下面兩個固定的替代寫法（每試一個就重新建置並判定，identical 就停）：（a）`hp`、`mp` 的四處讀取改成保留原本的有號讀法：`pBase->hp` 寫成 `*(const int16 *)&pBase->hp`、`pBase->mp` 寫成 `*(const int16 *)&pBase->mp`；（b）`(int)CHARACTER_BASE_CARRIED_SLOTS` 那一處恢復成字面 `4`。兩個都試過仍是 `changed` 就照 workflow 的規定回報，不要自行改別的寫法；用了（a）或（b）時在回報中寫明是哪一個（用了（a）時，留下的有號讀取已交給 rest_battle_btl_init，見「交出的事項」）。

Ghidra：struct `character_base`（已在 `/fd2/table`，欄位 `class_id`、`initial_spells`、`initial_items`）由 `ghidra_apply.py` 依 header 就地改成新的欄位（+1 改名 `job_id` 並套 1 byte 的 `job_id` enum 型別，+7 改名 `move_range`，+8 改名，+0x0C 拆成兩個陣列）；`enum table_record_dim` 的三個新成員也由腳本依 header 加上。

### 手動

- fd2_get_char_base_entry（0x4E4E8）的回傳型別從 `byte *` 改成 `character_base *`（參數與呼叫慣例不動）。
- 0x61DA1 的三個註解（PLATE、PRE、EOL）由本單位擁有，各自整段替換成下面的全文。現在的內容以舊欄位名 `class_id`、`mv`、`initial_spells`、`initial_items`、舊型別名 `char_base_entry`、`bRA` 描述，並寫著已推翻的「+8 是 4 個法術編號」「+0x0C 的 6 格都可以是 0xFF」（見「重大翻案」）。全文中成長表的欄位引用 `growth.<ap|dp|dx|hp|mp>.min` 依 `character_growth.md` 的設計（`character_growth` 的 `stat_growth_range` 欄位 `ap`、`dp`、`dx`、`hp`、`mp` 與其 `min`）；若該單位提交時的欄位名不同，只把這幾處換成提交時的名稱。`character_growth.md`「### 手動」中針對 0x61DA1 PLATE 與 PRE 的兩項不要套用（已交給該單位刪除，見「交出的事項」）；不論兩個單位誰先套用，0x61DA1 的三個註解都以本項的全文為準。各行依據：+1 0x10E81-0x10E84、0x113B4-0x113B7；+2 0x112EE、0x113BA-0x113BE；+3／+5 0x112F6-0x1131B、0x10E42-0x10E65；+7 0x10EA7-0x10EAA、0x11404-0x11407；+8 0x11399-0x113A3、0x113AB；+12 0x1134D-0x1135E；+14 0x11361-0x1138F；+18／+20／+22 0x1131F-0x11333、0x113D5-0x11422、0x10E69-0x10EB9；編號分界 0x10D99-0x10DAC；表長 0x4E4DE、0x4E4EE-0x4E4FB。
  - PLATE 改後全文：

```text
data_fd2_battle_character_base_table @ 0x61DA1  (const character_base[32], 768 bytes = 32 x 24)
Read-only player-character base-stat table; one entry per character id 0x00-0x1F.
struct character_base (24B, pack1 LE): race_id(+0) job_id(+1) level(+2) hp:u16(+3) mp:u16(+5)
move_range(+7) initial_spell_bitmap[4](+8, first 4 bytes of runtime_char.spells_known_bitmap)
equipped_items[2](+0xC, inventory slots 0-1 as SLOT_EQUIPPED, never empty) carried_items[4](+0xE, inventory slots 2-5, 0xFF=empty)
ap:u16(+0x12) dp:u16(+0x14) dx:u16(+0x16).
Accessor fd2_get_char_base_entry @ 0x4E4E8 returns base + idx*0x18 (= &table[idx]).
On recruit/spawn: HP=hp+(level-1)*growth.hp.min, MP likewise; AP=ap+level*growth.ap.min, DP/DX likewise.
Readers (via accessor): fd2_init_runtime_char_for_battle (0x10C50),
fd2_init_runtime_char_from_base_growth (0x112A5). No writers -> const.
```

  - PRE 改後全文：

```text
data_fd2_battle_character_base_table — read-only playable-character base-stat table.
Layout: const character_base[32] (768 B at 0x61DA1..0x620A0; abuts data_fd2_battle_character_growth_table at 0x620A1); entry stride 24 B:
  +0  race_id                  race id (enum race_id)
  +1  job_id                   job id (enum job_id)
  +2  level                    level on joining the party
  +3  hp (u16)                 HP at level 1   (effective HP = hp + (level-1)*growth.hp.min)
  +5  mp (u16)                 MP at level 1   (effective MP = mp + (level-1)*growth.mp.min)
  +7  move_range               move range
  +8  initial_spell_bitmap[4]  spells known on joining: copied to the first 4 bytes of runtime_char.spells_known_bitmap (5th byte cleared)
  +12 equipped_items[2]        item ids put into inventory slots 0-1 as SLOT_EQUIPPED (never checked for empty)
  +14 carried_items[4]         item ids put into inventory slots 2-5 (0xFF = empty slot)
  +18 ap (u16)                 AP at level 0   (effective AP = ap + level*growth.ap.min)
  +20 dp (u16)                 DP at level 0   (effective DP = dp + level*growth.dp.min)
  +22 dx (u16)                 DX at level 0   (effective DX = dx + level*growth.dx.min)
Entry 0 bytes: 01 01 01 2A 00 00 00 04 00 00 00 00 00 84 C0 FF FF FF 00 00 00 00 00 00 -> race_id=1, job_id=1, level=1, hp=42, mp=0, move_range=4, no spells, equipped_items=[0x00, 0x84], carried_items=[0xC0, empty x3], ap/dp/dx=0.
Character id namespace: fd2_init_runtime_char_for_battle routes spawn-record ids < UNIT_ID_BASE (0x44) here and ids >= 0x44 to data_fd2_battle_enemy_data_table; only ids 0x00-0x1F have entries.
Access: 1 direct xref from fd2_get_char_base_entry @ 0x4E4F5 (function entry 0x4E4E8; returns &table[idx] = 0x61DA1 + idx*0x18).
Indirect callers (2 — via accessor):
  fd2_init_runtime_char_for_battle @ 0x10C50         (battle setup; reads race_id, job_id, hp, mp, move_range, ap, dp, dx)
  fd2_init_runtime_char_from_base_growth @ 0x112A5   (a character joins the party; reads every field, combined with fd2_get_char_growth_entry)
Access kind: read-only.  caller_pool = fd2.  subsystem = battle.
emit_action = emit_c_const (.object3 read-only const; preserves byte order; LE FIXUP at 0x4E4F5 immediate only).
```

  - EOL 改後全文：

```text
const character_base[32], character id 0x00-0x1F (layout in PLATE/PRE)
```

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:memmove#2 | 0x4 | 1 | CHARACTER_BASE_SPELL_BITMAP_SIZE | 00011399-000113a3, 000113ab | character_base.initial_spell_bitmap 的 byte 數，memmove 的長度 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00010e4e:R | character_base.hp | 零擴展讀出，加上成長表 +6 × (等級 − 1) |
| M:00010e5f:R | character_base.mp | 零擴展讀出，加上成長表 +8 × (等級 − 1) |
| M:00010e69:R | character_base.ap | 零擴展讀出，加上成長表 +0 × 等級 |
| M:00010e70:R | character_base.dp | 零擴展讀出，加上成長表 +2 × 等級 |
| M:00010e74:R | character_base.dx | 零擴展讀出，加上成長表 +4 × 等級 |
| M:00010e78:R | character_base.race_id | 原樣寫進 runtime_char.race_id |
| M:00010e81:R | character_base.job_id | 原樣寫進 runtime_char.job_id；原名 class_id |
| M:00010ea7:R | character_base.move_range | 原樣寫進 runtime_char.move_range；原名 mv |
| M:000112ee:R | character_base.level | 零擴展讀出的加入等級 |
| M:00011301:R | character_base.hp | 零擴展讀出，加上成長表 +6 × (等級 − 1) |
| M:00011315:R | character_base.mp | 零擴展讀出，加上成長表 +8 × (等級 − 1) |
| M:0001131f:R | character_base.ap | 零擴展讀出，暫存後加上成長表 +0 × 等級 |
| M:00011327:R | character_base.dp | 零擴展讀出，暫存後加上成長表 +2 × 等級 |
| M:0001132f:R | character_base.dx | 零擴展讀出，暫存後加上成長表 +4 × 等級 |
| M:00011351:R | character_base.equipped_items[0] | 寫進背包第 0 格（旗標固定 SLOT_EQUIPPED）；原為 initial_items[0] |
| M:0001135b:R | character_base.equipped_items[1] | 寫進背包第 1 格（旗標固定 SLOT_EQUIPPED）；原為 initial_items[1] |
| M:0001136b:R | character_base.carried_items | 以索引 i 讀第 i 個攜帶道具編號，寫進背包第 2 + i 格；原為 initial_items[2..5] |
| I:00011374:1 | CHARACTER_BASE_CARRIED_SLOTS | 不在本單位候選中（`rest_battle_btl_init` 的候選）；carried_items 複製迴圈的上限，有號比較處在 src/ 寫 (int)CHARACTER_BASE_CARRIED_SLOTS |
| M:00011379:R | character_base.carried_items | 以索引 i 讀第 i 個攜帶道具編號，與 0xFF 比較決定格旗標 |
| D:0001139b:1 | character_base.initial_spell_bitmap | memmove 的來源位址；src/ 以陣列欄位本身（pBase->initial_spell_bitmap）當來源指標；原名 initial_spells |
| M:000113af:R | character_base.race_id | 原樣寫進 runtime_char.race_id |
| M:000113b4:R | character_base.job_id | 原樣寫進 runtime_char.job_id；原名 class_id |
| M:00011404:R | character_base.move_range | 原樣寫進 runtime_char.move_range；原名 mv |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00010e4e:R | character_base.hp | 零擴展讀出，加上成長表 +6 × (等級 − 1) |
| M:00010e5f:R | character_base.mp | 零擴展讀出，加上成長表 +8 × (等級 − 1) |
| M:00010e69:R | character_base.ap | 零擴展讀出，加上成長表 +0 × 等級 |
| M:00010e70:R | character_base.dp | 零擴展讀出，加上成長表 +2 × 等級 |
| M:00010e74:R | character_base.dx | 零擴展讀出，加上成長表 +4 × 等級 |
| M:00010e78:R | character_base.race_id | 原樣寫進 runtime_char.race_id |
| M:00010e81:R | character_base.job_id | 原樣寫進 runtime_char.job_id；原名 class_id |
| M:00010ea7:R | character_base.move_range | 原樣寫進 runtime_char.move_range；原名 mv |
| M:000112ee:R | character_base.level | 零擴展讀出的加入等級 |
| M:00011301:R | character_base.hp | 零擴展讀出，加上成長表 +6 × (等級 − 1) |
| M:00011315:R | character_base.mp | 零擴展讀出，加上成長表 +8 × (等級 − 1) |
| M:0001131f:R | character_base.ap | 零擴展讀出，暫存後加上成長表 +0 × 等級 |
| M:00011327:R | character_base.dp | 零擴展讀出，暫存後加上成長表 +2 × 等級 |
| M:0001132f:R | character_base.dx | 零擴展讀出，暫存後加上成長表 +4 × 等級 |
| M:00011351:R | character_base.equipped_items[0] | 寫進背包第 0 格（旗標固定 SLOT_EQUIPPED）；原為 initial_items[0] |
| M:0001135b:R | character_base.equipped_items[1] | 寫進背包第 1 格（旗標固定 SLOT_EQUIPPED）；原為 initial_items[1] |
| M:0001136b:R | character_base.carried_items | 以索引 i 讀第 i 個攜帶道具編號，寫進背包第 2 + i 格；原為 initial_items[2..5] |
| I:00011374:1 | CHARACTER_BASE_CARRIED_SLOTS | 不在本單位候選中（`rest_battle_btl_init` 的候選）；carried_items 複製迴圈的上限，有號比較處在 src/ 寫 (int)CHARACTER_BASE_CARRIED_SLOTS |
| M:00011379:R | character_base.carried_items | 以索引 i 讀第 i 個攜帶道具編號，與 0xFF 比較決定格旗標 |
| I:00011399:0 | CHARACTER_BASE_SPELL_BITMAP_SIZE | character_base.initial_spell_bitmap 的 byte 數，memmove 的長度 |
| D:0001139b:1 | character_base.initial_spell_bitmap | memmove 的來源位址；src/ 以陣列欄位本身（pBase->initial_spell_bitmap）當來源指標；原名 initial_spells |
| M:000113af:R | character_base.race_id | 原樣寫進 runtime_char.race_id |
| M:000113b4:R | character_base.job_id | 原樣寫進 runtime_char.job_id；原名 class_id |
| M:00011404:R | character_base.move_range | 原樣寫進 runtime_char.move_range；原名 mv |
