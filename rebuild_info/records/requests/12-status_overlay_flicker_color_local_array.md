# 12：0x51F15 的狀態閃爍顏色範本改成 fd2_animate_status_effect_overlay_flicker 的區域陣列初值

## 提議寫法

刪除全域 `data_fd2_animation_status_overlay_flicker_color_template`（0x51F15，`const uint8[30]`），改成 `fd2_animate_status_effect_overlay_flicker` 中帶初值的區域陣列：

1. `src/anim/anicombt.c`：原本先宣告 `uint8 tmp_copy[32]` 再以 `memcpy` 從全域複製，改成 `uint8 color_template[30] = { 0xc0 ×17, 0x92, 0x48, 0xd8, 0xc0, 0xc0, 0x23, 0xc0 ×7 };`（值照原表），刪掉 `memcpy`；「每個法術編號一個 byte、只傳給 callee 不讀的參數、對畫面沒有作用」的說明移到函式標頭或陣列旁的註解。
2. 刪除 `src/table/anitab.c` 中這個全域的定義與它的整段標頭註解，以及 `src/include/anim.h:454` 的 extern 宣告。
3. 初值由編譯器放在資料段，沒有名稱；Ghidra 的 0x51F15 標籤與 plate 比照同一檔 `fd2_animate_spell_impact_per_target` 的三張區域表（0x51F33、0x51F54、0x51F75）處理。

## 理由與 asm 位址（提出者）

- 原版在 0x1C2EF-0x1C2FD 以 `MOV ECX,7`、`MOV EDI,ESP`、`MOV ESI,0x51F15`、`REP MOVSD`、`MOVSW` 內嵌複製 30 byte。現在的 src/（memcpy 全域）編成 `PUSH 0x1E`／`PUSH 表`／`LEA`／`CALL memcpy`／`ADD ESP,0xC`，指令與堆疊框架都與原版不同（spell_id 改放 EDI，原版是 EBP）。
- 在 worktree 只改這一處、寫成帶初值的區域陣列後，重建版開頭變成 `MOV EBP,[ESP+0x3C]`、`MOV ECX,0x7`、`MOV EDI,ESP`、`MOV ESI,<初值>`、`REP MOVSD`、`MOVSW`，與原版 0x1C2EB-0x1C2FD 逐條相同；spell_id 回到 EBP，0x1C34B 對應的讀取變成 `MOVZX EAX,byte [ESP+EBP]`。
- 旁證：緊接著的 `fd2_animate_spell_impact_per_target` 的三張區域表 0x51F33、0x51F54、0x51F75 緊接在 0x51F15 之後（0x51F15 + 30 = 0x51F33），與同一模組依函式順序排放區域陣列初值相符。
- 這張表唯一的存取者是本函式（0x1C2F6、0x1C2FB）。

## 相關的 key

`rebuild_info/records/classify/fd2_animate_status_effect_overlay_flicker.tsv` 的 M:0001c2fb:R、M:0001c2fd:R、M:0001c2fb:W、M:0001c2fd:W、I:0001c2ef:1、S:0001c34b:R；資料物件紀錄 `rebuild_info/records/data/object2_00051ee5.md`（0x51F15 各列與「不改名，註解改正」一項）；`tools/data_emit/data/data_routing.json` 中以這個名稱為 key 的項目。

## 提出者

單位 fd2_animate_status_effect_overlay_flicker 的改寫者（第 36 張，順序 155/496）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_animate_status_effect_overlay_flicker`（0x1C2DA-0x1C4CB）的全部指令，以及 0x51F15 的引用與內容。

- get_xrefs_to 0x51F15 只有兩筆：0x1C2F6（DATA，取位址）與 0x1C2FB（READ），都在本函式；全程式沒有別的指令引用這 30 byte。
- read_memory 0x51F15 起 32 byte 是 `c0`×17、`92 48 d8 c0 c0 23`、`c0`×7，之後 0x51F33 起是 `31 31`（`fd2_animate_spell_impact_per_target` 的 `first_sprite` 初值）。前 30 byte 與提議的初值逐 byte 相同。

| 位址 | 內容 |
| --- | --- |
| 0x1C2DA-0x1C2DF | 堆疊探測 `PUSH 0x54`／`CALL 0x36CD7` |
| 0x1C2E4-0x1C2E8 | 保存 EBX、ESI、EDI、EBP，`SUB ESP,0x28`：ESP 為入口 −0x38 |
| 0x1C2EB | `MOV EBP,[ESP+0x40]`：第 2 個參數（法術編號），之後全程不變 |
| 0x1C2EF-0x1C2FD | `MOV ECX,0x7`、`MOV EDI,ESP`、`MOV ESI,0x51f15`、`REP MOVSD`、`MOVSW`：30 byte 複製到框架 [ESP+0]～[ESP+0x1D] |
| 0x1C2FF-0x1C309 | 播放狀態效果音效（第一個函式呼叫，排在複製之後） |
| 0x1C31E、0x1C3DB | 框架 [ESP+0x24]（快照緩衝區）與 [ESP+0x20]（繪製位址的部分和）；[ESP+0x1E]、[ESP+0x1F] 沒有讀寫 |
| 0x1C34B-0x1C34F | `MOVZX EAX,byte ptr [ESP+EBP]`、`PUSH EAX`：讀框架副本第「法術編號」項，當 `fd2_tile_blit_24x24_solid_color` 的第 4 個參數 |
| 0x1C4C4-0x1C4CB | `ADD ESP,0x28`、還原暫存器、`RET` |

判斷：

- 函式對 0x51F15 只有開頭的一次整段複製（`MOV EDI,ESP`／`MOV ESI,<表>`／`REP MOVSD`／`MOVSW`），之後只以索引讀框架上的副本（0x1C34B）；資料區的表沒有被直接以索引讀取，副本的位址也沒有傳給別的函式。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」中「更長的是 `REP MOVSD`」的情形，規定寫成那個函式中帶初值的區域陣列。複製排在函式本體的第一個呼叫之前，與「宣告時帶初值」相符。
- 陣列長度 30：複製只有 28 + 2 byte，框架 [ESP+0x1E]、[ESP+0x1F] 沒有任何讀寫，32 byte 的位置是 30 byte 對齊到 4 的結果。現行 src/ 的 `uint8 tmp_copy[32]` 若帶 30 個初值，編譯器還要把其餘 2 byte 補 0，指令不會只有 REP MOVSD 加 MOVSW；寫成 `[30]` 與 asm 相符。元素型別 `uint8`：0x1C34B 是 MOVZX 零擴充讀 byte。
- 這與第 5 則（0x51F33、0x51F54、0x51F75，同一資料物件內緊接的三張）、第 9 則（0x5204A）、第 10 則（0x52024）、第 11 則（0x52045）是同一種做法。全域是重建時為了放資料而造的，改寫後沒有引用，依同一條規定不保留。資料物件紀錄「設計」中對這張表的結論（不改名、註解改正：每個法術編號一個 byte、只傳給 callee 不讀的參數、對畫面沒有作用、索引是法術編號）的內容仍然成立，只是 src/ 的寫法由全域改成區域陣列初值；表的內容、長度、元素型別與「唯讀」的認定不變。
- Ghidra 的標籤 `data_fd2_animation_status_overlay_flicker_color_template` 與型別 `byte[30]` 照舊：這 30 byte 在原版確實是資料區的一個獨立項目，與 0x51F33 等三張的處置相同（標籤保留、紀錄的處置寫「對應」）。0x51F15 的 PLATE 註解描述的是位址上的資料與唯一讀者的用法，沒有說它是 src/ 的全域，不必改。審核者因此沒有改 Ghidra，快照不變。
- 區域陣列的名稱（提議 `color_template`）是區域變數，由單位的靜態 review 把關，本請求不裁決；它與上表讀到的用法沒有矛盾。
- 提出者所說的建置結果（開頭與原版 0x1C2EB-0x1C2FD 逐條相同、spell_id 回到 EBP）是 worktree 的建置結果，審核者沒有重做；刪除後資料區的位置與後面資料的移動，由單位自己的完整路徑關卡把關。
- 附帶觀察（不在本請求裁決）：同一資料物件中 0x52006 的 `data_fd2_animation_spell_overlay_blink_color_base_table`（`fd2_animate_spell_overlay_blink` 在 0x1CD2C-0x1CD3A 以 REP MOVSD／MOVSW 複製 30 byte，0x1CDE9 只讀副本），以及 0x51EE5～0x51F05 的四張選單／對話範本、0x51F96 的 `data_fd2_battle_job_magic_resist_table`，也都是「開頭整段複製到框架、之後只讀副本」；各自的單位改寫時依同一條規定處理。

**通過。**

## 套用的分工

改到 code 或 data（刪除 `_DATA` 的 30 byte 全域並改變 `fd2_animate_status_effect_overlay_flicker` 的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式還以 `memcpy` 讀這個全域，先在主線刪除會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra、沒有識別字改名（`rename.py` 沒有執行）。

由單位 fd2_animate_status_effect_overlay_flicker 的改寫者在 worktree 放進同一個改寫 commit 的：

1. `src/anim/anicombt.c`：改成帶 30 個初值的 `uint8` 區域陣列，刪掉 `memcpy`；函式標頭中「The colour table at 0x51F15 is copied into a 30-byte stack scratch ...」一段改成說明區域陣列帶初值（初值在 0x51F15，30 byte，框架對齊成 32），並把 anitab.c 原標頭註解中有效的內容（每個法術編號一個 byte；值只傳給 `fd2_tile_blit_24x24_solid_color` 不讀的第 4 個參數，實際填色是列距 0x1C8 的低 byte 0xC8，所以對畫面沒有作用；值看起來像色號只是推論）搬過來。參數說明中 `status_kind ... tmp_copy[status_kind]` 依陣列的新名稱改寫。
2. 刪除 `src/include/anim.h` 的 extern 宣告一行；刪除 `src/table/anitab.c` 的定義與它前面的區塊註解。被刪的位置留一段簡短的註解，說明 0x51F15～0x51F32 的 30 byte 是 `fd2_animate_status_effect_overlay_flicker` 的區域陣列初值（與第 10 則在 `anitab.c` 第 80 行留下的說明同一種做法），讓讀 anitab.c 的人知道位址為什麼跳過這段。
3. `rebuild_info/records/data/object2_00051ee5.md`：
   - 開頭「7 張是 src/ 的全域，0x51F33、0x51F54、0x51F75 三張在 src/ 是…的初值」改成 6 張全域加四張區域陣列初值（0x51F15 註明本請求第 12 則）。
   - 設計表 0x51F15 一列的「全域或區域陣列」欄改成「`fd2_animate_status_effect_overlay_flicker` 的區域陣列 `<名稱>` 的初值」，型別寫 `uint8[30]`（不帶 const，與 0x51F33 等三列一致）。
   - 「不改名，註解改正」一項改寫成：src/ 沒有全域（區域陣列初值，請求第 12 則）；註解的內容（沒有作用、索引是法術編號）照舊，寫在函式中；Ghidra 標籤保留。
   - 「型別、長度、邊界與依據」的 0x51F15 條目開頭改成區域陣列初值的說法、註明 src/ 沒有對應的全域，依據照舊。
   - 「全域型別」表移除 00051f15 一列。
   - 「Ghidra 標籤」表 00051f15 標籤列：處置改「對應」，src/ 寫法欄寫「`fd2_animate_status_effect_overlay_flicker` 的區域陣列 `<名稱>` 的初值」；`ref:` 列不動。
   - src/ 套用步驟（第 128～145 行一帶的 header 與 anitab.c 註解改寫指示）與「手動」的 Ghidra 註解指示是當時已執行的處置，不改；後續事項（給第 42 張的「整張表對畫面沒有作用」）照舊成立。
4. `rebuild_info/records/classify/fd2_animate_status_effect_overlay_flicker.tsv`：
   - M:0001c2fb:R 的 `target` 改成「資料區 0x51F15 的 30 byte 範本（區域陣列 `<名稱>` 的初值）的前 28 byte（REP MOVSD；0x1C2FD 讀最後 2 byte）」；M:0001c2fd:R 同樣改成「同一個 30 byte 範本的 +0x1C～+0x1D」。與第 5、10、11 則的寫法一致：MOVSD 不是直接位址的存取，不必寫 Ghidra 標籤；`range` 的 `len=0x1e` 照舊。
   - I:0001c2ef:1 的 note 中「即 `data_fd2_animation_status_overlay_flicker_color_template` 的長度；src/ 以 memcpy 的長度 30 表示」改成「即區域陣列的長度 30；src/ 以陣列的大小表示」。
   - M:0001c2fb:W、M:0001c2fd:W、S:0001c34b:R 描述的是框架副本，仍然成立；可補一句「區域陣列 `<名稱>`（30 byte，對齊成 32）」，不強制。
5. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單與議題是先前階段的產出紀錄，與第 11 則相同不改。知識庫沒有引用這個全域名。

## 意義被推翻而受影響的函式

無。範本的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_animate_status_effect_overlay_flicker` 是唯一的使用者，就是提出者的單位。
