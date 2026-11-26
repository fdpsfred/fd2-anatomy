# object2_00053a7d
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是資料區 .object2 的 0x53A7D～0x53A80，共 4 byte：一個未初始化的指標全域 `data_fd2_all_game_text_ptr`，指向 FDTXT.DAT entry 0（全遊戲共用的文字庫）載入後的緩衝區。設計只有一項：全域的型別從 `uint32` 改成 `int16 *`，名稱不變，宣告留在 `src/include/dialog.h`（Ghidra 型別在 `/fd2/dialog`）。

- 指標：唯一的寫入是 main 0x25CFF-0x25D14：`PUSH 0x0`（資源編號）、`PUSH dword ptr [0x53A7D]`（舊緩衝區）、`PUSH 0x51A43`（"FDTXT.DAT" 檔名）、`CALL 0x111BA`（`fd2_load_dat_resource`）、`MOV [0x53A7D],EAX`。回傳值是載入後的緩衝區位址。
- 指向的版面：其餘 90 筆讀取全都是 `PUSH dword ptr [0x53A7D]` 後緊接著 `CALL 0x15F84`（`fd2_display_dialog_scene`），也就是這個函式的第 1 個參數 `text_base`（逐筆讀過，位址見下一節）。全域本身從沒有被直接解參考；所指的版面由 `fd2_display_dialog_scene` 決定：0x15F95 `MOV ESI,[ESP+0x38]` 取 text_base，0x15FB5-0x15FB9 `MOVSX EAX,word ptr [ESI+EAX*0x2]` 以頁編號讀一個 int16，0x15FBD `ADD ESI,EAX` 把它當成從緩衝區起點算起的 byte 位移，之後從那裡逐一讀 int16 的對話指令（src/dialog/dialog.c 的 `*(int16 *)cur_op`）。整個緩衝區因此是一串 int16：開頭是以頁編號為索引的頁位移表，後面是各頁的 int16 指令流。所有解參考都是 int16，依 src_conventions「指標全域」宣告成 `int16 *`，不是 raw byte 緩衝區，所以不用 `uint8 *`。
- 不宣告 const：緩衝區由 `fd2_load_dat_resource` 配置、寫入，再次載入時由它釋放（0x25D01 把舊值傳回給它），不是映像中的唯讀表。
- 名稱保留：`all_game_text` 與 `enum game_text_page`（consts_fdtxt_page 定的 entry 0 頁編號）一致，也與 0x53A79 的 `data_fd2_current_chapter_text_ptr`（目前章節的 entry）形成對比；改名沒有更準確的收穫，卻要改動近百處使用處與知識庫，不改。
- src/ 的使用處：所有讀取都是把它交給 `uint32` 參數（`fd2_display_dialog_scene` 的 `text_base`、`fd2_load_dat_resource` 的 `buf`），改成指標後一律寫成 `(uint32)data_fd2_all_game_text_ptr`（與 object2_00053a49 對工作區指標的寫法相同），運算式的型別與值都和原本一樣，產生的指令不變。指定改成 `(int16 *)` 轉型。`fd2_display_dialog_scene` 的參數改成指標型別屬於逐函式改寫，本單位不動（見「交出的事項」）。
- 唯一的必要候選 I:00025cff:0（資源編號 0）是 `fd2_load_dat_resource` 第 3 個參數的值，與同一段 main 載入其他資源的編號（FDOTHER.DAT 的 1～6、0x1F）是同一種常數，歸 param_fd2_load_dat_resource 統一設計，本單位退回（與 object2_00053a4d 退回資源編號 1 的處理一致）。

## 型別、長度、邊界與依據

- 範圍：0x53A7D～0x53A80，4 byte，未初始化（BSS）。資料證據 `access.tsv` 中落在 0x53A7D 的 92 筆存取全部是從 +0 開始的 4 byte 直接存取（91 讀、1 寫），沒有從中段開始或超過 4 byte 的存取。前一個全域在 0x53A79（`data_fd2_current_chapter_text_ptr`），後一個在 0x53A81（main 0x25CFA `MOV [0x53A81],EAX`，`data_fd2_ui_anim_sprite_sheet_ptr`）。
- 寫入：0x25D14（main），值是 0x25D0C `CALL 0x111BA` 的回傳值。
- 讀取：0x25D01 推入當 `fd2_load_dat_resource` 的第 2 個參數。其餘 90 筆每一筆都是推入後下一條指令就 `CALL 0x15F84`：0x100E3、0x1606D（在 `fd2_display_dialog_scene` 自身內，-4／-5 子對話的遞迴呼叫）、0x1702F、0x17084、0x1718B、0x171F6、0x1724B、0x181D4、0x18205、0x18236、0x18581、0x18D79、0x19166、0x19229、0x192BE、0x1939C、0x193F3、0x194BC、0x19549、0x19F40、0x1A173、0x1A1D0、0x1A225、0x1A281、0x1A2D6、0x1A91A、0x1A9ED、0x1AAA2、0x1AB52、0x1ABD1、0x1ACBC、0x1B59E、0x1B5DF、0x1CF44、0x1E351、0x1E3CE、0x1E443、0x1E59D、0x2C87F、0x2C8D9、0x2CC4F、0x2CFF3、0x2D0F7、0x2DD21、0x2E489、0x2E58A、0x2EB16、0x2ED11、0x2F18A、0x2F288、0x2F2F5、0x2F3CA、0x2F447、0x2F6E4、0x2F812、0x2F96E、0x2F9C5、0x2FAAD、0x2FB57、0x2FD19、0x2FDDF、0x2FE2D、0x2FE88、0x301B6、0x303FA、0x30487、0x304BA、0x3051B、0x30837、0x308FE、0x30AB7、0x30AE4、0x30B11、0x30E0F、0x30E65、0x30F11、0x30F62、0x3108F、0x310BF、0x310EA、0x31131、0x313D8、0x3142E、0x314D5、0x31670、0x31741、0x31D62、0x31E3C、0x3556C、0x355E1。
- 所指為 int16：0x15FB9 `MOVSX EAX,word ptr [ESI+EAX*0x2]`（頁位移表，元素 2 byte、有號），0x15FBD `ADD ESI,EAX`（位移以 byte 計、從緩衝區起點算起）。

## 全域型別

| 位址 | 全域 | 型別 | 依據 |
| --- | --- | --- | --- |
| 00053a7d | data_fd2_all_game_text_ptr | int16 * | 00025cff-00025d14, 000100e3-000100e9, 00015f95, 00015fb5-00015fbd |

## 後續事項

followups.tsv 沒有分派給本單位的事項。已 commit 的其他資料物件紀錄的「交出的事項」中，交給本單位的有下面一則。

1. 來源 rebuild_info/records/data/object2_00053a79.md「## 交出的事項」第一項（給 object2_00053a7d）：建議 0x53A7D 與 0x53A79 採用同一個型別 `int16 *`，依據是 0x1606D `PUSH dword ptr [0x53A7D]`、0x16073 `CALL 0x15F84`，以及 0x15FB9、0x1630D 的 16 位元 word 存取。結論：採用 `int16 *`。核對 asm：0x1606D 推入 0x53A7D 後 0x16073 呼叫 `fd2_display_dialog_scene`，0x53A7D 就是它的 `text_base`；0x15FB9 `MOVSX EAX,word ptr [ESI+EAX*0x2]` 以頁編號從 text_base 讀一個有號 int16 位移，0x15FBD `ADD ESI,EAX` 把它加到緩衝區起點；0x1630D `MOVSX EAX,word ptr [ESI]` 從那裡逐一讀 int16 的對話指令。所指的元素都是 int16，與本單位的設計一致（見「## 全域型別」）。

## 重大翻案

無。

## 交出的事項

- 給 param_fd2_load_dat_resource：I:00025cff:0（0x25CFF `PUSH 0x0`，main 載入 FDTXT.DAT 的資源編號 0，回傳值存進 0x53A7D）退回，與同一段 main 載入 FDOTHER.DAT 各資源的編號（0x25C63、0x25C7D、0x25C97、0x25CB1、0x25CCB、0x25CE5、0x25D19）一起設計。
- 給逐函式改寫（第 36 張）：`fd2_display_dialog_scene`（0x15F84）的 `text_base` 參數仍是 `uint32`，因此本單位在 92 處讀取（另加 main 傳給 `fd2_load_dat_resource` 的 1 處）加了 `(uint32)` 轉型；參數依 0x15FB9-0x15FBD 改成 `int16 *`（或 `const int16 *`）後，這些轉型可以拿掉。`fd2_load_dat_resource` 的 `buf` 參數與回傳值也是 `uint32`，同理。

## 套用

src/ 的修改只有一個全域改型別、一段定義註解、使用處加轉型與一處指定改轉型；不改任何運算。FD2.EXE 預期與套用前完全相同（全域名稱不變、位置不變），以 `apply.py gate` 判定。任何一項使 FD2.EXE 的程式碼或資料改變時，還原那一項並回報，不自行改寫。函式標頭註解一律不動：下面的取代都不包含註解內的文字（以 ` * ` 或 `/*` 開頭的行）。行號以本紀錄寫成時的 src/ 為準，已移動時以原文定位。

1. `src/include/dialog.h` 第 42 行：`extern uint32 data_fd2_all_game_text_ptr;                               /* 0x53A7D */` 改成 `extern int16 *data_fd2_all_game_text_ptr;                               /* 0x53A7D  FDTXT.DAT entry 0: int16 page offset table, then int16 dialog opcode streams */`。
2. `src/life/main.c` 的定義（第 1119-1131 行）：從 `/*` 與 ` * data_fd2_all_game_text_ptr @ 0x53A7D -- base pointer of the global FDTXT.DAT` 起、到 `uint32 data_fd2_all_game_text_ptr;` 為止的整段註解與定義，換成：

```c
/*
 * data_fd2_all_game_text_ptr @ 0x53A7D  (.object2, pointer)
 *
 * Game-wide text bank: FDTXT.DAT entry 0, loaded once at startup by main
 * (the previous value is passed back to the loader, which frees it before
 * reloading). The buffer is a run of int16 words: a table indexed by page
 * number (enum game_text_page) whose entries are byte offsets from the start
 * of the buffer, followed by the pages' int16 dialog opcode streams. Every
 * reader passes it as the text_base of fd2_display_dialog_scene. The text of
 * the current chapter is in data_fd2_current_chapter_text_ptr. Zero until the
 * startup load fills it in.
 */
int16 *data_fd2_all_game_text_ptr;
```

3. `src/life/main.c` 第 97-100 行（main 的載入）：

```c
    data_fd2_all_game_text_ptr =
        fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdtxt_dat,
            data_fd2_all_game_text_ptr, 0);
```

改成

```c
    data_fd2_all_game_text_ptr =
        (int16 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdtxt_dat,
            (uint32)data_fd2_all_game_text_ptr, 0);
```

4. 其餘的讀取（92 處）：做完第 1～3 項之後，src/ 的 `.c` 檔中（註解以外）剩下的每個 `data_fd2_all_game_text_ptr` 整字取代成 `(uint32)data_fd2_all_game_text_ptr`。全部都是 `fd2_display_dialog_scene` 的第 1 個引數。每個檔的處數：`src/anim/aniend.c` 2、`src/battle/btl_turn.c` 10、`src/dialog/dialog.c` 1、`src/field/chevt2.c` 2、`src/field/chtrans.c` 2、`src/gfx/rndmenu.c` 14、`src/gfx/rndstat.c` 7、`src/life/main.c` 1（第 345 行）、`src/save/save.c` 2、`src/spell/spellsel.c` 1、`src/ui_menu/chintro.c` 8、`src/ui_menu/menu.c` 5、`src/ui_menu/menufld.c` 15、`src/ui_menu/promote.c` 10、`src/ui_menu/shop.c` 11、`src/util/misc.c` 1。註解中的名稱不動。
5. tests/：
   - `tests/include/minipfix.h` 第 76 行：`data_fd2_all_game_text_ptr = (uint32)(uint8 *)t_minip_text;` 改成 `data_fd2_all_game_text_ptr = (int16 *)t_minip_text;`。
   - `tests/include/savefix.h` 第 56 行：`data_fd2_all_game_text_ptr = (uint32)t_savefix_text;` 改成 `data_fd2_all_game_text_ptr = (int16 *)t_savefix_text;`。
   - 其他 tests/ 檔若以整數方式讀它（建置時的型別錯誤或警告），照第 4 項加 `(uint32)` 轉型。
6. Ghidra 資料定義缺陷：ghidra.tsv 的 92 筆 `undef:` 缺陷（90 筆 `fd2_display_dialog_scene` 引數的讀取，加上 main 0x25D01 的讀取與 0x25D14 的寫入，與 access.tsv 落在 0x53A7D 的 92 筆存取一一對應）都是同一件事——0x53A7D 沒有定義資料，4 byte 的存取落在預設的 1 byte 單位之外。`ghidra_apply.py` 依「全域型別」表在 0x53A7D 定義 `int16 *`（4 byte）後一次消失；沒有需要寫例外的缺陷。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 00053a7d | data_fd2_all_game_text_ptr | 同名 |  | 00025d14, 000100e3 |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_load_dat_resource#2 | 0x0 | 1 | - | 00025cff-00025d14 | → param_fd2_load_dat_resource fd2_load_dat_resource 第 3 個參數的資源編號（FDTXT.DAT entry 0），與 main 載入其他資源的編號同一種常數，由該單位統一設計 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00025cff:0 | - | → param_fd2_load_dat_resource fd2_load_dat_resource 第 3 個參數的資源編號（FDTXT.DAT entry 0），與 main 載入其他資源的編號同一種常數，由該單位統一設計 |
