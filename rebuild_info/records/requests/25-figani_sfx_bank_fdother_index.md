# 25：0x525D6 的 FIGANI 音效庫 FDOTHER 編號對照表改成 fd2_load_figani_sfx_bank 的區域陣列初值，並為 FDOTHER 0x30～0x35 補 enum 成員

## 提議寫法

1. 刪除全域 `data_fd2_audio_figani_sfx_bank_fdother_index_lut`（0x525D6，`const uint8[6]`），改成 `fd2_load_figani_sfx_bank` 中帶初值的區域陣列 `uint8 fdother_index[6] = { 0x30, 0x31, 0x32, 0x33, 0x34, 0x35 };`。單位 worktree 的 commit 1412b4f0 已經寫好區域陣列並刪掉 `memcpy`，全域暫時保留、沒有人引用。
   - `src/audio/audio.c`：維持 1412b4f0 的寫法（區域陣列；標頭說明初值在 0x525D6、6 byte、開頭複製到框架、框架佔 8 byte、索引沒有上界檢查）。
   - 刪除 `src/include/audio.h` 的 extern 宣告一行，以及 `src/table/audtab.c` 的定義與它前面的整段區塊註解；原位置留一段簡短註解，說明 0x525D6～0x525DB 的 6 byte 是 `fd2_load_figani_sfx_bank` 的區域陣列 `fdother_index` 的初值（比照第 13 則對 0x52618 的處理）。
   - Ghidra 的 0x525D6 標籤與型別照舊，紀錄的處置寫「對應」，比照第 12、13 則。
2. 在 `src/include/rsrc.h` 的 `enum fdother_resource` 為 0x30～0x35 補 6 個成員 `FDOTHER_FIGANI_SFX_BANK_1`～`FDOTHER_FIGANI_SFX_BANK_6`，區域陣列初值改寫成這 6 個常數。這是 `rebuild_info/records/data/param_fd2_load_dat_resource.md`「交出的事項」中「給 FDOTHER 編號表的持有單位」那一項的處置。
3. 紀錄同步修改：`rebuild_info/records/data/object2_00052539.md`（0x525D6 各列）、`rebuild_info/records/classify/fd2_load_figani_sfx_bank.tsv`（M:0002bcb6:R、M:0002bcb7:R 的 target，框架副本三筆可補說明）、`tools/rsrc_unresolved/verify_dead.py`（改從 `src/audio/audio.c` 的 `fdother_index[6]` 讀初值）；知識庫 `resource_info/fdother.md` 第 118 行與 `resource_info/figani.md` 第 49 行的說法由審核者決定。

## 理由與 asm 位址（提出者）

- 原版 0x2BCAF-0x2BCB7 以 `MOV EDI,ESP`、`MOV ESI,0x525d6`、`MOVSD`、`MOVSW` 把 6 byte 內嵌複製到框架，之後只在 0x2BCC7 以 `MOVZX EAX,byte ptr [ESP+EAX*1-0x1]` 讀這份副本，副本的位址沒有傳給任何 callee。主線的 src/（`memcpy` 全域）編成 `PUSH 6`／`PUSH 表`／`LEA`／`CALL memcpy`，堆疊探測 0x1C，保存 EBX；原版的堆疊探測是 0x20，保存 ESI、EDI。
- 在 worktree 寫成帶初值的區域陣列，並讓 `uint8 *sfx_bank = 0;` 先宣告後，重建版本體與原版 0x2BC9A-0x2BCE4 逐條相同。
- 這屬於 `src_conventions.md`「唯讀資料的 const 與擺放」中「函式開頭把它整段複製到框架，之後只讀副本」的情形；`object2_00052539.md`「交出的事項」把這類轉換交給逐函式改寫。
- get_xrefs_to 0x525D6 只有 0x2BCB1（DATA）與 0x2BCB6（READ）；read_memory 0x525D6 起是 `30 31 32 33 34 35`。
- 第 2 點：0x30～0x35 是 FDOTHER.DAT 中這 6 個 FIGANI 音效庫，只有這張表會產生這些編號（`resource_info/fdother.md`）。

## 相關的 key

`rebuild_info/records/classify/fd2_load_figani_sfx_bank.tsv` 的 M:0002bcb6:R、M:0002bcb7:R、M:0002bcb6:W、M:0002bcb7:W、S:0002bcc7:R；`rebuild_info/records/data/object2_00052539.md`（0x525D6 各列）；`rebuild_info/records/data/param_fd2_load_dat_resource.md`「交出的事項」；`tools/data_emit/data/data_routing.json` 中以這個名稱為 key 的項目（先前階段的產出，不改）。

## 提出者

單位 fd2_load_figani_sfx_bank 的改寫者（第 36 張，順序 323/496）。

## 狀態

通過（兩項都通過）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_load_figani_sfx_bank`（0x2BC9A-0x2BCE4）的全部指令，以及 0x525D6 的引用與內容。

- get_xrefs_to 0x525D6 只有兩筆：0x2BCB1（DATA，取位址）與 0x2BCB6（READ），都在本函式。
- read_memory 0x525D0 起 16 byte 是 `55 56 57 58 59 5a 30 31 32 33 34 35 33 6e 13 69`：0x525D6～0x525DB 是 `30 31 32 33 34 35`，與提議的初值相同；0x525DC 起是下一項（結局名單的表）。

| 位址 | 內容 |
| --- | --- |
| 0x2BC9A-0x2BC9F | 堆疊探測 `PUSH 0x20`／`CALL 0x36CD7` |
| 0x2BCA4-0x2BCA6 | 保存 ESI、EDI，`SUB ESP,8`：框架 8 byte |
| 0x2BCA9 | `MOV EAX,[ESP+0x14]`：唯一的參數（姿勢表指標） |
| 0x2BCAD | `XOR EDX,EDX`：回傳值先設 0，排在複製之前 |
| 0x2BCAF-0x2BCB7 | `MOV EDI,ESP`、`MOV ESI,0x525d6`、`MOVSD`、`MOVSW`：6 byte 整段複製到框架 [ESP+0]～[ESP+5]；[ESP+6]、[ESP+7] 沒有讀寫 |
| 0x2BCB9-0x2BCC1 | 指標為 0 或 `byte [EAX+4]`（`anim_sheet.sfx_bank_id`）為 0 時跳到 0x2BCDD，回傳 0 |
| 0x2BCC3-0x2BCC7 | `MOVZX EAX,byte [EAX+4]`、`MOVZX EAX,byte ptr [ESP+EAX-1]`：以 `sfx_bank_id − 1` 讀框架副本，沒有上界檢查 |
| 0x2BCCC-0x2BCD3 | `PUSH EAX`（資源編號）、`PUSH EDX`（0）、`PUSH 0x51a4d`（FDOTHER.DAT 的檔名）、`CALL 0x111BA`（`fd2_load_dat_resource`） |
| 0x2BCDB-0x2BCE4 | 回傳載入的指標；`ADD ESP,8`、還原暫存器、`RET` |

判斷：

- **第 1 項（刪除全域、改成區域陣列初值）通過。** 函式對 0x525D6 只有開頭的一次整段複製，之後只以索引讀框架上的副本（0x2BCC7），資料區的表沒有被直接以索引讀取，副本的位址也沒有傳給別的函式。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」的情形，規定寫成帶初值的區域陣列；複製排在第一個呼叫之前，與宣告時帶初值相符。長度 6：複製是 4 + 2 byte，框架其餘 2 byte 沒有讀寫，8 byte 是 6 對齊到 4 的結果。元素型別 `uint8`：0x2BCC7 是 MOVZX 零擴充讀 byte。不帶 `const`，與第 5、10～13、19、22、24 則的區域陣列一致。全域是重建時為了放資料而造的，改寫後沒有引用，不保留。
- **Ghidra 標籤保留。** 這 6 byte 在原版是資料區的一個獨立項目，標籤 `data_fd2_audio_figani_sfx_bank_fdother_index_lut` 與型別 `byte[6]` 照舊，資料物件紀錄的處置改寫「對應」，比照第 12、13、24 則。本函式的 Ghidra plate 中「copies data_fd2_audio_figani_sfx_bank_fdother_index_lut … onto the stack」的說法對原版仍然成立，函式註解由單位自己的 Ghidra 對齊處理。
- **第 2 項（enum 成員）通過，採用提議的 6 個名稱。** 0x2BCCC-0x2BCD3 證實副本的元素是以 0x51A4D（FDOTHER.DAT）呼叫 `fd2_load_dat_resource` 的資源編號，屬於 `enum fdother_resource` 的定義域；0x30～0x35 在 enum 中原本沒有成員。在主線 src/ 中，FDOTHER 的載入點（`tools/rsrc_unresolved/verify_dead.py` 列出的 62 處）沒有以這些值為字面值或常數的，唯一來源是這張表。成員名以 `sfx_bank_id` 的值（1～6）編號，與表的索引一一對應；每個音效庫的實際內容沒有逐一核對，所以名稱不寫內容。這與 `fd2_play_spell_cast_sequence` 的 `intro_sfx_bank` 初值改用 `FDOTHER_SPELL_*_SFX_BANK` 常數是同一種處理。
- 區域陣列名稱 `fdother_index` 是區域變數，由單位的靜態 review 把關，本請求不裁決。
- 提出者所說的建置結果（本體與原版逐條相同）是 worktree 的建置結果，審核者沒有重做；由單位自己的完整路徑關卡把關。

**通過。**

## 套用的分工

審核者在主線做完的（只增加 enum 成員，FD2.EXE 與 baseline 的 sha256 相同、`eqcheck.py` 為 STRICT 相同，點名 `failures 0`）：

- `src/include/rsrc.h` 的 `enum fdother_resource` 在 `FDOTHER_CH28_BG_TOP`（0x2E）之後新增 `FDOTHER_FIGANI_SFX_BANK_1`～`FDOTHER_FIGANI_SFX_BANK_6`（0x30～0x35），註解「SFX sample bank of FIGANI.DAT pose sheets with anim_sheet.sfx_bank_id N, loaded by fd2_load_figani_sfx_bank」。
- Ghidra 的 `/fd2/rsrc/fdother_resource` 新增同名同值的 6 個成員（大小維持 1 byte）並匯出快照。沒有識別字改名，`rename.py` 沒有執行。

由單位 fd2_load_figani_sfx_bank 的改寫者在 worktree 接上主線後、放進同一個改寫 commit 的（主線的本函式還在讀這個全域，先在主線刪除會讓主線建置不過；資料物件紀錄的「全域型別」與「Ghidra 標籤」兩列描述的是 src/ 的全域，必須與刪除同一個 commit）：

1. `src/audio/audio.c`：維持 1412b4f0 的寫法，區域陣列初值改寫成 `{ FDOTHER_FIGANI_SFX_BANK_1, FDOTHER_FIGANI_SFX_BANK_2, FDOTHER_FIGANI_SFX_BANK_3, FDOTHER_FIGANI_SFX_BANK_4, FDOTHER_FIGANI_SFX_BANK_5, FDOTHER_FIGANI_SFX_BANK_6 }`（值相同）。
2. 刪除 `src/include/audio.h` 的 extern 宣告一行；刪除 `src/table/audtab.c` 的定義與它前面的區塊註解，在原位置留一段簡短註解，說明 0x525D6～0x525DB 的 6 byte 是 `fd2_load_figani_sfx_bank` 的區域陣列 `fdother_index` 的初值。
3. `rebuild_info/records/data/object2_00052539.md`：
   - 設計第 1 部分的表 0x525D6 列的「表」欄改成「`fd2_load_figani_sfx_bank` 的區域陣列 `fdother_index` 的初值（請求第 25 則）」。
   - 開頭的「27 張是 src/ 的全域，17 張在 src/ 是區域陣列的初值」、「宣告方式」一項的「10 張寫成全域表……17 張寫成區域陣列初值」，以及「交出的事項」中相應的張數，依主線當時的數字把 0x525D6 從全域移到區域陣列初值，並在列舉處加上這一張。
   - 設計中「以字面值寫 `memcpy` 長度的 `src/audio/audio.c` 的 6 改成 `sizeof`」一句（審核時在第 75 行）已不成立，改成 0x525D6 的 6 byte 是區域陣列 `fdother_index` 的初值（請求第 25 則），長度由陣列大小表示，沒有 `memcpy`。
   - 「全域型別」表移除 000525d6 一列。
   - 「Ghidra 標籤」表 000525d6 列：處置改「對應」，src/ 寫法欄寫「`fd2_load_figani_sfx_bank` 的區域陣列 `fdother_index` 的初值」；`ref:0002bcb6` 列不動。
4. `rebuild_info/records/data/param_fd2_load_dat_resource.md`「交出的事項」給 FDOTHER 編號表持有單位的一則：0x525D6 的部分已完成，從那一則移除。
5. `rebuild_info/records/classify/fd2_load_figani_sfx_bank.tsv`：M:0002bcb6:R 的 `target` 改成「資料區 0x525D6 的 6 byte 對照表（區域陣列 `fdother_index` 的初值）起 4 byte」，M:0002bcb7:R 改成「同一個 6 byte 初值的 +4 起 2 byte」，`range` 照舊；M:0002bcb6:W、M:0002bcb7:W、S:0002bcc7:R 描述框架副本，可補「區域陣列 `fdother_index`（6 byte，框架佔 8 byte）」。
6. `tools/rsrc_unresolved/verify_dead.py`：`tbl_names` 移除這個名稱，改成比照 `town_picture_resource`，從 `src/audio/audio.c` 的 `fdother_index[6]` 讀初值並以 `fdother_enum()` 換成數值；改完執行一次，確認 0x30～0x35 仍列在表值中；`tools/rsrc_unresolved/_index.md` 若描述了讀取來源也一併更新。
7. 知識庫 `resource_info/fdother.md` 第 118 行與 `resource_info/figani.md` 第 49 行：Ghidra 標籤還在，位址與內容的說法仍然正確。依同一張表中 `sfx_bank_index[4]`、`intro_sfx_bank[10]` 的寫法，改成「`fdother_index[6]`（`fd2_load_figani_sfx_bank` 的區域陣列，初值 @ 0x525D6，Ghidra 標籤 `data_fd2_audio_figani_sfx_bank_fdother_index_lut`）」，並更新對應的 `_index.md`（若有描述）。
8. 改完後跑資料物件與靜態 review 的點名、`transcribe.py --complete --settled`、`renames.py`，再走完整路徑的關卡。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，與第 4、12、13 則相同不改。

## 意義被推翻而受影響的函式

無。表的內容、長度、索引（`sfx_bank_id − 1`）與元素的意義（FDOTHER.DAT 的資源編號）都沒有變，只是宣告的位置由全域改成區域陣列、初值改用 enum 常數；`fd2_load_figani_sfx_bank` 是唯一的使用者，就是提出者的單位。
