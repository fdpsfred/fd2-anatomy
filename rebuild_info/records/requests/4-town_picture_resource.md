# 4：0x526D7 的城鎮圖資源編號表改成 fd2_chapter_transition_menu 的區域陣列初值，enum fdother_resource 補三個城鎮圖成員

## 提議寫法

1. 刪除全域 `data_fd2_chapter_intro_panel_resource_idx_per_metadata_category_table`（0x526D7）：`src/include/field.h` 的 `extern` 宣告與 `src/table/chtab3.c` 的定義和它前面的區塊註解。唯一的使用者 `fd2_chapter_transition_menu`（`src/field/chtrans.c`）改成帶初值的區域陣列：

   ```c
       /* FDOTHER.DAT resource of the town picture for each
        * chapter_intro_metadata_entry.category (0..2). The original copies
        * these 3 bytes from 0x526D7 into the frame (0x2CAF3-0x2CAFE). */
       uint8 town_picture_resource[3] = { 0x0B, 0x3D, 0x3E };
   ```

   提出者建議刪除放在本單位 worktree 的改寫 commit（header、chtab3.c 與資料物件紀錄同一個 commit），這樣每個 commit 都建置得過；主線的函式目前仍逐 byte 讀這個全域。
2. Ghidra 0x526D7 的標籤保留，處置由「同名」改成「對應」（對應區域陣列 `town_picture_resource` 的初值），與 `src/anim/anispell.c` 六張表的做法相同。
3. 資料物件紀錄 `rebuild_info/records/data/object2_00052539.md` 跟著改：設計第 1 部分「13 張寫成全域表、14 張寫成區域陣列初值」改成 12 與 15；「全域型別」表 000526d7 一列移除；「Ghidra 標籤」表 000526d7 一列由「同名」改「對應」；「交出的事項」給第 36 張的那一則少一張表。`tools/rsrc_unresolved/verify_dead.py` 與 `tools/data_emit/data/data_routing.json` 以這個名稱當 key 的地方由審核者決定是否同步。
4. （可選）在 `src/include/rsrc.h` 的 `enum fdother_resource` 補三個成員，讓區域陣列的初值不用字面值：

   ```c
       FDOTHER_TOWN_PICTURE_VARIANT_0 = 0x0B, /* town screen picture, chapter_intro_metadata_entry.category 0 */
       FDOTHER_TOWN_PICTURE_VARIANT_1 = 0x3D, /* town screen picture, category 1 */
       FDOTHER_TOWN_PICTURE_VARIANT_2 = 0x3E, /* town screen picture, category 2 */
   ```

## 理由與 asm 位址（提出者）

- 原版對 0x526D7 的引用只有函式開頭的整段複製：0x2CAF3 `LEA EDI,[ESP+4]`、0x2CAF7 `MOV ESI,0x526d7`、0x2CAFC `MOVSW`、0x2CAFE `MOVSB`，之後 0x2CD49 `MOVZX EAX,byte ptr [ESP+EAX+4]` 讀的是框架中的副本。這是 WPP386 對「帶初值的 3 byte 區域陣列」的編法（`rebuild_info/original_compiler.md`「記憶體模型」；`rebuild_info/src_conventions.md`「唯讀資料的 const 與擺放」）。`object2_00052539.md` 設計第 1 部分已認定這 27 張表是區域陣列的初值，並在「交出的事項」把「全域表改成區域陣列初值」交給第 36 張。
- 保留全域的寫法都編不出原版的指令（提出者在 worktree 逐一建置後與原版比對）：逐 byte 指定是三組 `MOV AL,[表+n]`／`MOV [ESP+n],AL`；`memcpy(陣列, 表, 3)` 是呼叫 memcpy，框架與探測量也不同；以 3 byte 結構指定從全域複製雖然有 `MOVSW`／`MOVSB`，但整個函式多 4 條指令、框架位移不同。寫成帶初值的區域陣列後，0x2CAE7-0x2CAFF 的六條指令、四個框架位移與初始化順序都與原版相同。
- 改成區域陣列後，全域在 src/ 沒有任何引用；留著就是一份沒有人讀的重複資料。刪除會讓 chtab3.c 中它後面的資料往前移 3 byte（前面是 0x526B9 `data_fd2_chapter_per_chapter_category_table[30]`，後面是 0x526DA `data_fd2_ui_chapter_intro_dialog_corner_offset_table_a`）；初值的 3 byte 改由編譯器放在 chtrans.c 的 `_DATA`。本單位的機器碼比對已是 DIFFERENT，續做時走完整路徑。
- `param_fd2_load_dat_resource.md`「交出的事項」已指出這張表的元素是 FDOTHER.DAT 的資源編號、可補 `enum fdother_resource` 的成員。

## 相關的 key

- `fd2_chapter_transition_menu`：D:0002caf3:1、M:0002cafc:R、M:0002cafc:W、M:0002cafe:R、M:0002cafe:W（3 byte 整段複製）、S:0002cd49:R（讀副本）、I:0002cd94:0 與 I:0002cc9a:0（同一個 enum fdother_resource 的其他成員）。
- 資料物件紀錄：`rebuild_info/records/data/object2_00052539.md`（000526d7 的三列與交出的事項）、`rebuild_info/records/data/param_fd2_load_dat_resource.md`（交出的事項：FDOTHER 編號表可補成員）。

## 提出者

單位 fd2_chapter_transition_menu 的改寫者（第 36 張）。worktree 分支 rewrite/fd2_chapter_transition_menu，改寫 commit b88e892b（行為修正 commit 02b2b677 在它之前）。

## 狀態

通過（四項全部）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_chapter_transition_menu`（0x2CAD7-0x2CF70）的全部指令、0x526D7 的引用與內容，結論如下。

對 0x526D7 的引用與內容：

- get_xrefs_to 0x526D7 只有兩筆，都在本函式：0x2CAF7（取位址）與 0x2CAFC（讀）。全程式沒有別的指令引用這 3 byte。
- read_memory 0x526D7 的 3 byte 是 `0b 3d 3e`。前一項是 0x526B9 的 30 byte 表（0x2CBF7 `CMP byte ptr [EAX+0x526b9],0`），後一項從 0x526DA 開始，所以長度是 3。

函式中與這張表有關的指令：

| 位址 | 內容 |
| --- | --- |
| 0x2CAD7-0x2CAE4 | 堆疊探測 `PUSH 0x44`／`CALL 0x36CD7`；保存 EBX、ESI、EDI；`SUB ESP,0x10`，框架 16 byte |
| 0x2CAE7 | `MOV byte ptr [ESP+8],0`：選單結束旗標（0x2CF39 寫入、0x2CF3D 讀） |
| 0x2CAEC | `MOV dword ptr [ESP],0`：0x2CD4F 推入的緩衝區指標，全程是 0 |
| 0x2CAF3-0x2CAFE | `LEA EDI,[ESP+4]`、`MOV ESI,0x526d7`、`MOVSW`、`MOVSB`：把 3 byte 整段複製到框架 [ESP+4]～[ESP+6] |
| 0x2CAFF | `MOV byte ptr [ESP+0xC],0`：G 鍵的曲目編號（0x2CE52-0x2CE67） |
| 0x2CD1C-0x2CD29 | `CALL 0x4E4B9` 取章節開場中繼資料項、存進 0x54137，`MOV BL,[EAX]` 讀 +0 的 `category` |
| 0x2CD46-0x2CD58 | `MOVZX EAX,BL`、`MOVZX EAX,byte ptr [ESP+EAX+4]` 以 category 為索引讀框架中的副本，`PUSH EAX`、`PUSH dword ptr [ESP+4]`（就是 0x2CAEC 的 0）、`PUSH 0x51a4d`、`CALL 0x111BA`：副本的元素是 `fd2_load_dat_resource` 的資源編號，檔案是 0x51A4D |
| 0x2CD62-0x2CD87 | 載入的資源以 `CALL 0x4E63D` 解到 `[0x53A5D] + 0x8088`、列距 0x1C8，然後釋放 |

判斷：

- **第 1 項（刪除全域、改成區域陣列初值）通過。** 四個框架物件在函式開頭依位址以外的固定順序一次設好（0x2CAE7、0x2CAEC、0x2CAF3-0x2CAFE、0x2CAFF），其中三個是立即值、這一個是從資料區整段搬入；之後只有 0x2CD49 讀副本，沒有任何指令以索引直接讀 0x526D7，副本的位址也沒有傳給別的函式。這與 `object2_00052539.md` 設計第 1 部分對 27 張表的認定相同，也與該紀錄已經寫成區域陣列初值的召喚表（`MOV EAX,[表]`／`MOV [ESP+n],EAX`）和掉落紀錄（`MOV ESI,<表>`／`MOVSW`／`MOVSB`）是同一種編法。原始碼中這 3 byte 沒有名稱可言，是區域陣列的初值；全域是重建時為了放資料而造的，改寫後沒有引用，依 `src_conventions.md`「唯讀資料的 const 與擺放」不保留。提出者所說「其他三種寫法編不出原版指令」是提出者在 worktree 的建置結果，審核者沒有重做；它由單位自己的組語逐條比對關卡把關，不影響本項結論。
- **第 2 項（Ghidra 標籤保留、處置改「對應」）通過。** 0x526D7 的 3 byte 在原版確實是資料區的一個獨立項目，Ghidra 的標籤與 `byte[3]` 型別照舊，不需要改 Ghidra；紀錄的處置寫成「對應」，src/ 寫法欄寫 `fd2_chapter_transition_menu` 的區域陣列 `town_picture_resource` 的初值。
- **第 3 項（資料物件紀錄）通過**，內容照提出者所列。
- **第 4 項（enum 成員）通過，採用提議的三個名稱。** 0x2CD49-0x2CD58 證實元素是 FDOTHER.DAT（0x51A4D）的資源編號，屬於 `enum fdother_resource` 的定義域；0x0B、0x3D、0x3E 在 enum 中原本沒有成員。「town picture」的依據：解碼目的 `[0x53A5D] + 0x8088` 中 0x8088 = 72 × 0x1C8 + 72，而 0x2CD04 配置的工作區是 0x25680 = 0x1C8 × 0x150 byte，也就是四周各留 72 像素的工作區中畫面左上角的位置，載入的是鋪滿城鎮畫面的底圖；索引是 `chapter_intro_metadata_entry.category`，`src/include/table.h` 已把它註解成「town screen appearance variant (0..2)」，成員名的 `VARIANT_0`～`VARIANT_2` 與它一致。三張圖各自畫的是什麼沒有以實機核對，所以名稱只寫變體編號，不寫內容。

套用的分工：

- 審核者在主線做完的：`src/include/rsrc.h` 的 `enum fdother_resource` 新增 `FDOTHER_TOWN_PICTURE_VARIANT_0`（0x0B）、`FDOTHER_TOWN_PICTURE_VARIANT_1`（0x3D）、`FDOTHER_TOWN_PICTURE_VARIANT_2`（0x3E）；Ghidra 的 `/fd2/rsrc/fdother_resource` 新增同名同值的三個成員（大小維持 1 byte）並匯出快照。只增加 enum 成員，FD2.EXE 不變。沒有識別字改名，`rename.py` 沒有執行。
- 由單位 fd2_chapter_transition_menu 的改寫者在 worktree 接上主線後、放進同一個改寫 commit 的（主線的函式還在讀這個全域，先在主線刪除會讓主線建置不過；資料物件紀錄的「全域型別」與「Ghidra 標籤」兩列描述的是 src/ 的全域，必須與刪除同一個 commit 才與 src/ 相符）：
  1. `src/field/chtrans.c` 區域陣列的初值改寫成 `{ FDOTHER_TOWN_PICTURE_VARIANT_0, FDOTHER_TOWN_PICTURE_VARIANT_1, FDOTHER_TOWN_PICTURE_VARIANT_2 }`（值相同，機器碼不變）。
  2. 刪除 `src/include/field.h` 的 `extern` 一行，並把它上方區塊註解中講這張表的句子（「The intro panel resource idx is selected by the chapter-intro category byte (metadata[0]).」）一併刪掉；刪除 `src/table/chtab3.c` 的定義與它前面的區塊註解。
  3. `rebuild_info/records/data/object2_00052539.md`：設計第 1 部分的裁決改成 12 張全域表、15 張區域陣列初值（列舉處加上 `fd2_chapter_transition_menu` 的這一張），開頭「其中 30 張是 src/ 的全域，14 張在 src/ 是區域陣列的初值」改成 29 與 15；「全域型別」表移除 000526d7 一列；「Ghidra 標籤」表 000526d7 一列的處置改「對應」、src/ 寫法欄寫「`fd2_chapter_transition_menu` 的區域陣列 `town_picture_resource` 的初值」；「交出的事項」給第 36 張的那一則 13 張改成 12 張。
  4. `rebuild_info/records/data/param_fd2_load_dat_resource.md`「交出的事項」給 FDOTHER 編號表持有單位的一則：0x526D7 的部分已完成，從那一則移除。
  5. `tools/rsrc_unresolved/verify_dead.py`：`tbl_names` 移除這個名稱，改成像同檔對 `sfx_bank_index` 那樣從 `src/field/chtrans.c` 的 `town_picture_resource[3]` 讀初值（初值現在是 enum 常數，要經 `rsrc.h` 換成數值），否則這張表的三個編號會從它的統計中消失。
  6. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。
- 不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info.json`、`src_info_by_name.json`、`tools/code_emit/data/emit_issues.json`、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄（`object2_00052539.md`「交出的事項」已如此認定），不跟著改。
- 知識庫 `assets/tables/chapter_intro_metadata.md`、`program_info/town_menu.md`、`resource_info/fdother.md` 以這個名稱稱呼 0x526D7：Ghidra 的標籤還在，位址與內容的說法仍然正確；「src/ 的全域表」改成「區域陣列初值」的措辭交給知識庫翻新（第 42 張）。

## 意義被推翻而受影響的函式

無。表的內容、索引（`category`）與元素的意義（FDOTHER.DAT 的資源編號）都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_chapter_transition_menu` 是唯一的使用者，沒有別的單位受影響。
