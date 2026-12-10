# 5：fd2_blit_glyph_1bpp_with_outline 的 bg_color 改成 uint32；法術命中與彈道動畫的四張表改成區域陣列初值

## 提議寫法

1. `fd2_blit_glyph_1bpp_with_outline`（0x4EA2A）第 7 個參數 `bg_color` 的型別由 `uint16` 改成 `uint32`：`src/include/gfx.h` 的原型與 `src/gfx/blitspr.c` 的定義；`#pragma aux fd2_blit_glyph_1bpp_with_outline modify [eax ebx ecx edx]` 不變。
2. 四張「函式開頭整段複製到框架」的表改成區域陣列初值，刪除對應的全域：`src/include/anim.h` 的四行 `extern` 與 `src/table/anitab.c` 的四個定義和它們前面的區塊註解。Ghidra 的標籤保留，處置由「同名」改成「對應」。資料物件紀錄 `rebuild_info/records/data/object2_00051ee5.md`（00051f33、00051f54、00051f75 各列）與 `object2_0005202c.md`（0005202c 各列）跟著改。刪除放在本單位 worktree 的改寫 commit（header、anitab.c 與資料物件紀錄同一個 commit）。

   | 全域 | 位址 | 大小 | 改成 |
   | --- | --- | --- | --- |
   | `data_fd2_animation_spell_sprite_offset_table` | 0x51F33 | 33 | `fd2_animate_spell_impact_per_target` 的 `uint8 first_sprite[33]` |
   | `data_fd2_animation_spell_frame_count_table` | 0x51F54 | 33 | 同函式的 `uint8 frame_count[33]` |
   | `data_fd2_animation_spell_sfx_id_table` | 0x51F75 | 33 | 同函式的 `uint8 frame0_sfx[33]` |
   | `data_fd2_animation_spell_projectile_y_offset_table` | 0x5202C | 25 | `fd2_animate_spell_projectile_paths` 的 `uint8 hop_rows[25]` |

## 理由與 asm 位址（提出者）

第 1 項：

- 這個函式的呼叫點全程式只有兩個，都在 `fd2_display_dialog_scene`：0x16119（數字）與 0x16477（字形）。原版兩處都以 0x160F5／0x1645F 的 `PUSH dword ptr [ESP+0x50]` 把呼叫者自己的第 7 個參數槽整個 dword 推入，沒有 MOVZX。
- 原型是 `uint16` 時，重建版兩處都編成 `MOVZX EAX,word ptr [ESP+0x50]`／`PUSH EAX`（或經 EDI），每畫一個字多一條指令；`fd2_display_dialog_scene` 是時序敏感函式，計數會不相等。在呼叫端去掉 `(uint16)` 轉型沒有用（引數仍轉成 uint16）。
- 提出者在 src 的副本上把原型改成 `uint32` 實測：兩處都變成 `PUSH dword ptr [ESP+0x50]`，與原版相同。
- 被呼叫端（手寫組語，0x4EA5F-0x4EA62）是 `MOV EAX,dword ptr [EBP+0x20]`／`MOV byte ptr [0x627A6],AL`：讀整個 dword、只用低 byte，和第 5、6 個參數（0x4EA4F-0x4EA5A，已宣告成 `uint32`）的讀法相同。
- 把 `fd2_display_dialog_scene` 自己的 `glyph_bg_color` 改成 `uint16` 不可行：它有數十個呼叫者，傳變數的呼叫點會多出擴展指令。

第 2 項：

- 原版對這四個位址的引用都只有函式開頭的整段複製，之後只讀框架上的副本。`fd2_animate_spell_impact_per_target`：0x1C4E4-0x1C4F4（0x51F33 到 [ESP+0x48]）、0x1C4F5-0x1C503（0x51F54 到 [ESP]）、0x1C504-0x1C514（0x51F75 到 [ESP+0x24]），讀副本在 0x1C647、0x1C650、0x1C66F、0x1C67B。`fd2_animate_spell_projectile_paths`：0x1DF69-0x1DF77（0x5202C 到 [ESP]，排在 0x1DF78 的空佇列檢查之前），讀副本在 0x1E09A。
- Ghidra 的 get_xrefs_to 對四個位址各只有兩筆，都在上述函式。
- 這是 WPP386 對帶初值的區域陣列的編法（`rebuild_info/src_conventions.md`「唯讀資料的 const 與擺放」、`rebuild_info/original_compiler.md`「記憶體模型」）。保留全域而寫 memcpy 時重建版是呼叫 memcpy，框架與探測量也不同。
- worktree 的 commit ba211d60、68002f7c 已把兩個函式改成帶初值的區域陣列，重建版開頭的指令與原版相同；四個全域在 worktree 的 src/ 已沒有任何引用，刪除會讓 anitab.c 中它們後面的資料往前移。

## 相關的 key

- 第 1 項：`fd2_display_dialog_scene` 第 7 個參數的資料物件紀錄 `rebuild_info/records/data/param_fd2_display_dialog_scene_6.md`（依據 000160f5、0001645f；提出者寫成 `_7.md`，那一份是第 8 個參數行距）；`fd2_blit_glyph_1bpp_with_outline` 的 M:0004ea62:W（依據 0004ea5f）。
- 第 2 項：`fd2_animate_spell_impact_per_target` 的 I:0001c4e4:1、I:0001c4f5:1、I:0001c504:1 與 M:0001c4f2:R、M:0001c4f4:R、M:0001c501:R、M:0001c503:R、M:0001c512:R、M:0001c514:R；`fd2_animate_spell_projectile_paths` 的 I:0001df69:1、M:0001df75:R、M:0001df77:R；資料物件紀錄 `object2_00051ee5.md` 與 `object2_0005202c.md`。

## 提出者

單位 fd2_load_save_and_init_engine 的改寫者（第 64 張）。worktree 分支 rewrite/fd2_load_save_and_init_engine，HEAD be3d6b53。

## 狀態

通過（兩項全部）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_blit_glyph_1bpp_with_outline`（0x4EA2A-0x4EAE5）、`fd2_display_dialog_scene`（0x15F84-0x164E7）、`fd2_animate_spell_impact_per_target`（0x1C4CC-0x1C75D）、`fd2_animate_spell_projectile_paths`（0x1DF58-0x1E0DA）的全部指令，以及四個資料位址的引用與內容。

### 第 1 項：bg_color 的型別

| 位址 | 內容 |
| --- | --- |
| 0x15F8E-0x15F92 | `fd2_display_dialog_scene` 保存 4 個暫存器、`SUB ESP,0x24`：第 1 個參數在 [ESP+0x38]，第 4～9 個在 +0x44、+0x48、+0x4C、+0x50、+0x54、+0x58 |
| 0x160F5-0x16101 | 四條 `PUSH dword ptr [ESP+0x50]`：每推一次 ESP 少 4，依序推入的是呼叫者自己的第 7（+0x50）、第 6（+0x4C）、第 5（+0x48）、第 4（+0x44）個參數槽，四個都是整個 dword、沒有任何擴展指令 |
| 0x16105-0x1611E | `PUSH EBP`（目的位址）、數字字元減 0x30 後 `PUSH EAX`、`PUSH dword ptr [0x53a75]`（字型）、`CALL 0x4EA2A`、`ADD ESP,0x1C`：7 個 dword 引數 |
| 0x1645F-0x1647C | 一般字形的路徑，同樣四條 `PUSH dword ptr [ESP+0x50]`，再 `PUSH EBP`、`PUSH EAX`、`PUSH dword ptr [0x53a75]`、`CALL 0x4EA2A`、`ADD ESP,0x1C` |
| 0x4EA46-0x4EA49 | 被呼叫端：第 4 個參數 `MOV EAX,[EBP+0x14]`／`MOV [0x627a3],AX`（讀 dword、存低 16 bit） |
| 0x4EA4F-0x4EA5A | 第 5、6 個參數：`MOV EAX,[EBP+0x18]`／`MOV [0x627a5],AL`、`MOV EAX,[EBP+0x1c]`／`MOV [0x627a7],AL`（讀 dword、存低 byte） |
| 0x4EA5F-0x4EA7C | 第 7 個參數：`MOV EAX,dword ptr [EBP+0x20]`／`MOV [0x627a6],AL`，之後 0x4EA70 `OR AL,AL`、0x4EA74-0x4EA7C 把 AL 複製成 4 個 byte；只用到低 byte，讀的是整個 dword |

判斷：

- get_function_callers 對 0x4EA2A 只有 `fd2_display_dialog_scene`，呼叫點就是 0x16119 與 0x16477 兩個。
- 呼叫端把第 4～7 個引數以完全相同的方式推入（整個 dword 原樣轉送），被呼叫端對第 5、6、7 個參數的讀法也完全相同（讀 dword、用低 byte）。第 4～6 個參數在 src/ 已是 `uint32`，第 7 個單獨宣告成 `uint16` 沒有 asm 依據：兩端都沒有任何一條指令把它當 16 bit 處理。`uint32` 與兩端的指令一致，與 `fd2_display_dialog_scene` 自己的第 7 個參數（`uint32 glyph_bg_color`，原樣轉送）也一致。`phase1_followups.tsv` 第 93 則（第 1 階段對 0x4EA5F 的觀察）已指出同一件事。
- 參數的意義（背景填色的色盤索引、0 表示不填）沒有變，只是寬度的宣告改正。
- 「原型是 uint16 時重建版多一條 MOVZX、改成 uint32 後與原版相同」是提出者在 worktree 的建置結果，審核者沒有重做；它由單位自己的時序關卡與機器碼比對把關，不影響本項結論。

**第 1 項通過。**

### 第 2 項：四張表

對四個位址的引用（get_xrefs_to）與內容（read_memory）：

| 位址 | 引用 | 內容 |
| --- | --- | --- |
| 0x51F33 | 0x1C4ED（取位址）、0x1C4F2（讀） | 33 byte：`31 31 31 31 40 40 40 40 4c 57 31 31 31 39 39 39 39 b7 7e 93 cc d9 aa 31 31 bf 8a 9e 31 31 00 00 40` |
| 0x51F54 | 0x1C4FC、0x1C501 | 33 byte：`08 08 08 08 0a 0a 0a 0a 0b 1b 08 08 08 07 07 07 07 08 0c 0b 0d 0d 0d 08 08 0d 09 0c 08 08 00 00 0a` |
| 0x51F75 | 0x1C50D、0x1C512 | 33 byte：`06 06 06 06 09 09 09 09 0a 0e 00 00 00 0c 0c 0c 0c 06 07 08 04 04 03 00 00 05 03 02 00 00 00 00 09` |
| 0x5202C | 0x1DF70、0x1DF75 | 25 byte：`0f 0f 0f 0f 07 03 01 00 00 01 03 07 0f 0f 0b 09 08 08 09 0b 0f 0f 0f 0f 0f` |

全程式沒有別的指令引用這四個位址。worktree 的 `src/anim/anicombt.c`（HEAD be3d6b53）四個區域陣列的初值與上表逐 byte 相同。

`fd2_animate_spell_impact_per_target`：

| 位址 | 內容 |
| --- | --- |
| 0x1C4CC-0x1C4DD | 堆疊探測 `PUSH 0xa0`／`CALL 0x36CD7`；保存 EBX、ESI、EDI、EBP；`SUB ESP,0x74`；`MOV EBP,[ESP+0x8c]`（第 1 個參數，法術編號） |
| 0x1C4E4-0x1C4F4 | `MOV ECX,8`、`LEA EDI,[ESP+0x48]`、`MOV ESI,0x51f33`、`REP MOVSD`、`MOVSB`：33 byte 複製到框架 +0x48 |
| 0x1C4F5-0x1C503 | `MOV ECX,8`、`MOV EDI,ESP`、`MOV ESI,0x51f54`、`REP MOVSD`、`MOVSB`：33 byte 複製到框架 +0 |
| 0x1C504-0x1C514 | `MOV ECX,8`、`LEA EDI,[ESP+0x24]`、`MOV ESI,0x51f75`、`REP MOVSD`、`MOVSB`：33 byte 複製到框架 +0x24 |
| 0x1C647 | `CMP byte ptr [ESP+EBP+0x24],0`：第 0 畫格（0x1C643 `TEST EDI,EDI`）以法術編號讀 +0x24 的副本，0 就不播音效 |
| 0x1C64E-0x1C65C | `PUSH 1` 之後 `MOVZX EAX,byte ptr [ESP+EBP+0x28]`（多推了一個 dword，仍是 +0x24 的副本）、`PUSH EAX`、`PUSH dword ptr [0x53b13]`、`CALL 0x25A96`：副本的元素是法術音效庫的樣本索引 |
| 0x1C66F-0x1C675 | `MOVZX EAX,byte ptr [ESP+EBP]`、`CMP EDI,EAX`、`JGE`：+0 的副本是畫格數 |
| 0x1C67B-0x1C68E | `MOVZX EAX,byte ptr [ESP+EBP+0x48]`、`ADD EAX,EDI`、`MOV EAX,[EDX+EAX*4+6]`（EDX = [0x53ad1]）：+0x48 的副本是第 0 畫格在精靈表中的索引 |

`fd2_animate_spell_projectile_paths`：

| 位址 | 內容 |
| --- | --- |
| 0x1DF58-0x1DF66 | 堆疊探測 `PUSH 0x4c`／`CALL 0x36CD7`；保存 4 個暫存器；`SUB ESP,0x20` |
| 0x1DF69-0x1DF77 | `MOV ECX,6`、`MOV EDI,ESP`、`MOV ESI,0x5202c`、`REP MOVSD`、`MOVSB`：25 byte 複製到框架 +0 |
| 0x1DF78-0x1DF7F | `CMP dword ptr [0x53ec4],0`／`JZ` 到共用結尾：複製排在空佇列檢查之前，佇列是空的也照樣複製 |
| 0x1E089-0x1E0A7 | `IDIV`（i 除以 4 的餘數）、`LEA EAX,[EDX+EBP]`（加畫格編號，畫格 0～21、餘數 0～3，索引最大 24）、`MOVZX EAX,byte ptr [ESP+EAX]` 讀副本、`SUB EAX,3`、`IMUL EAX,EAX,0x1c8`：元素減 3 後乘工作區列距，是彈道在這個畫格的列位移 |

判斷：

- 兩個函式對這四張表都只有開頭的整段複製（`MOV ECX,n`、取框架位址到 EDI、`MOV ESI,<表>`、`REP MOVSD`、`MOVSB`），之後只以索引讀框架上的副本；沒有任何指令以索引直接讀資料區的表，副本的位址也沒有傳給別的函式。這是帶初值的區域陣列的編法，與 `object2_00051ee5.md` 開頭對整個 0x51EE5～0x52023 區段的認定（「每一張都是某個函式的區域陣列初值」）相同，也與第 4 則請求（0x526D7）和 `src/anim/anispell.c` 六張表是同一種做法。原始碼中這些 byte 是區域陣列的初值；全域是重建時為了放資料而造的，改寫後沒有引用，依 `src_conventions.md`「唯讀資料的 const 與擺放」不保留。
- 複製排在 0x1DF78 的檢查之前、三段複製排在函式的第一個呼叫（0x1C517）之前，都與「宣告時帶初值」相符，不是函式本體中途的 memcpy。
- Ghidra 的標籤與 `byte[33]`、`byte[25]` 型別照舊：這些 byte 在原版確實是資料區的獨立項目，不需要改 Ghidra；紀錄的處置寫成「對應」。
- 四個區域陣列的名稱（`first_sprite`、`frame_count`、`frame0_sfx`、`hop_rows`）是區域變數，由單位的靜態 review 把關，本請求不裁決；它們與上表讀到的用法沒有矛盾。

**第 2 項通過。**

### 套用的分工

兩項都改到 code 或 data（第 1 項改變 `fd2_display_dialog_scene` 兩個呼叫點的指令，也可能改變 `fd2_blit_glyph_1bpp_with_outline` 本體的指令；第 2 項刪除 `_DATA` 的 116 byte），依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的 `fd2_animate_spell_impact_per_target` 與 `fd2_animate_spell_projectile_paths` 目前還以 memcpy 讀這四個全域，先在主線刪除會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra、沒有識別字改名（`rename.py` 沒有執行）。

由單位 fd2_load_save_and_init_engine 的改寫者在 worktree 接上主線後、放進改寫 commit 的：

1. `src/include/gfx.h` 的原型與 `src/gfx/blitspr.c` 的定義：`uint16 bg_color` 改成 `uint32 bg_color`；`src/dialog/dialog.c` 兩個呼叫點的 `(uint16)glyph_bg_color` 去掉轉型。`fd2_blit_glyph_1bpp_with_outline` 是另一個單位（同名單位，尚未改寫），它在主線的本體還是 C：型別改了以後它的機器碼若不同，會列在機器碼比對的受影響函式中，照關卡處理（它是手寫組語函式，送件時的計數規格檢查也適用）；本體的寫法不在本請求的範圍，留給它自己的單位。
2. `rebuild_info/records/data/param_fd2_display_dialog_scene_6.md` 第 36 行提到的「`fd2_blit_glyph_1bpp_with_outline` 的 `uint16 bg_color`」改成 `uint32 bg_color`。`.scratch/src-ghidra-refine-run/phase1_followups.tsv` 第 93 則的後半（第 7 個參數宣告成 uint16）隨之完成；前半（本體以欄位判斷而不是 AL）仍屬於 `fd2_blit_glyph_1bpp_with_outline` 的單位。
3. 刪除 `src/include/anim.h` 的四行 `extern`（0x51F33、0x51F54、0x51F75、0x5202C）；刪除 `src/table/anitab.c` 的四個定義與各自前面的區塊註解，並改掉留下來的註解中指名這四個全域的句子（例如其他表的註解中「next table」「next distinct table」的說法）。
4. `rebuild_info/records/data/object2_00051ee5.md`：設計中列出全域的表（0x51F33、0x51F54、0x51F75 三列）與說明這三張表的段落改成「`fd2_animate_spell_impact_per_target` 的區域陣列 `first_sprite`／`frame_count`／`frame0_sfx` 的初值」；「全域型別」表移除 00051f33、00051f54、00051f75 三列；「Ghidra 標籤」表這三列的處置由「同名」改「對應」、src/ 寫法欄寫對應的區域陣列初值；「套用」中關於這三行 `extern` 與三條 memcpy 的敘述改成與刪除後的 src/ 相符；設計開頭「10 個全域」等計數跟著改。
5. `rebuild_info/records/data/object2_0005202c.md`：說明 0x5202C 的段落、「全域型別」表的 0005202c 一列（移除）、「Ghidra 標籤」表的 0005202c 一列（處置改「對應」，src/ 寫法欄寫「`fd2_animate_spell_projectile_paths` 的區域陣列 `hop_rows` 的初值」），計數跟著改；`ref:0001df75`、`ref:0001df77` 三列是 Ghidra 的引用，不動。
6. `rebuild_info/records/classify/fd2_animate_spell_impact_per_target.tsv` 與 `fd2_animate_spell_projectile_paths.tsv` 中以反引號引用這四個全域名的列（「相關的 key」所列）：全域不存在後，`target` 與 `note` 改成中性寫法或區域陣列的寫法，使點名（`--transcribed`、named 識別字要在 header 的檢查）通過；`## 紀錄對應` 有認領這些 key 的資料物件紀錄一併改。
7. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。

不改的：

- Ghidra：四個標籤與型別保留，沒有變更。`fd2_blit_glyph_1bpp_with_outline` 在 Ghidra 的簽章目前還沒有對齊（參數名稱是自動名稱），由它自己的單位在 Ghidra 對齊佇列依 src/ 寫入，屆時第 7 個參數就是 `uint32`。
- `tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，不跟著改。
- 知識庫 `program_info/anim.md`、`resource_info/figani.md` 以這些名稱稱呼 0x51F33、0x51F54、0x51F75：Ghidra 的標籤還在，位址與內容的說法仍然正確；「src/ 的全域表」改成「區域陣列初值」的措辭，以及兩份文件把 0x51F75 的元素說成「觸發畫格」的地方（元素是樣本索引，0x1C647-0x1C65C），交給知識庫翻新：`program_info/anim.md` 記在第 42 張、`resource_info/figani.md` 記在第 39 張的議題檔。

## 意義被推翻而受影響的函式

無。`bg_color` 的意義（背景填色的色盤索引，0 表示不填）與四張表的內容、索引、元素意義都沒有變；第 1 項只改正寬度的宣告，唯一的呼叫者 `fd2_display_dialog_scene` 就在提出者的單位中；第 2 項只是宣告的位置由全域改成區域陣列，兩個函式是僅有的使用者，也都在提出者的單位中。
