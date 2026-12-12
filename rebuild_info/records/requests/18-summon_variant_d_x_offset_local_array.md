# 18：0x52511 的 variant D 水平位移表改成 fd2_tick_summon_anim_variant_d_3slot 的區域陣列初值

## 提議寫法

1. 刪除全域 `data_fd2_animation_summon_variant_d_x_offsets`（0x52511，`const int32[SUMMON_VARIANT_D_X_OFFSET_COUNT]`），改成 `fd2_tick_summon_anim_variant_d_3slot`（src/anim/anisummn.c）中帶初值的區域陣列：

   ```c
       int32 x_offsets[SUMMON_VARIANT_D_X_OFFSET_COUNT] = {
           30, -10, 70, 20, 100, 130, 40, 80, 110, 60 };
   ```

   單位 worktree 的 commit cf7be8df 已寫好區域陣列並刪掉 `memcpy`。
2. 刪除 `src/include/anim.h` 的 extern 宣告，以及 `src/table/anitab.c` 的定義與它前面的整段區塊註解；原位置留一段短註解，比照第 12、13 則：`/* 0x52511-0x52538 (40 bytes) is the initial value of fd2_tick_summon_anim_variant_d_3slot's local array x_offsets. */`。
3. 初值由編譯器放在 anisummn.c 的資料段，沒有名稱。Ghidra 0x52511 的標籤與型別照舊，處置寫「對應」。
4. 紀錄同步：`classify/fd2_tick_summon_anim_variant_d_3slot.tsv` 的 I:000272cb:1、M:000272d7:R；`data/object2_000521b3.md` 的 0x52511 各列與 `local:fd2_tick_summon_anim_variant_d_3slot:iVar1`；`data/object2_00053f42.md` 提到 0x52511 表以常數當長度的句子。

## 理由與 asm 位址（提出者）

- 原版 0x272CB-0x272D7 以 `MOV ECX,0xA`／`MOV EDI,ESP`／`MOV ESI,0x52511`／`REP MOVSD` 把 40 byte 複製到框架 [ESP]～[ESP+0x27]，排在任何呼叫之前；之後只讀寫副本（0x272FA 敵方每項 `ADD [ESP+EBX*4],0x82`、0x27456 `ADD ECX,[ESP+EDX*4+8]`），副本位址沒有傳給任何 callee。
- 主線寫成 `memcpy(全域)`，編成真的呼叫 memcpy，並把階段參數留在 ESI，整個本體的暫存器配置與原版不同。worktree 改成帶初值的區域陣列（加上其他依原版選的寫法）後，重建版本體與原版 0x272B8-0x274AF 同為 473 byte，除了位址 fixup 與呼叫的相對位移外逐 byte 相同。
- 屬 `src_conventions.md`「唯讀資料的 const 與擺放」中「函式開頭把它整段複製到框架，之後只讀副本」的「更長的是 `REP MOVSD`」，與第 10～13、16、17 則同一種做法。

## 相關的 key

- `classify/fd2_tick_summon_anim_variant_d_3slot.tsv`：I:000272cb:1、M:000272d7:R、M:000272d7:W。
- 資料物件紀錄：`object2_000521b3.md`（0x52511 各列與 `local:fd2_tick_summon_anim_variant_d_3slot:iVar1`）、`object2_00053f42.md`（0x52511 相關句子）。
- `tools/data_emit/data/data_routing.json` 的 addr 52511 項目：先前階段的產出，不改。

## 提出者

單位 fd2_tick_summon_anim_variant_d_3slot 的改寫者（第 36 張，順序 235/496）。worktree 分支 rewrite/fd2_tick_summon_anim_variant_d_3slot，改寫 commit cf7be8df。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_tick_summon_anim_variant_d_3slot`（0x272B8-0x274AF）的全部指令、0x52511 的引用與內容。

| 位址 | 內容 |
| --- | --- |
| 0x272B8、0x272C6 | 探測量 `PUSH 0x50`；四次 PUSH 後 `SUB ESP,0x28`，框架 0x28 byte 正好是這份副本 |
| 0x272C9 | `XOR EBP,EBP`：完成旗標放在 EBP、清 0，排在複製之前 |
| 0x272CB-0x272D7 | `MOV ECX,0xA`／`MOV EDI,ESP`／`MOV ESI,0x52511`／`REP MOVSD`：10 dword 從 0x52511 複製到 [ESP]～[ESP+0x27] |
| 0x272F6-0x27305 | 敵方（0x272ED 讀到的 byte 為 0）時 EBX 跑 0..9，`ADD [ESP+EBX*4],0x82`：寫的是框架副本 |
| 0x27446-0x27456 | 兩次 PUSH 之後 `ADD ECX,[ESP+EDX*4+0x8]` 即 [ESP+EDX*4] 的副本；EDX 是 0x540A7 的槽位位移索引，只會是槽號 0..3（0x27326）或 mod 10 的輪替值（0x2740A-0x27415），在 0..9 內 |
| 0x273C1、0x27465、0x27498 | 三個呼叫的參數都是值或全域，沒有推入框架副本的位址 |

- get_xrefs_to 0x52511：只有 0x272D2（DATA）與 0x272D7（READ），都在本函式內。
- read_memory 0x52511 起 44 byte：dword 30、−10、70、20、100、130、40、80、110、60，與提議的初值逐值相同；0x52539 起是 `00 08 18 10`（下一個物件）。
- `SUMMON_VARIANT_D_X_OFFSET_COUNT` 在 src/include/anim.h 為 10，與 `MOV ECX,0xA` 相符。

判斷：

- 函式對這張表只有開頭的一次整段複製，之後只以索引讀寫框架上的副本；資料區的表沒有被直接索引，副本位址也沒有傳出。依 `src_conventions.md`「唯讀資料的 const 與擺放」寫成帶初值的區域陣列。副本在 0x272FA 被 `+0x82` 寫入，區域陣列不能帶 const，提議的寫法沒有 const，相符。
- 型別：表中有負值（−10），只做 ADD，維持 `int32`。
- 表的意義（槽位的水平位移，敵方加 0x82）沒有變，只是宣告的位置由全域改成區域陣列。
- 不改名、不改 Ghidra：0x52511 在原版是資料區的獨立項目，標籤與 `int32[10]` 型別保留（處置同第 12、13、16、17 則），審核者沒有執行 `rename.py`，快照不變。
- 逐筆歸類的寫法（審核者決定，同第 17 則）：
  - I:000272cb:1：ECX=10 是 REP MOVSD 的 dword 次數，等於區域陣列 `x_offsets` 的元素數；認領的寫法改成 `SUMMON_VARIANT_D_X_OFFSET_COUNT`。不採 `sizeof(x_offsets)`：區域變數名不在 header，點名檢查會失敗，而且 sizeof 是 byte 數 40，不是 ECX 的 10。
  - M:000272d7:R：block_range 本來就不必被認領（原本是「非必要候選」）。區域陣列的初值沒有 src/ 名稱可寫，所以從資料物件紀錄的「紀錄對應」移除這一列，classify 的 `target` 改成中性寫法「0x52511（Ghidra 標籤 `data_fd2_animation_summon_variant_d_x_offsets`）起 10 個 int32，區域陣列 `x_offsets` 的初值，整段複製來源」；`range` 照舊 `len=I:000272cb:1*4`。
  - M:000272d7:W 與 S: 系列描述的是框架副本，不必改。
- 提出者的建置結果（473 byte 逐 byte 相同）是 worktree 的結果，審核者沒有重做；刪除後資料區的位置變化由單位的完整路徑關卡把關。

**通過。**

## 套用的分工

改到 code 與 data（刪除 `_DATA` 的一個全域、改變函式的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的函式還以 `memcpy` 讀這個全域，先在主線刪除會讓建置不過，所以審核者在主線只寫這份請求紀錄，沒有改 src/、Ghidra 或資料物件紀錄，沒有識別字改名（同第 17 則）。

由單位的改寫者在 worktree 放進同一個 commit 的：

1. src/：依「提議寫法」第 2 項刪除 `anim.h` 的 extern 與 `anitab.c` 的定義和區塊註解，原位置留短註解。原區塊註解中仍成立的內容（索引來源 0x540A7 與 mod 10 輪替、敵方 +0x82、位移不乘列距直接加到位址）若函式標頭還沒有，移過去。
2. `rebuild_info/records/data/object2_000521b3.md`：
   - 開頭與設計中說 0x52511 是 src/ 全域的地方（第 36、87 行一帶），補註已由第 18 則改成區域陣列 `x_offsets` 的初值。
   - 「全域型別」表移除 00052511 一列（第 138 行）。
   - 「Ghidra 標籤」表 0x52511 一列處置改「對應」，src/ 寫法填「fd2_tick_summon_anim_variant_d_3slot 的區域陣列 `x_offsets` 的初值」；`ref:` 列（第 696 行）不動。
   - 第 713 行 `local:` 列與第 755 行 I:000272cb:1 的寫法改成 `SUMMON_VARIANT_D_X_OFFSET_COUNT`（理由「REP MOVSD 的 dword 次數 10，區域陣列 `x_offsets` 的元素數」）；第 734 行的個別決定與第 756 行 M:000272d7:R 的紀錄對應依上面的判斷移除認領、改成中性寫法的說明。
   - 第 146、153、178、313、463-470、497 行是當時的核對、交接與已執行的套用步驟：說明當時處置的不改；仍描述 src/ 現況的句子（第 313 行 memcpy 長度、第 463 行起要寫進 anitab.c 的區塊註解）補一句「已由第 18 則改成區域陣列初值」。
3. `rebuild_info/records/data/object2_00053f42.md`：以常數當 0x52511 表長度的句子，句尾註明該全域已由第 18 則刪除、長度改由區域陣列 `x_offsets` 使用；屬已執行的套用紀錄，其餘不改。
4. `classify/fd2_tick_summon_anim_variant_d_3slot.tsv`：M:000272d7:R 的 `target` 依上面的中性寫法改，`note` 的「內嵌 memcpy」改成對應區域陣列的初值；改完資料物件紀錄後執行 `python tools/data_design/transcribe.py --write`，讓 I:000272cb:1 的 `target` 轉錄成 `` `SUMMON_VARIANT_D_X_OFFSET_COUNT` ``（【中性寫法】中「src/ 寫成 memcpy 的長度字面值 40」改成區域陣列的元素數）。確認 `rollcall.py --overlap --transcribed` 與 `renames.py` 通過；若點名因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單，是先前階段的產出紀錄，同第 13、17 則。

## 意義被推翻而受影響的函式

無。表的內容、長度與意義都沒有變，唯一的使用者是提出者單位。
