# 60：0x51F96 的職業魔法抗性表改成 fd2_calc_magic_damage 的區域陣列初值

## 提議寫法

刪除全域 `data_fd2_battle_job_magic_resist_table`（0x51F96，`const int32[28]`），改成 `fd2_calc_magic_damage`（`src/battle/battle.c`）中帶初值的區域陣列 `int32 job_damage_tenths[28]`，28 項的值照原表（worktree commit 2c7772dd6 已做）。授權本單位在 worktree 一併做：

1. `src/include/battle.h`：刪除 extern。
2. `src/table/btltab.c`：刪除定義與註解區塊，原處留一段說明初值屬於哪個區域陣列；暴擊率表註解中引用這個全域的一句改掉。
3. `tools/emu/test_emu.py` 的 `RESIST` 改用函式仍會讀的全域，例如 `data_fd2_battle_spell_effect_table`，並重跑測試。
4. `data/object2_00051ee5.md` 與 `data/object2_000521b3.md` 引用這個全域的現行敘述。
5. `classify/fd2_calc_magic_damage.tsv` 的 I:0001c76e:1、M:0001c77a:R；I:0001c76e:1 的類別與維度 28 的寫法請審核者裁決。
6. Ghidra 0x51F96 的標籤與型別是否保留，請審核者決定。

## 理由與 asm 位址（提出者）

- 0x1C76E `MOV ECX,0x1C`、0x1C773 `MOV EDI,ESP`、0x1C775 `MOV ESI,0x51F96`、0x1C77A `REP MOVSD`：函式開頭把 112 byte 整張複製到框架；之後只在 0x1C7AB `IMUL EDX,[ESP+ESI*4-4]` 讀副本。副本沒有再寫入，位址也沒有傳出。這是 `src_conventions.md`「唯讀資料的 `const` 與擺放」中寫成帶初值區域陣列的情形。
- 元素有號：0x1C7A8 MOVSX 的威力與它相乘，0x1C7B7-0x1C7BA 做有號除法，型別維持 `int32`。
- 引用只有 0x1C775 與 0x1C77A（0x51F9A 只有 0x1C77A）；112 byte 與初值相同；src/ 與 tests/ 沒有其他使用處。
- worktree 實測：整個函式與原版 57 條指令 0 處不同；直接讀全域的寫法是 54 條。
- 名稱：元素是該職業承受的法術威力（十分之一計），數值越大抗性越低，所以取 job_damage_tenths，不叫 resist。

## 相關的 key

- `classify/fd2_calc_magic_damage.tsv`：I:0001c76e:1、M:0001c77a:R、M:0001c77a:W、S:0001c7ab:R。
- `data/object2_00051ee5.md`：0x51F96 各列、local:fd2_calc_magic_damage:result、ref:0001c77a。

## 提出者

單位 fd2_calc_magic_damage 的改寫者（問題帳本第 93 則的重看）。

## 狀態

通過（全部；維度寫成 `JOB_COUNT - 1`，不用字面值 28）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_calc_magic_damage`（0x1C75E-0x1C81E）的全部指令，以及 0x51F96 的引用與內容。

| 位址 | 內容 |
| --- | --- |
| 0x1C75E-0x1C76B | 堆疊探測，保存 EBX、ESI、EDI，`SUB ESP,0x74` |
| 0x1C76E-0x1C77A | `MOV ECX,0x1C`／`MOV EDI,ESP`／`MOV ESI,0x51F96`／`REP MOVSD`：112 byte 到 [ESP]～[ESP+0x6F]，在第一個遊戲函式呼叫（0x1C79E）之前 |
| 0x1C792 | `MOVZX ESI,byte ptr [EBX+EAX+0x20]`：`runtime_char.job_id` |
| 0x1C7A8-0x1C7BC | `MOVSX` 讀威力、`IMUL EDX,[ESP+ESI*4-4]`（副本第 job_id−1 項）、`SAR`／`IDIV` 除以 10 |
| 0x1C7C2、0x1C7FE | [ESP+0x70] 是命中率，緊接在副本之後，不與它重疊 |

- 引用：0x51F96 只有 0x1C775（DATA）與 0x1C77A（READ），0x51F9A 只有 0x1C77A。
- read_memory 0x51F96 起 112 byte：10,10,10,10,7,7,10,10,10,10,9,10,5,5,8,10,6,8,10,9,5,5,10,8,8,4,10,7，與 worktree 的初值逐項相同。

判斷：

- **第 1、2 項通過。** 只有開頭一次整段複製，之後只以索引讀副本，副本沒有再寫入、位址沒有傳出。型別維持 `int32`。名稱 job_damage_tenths 與 asm 相符（乘上威力再除以 10）。
- **維度寫成 `JOB_COUNT - 1`，I:0001c76e:1 維持 `named_const`、`target` 用同一個寫法。** 索引是 `job_id − 1`，`job_id` 的值域是 0x00～0x1C（`JOB_COUNT` = 29），0x00 沒有單位持有也沒有項目，所以項數是 `JOB_COUNT − 1` = 28。單位確實持有 0x1B 與 0x1C：敵方資料表 0x61AF9 起第 0x41～0x43 筆的 +1 是 0x1B、第 0x35 筆是 0x1C（0x10DDB-0x10DDE 寫進單位），角色基礎表 0x62042 是 0x1C（0x10E81-0x10E84）。紀錄先前說「與 `JOB_COUNT` 沒有關聯、第 26、27 項沒有職業會讀到」，依據的是 `JOB_COUNT` 還是 27 時的值，不成立。不新增常數，因為現有的常數已能表達。不改成編譯器寫法：0x1C 就是元素個數本身，與表被拆成 dword 加餘數的情形（例如第 52 則的 7）不同。
- **第 6 項：Ghidra 標籤與 `int[28]` 型別保留**，比照第 12、22、24、58 則，標籤當這 112 byte 的錨點，處置寫「對應」。
- **第 3 項通過。** `data_fd2_battle_spell_effect_table` 合用：0x1C79E 取得該表的項目，0x1C7A8 與 0x1C7BE 讀第 0、1、2 byte，原版與重建版都以符號名取址。`test_one_sided_preset_reads` 改的是 +2（法術 0 的命中率），那個測試的前提「原值不是 0x7F」由測試自己檢查；另一個測試改 +0（法術 0 的威力），只有法術 0 的執行會讀到。
- 提出者的指令比對是 worktree 的結果，審核者沒有重做，由單位的完整路徑關卡把關。

**通過。**

## 審核者在主線做的

這些是職業編號值域的舊說法（「職業編號只到 0x1A，第 26、27 項用不到」），`consts_job_id.md` 早已更正，但下列各處沒有跟上：

- Ghidra：0x51F96 與 0x5239B（暴擊率表）的 plate 改成「第 i 項屬於職業 i＋1，0x01～0x1C」，已存檔並匯出快照。
- `data/object2_000521b3.md`「設計」第 7 項與「重大翻案」中暴擊率表那一則。第 7 項不再以全域名稱引用魔法抗性表，單位不必再改。這份紀錄「套用」「手動」中的引文是已執行步驟的原文，不改。

主線的函式還在讀這個全域，單獨刪除會讓建置失敗，所以沒有改 src/。沒有識別字改名，`rename.py` 沒有執行。

## 授權單位在 worktree 做的

由單位 fd2_calc_magic_damage 的改寫者做，走完整路徑的關卡（行號以主線現在的內容為準）：

1. `src/battle/battle.c`：`int32 job_damage_tenths[JOB_COUNT - 1]`，初值不變。
2. `src/include/battle.h` 第 334 行：刪除 extern。
3. `src/table/btltab.c`：
   - 刪除第 337～371 行的註解區塊與定義，原處留一段「0x51F96-0x52005 (112 bytes) is the initial value of fd2_calc_magic_damage's local array job_damage_tenths.」。
   - 暴擊率表的註解從「Extent is 28 bytes, parallel to」到「entries 24..27 are 0.」改成：「Extent is 28 bytes: entry i belongs to job_id i + 1, 0x01-0x1C, the same extent as fd2_calc_magic_damage's local array job_damage_tenths. Entries 24..27 (JOB_MECH, JOB_UNKNOWN, JOB_BLANK, JOB_UNKNOWN_1C) are 0.」。其後「In the original image」起的句子照舊。
4. `tools/emu/test_emu.py` 第 47 行：改用 `data_fd2_battle_spell_effect_table`，常數名 `RESIST` 與第 482 行的註解一併改成符合新內容的說法；重跑整份測試。
5. `rebuild_info/records/data/object2_00051ee5.md`：
   - 「設計」第一段：src/ 的全域由 3 張改成 2 張（0x51EE5、0x51EED），區域陣列的初值由 7 張改成 8 張，補上 0x51F96（本則）。
   - 設計表第 20 行、「型別、長度、邊界與依據」第 46 行：改成「`fd2_calc_magic_damage` 的區域陣列 job_damage_tenths 的初值」，型別 `int32[28]`，註明 src/ 沒有對應的全域；依據照舊。
   - 第 31 行（元素改成 `int32`）：主詞改成這張表，理由照舊。
   - 「元素數與複製長度以 `sizeof` 表示」中 0x1C76E 的一點：改成 `JOB_COUNT - 1`，理由依上面的判斷；刪掉「第 26、27 項沒有職業編號會讀到」「不寫成 `JOB_COUNT + 1`」與「`fd2_calc_magic_damage` 直接索引全域表」的說法。
   - 說明 `fd2_calc_magic_damage` 對職業編號 0 的行為的一點：src/ 現在也讀副本的第 −1 項，與原版相同的是索引方式；沒有單位持有職業 0，這條路徑走不到。
   - 「全域型別」表：移除 00051f96 一列（第 57 行）。
   - 第 81 行：全域名稱改成「0x51F96 的職業魔法抗性表」。
   - 「Ghidra 標籤」表第 223 行：處置改「對應」，src/ 寫法「`fd2_calc_magic_damage` 的區域陣列 job_damage_tenths 的初值」。`ref:` 列不動。
   - 「決定」第 263 行與「紀錄對應」第 282 行：寫法改成 `JOB_COUNT - 1`，說明改成「REP MOVSD 的次數：複製 0x70 byte 區域陣列初值的 dword 數，等於項數；第 i 項屬於職業 i＋1（0x01～0x1C）」。
   - 「重大翻案」「套用」「手動」不改。
6. `rebuild_info/records/classify/fd2_calc_magic_damage.tsv`：
   - I:0001c76e:1 的 `target` 改成 `` `JOB_COUNT - 1` ``，`note` 的理由同上。
   - M:0001c77a:R 的 `target` 改成「資料區 0x51F96（Ghidra 標籤）起連續 0x70 byte：職業魔法抗性表，區域陣列 job_damage_tenths 的初值」，`note` 刪掉「src/ 直接以索引讀全域表」的說法，`range` 照舊。區域陣列名不放進反引號。
   - M:0001c77a:W、S:0001c7ab:R 的類別不變；其中的 uint32 改成 int32。
7. `rebuild_info/records/emulation/fd2_calc_magic_damage.md`：職業 0x06 那一段的理由是「只有原版讀整張表，比對時會核對重建版快照的同一個全域」。全域刪除後重建版沒有這個符號，這個理由不再成立。改用 `patch` 讓一個單位持有職業 0x06，使 28 項都由執行結果涵蓋（被改的單位仍要保留兩章原有的職業種類），並改寫這一段。
8. 單位自己的 review 紀錄依改寫後的 src/ 改寫。
9. `rebuild_info/equivalence/rules.md` 第 254 行：「平行的 `job_magic_resist_table[28]`」改成「平行的職業魔法抗性表（0x51F96，28 項）」。
10. 改完後跑 `rollcall.py --overlap --transcribed` 與資料物件的點名，再走關卡。點名若因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`rebuild_info/link/le_layout.md` 第 244 行說的是資料區的內容，仍然正確；`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/`、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄；知識庫中的過時說法已用 `problems.py report --scope kb` 留給第 4 階段。函式的 Ghidra plate 由單位合併後的對齊依 src/ 標頭更新。

## 意義被推翻而受影響的函式

無。表的內容、長度與意義沒有變，唯一的使用者就是提出者的單位；讀暴擊率表的 `fd2_execute_attack_damage_calculation` 與 `fd2_calculate_combat_hit_outcome` 的標頭沒有寫職業編號的上限，不受影響。
