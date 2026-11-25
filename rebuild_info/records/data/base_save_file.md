# base_save_file
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

基礎詞彙：存檔 FD2.SAV 的大小。遊戲每次讀寫存檔，都先配置一塊與檔案等大的緩衝區，把整個檔案讀進來、解密、改動其中一部分、算出檢查碼、加密後再整個寫回去。這些步驟用到的長度全部是同一個數 0x59CB（22987 byte）。

新增一組列舉常數 `enum save_file_layout`，放在 `src/include/save.h`（src/save/ 子系統；Ghidra 型別放 `/fd2/save`）：

| 常數 | 值 | 意義 |
| --- | --- | --- |
| SAVE_FILE_SIZE | 0x59CB | FD2.SAV 的 byte 數，也是存檔緩衝區的大小。用在配置緩衝區、整檔讀入與寫出、沒有存檔時整塊填 0xFF、整檔加解密，以及傳給檢查碼函式的總長度 |
| SAVE_FILE_CHECKSUM_OFFSET | SAVE_FILE_SIZE − 4（0x59C7） | 檢查碼（uint32）在存檔緩衝區中的位移：檔案的最後 4 byte |

每一組的寫法依「這個位置在被呼叫函式中的角色」決定，六組全部是 SAVE_FILE_SIZE：

- malloc（0x36D16）的大小：7 處，回傳值就是之後整個函式使用的存檔緩衝區（例如 0x10021-0x1002E 放進 EBP、0x30020-0x3002F 放進 EBX 與 ESI）。
- fread（0x37072）的第 3 個引數（個數）：7 處，每處的第 2 個引數（元素大小）都是緊接著推入的 1、第 1 個引數是剛配置的緩衝區，也就是一次讀入整個檔案（例如 0x10079-0x10082）。
- fwrite（0x3744B）的第 3 個引數：2 處，同樣是元素大小 1、整個緩衝區寫出（0x1A116-0x1A11F、0x3014F-0x30158）。
- memset（0x375C0）的第 3 個引數（長度）：3 處，都在 fopen 回傳 0（沒有 FD2.SAV）的分支，把整個緩衝區填成 0xFF（0x25FF9-0x26004、0x30073-0x3007E、0x30254-0x3025F）。
- `fd2_save_crypt_buffer`（0x4DBD8）的第 2 個引數：9 處。被呼叫函式把它放進 ECX 當迴圈次數（0x4DBE2、0x4DBF6 `LOOP`），每次處理一個 byte，所以是「要加解密的 byte 數」，整個緩衝區都處理。
- `fd2_save_compute_checksum`（0x4DBB9）的第 2 個引數：4 處。被呼叫函式先把它減 4（0x4DBC3 `MOV ECX,[EBP+0xc]`、0x4DBC6 `SUB ECX,0x4`）再當迴圈次數，所以它是「含檢查碼欄位的總長度」，仍是整個檔案的大小。

第 1 階段的說明有「FD2.SAV 存檔的 byte 數」「FD2.SAV 的大小」兩種說法，有的附註「含尾端 4 byte 檢查碼」「src/ 寫成字面值、沒有具名常數」，差別只在詳略；32 筆的 asm 都逐筆讀過（位址見「決定」表與下一節），全部是 `PUSH 0x59cb` 當上述六種引數之一，同義。以位元組樣式 `CB 59 00 00` 搜尋整個程式碼區，命中 32 處，正好是這 32 筆，沒有遺漏。

裁決的幾處：

- **檢查碼位移一併定義。** 檢查碼欄位的 4 筆記憶體存取（0x100B5、0x1FDEC 讀出比較，0x1A102、0x3013B 寫入）原本分屬四個單位的候選（rest_life_main、rest_anim_aniend、rest_ui_menu_menufld、rest_save_save）。它們存取的是同一個欄位，位移 0x59C7 又是由檔案大小決定的（檢查碼函式加總前「總長度 − 4」個 byte，結果就放在緊接著的 4 byte），所以在本單位用同一個名稱定義，寫在「個別決定」。以位元組樣式 `C7 59 00 00` 搜尋程式碼區，命中 4 處，正好是這 4 筆。
- **值寫成字面值 0x59CB，不寫成算式。** 算術上 0x59CB = 0x312B + 4 × 0xA28：存檔 slot 區從緩衝區 +0x312B 起（0x300C0 `LEA EBX,[ESI+0x312b]`），每個 slot 佔 0xA28 byte（0x300AF-0x300BE 以移位與加法算出 slot 編號 × 0xA28），共 4 個 slot。但 0x312B 與 0xA28 還沒有名稱，它們屬於存檔內容的版面（rest_save_save 等單位），本單位不替它們命名；等它們有名稱後可以把 SAVE_FILE_SIZE 改寫成算式（見「交出的事項」）。
- **不設計 struct。** 存檔緩衝區在六個函式中都是 malloc 得到的 byte 指標，內容的欄位（章節、金錢、四個 slot 等）是其他單位的候選；檢查碼又落在第 4 個 slot 的最後 4 byte 上（0x312B + 4 × 0xA28 − 4 = 0x59C7），與 slot 紀錄重疊，無法寫成「slot 陣列之後接一個檢查碼欄位」的 struct。所以本單位只定義兩個常數。
- **SAVE_FILE_CHECKSUM_OFFSET 寫成 `SAVE_FILE_SIZE - 4`。** 4 是 uint32 檢查碼欄位的 byte 數：寫入與讀出都是 32 bit（0x1A102 `MOV dword ptr [ESI+0x59c7],EAX`、0x100B5 `CMP EAX,dword ptr [EBP+0x59c7]`），檢查碼函式也正好扣掉 4（0x4DBC6）。
- `fd2_field_menu_status_save_load_quit_dispatch` 0x19E3D、0x19E4D：這一段配置緩衝區、讀入整個存檔後就關檔（0x19E5D-0x19E5E），讀到的內容在這段沒有被使用。長度的意義仍是整個存檔的大小，與同組其他成員相同，留在本組。

## 型別、長度、邊界與依據

- 兩個常數都是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這個 enum，所以沒有 `/* enum save_file_layout */` 註記，也不影響任何版面。Watcom 9.5a 把 enum 常數當立即數，與原本的字面值產生相同的指令，FD2.EXE 不變。
- 沒有用在比較：32 筆 0x59CB 都是 `PUSH 0x59cb`（呼叫引數），4 筆 0x59C7 都是記憶體運算元的位移（`[reg+0x59c7]`），所以沒有「enum 常數用在有號比較時要轉型」的地方。
- 檔案大小 0x59CB 的依據，依函式列出全部 32 處：
  - `fd2_load_save_and_init_engine`：0x10021（malloc）、0x1007A（fread）、0x10093（解密）、0x100A7（檢查碼）；
  - `fd2_field_menu_status_save_load_quit_dispatch`：0x19E3D（malloc）、0x19E4D（fread）、0x19F7A（malloc）、0x19FA4（fread）、0x19FB4（解密）、0x1A0F4（檢查碼）、0x1A108（加密）、0x1A117（fwrite）；
  - `fd2_title_attract_and_main_menu`：0x1FD9D（malloc）、0x1FDB1（fread）、0x1FDCA（解密）、0x1FDDE（檢查碼）；
  - `fd2_main_menu_dispatcher`：0x25FA6（malloc）、0x25FD0（fread）、0x25FE0（解密）、0x25FF9（memset）；
  - `fd2_save_current_state_to_slot`：0x30020（malloc）、0x3004A（fread）、0x3005A（解密）、0x30073（memset）、0x3012D（檢查碼）、0x30141（加密）、0x30150（fwrite）、0x30169（寫檔後再解密回明文）；
  - `fd2_load_state_from_selected_slot`：0x30201（malloc）、0x3022B（fread）、0x3023B（解密）、0x30254（memset）。
- 檢查碼欄位：位移 0x59C7、寬 32 bit。寫入：0x1A0FA 呼叫檢查碼函式、0x1A102 把 EAX 存進 [ESI+0x59C7]；0x30133、0x3013B 相同。讀出：0x100AD 呼叫、0x100B5 `CMP EAX,dword ptr [EBP+0x59c7]`、0x100BB `JZ`；0x1FDE4、0x1FDEC、0x1FDF2 `JNZ`。比較只看相等與否，號性沒有影響；src/ 以 uint32 存取，維持不變。
- 邊界：檢查碼函式加總緩衝區第 0～0x59C6 byte（0x4DBC6 扣 4 後的 0x59C7 次 `LODSB`，0x4DBCD-0x4DBD0），每個 byte 零延伸後加進 32 bit 的和（0x4DBCB `XOR EAX,EAX`、0x4DBCE `ADD EBX,EAX`）；檢查碼佔第 0x59C7～0x59CA byte，檔案最後一個 byte 是第 0x59CA byte。加解密函式處理第 0～0x59CA byte（0x4DBE9-0x4DBF6）。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有分派給本單位的事項；已 commit 的其他設計紀錄的「交出的事項」中也沒有交給本單位、或提到本單位候選 key 與位址的項目。

## 重大翻案

無

## 交出的事項

- rest_save_save（以及持有存檔 slot 版面紀錄的單位）：SAVE_FILE_SIZE 在算術上等於「slot 區起點 0x312B + 4 × 每個 slot 的 0xA28 byte」（0x300C0 的 `LEA EBX,[ESI+0x312b]`、0x300AF-0x300BE 算出 slot 編號 × 0xA28）。這兩個數有了名稱之後，`src/include/save.h` 的 `SAVE_FILE_SIZE = 0x59CB` 可以改寫成由它們組成的算式，值不變。「檔案大小就是這樣訂出來的」是推論，只有算術依據。
- rest_save_save、rest_ui_menu_menufld：檢查碼落在第 4 個 slot 紀錄的最後 4 byte（slot 內位移 0xA24～0xA27；0x312B + 3 × 0xA28 + 0xA24 = 0x59C7），不是 slot 區之後的獨立欄位。設計 slot 紀錄的版面時，尾端沒有被寫入的區域（寫入只到 slot 內 +0xA09，0x300DC-0x30116）在第 4 個 slot 會被檢查碼覆寫（0x3013B、0x1A102）。
- rest_ui_menu_menufld：`fd2_field_menu_status_save_load_quit_dispatch` 在沒有存檔時寫入的四個空 slot 標記位移 0x3B2B、0x4553、0x4F7B、0x59A3（0x19FCD-0x19FE2）等於「0x312B + slot 編號 × 0xA28 + 0xA00」，也就是每個 slot 的章節 byte（0x300DC `ADD EBX,0xa00`、0x300E2-0x300E7 寫入章節編號）。
- params_save_save：`fd2_save_compute_checksum` 0x4DBC6 `SUB ECX,0x4` 的 4（I:0004dbc6:1）與本單位 `SAVE_FILE_CHECKSUM_OFFSET = SAVE_FILE_SIZE - 4` 的 4 是同一個數：uint32 檢查碼欄位的 byte 數。本單位沒有為它另取名稱。
- 知識庫翻新：`program_info/save.md` 與 `resource_info/save_format.md` 中的 0x59CB、+0x59C7 可以加註常數名 SAVE_FILE_SIZE、SAVE_FILE_CHECKSUM_OFFSET。

## 套用

src/ 修改只把字面值換成常數名，FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；第 2、3 項不增減行數。

1. `src/include/save.h`：在第 6 行的註解 `/* Types, constants, globals and prototypes of the src/save/ subsystem. */` 之後、`/* ---- src/save/save.c ---- */` 之前加入（前後各空一行）：

```c
/* FD2.SAV, the save file. Every reader and writer allocates a buffer of
 * SAVE_FILE_SIZE bytes and transfers the whole file in one fread or fwrite;
 * the file is encrypted on disk by fd2_save_crypt_buffer. Its last four
 * bytes hold a uint32 checksum, the sum of all the bytes before it
 * (fd2_save_compute_checksum). */
enum save_file_layout {
    SAVE_FILE_SIZE            = 0x59CB,            /* 22987 bytes: size of FD2.SAV and of the save buffer */
    SAVE_FILE_CHECKSUM_OFFSET = SAVE_FILE_SIZE - 4 /* 0x59C7: offset of the uint32 checksum, the last 4 bytes */
};
```

2. 字面值換成 SAVE_FILE_SIZE（規則式，不需判斷）：在下表四個檔的程式碼中（不含註解），每個正好是 `0x59CB` 或 `0x59cb` 的 token 換成 `SAVE_FILE_SIZE`。本紀錄寫成時符合的 token 共 32 個，每一個都由判斷者依所在的呼叫核對過（malloc 的大小、fread 與 fwrite 的個數、memset 的長度、`fd2_save_crypt_buffer` 與 `fd2_save_compute_checksum` 的第 2 個引數）：

| 檔案 | 個數 | 行 |
| --- | --- | --- |
| `src/anim/aniend.c` | 4 | 263、264、266、267 |
| `src/life/main.c` | 8 | 237、240、242、243、328、339、341、342 |
| `src/save/save.c` | 12 | 300、303、305、306、328、330、331、333、396、399、401、402 |
| `src/ui_menu/menufld.c` | 8 | 264、265、305、313、314、345、347、348 |

3. 字面值換成 SAVE_FILE_CHECKSUM_OFFSET（規則式）：在同樣四個檔的程式碼中（不含註解），每個正好是 `0x59C7` 或 `0x59c7` 的 token 換成 `SAVE_FILE_CHECKSUM_OFFSET`。共 4 個：`src/anim/aniend.c` 第 268 行、`src/life/main.c` 第 343 行、`src/save/save.c` 第 329 行、`src/ui_menu/menufld.c` 第 346 行，都是 `*(uint32 *)(<存檔緩衝區> + 0x59C7)` 的位移。
4. 不改的地方：註解中的 0x59CB、0x59C7（`src/life/main.c` 第 312 行、`src/save/save.c` 第 74、270、280、360 行、`src/table/strtab.c` 第 8 行、`src/ui_menu/menufld.c` 第 217、218 行）；存檔內容的其他位移（0x312B、0xA28、0x30C5、0x3B2B 等，屬於其他單位）；`tools/` 之下 Python 腳本自己的常數。
5. 四個檔都 include `fd2.h`（`src/anim/aniend.c` 第 11 行、`src/life/main.c` 第 5 行、`src/save/save.c` 第 5 行、`src/ui_menu/menufld.c` 第 10 行），由它帶入 `save.h`（`src/include/fd2.h` 第 17 行），不需新增 include。
6. tests/ 不需修改。tests/ 沒有 0x59C7，也沒有因本設計改名的識別字（本設計只新增名稱，沒有改名）。0x59CB 在 tests/ 出現在下列五個檔，全部是 Markdown 檔的說明文字，或是由測試工具當數值讀的測試規格引數，不是 C 程式碼，不能也不必換成 enum 常數名，全部保持原樣：
   - `tests/func_io/save_compute_checksum.md`：第 3 行的說明文字；規格區塊的 31 行 `call fd2_save_compute_checksum buf0 0x59CB`。
   - `tests/func_io/save_crypt_buffer.md`：第 3 行的說明文字；規格區塊的 62 行 `call fd2_save_crypt_buffer buf0 0x59CB`。
   - `tests/timing/save_compute_checksum.md`：第 3、5 行的說明文字；規格區塊的 30 行 `call fd2_save_compute_checksum buf0 0x59CB` 與 1 行 `track fd2_save_compute_checksum arg0:h0x59CB arg1:v`。
   - `tests/timing/save_crypt_buffer.md`：第 3、5 行的說明文字；規格區塊的 60 行 `call fd2_save_crypt_buffer buf0 0x59CB` 與 1 行 `track fd2_save_crypt_buffer arg0:h0x59CB arg1:v`。
   - `tests/saves/_index.md`：第 3 行的說明文字。
7. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `save_file_layout`（`/fd2/save`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_save_crypt_buffer#1 | 0x59cb | 9 | SAVE_FILE_SIZE | 00010093, 00019fb4, 0001a108, 0001fdca, 00025fe0, 0003005a, 00030141, 00030169, 0003023b, 0004dbe2, 0004dbf6 | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| param:fread#2 | 0x59cb | 7 | SAVE_FILE_SIZE | 0001007a, 00019e4d, 00019fa4, 0001fdb1, 00025fd0, 0003004a, 0003022b | 第 3 個引數：個數，元素大小是 1，一次讀入整個存檔 |
| param:malloc#0 | 0x59cb | 7 | SAVE_FILE_SIZE | 00010021, 00019e3d, 00019f7a, 0001fd9d, 00025fa6, 00030020, 00030201 | 配置存檔緩衝區 |
| param:fd2_save_compute_checksum#1 | 0x59cb | 4 | SAVE_FILE_SIZE | 000100a7, 0001a0f4, 0001fdde, 0003012d, 0004dbc3, 0004dbc6 | 第 2 個引數：含檢查碼欄位的總長度，被呼叫函式自己扣掉 4 |
| param:memset#2 | 0x59cb | 3 | SAVE_FILE_SIZE | 00025ff9, 00030073, 00030254 | 第 3 個引數：長度，沒有存檔時把整個緩衝區填成 0xFF |
| param:fwrite#2 | 0x59cb | 2 | SAVE_FILE_SIZE | 0001a117, 00030150 | 第 3 個引數：個數，元素大小是 1，一次寫出整個存檔 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:000100b5:R | SAVE_FILE_CHECKSUM_OFFSET | 不在候選中：存檔緩衝區 +0x59C7 的 uint32 檢查碼，讀出與算出的值比較（0x100AD、0x100B5、0x100BB） |
| M:0001a102:W | SAVE_FILE_CHECKSUM_OFFSET | 不在候選中：寫入算出的檢查碼（0x1A0FA、0x1A102） |
| M:0001fdec:R | SAVE_FILE_CHECKSUM_OFFSET | 不在候選中：讀出與算出的值比較（0x1FDE4、0x1FDEC、0x1FDF2） |
| M:0003013b:W | SAVE_FILE_CHECKSUM_OFFSET | 不在候選中：寫入算出的檢查碼（0x30133、0x3013B） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010021:0 | SAVE_FILE_SIZE | 配置存檔緩衝區 |
| I:0001007a:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次讀入整個存檔 |
| I:00010093:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:000100a7:0 | SAVE_FILE_SIZE | 第 2 個引數：含檢查碼欄位的總長度，被呼叫函式自己扣掉 4 |
| M:000100b5:R | SAVE_FILE_CHECKSUM_OFFSET | 不在候選中：存檔緩衝區 +0x59C7 的 uint32 檢查碼，讀出與算出的值比較（0x100AD、0x100B5、0x100BB） |
| I:00019e3d:0 | SAVE_FILE_SIZE | 配置存檔緩衝區 |
| I:00019e4d:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次讀入整個存檔 |
| I:00019f7a:0 | SAVE_FILE_SIZE | 配置存檔緩衝區 |
| I:00019fa4:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次讀入整個存檔 |
| I:00019fb4:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:0001a0f4:0 | SAVE_FILE_SIZE | 第 2 個引數：含檢查碼欄位的總長度，被呼叫函式自己扣掉 4 |
| M:0001a102:W | SAVE_FILE_CHECKSUM_OFFSET | 不在候選中：寫入算出的檢查碼（0x1A0FA、0x1A102） |
| I:0001a108:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:0001a117:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次寫出整個存檔 |
| I:0001fd9d:0 | SAVE_FILE_SIZE | 配置存檔緩衝區 |
| I:0001fdb1:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次讀入整個存檔 |
| I:0001fdca:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:0001fdde:0 | SAVE_FILE_SIZE | 第 2 個引數：含檢查碼欄位的總長度，被呼叫函式自己扣掉 4 |
| M:0001fdec:R | SAVE_FILE_CHECKSUM_OFFSET | 不在候選中：讀出與算出的值比較（0x1FDE4、0x1FDEC、0x1FDF2） |
| I:00025fa6:0 | SAVE_FILE_SIZE | 配置存檔緩衝區 |
| I:00025fd0:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次讀入整個存檔 |
| I:00025fe0:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:00025ff9:0 | SAVE_FILE_SIZE | 第 3 個引數：長度，沒有存檔時把整個緩衝區填成 0xFF |
| I:00030020:0 | SAVE_FILE_SIZE | 配置存檔緩衝區 |
| I:0003004a:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次讀入整個存檔 |
| I:0003005a:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:00030073:0 | SAVE_FILE_SIZE | 第 3 個引數：長度，沒有存檔時把整個緩衝區填成 0xFF |
| I:0003012d:0 | SAVE_FILE_SIZE | 第 2 個引數：含檢查碼欄位的總長度，被呼叫函式自己扣掉 4 |
| M:0003013b:W | SAVE_FILE_CHECKSUM_OFFSET | 不在候選中：寫入算出的檢查碼（0x30133、0x3013B） |
| I:00030141:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:00030150:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次寫出整個存檔 |
| I:00030169:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:00030201:0 | SAVE_FILE_SIZE | 配置存檔緩衝區 |
| I:0003022b:0 | SAVE_FILE_SIZE | 第 3 個引數：個數，元素大小是 1，一次讀入整個存檔 |
| I:0003023b:0 | SAVE_FILE_SIZE | 第 2 個引數：要加解密的 byte 數，整個存檔緩衝區 |
| I:00030254:0 | SAVE_FILE_SIZE | 第 3 個引數：長度，沒有存檔時把整個緩衝區填成 0xFF |
