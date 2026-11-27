# params_library
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 40 筆必要候選都是以 `PUSH imm` 傳給 src/ 沒有定義的函式庫函式（Watcom CRT 的 `int386`、`fseek`、`fread`、`fwrite`，AIL 的 `AIL_set_sequence_volume`）的常數。每一筆都讀過 asm：立即數緊接在呼叫之前推入，依 cdecl 由右到左推入的順序對出它是第幾個參數，再看參數的用途（中斷號、檔案位移、讀寫長度、音量）。決定的原則是：硬體介面的編號訂具名常數；讀寫長度等於某個已有版面時寫成那個版面的常數或算式；C 標準函式庫自己的常數沿用標準名稱。

### 1. int386 的中斷號：`src/include/common.h` 新增 `enum software_interrupt`

22 筆 `int386`（0x36D98）第 1 個參數都是中斷號，三種值：

| 常數 | 值 | 依據 |
| --- | --- | --- |
| `INT_BIOS_VIDEO` | 0x10 | BIOS 視訊服務。8 處都先寫 [0x53A8D] 的 AX（0x10034、0x1019C、0x102CC、0x109E4、0x10A34、0x10B77、0x25E9C 寫 3，main 0x25D66 寫 0x13：AH = 0 設定模式、AL 是模式號），再推兩次 0x53A8D（`data_fd2_input_int16_regs`）當輸入與輸出暫存器、最後推 0x10 呼叫 |
| `INT_BIOS_KEYBOARD` | 0x16 | BIOS 鍵盤服務。11 處都先把功能號 0x10 寫進 [0x53A8E]（REGS 的 AH，例如 0x11AF7、0x12DE6、0x2CE12），推兩次 0x53A8D、最後推 0x16 呼叫，呼叫後讀 [0x53A8E] 的掃描碼（例如 0x11B12、0x12E01） |
| `INT_DPMI` | 0x31 | DPMI 服務。fd2_dpmi_alloc_dos_memory（0x361ED）、fd2_dpmi_free_dos_memory（0x36276）、fd2_dpmi_lock_region（0x362D6）先 `LEA EAX,[ESP+0x1C]` 推入輸出 REGS、再 `LEA EAX,[ESP+0x4]`（PUSH 後 ESP 已減 4，即進入時的 [ESP]）推入輸入 REGS，共推入兩個堆疊上的 REGS（輸入 [ESP]、輸出 [ESP+0x1C]；0x361E3-0x361EC、0x3626C-0x36275、0x362CC-0x362D5）後推 0x31 呼叫 int386，與 src/util/dpmi.c 的 `int386(0x31, &in_r, &out_r)` 一致 |

中斷號是 DOS／BIOS／DPMI 的介面編號，跨 input、life、rsrc、dialog、field、anim、save、ui_menu、util 九個子系統使用，所以與 BIOS 資料區的位址巨集一起放在共用 header `common.h`，Ghidra category `/fd2/common`。功能號與暫存器內容（INT 10h 的模式號、INT 16h 的 AH 功能號）不是本單位的候選，由 object2_00053a81 設計（它的 `enum bios_service_value`）。

### 2. fseek 的起點：沿用 C 標準常數 `SEEK_SET`

7 筆 `fseek`（0x375F0）第 3 個參數都是 0（0x11211、0x11278、0x11033、0x110B5、0x1113E、0x204A8、0x204CC 各是呼叫前第一個推入的值，即最右邊的參數 whence）。值 0 在 Watcom `<stdio.h>` 是 `SEEK_SET`，src/ 現在 7 處都已寫成 `SEEK_SET`，不改 src/。

### 3. fread／fwrite 的長度

| 寫法 | 筆數 | 意義與依據 |
| --- | --- | --- |
| `2 * sizeof(uint32)` | 2 | DAT 檔位移表的連續兩項（本筆起點、下一筆起點）。fd2_load_dat_resource 以 `index × 4 + 6` fseek（0x11213-0x1121F）後讀 8 byte（0x11228-0x1122D），0x11235 讀 [EBX]、0x11237 讀 [EBX+4] 相減得長度；fd2_play_ani_file_animation_sequence 對 ANI.DAT 做同一件事（0x204AA-0x204B6 fseek 到 `anim_idx × 4 + 6`，0x204BF-0x204C4 讀 8 byte），之後只用第 0 項（0x204CE `PUSH [ESI]` 當下一次 fseek 的位移）。與 param_malloc 對 0x11205 `malloc(8)` 的寫法相同 |
| `ANI_STREAM_HEADER_SIZE` | 1 | ANI 動畫串流開頭的 0xAD byte 檔頭：0x204CC-0x204D1 fseek 到串流起點後，0x204DA-0x204E2 讀 0xAD byte，0x204EA 讀它 +0xA5 的 word 當畫格數；讀完後檔案位置就在第一個畫格 |
| `ANI_FRAME_HEADER_SIZE` | 1 | 每個畫格前的 8 byte 檔頭：0x20509-0x20512 讀進框架上的 8 byte 區塊（`LEA EAX,[ESP+0xC]`），src/ 依序以 +0 的 uint16（原始 byte 數）、+2 的 uint16（解碼 chunk 數）使用 |
| `PORTRAIT_FILE_OFFSET_TABLE_SIZE` | 1 | fd2_load_portrait_to_cache 0x11056-0x1105E 讀 FDICON.B24 的精靈位移表，與 0x11043 的 `malloc(0x1A40)` 同一個長度；常數由 param_malloc 定義（0x690 項 × 4 byte） |
| `PORTRAIT_CACHE_SIZE` | 3 | 肖像快取 `data_fd2_portrait_sprite_cache`（0x53A61）整塊的長度：fd2_load_save_and_init_engine 0x103BE-0x103CB 與 fd2_load_chapter_portraits_and_dump_tmp 0x10C2E-0x10C3B 以 `fwrite([0x53A61], 1, 0x32A00, fp)` 寫進 FD2.TMP（0x103AE、0x10C1E 推入的檔名）；fd2_restore_portrait_cache_from_tmp 0x29136-0x29143 配置 0x32A00 存進 0x53A61 後，0x29149-0x29151 以同一個長度讀回。常數由 param_malloc 定義 |

ANI 的兩個長度新增在 `src/include/anim.h` 的 `enum ani_stream_layout`（播放函式在 src/anim/anispell.c），Ghidra category `/fd2/anim`。

### 4. FDICON.B24 的檔頭長度：`enum portrait_file_layout` 加成員 `PORTRAIT_FILE_HEADER_SIZE = 6`

fd2_load_portrait_to_cache 一開始 `fseek(fp, 6, SEEK_SET)`（0x11033 推 0、0x11035 推 6、0x1103B 呼叫），接著讀 0x1A40 byte 的位移表（0x11056-0x1105E）。所以 6 是位移表之前的檔頭長度。遊戲檔 FDICON.B24 的前 6 byte 是三個 uint16：0x18、0x18、0x690（第三個等於 param_malloc 的 `PORTRAIT_FILE_SPRITE_COUNT`）；本函式不讀這三個值，直接跳過（FDICON.B24 的其他開檔者是否讀它，本單位沒有核對，所以註解只說本函式跳過）。前兩個是精靈寬高 24 × 24 是推論，只有檔案內容與 FDICON.B24 是 24 × 24 精靈的既有說法支持，所以註解只寫檔頭長度與檔案中的值，不寫欄位意義、不訂 struct。

FDICON.B24 的檔頭不是 DAT 封裝檔的 `"LLLLLL"`（ANI.DAT、FDOTHER.DAT 的前 6 byte 才是），所以不沿用 param_fd2_load_dat_resource 的 `DAT_OFFSET_TABLE_POS`；兩者只是長度碰巧都是 6。

這個成員加進 param_malloc 新增的 `enum portrait_file_layout`（同一份檔案格式的版面），本單位因此以 param_malloc 為前置單位（見「套用」）。

### 5. BGM 音量：`src/include/audio.h` 新增 `enum bgm_volume`

`AIL_set_sequence_volume`（0x3ADD4）第 2 個參數是音量，0x7F 是 AIL 序列音量的上限（MIDI 音量 0～127）。兩筆：

- fd2_set_bgm_track_with_fade 0x25A68 `PUSH 0x7f` 後 0x25A6A 跳到 0x25A74 推 handle、呼叫。淡入路徑（0x25A63 `PUSH 0x7d0` 毫秒）與轉職、復活曲的立即播放路徑（0x25A6C `PUSH 0` 毫秒後 0x25A6E 跳回 0x25A68）共用這一個 `PUSH 0x7f`，所以 src/ 的兩處 `0x7F`（src/audio/audio.c 兩次呼叫）都是這一筆。
- fd2_game_options_menu_loop 0x17398：開啟 BGM 時 0x17393 推 1000 毫秒、0x17398 推 0x7F，0x1739A 跳到 0x17380 推 handle 後 0x17386 呼叫；關閉時推 EAX（0x1737F）。src/ 是 src/ui_menu/menucfg.c 的 `new_volume = 0x7f`。

常數 `BGM_VOLUME_FULL = 0x7F`，Ghidra category `/fd2/audio`。關閉音量的 0 不是本單位的候選，保留字面。

## 型別、長度、邊界與依據

- 新常數都是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這些 enum，所以沒有 `/* enum ... */` 註記，也不影響任何版面。
- 全部寫法都是編譯期常數，Watcom 9.5a 摺成與原本相同的立即數，`PUSH imm` 不變：0x10、0x16、0x31、0x7F、6、0xAD、8、0x1A40、0x32A00、2 × 4 = 8。這些參數都直接推入、沒有比較，不涉及號性：`int386` 的中斷號是 `int`、`fseek` 的位移是 `long`、`fread`／`fwrite` 的長度是 `size_t`，enum 常數與 `sizeof` 算式轉成這些型別後值不變。
- `ANI_FRAME_HEADER_SIZE` 同時用在 fd2_play_ani_file_animation_sequence 區域陣列 `frame_header` 的長度宣告，值仍是 8，框架版面不變。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有分派給本單位的事項。其他設計紀錄中交給本單位候選的事項逐項核對如下：

1. param_malloc「交出的事項」給 rest_rsrc_rsrc 與 rest_life_main（或持有者）的一項（rebuild_info/records/data/param_malloc.md）：0x32A00 的 I:00010c2e:0、I:000103be:0、I:00029149:0 寫 `PORTRAIT_CACHE_SIZE`——核對 0x103BE-0x103CB、0x10C2E-0x10C3B、0x29136-0x29151，三筆都是整個快取緩衝區的寫出或讀回，成立，本單位採用。0x11056 的 0x1A40（I:00011056:0）寫 `PORTRAIT_FILE_OFFSET_TABLE_SIZE`——核對 0x11043-0x1105E，成立，採用。0x11035 的 6（I:00011035:0）是 FDICON.B24 的檔頭長度——核對 0x11033-0x1103B 與遊戲檔，成立，訂為 `PORTRAIT_FILE_HEADER_SIZE`（設計第 4 項）。0x11228 的 8 寫 `2 * sizeof(uint32)`——核對 0x11213-0x11237，成立，採用，並把同樣讀兩項位移的 ANI.DAT 一筆（0x204BF）寫成相同寫法。

## 重大翻案

無

## 交出的事項

- 給編排者（工具）：本單位 7 筆 fseek 起點寫成 C 標準常數 `SEEK_SET`（Watcom `<stdio.h>`，src/ 現在就這樣寫；依據 0x11211、0x11278、0x11033、0x110B5、0x1113E、0x204A8、0x204CC）。`tools/data_rollcall/` 的「src/ 寫法的識別字必須在 src/ header 中」檢查（data_rollcall.py `check_claims`，例外只有 `rollcall.C_WORDS` 的 C 關鍵字）不認得標準函式庫 header 的常數，`--stage final` 會對這 7 筆報 `SEEK_SET not in the headers of src/`，套用者無法 commit。需要讓檢查接受 C 標準函式庫的常數（例如把 `SEEK_SET`、`SEEK_CUR`、`SEEK_END` 這類標準名稱加進允許清單），本紀錄不改寫法：在 src/ 另訂同值常數會與標準名稱重複。
- 給編排者（前置單位）：本單位的套用沿用 param_malloc 新增的 `PORTRAIT_CACHE_SIZE`、`PORTRAIT_FILE_OFFSET_TABLE_SIZE`，並在它新增的 `enum portrait_file_layout` 加一個成員（依據 0x11033-0x1105E、0x103BE、0x10C2E、0x29149）。param_malloc 尚未審核通過；它的名稱在審核中改動時，本紀錄的「決定」與「套用」第 1、4 步要跟著改。
- 給 params_anim_anispell、rest_anim_anispell（或持有者）：fd2_play_ani_file_animation_sequence 0x204B1 `ADD EAX,0x6` 的 6 是 ANI.DAT 的 `"LLLLLL"` 封裝檔頭長度（遊戲檔 ANI.DAT 前 6 byte 是 `LLLLLL`），可沿用 param_fd2_load_dat_resource 的 `DAT_OFFSET_TABLE_POS`；0x204EA 讀的串流檔頭 +0xA5（畫格數）與畫格檔頭 +0、+2 的 word（0x20512 之後）若要具名，與本單位 `enum ani_stream_layout` 放在一起。

## 套用

src/ 的修改是新增常數，並把函式庫呼叫的字面參數換成值相同的常數，不改任何運算；FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）。任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。函式標頭註解與函式中的其他註解一律不動。行號以本紀錄寫成時的 src/ 為準，已移動時以引號中的原文定位。

**前置條件**：第 1、4 步用到 param_malloc 的套用加入 `src/include/rsrc.h` 的 `enum portrait_file_layout`（含 `PORTRAIT_FILE_OFFSET_TABLE_SIZE`）與 `enum portrait_sprite_cache_layout` 的成員 `PORTRAIT_CACHE_SIZE`。套用本紀錄時若 rsrc.h 還沒有這兩個名稱，表示 param_malloc 尚未套用，先停下回報 blocked，不自行加入。

1. `src/include/rsrc.h`：在 `enum portrait_file_layout {` 的下一行插入（成為第一個成員，其餘成員不動）：

```c
    PORTRAIT_FILE_HEADER_SIZE       = 6,      /* bytes before the offset table; the shipped file holds three uint16 there (0x18, 0x18, 0x690); fd2_load_portrait_to_cache skips them */
```

2. `src/include/common.h`：在 `/* BIOS Data Area addresses (DOS/4G flat model, real-mode mem mapped linearly) */` 那一行之前（段後空一行）加入：

```c
/* Software interrupt numbers passed to int386(). */
enum software_interrupt {
    INT_BIOS_VIDEO    = 0x10, /* BIOS video services; AH = 0 sets the video mode in AL */
    INT_BIOS_KEYBOARD = 0x16, /* BIOS keyboard services; function number in AH */
    INT_DPMI          = 0x31  /* DPMI services; function number in AX */
};
```

3. `src/include/audio.h`：在 `enum common_sfx { ... };` 之後、`/* ---- globals ---- */` 之前（前後各空一行）加入：

```c
/* Sequence volume of AIL_set_sequence_volume (the AIL range is 0..127). */
enum bgm_volume {
    BGM_VOLUME_FULL = 0x7F  /* music on */
};
```

4. `src/include/anim.h`：在 `enum footstep_sfx_period { ... };` 之後、`/* ---- globals ---- */` 之前（前後各空一行）加入：

```c
/* Animation stream of ANI.DAT (fd2_play_ani_file_animation_sequence): an
 * ANI_STREAM_HEADER_SIZE-byte header whose word at +0xA5 is the frame count,
 * then each frame as an ANI_FRAME_HEADER_SIZE-byte header (+0 uint16 raw
 * byte count, +2 uint16 decoded chunk count) followed by the raw bytes. */
enum ani_stream_layout {
    ANI_STREAM_HEADER_SIZE = 0xAD,
    ANI_FRAME_HEADER_SIZE  = 8
};
```

5. 字面換成常數（每項只改引號中的參數，其餘不動）：
   - `int386(0x16,` → `int386(INT_BIOS_KEYBOARD,`，共 11 行：`src/input/input.c` 第 122、212、312、413、493、527 行（fd2_wait_for_input_with_idle、fd2_wait_for_input_dialog_with_blink、fd2_wait_for_input_v2、fd2_wait_input_with_dialog_repaint、fd2_wait_input_with_chapter_dialog_blink、fd2_wait_input_with_recruitment_repaint；0x11B08、0x16DE1、0x12DF7、0x17993、0x2D9B8、0x3207F）、`src/anim/aniend.c` 第 288 行（0x1FE59）、`src/dialog/dialog.c` 第 1088 行（0x19D72）、`src/field/chtrans.c` 第 372 行（0x2CE23）、`src/save/save.c` 第 530 行（0x3065F）、`src/ui_menu/menufld.c` 第 564 行（0x202F8）。
   - `int386(0x10,` → `int386(INT_BIOS_VIDEO,`，共 8 行：`src/life/main.c` 第 111、173 行（main 0x25D79、0x25EAF）與第 331、372、417 行（fd2_load_save_and_init_engine 0x10047、0x101AF、0x102DF）、`src/rsrc/rsrc.c` 第 354、364 行（fd2_load_chapter_battle_data 0x109F7、0x10A47）與第 445 行（fd2_load_chapter_portraits_and_dump_tmp 0x10B8A）。
   - `int386(0x31,` → `int386(INT_DPMI,`，共 4 行：`src/util/dpmi.c` 第 50、78、107、132 行（0x361ED、0x36276、0x362D6；第 132 行 fd2_dpmi_unlock_region 沒有自己的候選 key：它 0x362F1 起算出長度後，在 0x3630D 寫 `MOV [ESP],0x601`，0x36314 `JMP 0x362A7` 跳進 fd2_dpmi_lock_region 的尾段，用的正是 0x362D6 的 `PUSH 0x31`，所以第 132 行的 0x31 就是 I:000362d6:0 這一筆，換成常數不改程式碼）。
   - `src/audio/audio.c` 第 72 行 `data_fd2_audio_bgm_sequence_handle, 0x7F, 0);` 與第 78 行 `0x7F, 2000);`：`0x7F` → `BGM_VOLUME_FULL`（0x25A68）。
   - `src/ui_menu/menucfg.c` 第 68 行：`new_volume = 0x7f;` → `new_volume = BGM_VOLUME_FULL;`（0x17398）。
   - `src/rsrc/rsrc.c` 第 54 行：`fread(header, 1, 8, fp);` → `fread(header, 1, 2 * sizeof(uint32), fp);`（0x11228）。
   - `src/rsrc/rsrc.c` 第 211 行：`fseek((void *)fp, 6, SEEK_SET);` → `fseek((void *)fp, PORTRAIT_FILE_HEADER_SIZE, SEEK_SET);`（0x11035）。
   - `src/rsrc/rsrc.c` 第 213 行：`fread(hdr_buf, 1, 0x1a40, (void *)fp);` → `fread(hdr_buf, 1, PORTRAIT_FILE_OFFSET_TABLE_SIZE, (void *)fp);`（0x11056）。
   - `src/rsrc/rsrc.c` 第 471 行：`fwrite((void *)data_fd2_portrait_sprite_cache, 1, 0x32a00, fp);` 的 `0x32a00` → `PORTRAIT_CACHE_SIZE`（0x10C2E）。
   - `src/rsrc/rsrc.c` 第 626 行：`fread((void *)data_fd2_portrait_sprite_cache, 1, 0x32a00, fp);` 的 `0x32a00` → `PORTRAIT_CACHE_SIZE`（0x29149）。
   - `src/life/main.c` 第 444 行：`fwrite((void *)data_fd2_portrait_sprite_cache, 1, 0x32A00, fp);` 的 `0x32A00` → `PORTRAIT_CACHE_SIZE`（0x103BE）。
   - `src/anim/anispell.c` 第 53 行：`uint8   frame_header[8];` → `uint8   frame_header[ANI_FRAME_HEADER_SIZE];`。
   - `src/anim/anispell.c` 第 70 行：`fread(backbuf, 1, 8, fp);` → `fread(backbuf, 1, 2 * sizeof(uint32), fp);`（0x204BF）。
   - `src/anim/anispell.c` 第 72 行：`fread(backbuf, 1, 0xad, fp);` → `fread(backbuf, 1, ANI_STREAM_HEADER_SIZE, fp);`（0x204DA）。
   - `src/anim/anispell.c` 第 76 行：`fread(frame_header, 1, 8, fp);` → `fread(frame_header, 1, ANI_FRAME_HEADER_SIZE, fp);`（0x20509）。
6. 不改的地方：7 處 fseek 的 `SEEK_SET`（已是正式寫法）；註解中的 `int386(0x16, ...`、`0x7F`、`0xAD-byte header`、`fwrite(..., 0x32A00)` 等文字（例如 `src/input/input.c` 第 741 行、`src/audio/audio.c` 第 24、25 行、`src/ui_menu/menucfg.c` 第 20 行、`src/anim/anispell.c` 第 32 行、`src/rsrc/rsrc.c` 第 428 行）；關閉音量的 0 與其他單位持有的參數。
7. 修改的 .c 都只 include `fd2.h`（另 include 的標準 header 不動），由它帶入 common.h、audio.h、anim.h、rsrc.h。
8. tests/ 不需修改：本設計只新增名稱，沒有改名（套用時以 `grep -rn "software_interrupt\|INT_BIOS_\|INT_DPMI\|bgm_volume\|BGM_VOLUME_FULL\|ani_stream_layout\|ANI_STREAM_HEADER_SIZE\|ANI_FRAME_HEADER_SIZE\|PORTRAIT_FILE_HEADER_SIZE" src tests` 確認新名稱沒有撞名）。

Ghidra 的 enum `software_interrupt`（`/fd2/common`）、`bgm_volume`（`/fd2/audio`）、`ani_stream_layout`（`/fd2/anim`）與 `portrait_file_layout` 的新成員（`/fd2/rsrc`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改（被呼叫的都是 CRT 與 AIL 函式，參數型別不改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:int386#0 | 0x16 | 11 | INT_BIOS_KEYBOARD | 00011af7, 00011b03, 00011b08, 00011b0a, 00011b12, 00012df7, 00016de1, 00017993, 00019d72, 0001fe59, 000202f8, 0002ce23, 0002d9b8, 0003065f, 0003207f | BIOS 鍵盤服務的中斷號 |
| param:int386#0 | 0x10 | 8 | INT_BIOS_VIDEO | 00010034, 00010047, 000101af, 000102df, 000109f7, 00010a47, 00010b8a, 00025d66, 00025d79, 00025eaf | BIOS 視訊服務的中斷號 |
| param:fseek#2 | 0x0 | 7 | SEEK_SET | 00011211, 0001121f, 00011278, 0001127c, 00011033, 0001103b, 000110b5, 000110bf, 0001113e, 00011148, 000204a8, 000204b6, 000204cc, 000204d1 | fseek 的起點，C 標準常數 |
| param:fread#2 | 0x8 | 3 | 2 * sizeof(uint32) | 00011213-0001121f, 00011228, 0001122d, 00011235, 00011237, 000204aa-000204b6, 000204bf, 000204c4, 000204ce | DAT 檔位移表的連續兩項；成員 I:00020509:0 另見個別決定 |
| param:int386#0 | 0x31 | 3 | INT_DPMI | 000361e7-000361ef, 00036270-00036278, 000362d0-000362d8 | DPMI 服務的中斷號 |
| param:AIL_set_sequence_volume#1 | 0x7f | 2 | BGM_VOLUME_FULL | 00025a63, 00025a68, 00025a6a, 00025a6c, 00025a6e, 00025a74, 00017393, 00017398, 0001739a, 00017380, 00017386 | BGM 開啟時的音量 |
| param:fwrite#2 | 0x32a00 | 2 | PORTRAIT_CACHE_SIZE | 000103ae, 000103be, 000103c5, 000103cb, 00010c1e, 00010c2e, 00010c35, 00010c3b | 肖像快取整塊寫進 FD2.TMP |
| param:fread#2 | 0xad | 1 | ANI_STREAM_HEADER_SIZE | 000204cc-000204d1, 000204da, 000204e2, 000204ea | ANI 動畫串流的檔頭長度 |
| param:fread#2 | 0x1a40 | 1 | PORTRAIT_FILE_OFFSET_TABLE_SIZE | 00011043, 00011056, 0001105e | FDICON.B24 的精靈位移表長度 |
| param:fread#2 | 0x32a00 | 1 | PORTRAIT_CACHE_SIZE | 00029136, 00029143, 00029149, 00029151 | 從 FD2.TMP 讀回整個肖像快取 |
| param:fseek#1 | 0x6 | 1 | PORTRAIT_FILE_HEADER_SIZE | 00011033, 00011035, 0001103b, 00011056 | FDICON.B24 位移表之前的檔頭長度 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00020509:0 | ANI_FRAME_HEADER_SIZE | ANI 畫格檔頭長度，不是位移表兩項（0x20509-0x20512 讀進框架上的 8 byte 區塊） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010047:0 | INT_BIOS_VIDEO | BIOS 視訊服務的中斷號 |
| I:000101af:0 | INT_BIOS_VIDEO | BIOS 視訊服務的中斷號 |
| I:000102df:0 | INT_BIOS_VIDEO | BIOS 視訊服務的中斷號 |
| I:000103be:0 | PORTRAIT_CACHE_SIZE | 肖像快取整塊寫進 FD2.TMP |
| I:000109f7:0 | INT_BIOS_VIDEO | BIOS 視訊服務的中斷號 |
| I:00010a47:0 | INT_BIOS_VIDEO | BIOS 視訊服務的中斷號 |
| I:00010b8a:0 | INT_BIOS_VIDEO | BIOS 視訊服務的中斷號 |
| I:00010c2e:0 | PORTRAIT_CACHE_SIZE | 肖像快取整塊寫進 FD2.TMP |
| I:00011033:0 | SEEK_SET | fseek 的起點，C 標準常數 |
| I:00011035:0 | PORTRAIT_FILE_HEADER_SIZE | FDICON.B24 位移表之前的檔頭長度 |
| I:00011056:0 | PORTRAIT_FILE_OFFSET_TABLE_SIZE | FDICON.B24 的精靈位移表長度 |
| I:000110b5:0 | SEEK_SET | fseek 的起點，C 標準常數 |
| I:0001113e:0 | SEEK_SET | fseek 的起點，C 標準常數 |
| I:00011211:0 | SEEK_SET | fseek 的起點，C 標準常數 |
| I:00011228:0 | 2 * sizeof(uint32) | DAT 檔位移表的連續兩項；成員 I:00020509:0 另見個別決定 |
| I:00011278:0 | SEEK_SET | fseek 的起點，C 標準常數 |
| I:00011b08:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:00012df7:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:00016de1:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:00017398:0 | BGM_VOLUME_FULL | BGM 開啟時的音量 |
| I:00017993:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:00019d72:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:0001fe59:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:000202f8:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:000204a8:0 | SEEK_SET | fseek 的起點，C 標準常數 |
| I:000204bf:0 | 2 * sizeof(uint32) | DAT 檔位移表的連續兩項；成員 I:00020509:0 另見個別決定 |
| I:000204cc:0 | SEEK_SET | fseek 的起點，C 標準常數 |
| I:000204da:0 | ANI_STREAM_HEADER_SIZE | ANI 動畫串流的檔頭長度 |
| I:00020509:0 | ANI_FRAME_HEADER_SIZE | ANI 畫格檔頭長度，不是位移表兩項（0x20509-0x20512 讀進框架上的 8 byte 區塊） |
| I:00025a68:0 | BGM_VOLUME_FULL | BGM 開啟時的音量 |
| I:00025d79:0 | INT_BIOS_VIDEO | BIOS 視訊服務的中斷號 |
| I:00025eaf:0 | INT_BIOS_VIDEO | BIOS 視訊服務的中斷號 |
| I:00029149:0 | PORTRAIT_CACHE_SIZE | 從 FD2.TMP 讀回整個肖像快取 |
| I:0002ce23:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:0002d9b8:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:0003065f:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:0003207f:0 | INT_BIOS_KEYBOARD | BIOS 鍵盤服務的中斷號 |
| I:000361ed:0 | INT_DPMI | DPMI 服務的中斷號 |
| I:00036276:0 | INT_DPMI | DPMI 服務的中斷號 |
| I:000362d6:0 | INT_DPMI | DPMI 服務的中斷號 |
