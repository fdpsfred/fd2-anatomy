# 9：0x5204A 的未命中標示精靈編號表改成 fd2_show_miss_indicator 的區域陣列初值，enum ui_sprite 補三個 MISS 字形成員

## 提議寫法

1. 刪除全域 `data_fd2_battle_miss_indicator_sprite_ids`（0x5204A，`const uint8[4]`）：`src/include/anim.h` 的 `extern` 一行、`src/table/btltab.c` 的定義與它前面的區塊註解；前一個全域 `data_fd2_battle_damage_number_format_buffer` 的區塊註解中提到它的那一句一併改寫。唯一的使用者 `fd2_show_miss_indicator`（`src/anim/anicombt.c`）在 worktree 已改成帶初值的區域陣列 `uint8 sprite_ids[FLOATING_DAMAGE_SPRITES_PER_ENTRY] = { 0x74, 0x75, 0x76, 0x76 };`。刪除放進本單位 worktree 的改寫 commit（主線的函式還以 memcpy 讀這個全域）。
2. Ghidra 0x5204A 的標籤與 `uint8[4]` 型別保留；資料物件紀錄 `rebuild_info/records/data/object2_0005202c.md` 的處置由「拆開」改成「對應」，對應 `fd2_show_miss_indicator` 的區域陣列 `sprite_ids` 的初值（與同一份紀錄中 0x5202C 的做法相同）。
3. `object2_0005202c.md` 的開頭計數、設計第 2 項、「型別、長度、邊界與依據」的 0x5204A 條目、「全域型別」表的 0005204a 一列（移除）、「Ghidra 標籤」表的 0005204a 一列跟著改；逐筆歸類 `classify/fd2_show_miss_indicator.tsv` 的 M:0001e1ee:R 的寫法交審核者決定。`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info.json`、`src_info_by_name.json` 不動。
4. `src/include/gfx.h` 的 `enum ui_sprite` 在 `UI_SPRITE_FLOAT_DIGITS_GREEN`（0x69..0x73）與 `UI_SPRITE_DIGITS_YELLOW`（0x77）之間補三個成員：

   ```c
   UI_SPRITE_FLOAT_MISS_M = 0x74, /* floating "MISS" mark: 'M' (7x7) */
   UI_SPRITE_FLOAT_MISS_I = 0x75, /* floating "MISS" mark: 'I' (5x7) */
   UI_SPRITE_FLOAT_MISS_S = 0x76, /* floating "MISS" mark: 'S' (6x7), used for both the third and the fourth glyph */
   ```

   區域陣列的初值寫成 `{ UI_SPRITE_FLOAT_MISS_M, UI_SPRITE_FLOAT_MISS_I, UI_SPRITE_FLOAT_MISS_S, UI_SPRITE_FLOAT_MISS_S }`。
5. `src/include/anim.h` 的原型 `void fd2_show_miss_indicator(uint32 target);` 參數名改成與定義相同的 `target_idx`。

## 理由與 asm 位址（提出者）

- 原版對 0x5204A 的引用只有函式開頭的整段複製：0x1E1EE `MOV EAX,[0x5204a]`、0x1E1F3 `MOV dword ptr [ESP],EAX`；之後 0x1E255 `MOV BL,byte ptr [ESP+EDX]` 讀框架上的副本，副本的位址沒有傳出。這是 WPP386 對帶初值的 4 byte 區域陣列的編法（`rebuild_info/src_conventions.md`「唯讀資料的 const 與擺放」、`rebuild_info/original_compiler.md`「記憶體模型」）。
- 主線的 `memcpy(sprite_ids, data_fd2_battle_miss_indicator_sprite_ids, 4)` 編成真的呼叫 memcpy，探測量 `PUSH 0x18`（原版 `PUSH 0xC`），60 條指令（原版 55 條）。worktree commit 3b3e5c41 改成帶初值的區域陣列後 55 條指令與原版逐條相同。
- 字形：以真實的 FDOTHER.DAT 第 5 項（UI 精靈表）解出 0x74 是 7×7 的「M」、0x75 是 5×7 的「I」、0x76 是 6×7 的「S」；0x73 是綠色浮動數字組的「?」，0x77 起是黃色數字組。精靈編號寫進 `data_fd2_battle_floating_damage_sprite_id_queue`（0x1E258），消費者在 0x1E03D-0x1E049 以它當 `data_fd2_ui_anim_sprite_sheet_ptr`（0x53A81）位移表的索引，屬於 `enum ui_sprite` 的定義域。

## 相關的 key

- `fd2_show_miss_indicator`：M:0001e1ee:R（0x5204A 起 4 byte 的整段讀取）、S:0001e1f3:W（寫進框架副本）、S:0001e255:R（讀副本）、M:0001e258:W（寫進精靈編號佇列）。
- 資料物件紀錄 `object2_0005202c.md` 中的 0005204a。

## 提出者

單位 fd2_show_miss_indicator 的改寫者（第 36 張）。worktree 分支 rewrite/fd2_show_miss_indicator，改寫 commit 3b3e5c41（接上主線 ecc8db97；沒有行為修正）。

## 狀態

通過（五項全部）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_show_miss_indicator`（0x1E1DC-0x1E291）的全部指令、消費者 `fd2_animate_spell_projectile_paths`（0x1DF58-0x1E0DA）的全部指令，以及 0x5204A 的引用與內容，並以真實遊戲檔解出三個精靈。

對 0x5204A 的引用與內容：

- get_xrefs_to 0x5204A 只有一筆：0x1E1EE（讀），在本函式。全程式沒有別的指令引用這 4 byte。
- read_memory 0x52045 起 12 byte 是 `20 20 20 20 00 74 75 76 76 08 02 00`：0x52045～0x52049 是 5 byte 的格式緩衝區，0x5204A～0x5204D 是 `74 75 76 76`，0x5204E 起是下一張表。Ghidra 現在的定義是 0x52045 `uchar[5]`、0x5204A `uchar[4]`（`ghidra_snapshot/data.txt`）。

`fd2_show_miss_indicator`：

| 位址 | 內容 |
| --- | --- |
| 0x1E1DC-0x1E1E7 | 堆疊探測 `PUSH 0xc`／`CALL 0x36CD7`；`PUSH EBX`、`SUB ESP,0x4`：框架只有 4 byte |
| 0x1E1EA | `MOV ECX,[ESP+0xc]`：第 1 個參數（角色索引） |
| 0x1E1EE-0x1E1F3 | `MOV EAX,[0x5204a]`、`MOV [ESP],EAX`：4 byte 一次搬進框架，排在讀角色座標（0x1E201 起）與視窗裁切（0x1E20F-0x1E243）之前；被裁掉時也照樣搬 |
| 0x1E245-0x1E263 | 迴圈 EDX 從 0 到 3（0x1E260 `CMP EDX,0x4`／`JGE`） |
| 0x1E249-0x1E258 | `MOV EAX,[0x53ec4]`；`MOV [EDX+EAX+0x53dfc],CL` 寫目標角色索引；`MOV BL,[ESP+EDX]` 讀框架副本的第 EDX byte，`MOV [EDX+EAX+0x53c6c],BL` 寫進精靈編號佇列 |
| 0x1E265-0x1E284 | `MOV AL,DL`、`MOV AH,5`、`MUL AH`：格序×5；格序 1 加 3、其餘加 2，寫進 0x53D34 的 X 偏移佇列：2、8、12、17 |
| 0x1E286 | `ADD dword ptr [0x53ec4],4` |

消費者 `fd2_animate_spell_projectile_paths`：0x1E012 `MOVZX EDX,byte ptr [ESI+0x53c6c]` 讀精靈編號（0 就跳過），0x1E03D-0x1E049 `MOV EDX,[0x53a81]`、`MOV ECX,[EDX+EAX*4+6]`、`ADD ECX,EDX`：以編號為索引取 UI 精靈表（`data_fd2_ui_anim_sprite_sheet_ptr`）位移表在 +6 的第 n 項，加上表的基底就是這個精靈的位址，0x1E0B0 交給 0x4E85B 畫出。

字形（以 `tools/decoders/rle_decoder.py` 的 `_read_dat_entry` 讀 `fd2_game_files/FDOTHER.DAT` 第 5 項，位移表在 +6、每項 4 byte，精靈開頭是寬、高各 2 byte，接著以 `dialog_pixel_decode` 解出像素；`#` 是非 0 像素，含黑色外框）：

```
0x74 7x7    0x75 5x7   0x76 6x7
.##.##.     .###.      ..###.
#######     #####      .#####
#######     .###.      #####.
#######     .###.      .####.
###.###     .###.      .#####
###.###     #####      #####.
.#...#.     .###.      .###..
```

同時解出的 0x72（6×7）與 0x73（6×7，綠色組的「?」位置）是另一種形狀，0x77 是 6×8 的實心方塊（黃色數字組的第一個精靈，大小與前面不同），三個字形夾在兩組數字精靈之間，與提出者所說一致。四格依序是 M、I、S、S，X 偏移 2、8、12、17 讓 5 像素寬的「I」前後各少留一點空隙，畫出來就是「MISS」。

判斷：

- **第 1 項（刪除全域、改成區域陣列初值）通過。** 全程式對 0x5204A 只有開頭的一次整段搬移，之後只以索引讀框架上的副本，副本的位址沒有傳給別的函式；搬移排在裁切檢查之前，與「宣告時帶初值」相符。這與第 4、5 則請求和 `object2_0005202c.md` 對 0x5202C 的認定是同一種編法（4 byte 的初值由 WPP386 編成一次 dword 搬移，與第 4 則召喚表的 `MOV EAX,[表]`／`MOV [ESP+n],EAX` 相同）。全域是重建時為了放資料而造的，改寫後沒有引用，依 `src_conventions.md`「唯讀資料的 const 與擺放」不保留。提出者所說「改寫後 55 條指令與原版逐條相同」是 worktree 的建置結果，審核者沒有重做；它由單位自己的關卡把關。
- **第 2 項（Ghidra 標籤保留、處置改「對應」）通過。** 這 4 byte 在原版確實是資料區的一個獨立項目，Ghidra 的標籤與型別照舊，不需要改 Ghidra。
- **第 3 項（資料物件紀錄與逐筆歸類）通過**，逐筆歸類的寫法由審核者決定如下（見「套用的分工」第 4 點）：M:0001e1ee:R 是直接位址的封閉事實與紀錄重疊的 key（`workspace/rollcall/closed_facts.tsv` 列為 `fact_direct_addr`），點名在 `--overlap` 下要求它的 `target` 以反引號寫出這個位址上的 Ghidra 標籤，所以反引號中的 `data_fd2_battle_miss_indicator_sprite_ids` 保留（它是 Ghidra 的標籤名，標籤不刪），只加上「區域陣列 `sprite_ids` 的初值」的說法；這與第 5 則對 0x5202C 的處理（中性寫法加「區域陣列 `hop_rows` 的初值」）一致，差別只在於 0x5202C 的那筆不是直接位址、不必寫標籤。
- **第 4 項（enum 成員）通過，採用提議的三個名稱。** 精靈編號以 0x53A81 位移表的索引使用，屬於 `enum ui_sprite` 的定義域（`gfx.h` 的註解：FDOTHER.DAT[5] 的精靈索引）；0x74～0x76 在 enum 中原本沒有成員。名稱的 `FLOAT_` 與同一個佇列的 `UI_SPRITE_FLOAT_DIGITS_WHITE`／`_GREEN` 一致，`MISS_M`／`_I`／`_S` 是解出的字形。0x76 同時是第 3、4 格，只要一個成員。
- **第 5 項（原型參數名）通過。** 只改名稱，定義已是 `target_idx`。

## 套用的分工

- 審核者在主線做完的：`src/include/gfx.h` 的 `enum ui_sprite` 新增 `UI_SPRITE_FLOAT_MISS_M`（0x74）、`UI_SPRITE_FLOAT_MISS_I`（0x75）、`UI_SPRITE_FLOAT_MISS_S`（0x76）；`src/include/anim.h` 的 `fd2_show_miss_indicator` 原型參數名改成 `target_idx`；Ghidra 的 `/fd2/gfx/ui_sprite` 新增同名同值的三個成員（大小維持 1 byte）並匯出快照。建置的 FD2.EXE 與 baseline 逐 byte 相同（`hash_check.py`），`rollcall.py --overlap --transcribed` 與 `data_rollcall.py --complete` 都是 failures 0。沒有識別字改名，`rename.py` 沒有執行。
- 由單位 fd2_show_miss_indicator 的改寫者在 worktree 接上主線後、放進同一個改寫 commit 的（主線的函式還在讀這個全域，先在主線刪除會讓主線建置不過；資料物件紀錄的「全域型別」與「Ghidra 標籤」兩列描述的是 src/ 的全域，必須與刪除同一個 commit 才與 src/ 相符）：
  1. `src/anim/anicombt.c` 區域陣列的初值改寫成 `{ UI_SPRITE_FLOAT_MISS_M, UI_SPRITE_FLOAT_MISS_I, UI_SPRITE_FLOAT_MISS_S, UI_SPRITE_FLOAT_MISS_S }`（值相同，機器碼不變）；標頭註解中「sprites 0x74 'M', ...」的地方可改用成員名。
  2. 刪除 `src/include/anim.h` 的 `extern const uint8 data_fd2_battle_miss_indicator_sprite_ids[4];` 一行；刪除 `src/table/btltab.c` 的定義與它前面的區塊註解；`data_fd2_battle_damage_number_format_buffer` 區塊註解中「The next symbol, data_fd2_battle_miss_indicator_sprite_ids, starts at 0x5204A.」改成說明 0x5204A 起的 4 byte 是 `fd2_show_miss_indicator` 的區域陣列 `sprite_ids` 的初值。
  3. `rebuild_info/records/data/object2_0005202c.md`：開頭「28 張唯讀的表（27 個 src/ 的全域，加上 0x5202C 那張…）」改成 26 個全域加兩張區域陣列初值（0x5202C 與 0x5204A，後者註明本請求第 9 則），「27 個全域中…其餘 26 個維持現名」的計數跟著改成 26 與 25；設計第 2 項與「型別、長度、邊界與依據」的 0x5204A 條目改寫成「`fd2_show_miss_indicator` 的區域陣列 `sprite_ids` 的初值（0x5204A，`uint8[4]`，src/ 沒有對應的全域）」，依據照舊；「全域型別」表移除 0005204a 一列；「Ghidra 標籤」表 0005204a 一列的處置改「對應」、src/ 寫法欄寫「`fd2_show_miss_indicator` 的區域陣列 `sprite_ids` 的初值」。「後續事項」152 與「重大翻案」中講 0x5204D 的段落是當時的結論與處置，不改。
  4. `rebuild_info/records/classify/fd2_show_miss_indicator.tsv` 的 M:0001e1ee:R：`target` 改成「0x5204A（`data_fd2_battle_miss_indicator_sprite_ids`）起 4 byte 的未命中標示精靈編號（區域陣列 `sprite_ids` 的初值，內容 0x74、0x75、0x76、0x76），以一次 dword 讀出」：反引號中的 Ghidra 標籤名要保留，否則點名的 `--overlap` 檢查 3 失敗。`note` 中「對應 src 的 4 byte memcpy」改成對應區域陣列的初值，並刪掉「Ghidra 目前把 0x52045 定義成 byte[8]…這次讀取跨過該資料項目的邊界」這段已不成立的敘述（Ghidra 已是 0x52045 `uchar[5]`、0x5204A `uchar[4]`，0x5204D 的標籤已刪）。S:0001e1f3:W、S:0001e255:R 已是中性寫法，不必改。
  5. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查要求 classify 中反引號的名稱是 src/ 的識別字而因此失敗，那是點名規則與「Ghidra 標籤保留、src/ 刪除全域」的衝突，回報給問題帳本，不要以刪掉反引號繞過。
- 不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info.json`、`src_info_by_name.json`、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，不跟著改。知識庫沒有引用這個全域名。

## 意義被推翻而受影響的函式

無。表的內容、索引與元素的意義（UI 精靈表的精靈編號）都沒有變，只是宣告的位置由全域改成區域陣列，三個 enum 成員是新增的名稱；`fd2_show_miss_indicator` 是唯一的使用者，沒有別的單位受影響。
