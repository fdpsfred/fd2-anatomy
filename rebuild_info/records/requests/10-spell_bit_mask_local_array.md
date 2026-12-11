# 10：0x52024 的位元遮罩表改成 fd2_grant_spell_to_char 的區域陣列初值

## 提議寫法

刪除全域 `data_fd2_battle_spell_bit_mask_lookup_table`（0x52024，8 byte `{1,2,4,8,0x10,0x20,0x40,0x80}`），改成 `fd2_grant_spell_to_char` 中帶初值的區域陣列 `uint8 bit_mask[8] = { 1, 2, 4, 8, 0x10, 0x20, 0x40, 0x80 };`（worktree 的 commit a9bb0259 已寫好）。要改的地方：

1. 刪掉 `src/include/spell.h` 第 136 行的 `extern const uint8 data_fd2_battle_spell_bit_mask_lookup_table[8];`。
2. 刪掉 `src/spell/spellsel.c` 第 64-71 行的定義與它前面的區塊註解。
3. `src/table/anitab.c` 第 80 行註解「the table ends where data_fd2_battle_spell_bit_mask_lookup_table begins (0x52024)」改成指向 `fd2_grant_spell_to_char` 的區域陣列初值。
4. 資料物件紀錄 `rebuild_info/records/data/data_fd2_battle_spell_bit_mask_lookup_table.md`：Ghidra 標籤保留，處置由「同名」改成「對應」，src/ 寫法改為 `fd2_grant_spell_to_char` 的 `bit_mask`。
5. `classify/fd2_grant_spell_to_char.tsv` 的 M:0001d7b7:R 與 M:0001d7b8:R 的 `target` 改成區域陣列 `bit_mask` 的初值。

刪除放在本單位 worktree 的改寫 commit 中，header、spellsel.c、anitab.c 與紀錄在同一個 commit。做法與第 5 則請求相同。

## 理由與 asm 位址（提出者）

- Ghidra get_xrefs_to(0x52024) 只有兩筆，都在 `fd2_grant_spell_to_char`：0x1D7B2（取位址，`MOV ESI,0x52024`）與 0x1D7B7（MOVSD 讀取）。
- 0x1D7B0 `MOV EDI,ESP` 加上 0x1D7B7、0x1D7B8 的兩個 MOVSD，把這 8 byte 整段複製到框架 −0x1C，之後只有 0x1D7FF 的 `OR BL,[ESP+EDX]` 讀這份副本。這是 WPP386 對帶初值區域陣列的編法（`original_compiler.md`「記憶體模型」），`src_conventions.md`「唯讀資料的 const 與擺放」規定這種讀法要寫成那個函式中帶初值的區域陣列。
- 緊接在後面的 0x5202C 也是另一個函式的區域陣列初值（`hop_rows`，第 5 則請求），符合編譯器依函式順序把初值放進 `_DATA` 的排列。
- 實測：主線原本的逐項複製寫法編出的指令與原版不同（code_compare 顯示 0x3120F 起的多條指令被替換）；改成帶初值的區域陣列後，本體 `PUSH 0x20` … `MOV [ECX+EAX+0x1A],BL` 與原版 0x1D79C-0x1D802 逐條相同。全域定義還留著時已沒有引用，卻仍佔 `_DATA` 的 8 byte，code_compare 顯示 `data_fd2_battle_spell_bit_mask_lookup_table` 與 `___Argc` 兩個資料區段不同。
- 資料物件紀錄當初的設計（保留全域、維持逐項複製）把 0x52024 當成具名的全域表，與上述 asm 及 `src_conventions.md` 矛盾。read_memory 0x52024 = `01 02 04 08 10 20 40 80`。

## 相關的 key

`fd2_grant_spell_to_char` 的 M:0001d7b7:R、M:0001d7b8:R、M:0001d7b7:W、M:0001d7b8:W、S:0001d7ff:R；資料物件紀錄 `rebuild_info/records/data/data_fd2_battle_spell_bit_mask_lookup_table.md`（Ghidra 標籤 00052024 各列）。

## 提出者

單位 fd2_grant_spell_to_char 的改寫者（第 36 張）。worktree 分支 rewrite/fd2_grant_spell_to_char，HEAD a9bb0259。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_grant_spell_to_char`（0x1D79C-0x1D806）的全部指令，以及 0x52024 的引用與內容。

- get_xrefs_to 0x52024 只有兩筆：0x1D7B2（DATA，取位址）與 0x1D7B7（READ），都在本函式；全程式沒有別的指令引用這 8 byte。
- read_memory 0x52024 起 8 byte 是 `01 02 04 08 10 20 40 80`，與 worktree 中 `bit_mask` 的初值逐 byte 相同。

| 位址 | 內容 |
| --- | --- |
| 0x1D79C-0x1D7A1 | 堆疊探測 `PUSH 0x20`／`CALL 0x36CD7` |
| 0x1D7A6-0x1D7A9 | 保存 EBX、ESI、EDI，`SUB ESP,0x10`：ESP 為入口 −0x1C |
| 0x1D7AC | `MOV EBX,[ESP+0x24]`：第 2 個參數 spell_id |
| 0x1D7B0-0x1D7B8 | `MOV EDI,ESP`、`MOV ESI,0x52024`、兩個 `MOVSD`：8 byte 複製到框架 [ESP+0]～[ESP+7]，排在讀第 1 個參數（0x1D7B9）之前 |
| 0x1D7B9-0x1D7CF | char_idx×0x50 加上 [0x53A45]（`data_fd2_battle_runtime_char_array_ptr`），存到 [ESP+8] |
| 0x1D7D3-0x1D7E2 | 有號除以 8（SAR／SHL／SBB／SAR 3），結果在 ECX |
| 0x1D7E4-0x1D7F3 | 8 寫到 [ESP+0xC]，`IDIV` 取有號餘數，結果在 EDX |
| 0x1D7FB-0x1D802 | `MOV BL,[ECX+EAX+0x1A]`、`OR BL,[ESP+EDX]`（讀框架副本的第 EDX 項）、`MOV [ECX+EAX+0x1A],BL` |
| 0x1D806 | `JMP 0x114FF`：共用結尾 |

判斷：

- 函式對 0x52024 只有開頭的一次整段複製（`MOV EDI,ESP`／`MOV ESI,<表>`／`MOVSD`×2），之後只以索引讀框架上的副本；副本的位址沒有傳給別的函式，資料區的表也沒有被直接以索引讀取。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」的情形，應寫成那個函式中帶初值的區域陣列；`original_compiler.md` 也把不帶 `REP` 的 `MOVSD` 列為帶初值的區域陣列的編法之一。複製排在函式本體的其他工作之前，與「宣告時帶初值」相符。
- 這與第 5 則（0x5202C 等四張表）、第 9 則（0x5204A）是同一種做法。全域是重建時為了放資料而造的，改寫後沒有引用，依同一條規定不保留。資料物件紀錄「設計」第 3、4 項（去掉 `static`、在 `spell.h` 加 `extern const`）與「後續事項 325」的處置因此被本請求取代；表的內容、長度、元素型別與「唯讀」的認定不變。
- Ghidra 的標籤 `data_fd2_battle_spell_bit_mask_lookup_table` 與型別 `byte[8]` 照舊：這 8 byte 在原版確實是資料區的一個獨立項目，不需要改 Ghidra；紀錄的處置寫成「對應」。
- 區域陣列的名稱 `bit_mask` 是區域變數，由單位的靜態 review 把關，本請求不裁決；它與上表讀到的用法沒有矛盾。
- 提出者所說的建置結果（本體與原版逐條相同、全域留著時資料區段不同）是 worktree 的建置結果，審核者沒有重做；刪除後初值在 `_DATA` 的位置是否回到 0x52024，由單位自己的關卡把關。

**通過。**

## 套用的分工

改到 code 或 data（刪除 `_DATA` 的 8 byte，並改變 `fd2_grant_spell_to_char` 的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的 `fd2_grant_spell_to_char` 還以逐項複製讀這個全域，先在主線刪除會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra、沒有識別字改名（`rename.py` 沒有執行）。

由單位 fd2_grant_spell_to_char 的改寫者在 worktree 放進同一個改寫 commit 的：

1. 刪除 `src/include/spell.h` 的 `extern const uint8 data_fd2_battle_spell_bit_mask_lookup_table[8];` 一行；刪除 `src/spell/spellsel.c` 的定義與它前面的區塊註解。
2. `src/table/anitab.c` 中 `data_fd2_animation_spell_overlay_blink_color_base_table` 區塊註解的最後一句改成說明 0x52024 起的 8 byte 是 `fd2_grant_spell_to_char` 的區域陣列 `bit_mask` 的初值。`rebuild_info/records/data/object2_00051ee5.md` 中引用這段註解原文的地方（第 177 行附近的程式碼區塊）跟著改；第 47 行以 Ghidra 標籤名稱呼 0x52024，可補上「`fd2_grant_spell_to_char` 的區域陣列初值」。`object2_0005202c.md` 第 38 行與 `functions/fd2_grant_spell_to_char.md` 第 19 行以 Ghidra 標籤稱呼這個位址，說法仍然正確，可不改。
3. `rebuild_info/records/data/data_fd2_battle_spell_bit_mask_lookup_table.md`：
   - 「設計」改寫成：0x52024 起 8 byte 是 `fd2_grant_spell_to_char` 的區域陣列 `bit_mask` 的初值，src/ 沒有對應的全域（依據本請求第 10 則）；刪掉「去掉 `static`、加 `extern const`」與「逐項複製寫法不在本設計範圍」兩項。除數 8 保留字面的那一項不變，但其中「改寫成 `sizeof(data_fd2_battle_spell_bit_mask_lookup_table)`」的說法改成 `sizeof(bit_mask)`（理由相同：`sizeof` 是無號）。
   - 「型別、長度、邊界與依據」的「宣告成 `const`」改成區域陣列初值的說法（區域陣列本身不宣告 `const`，與第 5、9 則相同）；「與 src/ 的初值相同」照舊成立。
   - 「套用」改成與刪除後的 src/ 相符（Ghidra 的三項不變）。
   - 「Ghidra 標籤」表 00052024 的標籤列：處置改「對應」，src/ 寫法欄寫「`fd2_grant_spell_to_char` 的區域陣列 `bit_mask` 的初值」；兩筆 `ref:` 列不動。
   - 「後續事項 325」是當時的處置，保留，後面加一句「全域的部分由請求第 10 則取代」。
4. `rebuild_info/records/classify/fd2_grant_spell_to_char.tsv`：
   - M:0001d7b7:R 的 `target` 改成「資料區 0x52024 的 8 byte 表（區域陣列 `bit_mask` 的初值）的第 0～3 byte」，M:0001d7b8:R 改成同一張表的第 4～7 byte（與第 5 則對 0x5202C 的 M:0001df75:R 寫法一致；MOVSD 不是直接位址，不必寫 Ghidra 標籤）。
   - M:0001d7b7:W 的 `note` 中「src/ 的 bit_mask_table[8]」改成 `bit_mask[8]`；I:0001d7e4:1 的 `note` 中「src/spell/spellsel.c 的 static 陣列 data_fd2_battle_spell_bit_mask_lookup_table」改成「區域陣列 `bit_mask` 的初值」；S:0001d7cf:W、S:0001d7f7:R 的「src/ 的 pChar」跟著 worktree 的區域變數名改成 `unit`。
5. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`tools/src_refine/data/baseline_hash.txt` 的歷史註解、`.scratch/src-ghidra-refine-run/` 下的清單與議題是先前階段的產出紀錄。`tools/data_design/test_data_design.py`、`test_transcribe.py` 以資料物件單位名稱（紀錄檔名）與 Ghidra 標籤引用這個名字，兩者都還在，不受影響。知識庫沒有引用這個全域名。

## 意義被推翻而受影響的函式

無。表的內容、索引與元素的意義（第 n 項是 1<<n 的位元遮罩）都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_grant_spell_to_char` 是唯一的使用者，就是提出者的單位。
