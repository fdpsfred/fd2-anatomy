# 52：0x52006 的法術命中閃爍色帶起點表改成 fd2_animate_spell_overlay_blink 的區域陣列初值，原型註明 enum spell_id

## 提議寫法

1. 刪除全域 `data_fd2_animation_spell_overlay_blink_color_base_table`（0x52006，`const uint8[30]`）：`src/table/anitab.c` 的定義與標頭註解、`src/include/anim.h` 的 extern 宣告。anitab.c 原處留一段註解：0x52006-0x52023 的 30 byte 是 fd2_animate_spell_overlay_blink 的區域陣列 color_base 的初值（與 0x51F15 的做法相同）。
2. `src/anim/anicombt.c` 的 `fd2_animate_spell_overlay_blink` 改成帶初值的區域陣列，刪掉 memcpy：`uint8 color_base[30] = { 0x20 ×4, 0x08 ×4, 0xC8, 0x08 ×5, 0x10 ×4, 0x08 ×2, 0x10 ×3, 0x08 ×2, 0x10 ×3, 0x08 ×2 };`
3. `src/include/anim.h` 的原型由 `(uint32, uint32, uint32, uint32)` 改成 `void fd2_animate_spell_overlay_blink(uint32 caster_idx, uint32 /* enum spell_id */ spell_id, uint32 target_count, uint32 target_idx_array);`，定義相同。寬度不變，與同檔的 `fd2_animate_spell_impact_per_target`、`fd2_animate_status_effect_overlay_flicker` 一致。
4. Ghidra 的 0x52006 標籤與 plate 比照 0x51F15（第 12 則）保留。

## 理由與 asm 位址（提出者）

- 0x1CD2C `MOV ECX,0x7`、0x1CD31 `MOV EDI,ESP`、0x1CD33 `MOV ESI,0x52006`、0x1CD38 `REP MOVSD`、0x1CD3A `MOVSW`：在本體第一個呼叫（0x1CD41 malloc）之前把 30 byte 整段複製到框架。之後只在 0x1CDE9 `MOVZX EAX,byte ptr [ESP+EBP+0x4]` 以法術編號讀框架上的副本。這是 `src_conventions.md`「唯讀資料的 const 與擺放」規定寫成「帶初值的區域陣列」的情形。
- 長度 30：複製 28 + 2 byte，框架陣列的 +0x1E、+0x1F 沒有讀寫。以 read_memory 核對過 0x52006 起的 30 byte 與初值相同。
- 依現有的資料物件紀錄，本函式是這張表唯一的讀者；提出者沒有另外查 xref。
- 現在的 memcpy 寫法：重建版 127 條，原版 133 條，fndiff differing 81。改成區域陣列並調整其他寫法後是 133 條，differing 2。
- spell_id 是法術編號：三個呼叫者在 0x20F9B、0x21263、0x212F5 呼叫，推入的第 2 個參數都是法術編號（0x20F90 是道具使用效果的參數，0x21235、0x212C7 是施法函式的法術編號參數）。
- 第 12 則的審核結果已指出 0x52006 屬於同一種情形，由本單位改寫時依同一條規定處理。

## 相關的 key

- `classify/fd2_animate_spell_overlay_blink.tsv`：I:0001cd2c:1、M:0001cd38:R、M:0001cd38:W、M:0001cd3a:R、M:0001cd3a:W、S:0001cde9:R、S:0001cd28:R。
- `data/object2_00051ee5.md`：0x52006 的各列。

## 提出者

單位 fd2_animate_spell_overlay_blink 的改寫者。

## 狀態

通過（四項全部；審核者另增陣列長度的具名常數 `SPELL_OVERLAY_BLINK_SPELL_COUNT`）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_animate_spell_overlay_blink`（0x1CD17-0x1CEE8）與 `fd2_tile_blit_24x24_with_tint_offset`（0x4DC34-0x4DCC5）的全部指令、三個呼叫點，以及 0x52006 的引用與內容。

- get_xrefs_to 0x52006 只有 0x1CD33（DATA，取位址）與 0x1CD38（READ），都在本函式；補上提出者沒有查的一項，唯一讀者成立。
- read_memory 0x52006 起 32 byte：`20`×4、`08`×4、`c8`、`08`×5、`10`×4、`08`×2、`10`×3、`08`×2、`10`×3、`08`×2，之後 0x52024 起是 `01 02`（`fd2_grant_spell_to_char` 的 `bit_mask` 初值）。前 30 byte 與提議的初值逐 byte 相同。

| 位址 | 內容 |
| --- | --- |
| 0x1CD17-0x1CD25 | 堆疊探測，保存 EBX、ESI、EDI、EBP，`SUB ESP,0x28`：ESP 為入口 −0x38 |
| 0x1CD28 | `MOV EBP,[ESP+0x40]`：第 2 個參數，之後全程不變 |
| 0x1CD2C-0x1CD3A | `MOV ECX,7`、`MOV EDI,ESP`、`MOV ESI,0x52006`、`REP MOVSD`、`MOVSW`：30 byte 複製到 [ESP+0]～[ESP+0x1D] |
| 0x1CD41 | 本體第一個呼叫（malloc），在複製之後 |
| 0x1CD49、0x1CE9D | 框架 [ESP+0x20]（快照）與 [ESP+0x24]（繪製位址）；[ESP+0x1E]、[ESP+0x1F] 沒有讀寫 |
| 0x1CDE8-0x1CDEE | 推入旋轉量後 `MOVZX EAX,byte ptr [ESP+EBP+0x4]`、`PUSH EAX`：副本第「第 2 個參數」項當 0x4DC34 的第 4 個參數 |
| 0x4DC46、0x4DC6B-0x4DC6F | 第 4 個參數放進 DL，像素算成 `((像素 + 旋轉量) & 7) + DL`：這個 byte 是色帶的起點色號 |

第 2 個參數：0x21235 與 0x212C7 把施法函式的第 2 個參數（法術編號）載入 EDI，0x2125E、0x212F0 推入；0x20F90 推入使用效果的參數，這條路徑只在效果 0x14、0x18（0x20F5F、0x20F64）時走到，兩者的參數都是法術編號。

判斷：

- **第 1、2 項通過。** 只有開頭一次整段複製、排在第一個呼叫之前，之後只以索引讀副本，副本位址沒有傳出，是 `src_conventions.md`「唯讀資料的 const 與擺放」中「更長的是 `REP MOVSD`」的情形。做法同第 5、9、10、11、12 則。表的內容、長度、元素型別與意義都沒有變。
- **陣列長度用新的具名常數 `SPELL_OVERLAY_BLINK_SPELL_COUNT`（30），不寫字面值。** I:0001cd2c:1 目前以 `sizeof(<全域>)` 認領；全域刪除後點名檢查 4 只接受 header 的名稱，區域陣列不行（第 17、37 則）。這個 30 是有色帶起點的法術編號個數（0x00～0x1D），不是 `SPELL_COUNT`（36），也與同值的 `SPELL_CAST_FIGANI_SLOT_COUNT`（目標姿勢圖的槽數）無關，所以另立。ECX 的 7 是編譯器由 30 byte 拆出的 dword 數（餘 2 byte 由 `MOVSW` 補），src/ 中唯一的來源是陣列維度，與第 19 則 `SUMMON_VARIANT_E_SLOT_COUNT` 的認領方式相同。
- **第 3 項通過。** 依據見上；`target_idx_array` 是 byte 陣列的位址（0x1CE0C、0x1CE10），與兩個同族函式同名。
- **第 4 項通過。** 標籤與 `byte[30]` 型別保留，plate 描述的是資料本身與唯一讀者的用法，仍然正確。
- 區域陣列的名稱 `color_base` 由單位的靜態 review 把關；它與 0x4DC34 第 4 個參數的名稱一致，沒有矛盾。
- 初值中的 0x20 維持字面值：它與 `SPELL_HIT_TINT_RAMP_EARLY_SPELLS` 同值，但那是另一個函式的另一組色帶選擇，沒有共用的 asm 依據。
- 提出者的 fndiff 結果是 worktree 的建置結果，審核者沒有重做，由單位的完整路徑關卡把關。

**通過。**

## 套用的分工

審核者在主線做的：

- `src/include/anim.h` 新增 `enum spell_overlay_blink`（`SPELL_OVERLAY_BLINK_SPELL_COUNT = 30`）。單獨成立：建置通過，`eqcheck.py` `PASS[STRICT]`，`hash_check.py` 與 baseline 相同，點名 0 失敗。
- Ghidra 新增 `/fd2/anim/spell_overlay_blink`（1 byte），對齊報告沒有這個型別的列；已存檔並匯出快照。
- `program_info/anim.md` 說這個函式與這張表的三處：舊名 `..._mask_table` 改成現在的標籤名，「tint mask」改成色帶起點色號，「漸隱、alpha 由 7 遞減到 0」改成色帶輪替（0x1CDD3-0x1CDE8、0x4DC6B-0x4DC6F）。

主線的函式還以 `memcpy` 讀這個全域，先刪會讓建置不過；原型要與定義一起改名。所以以下由單位 fd2_animate_spell_overlay_blink 的改寫者在 worktree 接上主線後、放進同一個改寫 commit：

1. `src/anim/anicombt.c`：`uint8 color_base[SPELL_OVERLAY_BLINK_SPELL_COUNT]` 帶上述 30 個初值，刪掉 `memcpy`；定義的參數名與型別註解依第 3 項。函式標頭改掉「tint-mask byte table」「fades out」「caster_idx only forwarded to the stack check」，並把 anitab.c 區塊註解中仍成立的內容（初值在 0x52006、每個法術編號 0x00～0x1D 一個 byte、是 8 色色帶的第一個色號）移過來。
2. `src/include/anim.h`：刪除 extern 一行，原型依第 3 項。
3. `src/table/anitab.c`：刪除定義與區塊註解，原處留一段短註解（寫法同 0x51F15 那段）。
4. `src/gfx/blittile.c` 中 `fd2_tile_blit_24x24_with_tint_offset` 的標頭（第 569-571 行）寫著 color_base 取自這個全域：改成取自呼叫者的區域陣列 color_base（初值在 0x52006），依法術編號索引。只改這一句。意義沒有變，不必重看那個單位；它的 Ghidra plate 與標頭同文，由本單位合併後的對齊一併更新。
5. `rebuild_info/records/data/object2_00051ee5.md`：
   - 「設計」第一段的張數改成與表一致：3 張是 src/ 的全域（0x51EE5、0x51EED、0x51F96），其餘 7 張是區域陣列初值；現在寫的 5 與 5 漏了 0x51EF5。補上 0x52006（本請求）。
   - 設計表 0x52006 一列改成「`fd2_animate_spell_overlay_blink` 的區域陣列 color_base 的初值」，型別 `uint8[30]`。
   - 「0x52006 改名」一項與「型別、長度、邊界與依據」的條目：註明 src/ 沒有對應的全域，依據與 Ghidra 標籤名照舊。
   - 「元素數與複製長度以 `sizeof` 表示」中 0x1CD2C 那一點改成 `SPELL_OVERLAY_BLINK_SPELL_COUNT`，不再是 `memcpy` 的長度。
   - 「全域型別」表移除 00052006 一列。
   - 「Ghidra 標籤」表：舊名 `..._mask_table` 的刪除列不動；新增 00052006 `data_fd2_animation_spell_overlay_blink_color_base_table` 一列，處置「對應」，src/ 寫法「`fd2_animate_spell_overlay_blink` 的區域陣列 color_base 的初值」，依據 0001cd2c-0001cd3a；`ref:` 列不動。
   - 「決定」的 `local:fd2_animate_spell_overlay_blink:frame_idx` 列與「紀錄對應」的 I:0001cd2c:1：寫法改成 `SPELL_OVERLAY_BLINK_SPELL_COUNT`，說明改成「REP MOVSD 的次數 7：30 byte 區域陣列的 dword 部分，餘 2 byte 由 0x1CD3A 的 MOVSW 補；長度由陣列維度表示」。
   - 「個別決定」與「紀錄對應」的 M:0001cd38:R、M:0001cd3a:R 移除（block_range 不必被認領）。
   - 「套用」與「手動」是當時已執行的指示，不改。
6. `rebuild_info/records/classify/fd2_animate_spell_overlay_blink.tsv`：
   - I:0001cd2c:1 的 `target` 改成 `` `SPELL_OVERLAY_BLINK_SPELL_COUNT` ``（以 `python tools/data_design/transcribe.py --write` 轉錄），`note` 中 memcpy 長度的說法改成區域陣列的維度。
   - M:0001cd38:R 的 `target` 改成「資料區 0x52006 的 30 byte 色帶起點表（區域陣列 color_base 的初值）的前 28 byte」，M:0001cd3a:R 改成「同一張表的 +0x1C 起 2 byte」；`note` 不再寫成 src/ 的全域，`range` 照舊。區域陣列名不放進反引號。
   - M:0001cd38:W、M:0001cd3a:W、S:0001cde9:R、S:0001cd28:R 仍然成立，不必改。
7. `rebuild_info/records/data/data_fd2_battle_spell_bit_mask_lookup_table.md` 第 29 行：說的是 anitab.c 被刪的那段註解，改成新的短註解的說法，或刪掉那一句。
8. 改完後跑 `rollcall.py --overlap --transcribed` 與資料物件的點名，再走完整路徑的關卡。點名若因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`src/table/btltab.c` 說下一張表從 0x52006 開始的一句仍然正確；`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄。

沒有識別字改名，`rename.py` 沒有執行。

## 意義被推翻而受影響的函式

無。表的內容與意義沒有變，只是宣告的位置由全域改成區域陣列；「遮罩」與「淡出」的舊說法在資料物件設計時已翻案，還留在 src/ 的只有提出者單位自己的標頭。
