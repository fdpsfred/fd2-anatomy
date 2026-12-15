# 36：0x525DC、0x525F0、0x52604 三張片尾名單表改成 fd2_play_game_ending_cinematic 的區域陣列初值

## 提議寫法

1. 刪除三個全域，都是 `const uint8[20]`：`data_fd2_chapter_ending_credit_roll_top_portrait_id_table`（0x525DC）、`data_fd2_chapter_ending_credit_roll_bottom_portrait_id_table`（0x525F0）、`data_fd2_chapter_ending_credit_roll_scripted_outcome_table`（0x52604）。內容改成 `fd2_play_game_ending_cinematic`（`src/anim/aniend.c`）中帶初值的區域陣列 `uint8 top_form[20]`、`bottom_form[20]`、`duel_mode[20]`，初值與現在的全域逐 byte 相同。單位 worktree 的 commit 3312cbe1 已這樣寫，函式不再引用這三個全域。
   - 刪除 `src/include/anim.h` 第 412-415 行：註解「game-clear credit-roll per-duel tables」與三行 extern。
   - 刪除 `src/table/chtab2.c` 第 231-286 行的三段區塊註解與定義，原位置留一段短註解：`/* 0x525DC-0x52617 (60 bytes) is the initial value of fd2_play_game_ending_cinematic's local arrays top_form, bottom_form and duel_mode. */`
   - Ghidra 標籤是否保留由審核者決定（建議比照第 35 則保留，處置改「對應」）。
2. 紀錄同步修改：`data/object2_00052539.md` 的張數（18／26 → 15／29，宣告方式 7／26 → 4／29）、全域型別表、Ghidra 標籤表、「交出的事項」給第 36 張那則；`classify/fd2_play_game_ending_cinematic.tsv` 的 M:0002bd24:R、M:0002bd34:R、M:0002bd42:R 與 I:0002c313:1；`data/rest_anim_aniend.md` 第 110、148、210 行的 `sizeof` 寫法。

## 理由與 asm 位址（提出者）

- get_xrefs_to：0x525DC 只有 0x2BD1F（DATA）與 0x2BD24（READ），0x525F0 只有 0x2BD2F、0x2BD34，0x52604 只有 0x2BD3D、0x2BD42，全部在 `fd2_play_game_ending_cinematic`。
- 0x2BD16-0x2BD42 以 `MOV ECX,5`、`LEA EDI,[ESP+0x28]`／`[ESP+0x14]`／`MOV EDI,ESP`、`MOV ESI,<表>`、`REP MOVSD` 把三張表各 20 byte 複製到框架，之後只以 EBX 索引讀副本（0x2C268、0x2C31E、0x2C26F、0x2C295、0x2C29C），副本位址沒有傳出。屬於 `src_conventions.md`「唯讀資料的 `const` 與擺放」中「函式開頭把它整段複製到框架，之後只讀副本」的情形。
- read_memory 0x525DC 起 60 byte 與提議的初值相同。
- worktree 的正式建置（3312cbe1）中，入口三組 LEA／MOV ESI／REP MOVSD 與原版相同；整個函式 501 對 501 條指令，只差兩個資源變數在框架中的位置對調。保留全域的話資料區比原版多 60 byte。

## 相關的 key

`rebuild_info/records/classify/fd2_play_game_ending_cinematic.tsv` 的 M:0002bd24:R、M:0002bd34:R、M:0002bd42:R、I:0002c313:1；`rebuild_info/records/data/object2_00052539.md`；`rebuild_info/records/data/rest_anim_aniend.md`。

## 提出者

單位 fd2_play_game_ending_cinematic 的改寫者。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_play_game_ending_cinematic`（0x2BCE5-0x2C39A）的全部指令，以及三張表的引用與內容。

- get_xrefs_to 0x525DC：0x2BD24（READ）、0x2BD1F（DATA）；0x525F0：0x2BD34、0x2BD2F；0x52604：0x2BD42、0x2BD3D。都在本函式，沒有其他引用。
- read_memory 0x525DC 起 60 byte：`336e136936751e7b277f4051347d1a73295b1f7e | 6714531c7c265d22702c5635503778246a3c7a32 | 0403330e1912283516181c111e1f32212234242f`。與 `src/table/chtab2.c` 現有的三張初值、以及 3312cbe1 中 `top_form`、`bottom_form`、`duel_mode` 的初值逐 byte 相同。

| 位址 | 內容 |
| --- | --- |
| 0x2BCE5-0x2BCF3 | 堆疊探測 `PUSH 0x80`；保存 EBX、ESI、EDI、EBP；`SUB ESP,0x54` |
| 0x2BCF6-0x2BD0E | 框架 +0x50、+0x4C、+0x40、+0x44 的初值 |
| 0x2BD16-0x2BD24 | `MOV ECX,5`、`LEA EDI,[ESP+0x28]`、`MOV ESI,0x525DC`、`REP MOVSD`：20 byte 到框架 +0x28～+0x3B |
| 0x2BD26-0x2BD34 | 同樣，`LEA EDI,[ESP+0x14]`、`MOV ESI,0x525F0`：框架 +0x14～+0x27 |
| 0x2BD36-0x2BD42 | 同樣，`MOV EDI,ESP`、`MOV ESI,0x52604`：框架 +0x00～+0x13；以上都在第一個呼叫（0x2BD49）之前 |
| 0x2C31E | `MOVZX ECX,byte [ESP+EBX+0x28]`、`CMP ECX,0x4C`：top 副本，決定 [0x53A45]+0x6 寫 2 或 0 |
| 0x2C268 | `MOV CL,byte [ESP+EBX+0x28]` 寫 [0x53A45]+0x7：top 副本 |
| 0x2C26F | `MOVZX ESI,byte [ESP+EBX+0x14]`、`CMP ESI,0x4C`：bottom 副本，決定 +0x56 寫 2 或 0 |
| 0x2C295 | `MOV CL,byte [ESP+EBX+0x14]` 寫 +0x57：bottom 副本 |
| 0x2C29C | `MOVZX ECX,byte [ESP+EBX]` 寫 [0x540FF]：duel_mode 副本 |
| 0x2C251、0x2C312-0x2C316 | EBX 從 0 起，`INC EBX`、`CMP EBX,0x14`、`JGE`：迴圈 20 圈，等於三張副本的長度 |

這些讀取點之前都沒有推入堆疊，位移就是框架位移。其餘框架存取逐一換算推入的量後是 +0x3C（0x2C10A 寫、0x2C123 讀，各在推入 3 個 dword 之後）、+0x40、+0x44、+0x48、+0x4C、+0x50，都不在 +0x00～+0x3B；沒有指令寫入三份副本，副本位址除了當 MOVSD 的目的外沒有被取用或傳出。

判斷：

- **刪除三個全域、改成區域陣列初值：通過。** 函式對三張表只有開頭的整段複製（`REP MOVSD`），之後只以迴圈索引讀框架上的副本，是 `src_conventions.md`「唯讀資料的 `const` 與擺放」規定寫成帶初值區域陣列的情形。不帶 `const`，與第 19、25、33、34、35 則的區域陣列一致。全域是重建時為了放資料而造的，改寫後沒有引用，不保留。
- **元素型別與長度。** 讀取都是 byte（MOVZX 或 8 位元 MOV），比較 `CMP …,0x4C` 是零擴展後的無號值，所以 `uint8`；長度 20 由 `MOV ECX,5` 個 dword 得出。
- **迴圈上限寫成 `(int)sizeof(top_form)`：通過。** 0x14 等於副本長度，原有的 `(int)sizeof(<全域>)` 寫法改指區域陣列，值與有號比較不變。
- **Ghidra 標籤保留。** 三段在原版是資料區的獨立項目，標籤、型別與引用照舊；資料物件紀錄的處置改「對應」，比照第 12、13、19、24、25、33、34、35 則。
- 區域陣列名稱 `top_form`、`bottom_form`、`duel_mode` 是區域變數，由單位的靜態 review 把關，本請求不裁決。兩個資源變數在框架中的位置對調是變數配置的問題，同樣由單位的靜態 review 與關卡處理。
- 提出者所說的建置結果是 worktree 的結果，審核者沒有重做；由單位自己的完整路徑關卡把關。
- 知識庫（chapters/、program_info/、resource_info/、assets/）以三個全域名稱與 0x525DC、0x525F0、0x52604 搜尋都沒有出現，不需改正。

**通過。**

## 套用的分工

改到 data（刪除 `_DATA` 的三個全域）與函式的機器碼，依 `rebuild_info/verification.md`「改到 code 或 data」須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式仍以迴圈從這三個全域複製（`src/anim/aniend.c` 第 503、506、509 行），也在第 660 行以 `sizeof` 引用，先在主線刪除 extern 會讓建置不過，所以審核者在主線只寫這份請求紀錄，沒有改 src/、header、Ghidra 或資料物件紀錄，沒有識別字改名（同第 17、18、19、33、34、35 則）。

由單位 fd2_play_game_ending_cinematic 的改寫者在 worktree 接上主線後、放進同一個改寫 commit 的：

1. src/：
   - `src/anim/aniend.c`：維持 3312cbe1 的三個區域陣列與初值，迴圈上限 `(int)sizeof(top_form)`。`chtab2.c` 三段區塊註解中仍成立而標頭或陣列旁還沒有的內容（大於等於 0x4C 的編號放到敵方、duel_mode 寫進 `data_fd2_battle_scripted_cinematic_mode_or_terrain_idx` 後呼叫 `fd2_play_full_combat_cinematic`）依 asm 確認後移到標頭或陣列旁。
   - 刪除 `src/include/anim.h` 第 412-415 行（註解「game-clear credit-roll per-duel tables, 20 bytes each」與三行 extern），連同多出的空行。
   - 刪除 `src/table/chtab2.c` 第 231-286 行的三段定義與區塊註解，原位置留一段短註解：`/* 0x525DC-0x52617 (60 bytes) is the initial value of fd2_play_game_ending_cinematic's local arrays top_form, bottom_form and duel_mode. */`
2. `rebuild_info/records/data/object2_00052539.md`：
   - 開頭（審核時第 10 行）「18 張是 src/ 的全域，26 張在 src/ 是區域陣列的初值」改成 15／29，列舉加上「`fd2_play_game_ending_cinematic` 的三張片尾名單表（0x525DC～0x52604，請求第 36 則）」。
   - 設計第 1 部分的表中「0x525DC、0x525F0、0x52604 | 結局名單的三張表」一列（審核時第 29 行）的表名改成「`fd2_play_game_ending_cinematic` 的區域陣列 `top_form`、`bottom_form`、`duel_mode` 的初值（請求第 36 則）」，其餘欄不變。
   - 「宣告方式」（審核時第 39 行）「7 張寫成全域表……26 張寫成區域陣列初值」改成 4／29，列舉加上這三張（請求第 36 則）。
   - 「全域型別」表刪除 000525dc、000525f0、00052604 三列（審核時第 137-139 行）。
   - 「交出的事項」給第 36 張那則（審核時第 197 行）的「7 張全域表」改成 4 張（對話框角落位移 2 張、賣出文字頁 2 張），已改成區域陣列初值的列舉加上這三張（請求第 36 則）。
   - 「Ghidra 標籤」表這三列（審核時第 265、267、269 行）：處置由「同名」改「對應」，src/ 寫法欄依序寫「`fd2_play_game_ending_cinematic` 的區域陣列 `top_form` 的初值」「… `bottom_form` 的初值」「… `duel_mode` 的初值」。
   - 引用表的 `ref:0002bd24`、`ref:0002bd34`、`ref:0002bd42` 三列（審核時第 364、366、368 行）與「邊界」一段（第 120 行）不變。
   - 若主線在套用前又有其他請求先動了這些數字，就在當時的實際數目上做同樣的移動（全域減 3、區域陣列加 3）。
3. `rebuild_info/records/classify/fd2_play_game_ending_cinematic.tsv`：M:0002bd24:R、M:0002bd34:R、M:0002bd42:R 的 `target` 改成「資料區 0x525DC（Ghidra 標籤 `data_fd2_chapter_ending_credit_roll_top_portrait_id_table`）起的區域陣列 `top_form` 初值，整段 0x14 byte」這種寫法（0x525F0 → `bottom_form`、0x52604 → `duel_mode`）；I:0002c313:1 的 `target` 改成 `` `(int)sizeof(top_form)` ``。
4. `rebuild_info/records/data/rest_anim_aniend.md`：第 110、148、210 行的 `(int)sizeof(data_fd2_chapter_ending_credit_roll_top_portrait_id_table)` 改成 `(int)sizeof(top_form)`；第 21 行「在 src/ 宣告成 `const uint8 [20]`（object2_00052539 已審核）。0x14 等於表的長度，寫成 `(int)sizeof(data_fd2_chapter_ending_credit_roll_top_portrait_id_table)`」改成「在 src/ 是 `fd2_play_game_ending_cinematic` 的區域陣列 `top_form`、`bottom_form`、`duel_mode`（`uint8[20]`，請求第 36 則）的初值。0x14 等於陣列的長度，寫成 `(int)sizeof(top_form)`」（提出者沒有列出這一行，審核者補上）。
5. 單位自己的 `functions/`、`review/` 紀錄若有「src 讀全域表」一類的說法，依改寫後的 src/ 重寫。
6. 改完後跑資料物件與靜態 review 的點名、`transcribe.py --complete --settled`、`renames.py`，再走完整路徑的關卡。若點名因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單，是先前階段的產出紀錄，同第 4、12、13、19、25、33、34、35 則。

## 意義被推翻而受影響的函式

無。表的內容、長度、索引與元素的意義都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_play_game_ending_cinematic` 是唯一的使用者，就是提出者的單位。
