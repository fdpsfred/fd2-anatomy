# 43：fd2_get_attack_anim_pattern_for_weapon 的回傳值與 0x61955 指標表的元素改成 `const attack_anim_script *`

## 提議寫法

1. `src/include/table.h`：`fd2_get_attack_anim_pattern_for_weapon` 的原型改成 `const attack_anim_script *fd2_get_attack_anim_pattern_for_weapon(int weapon_type);`，後面的 `#pragma aux ... modify [eax ebx ecx edx]` 不變。
2. `src/include/table.h` 第 436 行的 extern 與 `src/table/btltab3.c` 第 572 行的定義：`data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 的元素型別從 `const uint8 *const` 改成 `const attack_anim_script *const`；btltab3.c 的 21 個初值改寫成 `(const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[N]`，N 照舊。腳本池本身維持 `const uint8[84]`（腳本是變長記錄）。
3. 連帶的改動：`src/table/table.c` 兩份實作的回傳型別跟著改（C 版拿掉去 const 的 `(uint8 *)` 轉型；組語版 `_body` 的宣告改成同一個回傳型別）；`src/anim/anicombt.c` 第 986 行（`fd2_animate_attack_hit_sequence`）拿掉 `(const attack_anim_script *)` 轉型；`tests/table/table.c` 的 `test_weapon_anim_deref` 把結果與期望值轉成同一型別後比較；`rebuild_info/records/data/object3_00060000.md` 第 223 行的型別欄與 `rest_anim_anicombt.md` 第 19 行的陳述改成現在成立的結論。

## 理由與 asm 位址（提出者）

- 0x4E52D-0x4E53D：`PUSH EBP`／`MOV EBP,ESP`／0x4E530 `MOV EBX,[EBP+8]`／0x4E533 `SHL EBX,2`／0x4E536 `MOV EAX,[EBX+0x61955]`／`POP EBP`／`RET`：回傳指標表 0x61955 的一個元素。表的 21 個元素都指向腳本池 0x619A9 中某一筆腳本的開頭（+0、+13、+26、+39、+56、+73）。
- 唯一的呼叫者 `fd2_animate_attack_hit_sequence` 在 0x1E9C9 CALL 之後，0x1E9D1 把回傳值存進 EDI；0x1E9D3 `MOVZX EAX,byte ptr [EAX]` 讀 +0 當步數，0x1EA63 讀 `[EDI+n*2+1]`、0x1EAB5 讀 `[EDI+n*2+2]`，正是 `attack_anim_script` 的 `step_count` 與 `steps[n].sprite_id`／`sfx_id`。
- 原版全程式只讀這張表，維持 const。指標寬度不變、轉型不產生指令，機器碼預期不變。
- 同族的查表函式已回傳有型別的指標（例如 `fd2_get_item_effect_entry` 回傳 `const item_effect *`）。

## 相關的 key

- 函式 `fd2_get_attack_anim_pattern_for_weapon` @ 0x4E52D（M:0004e536:R、S:0004e530:R）
- 全域 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` @ 0x61955、`data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b` @ 0x619A9
- struct `attack_anim_script`（`src/include/table.h`）
- 呼叫點 0x1E9C9（`fd2_animate_attack_hit_sequence`，M:0001e9d3:R）
- `rebuild_info/records/data/rest_anim_anicombt.md`「交出的事項」第 4 項；`object3_00060000.md`

## 提出者

單位 fd2_get_attack_anim_pattern_for_weapon 的改寫者（第 63 張），worktree 分支 rewrite/fd2_get_attack_anim_pattern_for_weapon，HEAD db7fd7e7。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動都由提出的單位在它的 worktree 做，不在主線先改（理由見「套用的分工」）。沒有改名，沒有意義被推翻的函式。

## 審核結果

審核者獨立讀了下列 asm 與資料：

- `fd2_get_attack_anim_pattern_for_weapon` 的全部 7 條指令（0x4E52D-0x4E53D），與提出者所寫相同：回傳的是 0x61955 + 4 × 參數處的 dword 的值（不是位址）。
- get_xrefs_to：0x61955 只有 0x4E536 一筆（DATA，讀取）；0x4E52D 只有 0x1E9C9 一筆呼叫（`fd2_animate_attack_hit_sequence`）。全程式沒有對這張表的寫入。
- read_memory 0x61955 起 168 byte：21 個 dword 依序是 0x619A9 ×3、0x619B6、0x619C3、0x619D0、0x619E1、0x619F2、0x619E1、0x619A9、0x619B6、0x619D0、0x619A9、0x619E1、0x619F2、0x619E1、0x619E1、0x619B6、0x619A9、0x619E1、0x619E1。腳本池 0x619A9 起：+0 步數 6（13 byte）→ +13 步數 6（13 byte）→ +26 步數 6（13 byte）→ +39 步數 8（17 byte）→ +56 步數 8（17 byte）→ +73 步數 5（11 byte），合計 84 byte。六個目標正好是六筆腳本的開頭（每筆長 1 + 2 × 步數，首尾相接），沒有指向腳本中段的元素。
- 呼叫端 0x1E9C5-0x1EABF：0x1E9C5 `MOVZX EAX,byte ptr [EAX]`（`item_effect.type`）推入、0x1E9C9 CALL、0x1E9CE `ADD ESP,4`、0x1E9D1 `MOV EDI,EAX`、0x1E9D3 `MOVZX EAX,byte ptr [EAX]` 存到 `[ESP+8]` 當迴圈上限（0x1EAA9 `CMP EBX,[ESP+8]`／0x1EAAD JGE）；0x1EAB5 `MOVZX EAX,byte ptr [EDI+EAX*2+2]` 與 0xFF 比較（0x1EABA-0x1EABF），0x1EA63 `MOVZX EAX,byte ptr [EDI+EAX*2+1]` 推給 0x15F0E 當精靈索引。EBX 是步序。所以回傳值只被當成「+0 步數、+1 起每步 2 byte（精靈、音效）」的記錄起點使用，與 `src/include/table.h` 的 `attack_anim_script`（`step_count` +0、`steps` +1，`attack_anim_step` 2 byte）完全相符，呼叫端讀不到池中別的位置。

判斷：

- 回傳值與表的每個元素都是指向一筆 `attack_anim_script` 的指標，宣告成 `const attack_anim_script *` 是型別的正確表達；表沒有寫入，元素與陣列都維持 const。腳本是變長記錄、宣告大小 3 不是一筆的長度，所以池本身維持 `const uint8[84]`、表的初值以 `&pool[N]` 轉型，這是 `rest_anim_anicombt.md` 已定的版面在指標上的延伸，不改任何欄位。
- 指標寬度不變，轉型不產生指令；改動對機器碼與資料的影響由單位在 worktree 以關卡確認（見下）。
- `fd2_animate_attack_hit_sequence` 第 986 行的轉型在改動後變成多餘的同型別轉型，拿掉不改指令；那個單位還沒有改寫、沒有 worktree，一行的刪除不會與它衝突，所以授權提出的單位一併拿掉。
- 提出者漏列的兩處，審核者補上：
  - `object3_00060000.md` 第 150 行（「## 設計」）「兩張指標表是 `const uint8 *const [N]`」也陳述了這張表的型別，要一併改。第 283 行在「## 交出的事項」、是當時的交辦事項，不改。
  - `src/table/btltab3.c` 第 529～553 行表的區塊註解說呼叫端「dereferences the returned pointer as a byte stream: step_count = p[0]; ... p[step*2+1] ... p[step*2+2]」，改型別後要改成以 `attack_anim_script` 的欄位說明；同一段的「indexed by weapon attack-pattern id (0..20)」與「MOV EAX,[EBX*4 + 0x61955]」與 asm 不符（索引是武器的道具種類，0x4E533 `SHL EBX,2`、0x4E536 `MOV EAX,[EBX+0x61955]`），提出者的交接筆記已列為要改，一併在這次改正。
- Ghidra：`attack_anim_script` 已在 `/fd2/table`（3 byte），struct 沒有變，不必建型別。函式的回傳型別由這個單位的 Ghidra 對齊（`ghidra_sync.py apply` 的 `return-type`）依 src/ 寫入。0x61955 的資料型別（現在是 `uchar *[21]`）不在 `ghidra_sync.py apply` 的範圍、`finish` 的 `ghidra_align.py --only` 也不比全域，見「套用的分工」第 7 項；審核者沒有改 Ghidra（主線的 src/ 還是 `uint8 *`，先改會讓兩邊在合併前不一致）。

**通過。**

## 套用的分工

header 單獨改會讓主線建置不過：extern 與 `btltab3.c` 的定義型別不同、`table.c` 回傳 `uint8 *`。連帶的 `.c` 改動屬於 src/，要在 worktree 走關卡（提出者的 worktree 已把 `table.c` 改寫成兩份實作，主線改同一段也會衝突）。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra，沒有遊戲函式改名（`rename.py` 沒有執行）。

由單位 fd2_get_attack_anim_pattern_for_weapon 的改寫者在 worktree 放進改寫的 commit 的：

1. `src/include/table.h`：原型改成 `const attack_anim_script *fd2_get_attack_anim_pattern_for_weapon(int weapon_type);`（`#pragma aux` 行不變）；extern 改成 `extern const attack_anim_script *const data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21[21]; /* 0x61955 */`。`attack_anim_script` 定義在同一個 header 的前面（第 395～398 行），不必調整順序。
2. `src/table/btltab3.c`：定義的元素型別同上，21 個初值改成 `(const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[N]`，N 與行註解照舊；區塊註解改正上一節所列兩處。
3. `src/table/table.c`：C 版回傳型別改成 `const attack_anim_script *`、直接回傳表的元素（不轉型）；組語版 `fd2_get_attack_anim_pattern_for_weapon_body` 的宣告與外層定義的回傳型別改成同一個型別。
4. `src/anim/anicombt.c` 第 986 行：拿掉 `(const attack_anim_script *)`，其餘不動。
5. `tests/table/table.c` 的 `test_weapon_anim_deref`：結果與期望值用同一型別（`const attack_anim_script *`，期望值由 `&pool[0x619B6 - 0x619A9]` 轉型）比較；內容檢查改以欄位寫（`step_count` 6、`steps[0].sprite_id` 6、`steps[0].sfx_id` 3、`steps[1].sprite_id` 7，與原本檢查的 4 個 byte 相同）。單元測試照 `unit_scope.py check ... --run` 執行。
6. 資料物件紀錄（行號是主線 874774d0 的；「## 交出的事項」「## 套用」不改）：
   - `object3_00060000.md` 第 150 行：改成腳本池維持 `const uint8[84]`，`data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 是 `const attack_anim_script *const [21]`（元素指向一筆變長腳本的開頭，依據 0x4E536、0x1E9D1-0x1E9D3、0x1EA63、0x1EAB5），`data_fd2_chapter_cutscene_event_script_ptr_table_106` 仍是 `const uint8 *const [106]`。
   - `object3_00060000.md` 第 223 行的型別欄改成 `const attack_anim_script *const [21]`。
   - `rest_anim_anicombt.md` 第 19 行：指標表與回傳型別是 `const attack_anim_script *`、呼叫端直接存取欄位，刪掉「轉型後存取」與「交給逐函式改寫」的說法。
7. Ghidra 0x61955 的資料型別：合併之後這個單位的 Ghidra 對齊要把它改成 `/fd2/table/attack_anim_script *[21]`（84 byte，標籤與註解不動），以 `ghidra_align.py`（完整比對）確認報告中沒有這個全域的列。這一步不在現有的對齊步驟中，已回報給問題帳本（process），由編排者決定由誰在何時做。
8. 改完後照常建置並走關卡：fndiff、asm_align、code_compare、時序計數與 func_io（規格用 `pointer`，型別改動不影響），預期機器碼不變；rollcall `--overlap --transcribed`、`transcribe.py --complete --settled`、`renames.py` 結束碼都要是 0。

不改的：`tools/src_refine/data/`、`tools/data_emit/data/` 下的 json 是先前階段的產出紀錄；`ghidra_snapshot/` 隨 Ghidra。Ghidra 0x61955 的 PRE 與 PLATE 註解還寫「indexed by weapon attack-pattern id」「byte stream」等舊說法，與第 7 項的資料型別一起回報（process）。

## 意義被推翻而受影響的函式

無。回傳值、表與腳本的意義都沒有變，只是把已定的 `attack_anim_script` 版面寫進指標型別。
