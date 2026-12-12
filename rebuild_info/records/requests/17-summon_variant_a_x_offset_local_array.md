# 17：0x524A8 的 variant A 水平位移表改成 fd2_tick_summon_anim_variant_a_6slot 的區域陣列初值

## 提議寫法

1. 刪除全域 `data_fd2_battle_summon_anim_variant_a_x_offset_table`（0x524A8，`const int32[SUMMON_VARIANT_A_X_OFFSET_COUNT]`）：`src/include/anim.h` 第 483 行的 `extern` 宣告、`src/table/btltab2.c` 第 70-84 行的區塊註解與定義。同檔下一個全域 `data_fd2_battle_summon_anim_variant_b_x_offset_table` 的區塊註解（第 93 行「same data as the variant-A table @ 0x524A8 but a distinct object」）一併改寫，拿掉對已刪全域的引用。唯一的使用者 fd2_tick_summon_anim_variant_a_6slot（src/anim/anisummn.c）在 worktree 已改成帶初值的區域陣列（commit 6708a1a9）：

   ```c
       /* x offsets of the slots; the initial values are the ten dwords at
        * 0x524A8 (copied 0x269E6-0x269F2) */
       int32 x_offset[SUMMON_VARIANT_A_X_OFFSET_COUNT] =
           { 30, 50, 70, 40, 80, 100, 70, 30, 60, 90 };
   ```

   比照 fd2_show_miss_indicator（0x5204A）的分工：刪除放在本單位 worktree 的 commit（header、btltab2.c 與資料物件紀錄同一個 commit），因為主線的函式目前仍以 memcpy 讀這個全域。
2. Ghidra 0x524A8 的標籤與 `int32[10]` 型別保留。資料物件紀錄 `rebuild_info/records/data/object2_000521b3.md` 中 0x524A8 的處置改成「對應」，對應到 fd2_tick_summon_anim_variant_a_6slot 的區域陣列 `x_offset` 的初值；要改的地方有第 34、87、134、144、153、178、314、431、495 行一帶，以及第 710、732、749、750 行的認領表。`object2_00053f42.md` 第 278 行把該 extern 的 `[10]` 改成常數的那一句，跟著註明全域已刪除。
3. 逐筆歸類紀錄 `classify/fd2_tick_summon_anim_variant_a_6slot.tsv` 有兩筆以反引號引用這個全域：I:000269e6:1（named_const，`sizeof(data_fd2_battle_summon_anim_variant_a_x_offset_table)`）與 M:000269f2:R（block_range，複製來源）。建議 I:000269e6:1 改成 `` `SUMMON_VARIANT_A_X_OFFSET_COUNT` ``，M:000269f2:R 改成「區域陣列 `x_offset` 的初值（0x524A8 起 10 個 int32）」；寫法由審核者決定。`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info*.json` 中的同名項目是先前階段的產出，建議不動。

## 理由與 asm 位址（提出者）

- 原版對 0x524A8 的引用只有函式開頭的整段複製：0x269E6 `MOV ECX,0xA`、0x269EB `MOV EDI,ESP`、0x269ED `MOV ESI,0x524A8`、0x269F2 `REP MOVSD`。之後的 0x26A1A（`ADD [ESP+EAX*4],0x8F`）與 0x26B16（`ADD EBX,[ESP+EDX*4+8]`）讀寫的都是框架上的副本，副本的位址沒有傳出，也沒有任何指令以索引直接讀資料區。這是 WPP386 對帶初值的區域陣列的編法（`original_compiler.md`「記憶體模型」、`src_conventions.md`「唯讀資料的 const 與擺放」）。同一個檔裡 fd2_tick_summon_spell_setup_pre_animation_8slot 的三張表已以同樣理由改成區域陣列初值（第 16 則）。
- 主線現在的寫法 `memcpy(local_offsets, table, sizeof(table))` 編成真的呼叫 memcpy，探測量 `PUSH 0x50`（原版 `PUSH 0x54`），迴圈索引也被分配到 ESI。改成帶初值的區域陣列並配合其他寫法後，重建版的 146 條指令與原版逐條相同（`tools/compiler_id/cid.py` 正規化序列距離 0；組語逐條比對關卡通過；`signedness.py` 列出 0 處）。
- 改成區域陣列後，這個全域在 src/ 沒有任何引用；刪除會讓 btltab2.c 中它後面的資料往前移 40 byte，初值的 40 byte 改由編譯器放在 anisummn.c 的 `_DATA`。
- 同樣的形狀也出現在 variant B 的 0x524D0（0x26C10-0x26C1C 的 REP MOVSD），屬於 fd2_tick_summon_anim_variant_b_6slot 的單位，這次不處理。

## 相關的 key

- `classify/fd2_tick_summon_anim_variant_a_6slot.tsv`：I:000269e6:1、M:000269f2:R（整段讀取）、M:000269f2:W（寫進框架副本）、S:00026a1a:R/W、S:00026b16:R（讀副本）。
- 資料物件紀錄：`object2_000521b3.md`（0x524A8 各處）、`object2_00053f42.md` 第 278 行。

## 提出者

單位 fd2_tick_summon_anim_variant_a_6slot 的改寫者（第 36 張）。worktree 分支 rewrite/fd2_tick_summon_anim_variant_a_6slot，行為修正 commit f83f7e15，改寫 commit 6708a1a9。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_tick_summon_anim_variant_a_6slot`（0x269D3-0x26BFC）的全部指令、0x524A8 的引用與內容。

| 位址 | 內容 |
| --- | --- |
| 0x269D3、0x269E1 | 探測量 `PUSH 0x54`；`SUB ESP,0x2C`，框架 0x2C byte |
| 0x269E4 | `XOR EBP,EBP`：完成旗標放在 EBP、清 0，排在複製之前 |
| 0x269E6-0x269F2 | `MOV ECX,0xA`／`MOV EDI,ESP`／`MOV ESI,0x524A8`／`REP MOVSD`：10 dword 從 0x524A8 複製到 [ESP]～[ESP+0x27] |
| 0x26A16-0x26A2A | 敵方時以 [ESP+0x28] 為索引跑 0..9，`ADD [ESP+EAX*4],0x8F`：寫的是框架副本 |
| 0x26B06-0x26B16 | 兩次 PUSH 之後 `ADD EBX,[ESP+EDX*4+0x8]` 即 [ESP+EDX*4] 的副本，EDX 是 0x53FFC 的槽位位移索引 |
| 0x26B31、0x26B51、0x26A55、0x26BC8 | 呼叫的參數都是值，沒有推入框架副本的位址 |

- get_xrefs_to 0x524A8：只有 0x269ED（DATA）與 0x269F2（READ），都在本函式內；全程式沒有別的引用。
- read_memory 0x524A8 起 40 byte：dword 30、50、70、40、80、100、70、30、60、90，與提議的初值逐值相同；0x524D0 起是 variant B 的表（同值，另一個物件）。

判斷：

- 函式對這張表只有開頭的一次整段複製，之後只以索引讀寫框架上的副本；資料區的表沒有被直接索引，副本位址也沒有傳出。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」的情形，規定寫成帶初值的區域陣列。副本被 `+0x8F` 寫入（0x26A1A），區域陣列不能帶 const，提議的寫法沒有 const，相符。
- 長度與型別：`MOV ECX,0xA` 決定 10 個 dword，與 `SUMMON_VARIANT_A_X_OFFSET_COUNT`（10）相同；值全正、只做 ADD，資料物件紀錄定為 `int32`，維持。
- 表的意義（槽位的水平位移，敵方加 0x8F）沒有變，只是宣告的位置由全域改成區域陣列。
- 不改名、不改 Ghidra：0x524A8 在原版確實是資料區的獨立項目，標籤與 `int32[10]` 型別保留（處置同第 5、9、10、11、12、16 則），審核者沒有執行 `rename.py`，快照不變。
- 逐筆歸類的寫法（審核者決定）：
  - I:000269e6:1：ECX=10 是 REP MOVSD 的 dword 次數，等於區域陣列 `x_offset` 的元素數；src/ 中以陣列長度 `SUMMON_VARIANT_A_X_OFFSET_COUNT` 寫出（初值複製的次數由編譯器依陣列大小產生）。認領的寫法改成 `SUMMON_VARIANT_A_X_OFFSET_COUNT`。不採 `sizeof(x_offset)`：區域變數名不在 header，點名檢查 4 會失敗，而且 sizeof 是 byte 數 40，不是 ECX 的 10。
  - M:000269f2:R：block_range 本來就不必被認領，原本是「非必要候選」。轉錄的寫法不能含中文，而區域陣列的初值沒有一個 src/ 名稱可寫，所以從資料物件紀錄的「紀錄對應」移除這一列，classify 的 `target` 改成中性寫法「0x524A8（Ghidra 標籤 `data_fd2_battle_summon_anim_variant_a_x_offset_table`）起 10 個 int32，區域陣列 `x_offset` 的初值，整段複製來源」；`range` 照舊 `len=I:000269e6:1*4`。保留 Ghidra 標籤名是因為標籤仍在，`renames.py` 不會把它列成殘留舊名，也讓讀者對得到資料區的位置。
- 提出者的建置結果（146 條逐條相同）是 worktree 的結果，審核者沒有重做；刪除後資料區的位置變化由單位的完整路徑關卡把關。

**通過。**

## 套用的分工

改到 code 與 data（刪除 `_DATA` 的一個全域、改變函式的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的函式還以 `memcpy` 讀這個全域，先在主線刪除會讓建置不過，所以審核者在主線只寫這份請求紀錄，沒有改 src/、Ghidra 或資料物件紀錄，沒有識別字改名。

由單位的改寫者在 worktree 放進同一個 commit 的：

1. src/：依「提議寫法」第 1 項刪除 `anim.h` 的 extern 與 `btltab2.c` 的定義和區塊註解，被刪處留一段短註解，說明 0x524A8～0x524CF 是 `fd2_tick_summon_anim_variant_a_6slot` 的區域陣列 `x_offset` 的初值（做法同第 12、16 則）；原區塊註解中仍成立的內容（索引來源 0x53FFC 與 mod 10 輪替、敵方 +0x8F、位移不乘比例直接加到位址）若函式標頭還沒有，移過去。variant B 表的區塊註解第 93 行改成「same values as the initial values of the variant-A local array (0x524A8)」之類，不再引用被刪的名稱。
2. `rebuild_info/records/data/object2_000521b3.md`：
   - 開頭與設計中說 0x524A8 是 src/ 全域的地方（第 34、87 行一帶），改成區域陣列初值（註明本請求第 17 則）。
   - 「全域型別」表移除 000524a8 一列（第 134 行）。
   - 「Ghidra 標籤」表 0x524A8 一列處置改「對應」，src/ 寫法填「fd2_tick_summon_anim_variant_a_6slot 的區域陣列 `x_offset` 的初值」；`ref:` 列不動。
   - 第 710 行 `local:` 列與第 749 行 I:000269e6:1 的寫法改成 `SUMMON_VARIANT_A_X_OFFSET_COUNT`（理由改寫成「REP MOVSD 的 dword 次數 10，區域陣列 `x_offset` 的元素數」）；第 732 行的個別決定與第 750 行 M:000269f2:R 的紀錄對應依上面的判斷移除認領、改成中性寫法的說明。
   - 第 144、153、178、314、431、495 行是當時的核對、交接與已執行的套用步驟：說明當時處置的不改；仍描述 src/ 現況的句子（例如第 314 行 memcpy 長度、第 431 行要寫進 src/ 的區塊註解）補一句「已由第 17 則改成區域陣列初值」。
3. `rebuild_info/records/data/object2_00053f42.md` 第 278 行：句尾註明該全域已由第 17 則刪除。
4. `classify/fd2_tick_summon_anim_variant_a_6slot.tsv`：M:000269f2:R 的 `target` 依上面的中性寫法改，`note` 中「對應 src/ 的 memcpy」改成對應區域陣列的初值；改完資料物件紀錄後執行 `python tools/data_design/transcribe.py --write`，讓 I:000269e6:1 的 `target` 轉錄成 `` `SUMMON_VARIANT_A_X_OFFSET_COUNT` ``（`note` 的【中性寫法】中「src/ 寫成 memcpy 的長度 40」也改成區域陣列的元素數）。確認 `rollcall.py --overlap --transcribed` 與 `renames.py` 通過；若點名因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單，是先前階段的產出紀錄，同第 11、12、16 則。知識庫沒有引用這個全域名。

## 意義被推翻而受影響的函式

無。表的內容、長度與意義都沒有變，唯一的使用者是提出者單位；variant B 的 0x524D0 由它自己的單位處理。
