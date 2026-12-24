# object2_00053a6d
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是資料區 .object2 的 0x53A6D～0x53A78，共 12 byte：三個未初始化的 4 byte 指標全域。三個都保留原名；`data_fd2_graphics_palette_remap_tables_base` 維持 `uint32`，`data_fd2_cross_menu_area_backup_buffer` 從 `void *`、`data_fd2_chinese_font_sheet` 從 `uint32` 改成 `uint8 *`；另訂一組列舉 `palette_remap_ramp`，給兩個施法動畫函式選色盤轉換表時用。

**1. `data_fd2_graphics_palette_remap_tables_base`（0x53A6D）：維持 `uint32`。** main 以 `fd2_load_dat_resource(FDOTHER.DAT, 舊值, 3)` 載入並寫回（0x25CB1-0x25CC6），程式中沒有別的寫入。所指的資源（實檔 FDOTHER.DAT 第 3 項，5990 byte）是 23 張色盤轉換表：+0 起 4 byte 簽名 `LMI1`、+4 是 uint16 表數 23，+6 起是 24 個 4 byte 位移（從緩衝區起點算起；第 0～22 項各指向一張 256 byte 的「色盤索引 → 色盤索引」轉換表，第 23 項等於資源長度）。11 個讀者全都以 `起點 + *(int32 *)(起點 + 6 + i × 4)` 取第 i 張表的位址（0x21CE3 的 `+0x12` 是第 3 項），再把它當轉換表傳給 blit 函式；沒有其他存取（Ghidra 對 0x53A6D 的引用：main 0x25CB3 讀、0x25CC6 寫，其餘 11 筆讀在 0x12170、0x12B8C、0x21922、0x21CE3、0x21F19、0x21FAD、0x225B7、0x22672、0x24696、0x2B346、0x2B778）。

依讀者，它是 byte 緩衝區的指標，語意上應宣告成 `uint8 *`；但改成指標後 FD2.EXE 必定改變，所以維持 `uint32`。依據是本紀錄「改成指標後的建置比對」：fd2_play_rising_pre_cast_effect、fd2_play_variant_b_slide_pre_effect（兩處）、fd2_animate_warp_light_rise、fd2_animate_warp_light_fade_out、fd2_cast_screen_wide_spell_with_fade 這六處（src/spell/spellcin.c 211、538、555、824、884、985；原版 0x21920-0x2192C 一帶是 `MOV EAX,EBX`、`MOV EDX,[0x53a6d]`、`MOV EDI,[EDX+EAX*4+0x6]`、`ADD EDI,EDX`）在全域是指標時，Watcom 一律把 `MOV EDX,[0x53a6d]` 排到 `MOV EAX,EBX` 前面；試過的 8 種寫法中只有把全域當整數重讀的 `*(uint32 *)&data_fd2_graphics_palette_remap_tables_base` 能回到原樣。這與 object2_00053a4d 讓 0x53A4D 維持 `uint32` 的理由相同（該紀錄「交出的事項」的共用型別一則：0x53A4D 改成指標後 fd2_blit_24x24_at_window_relative_pos 編不回 0x12779／0x1277F 的指令順序，同類全域改型別時要逐一建置比對）。本單位照那個做法逐一建置比對，結論相同，所以不為整數重讀的寫法改型別。所指資源的版面寫在 header 與定義的註解中，不訂 struct（理由見「交出的事項」的共用型別一則）。

以 FDOTHER.DAT 第 0 項的基本色盤檢視 23 張表的內容（資料事實，不是 asm）：第 0～0x0A 張把顏色往白色調亮，第 0 張最亮、第 0x0A 張幾乎不變（208 個索引對應到自己）；第 0x0B～0x0E 張往紅色偏，第 0x0F～0x12 張往藍色偏，兩組都是第一張最強；第 0x13～0x16 張與第 4、6、8、0x0A 張逐 byte 相同，是一組四張的往白色調亮。

**2. 列舉 `palette_remap_ramp`（`src/include/gfx.h`）。** fd2_play_figani_animation_loop 與 fd2_play_spell_cast_sequence 都先依法術編號選一個起始表號：

- fd2_play_figani_animation_loop：預設 0x0B（0x2B688）；法術 8、0x20、0x21 改成 0x13（0x2B690-0x2B69F）；其餘法術編號大於 3 或等於 0x23 時改成 0x0F（0x2B6A9-0x2B6B3）。之後直接以這個表號取表（0x2B77E-0x2B786）。
- fd2_play_spell_cast_sequence：預設 0x0B（0x2A75E）；法術 8 改成 0x13（0x2A802-0x2A812）；其餘大於 3 改成 0x0F（0x2A81F-0x2A82F）。收尾三個畫格以「起始表號 + 畫格 1～3」取表（0x2B33D-0x2B350）。

兩處的 0x0B、0x0F、0x13 是同一個意思：四張一組的偏紅、偏藍、偏白轉換表中最強的第一張（後面三張漸弱）。訂成：

```c
enum palette_remap_ramp {
    PALETTE_REMAP_RED_RAMP   = 0x0B,
    PALETTE_REMAP_BLUE_RAMP  = 0x0F,
    PALETTE_REMAP_WHITE_RAMP = 0x13
};
```

名稱依表的色調而不依法術系別：藍色組也用在咒殺術（9）與召喚破壞神、暗邪鬼（0x22、0x23），白色組用在聖光彈與召喚熾天使、風妖精。第 0～0x0A 張的白色漸層由其他讀者以畫格或相位直接索引（例如 0x24694-0x246A0、0x12170-0x1217C），不是本單位的候選，不另訂常數。

**3. `data_fd2_cross_menu_area_backup_buffer`（0x53A71）：`uint8 *`。** fd2_backup_cross_menu_area_to_buffer 先檢查非 0 就 free（0x175B5-0x175C4），再存入 `malloc(0x1440)` 的回傳值（0x175CC-0x175D9），然後以「緩衝區 + 列 × 0x48」當每列 0x48 byte 的 memmove 目的地（0x17616-0x1762C）；fd2_restore_cross_menu_area_from_buffer 以同樣的位址當來源（0x17689-0x1769D）。它是 0x48 × 0x48 個像素的 raw byte 緩衝區，所有讀者都以 byte 位址使用，宣告成 `uint8 *`；改型別後的使用處寫法與建置結果見「改成指標後的建置比對」。

**4. `data_fd2_chinese_font_sheet`（0x53A75）：`uint8 *`。** main 以 `fd2_load_dat_resource(FDOTHER.DAT, 舊值, 4)` 載入並寫回（0x25CCB-0x25CE0）；唯一的讀者 fd2_display_dialog_scene 兩處都把它原樣當第 1 個參數傳給 fd2_blit_glyph_1bpp_with_outline（0x16113、0x16471），該函式把它存進 `glyph_blit_state`（0x4EA2E-0x4EA31）再依字號取字模，也就是以 byte 位址使用。資源是 1824 個 1bpp 16 × 16 字模、每字 32 byte（`resource_info/fdother.md`），宣告成 byte 緩衝區 `uint8 *`；建置結果見「改成指標後的建置比對」。

本單位不改全域名稱。`data_fd2_graphics_palette_remap_tables_base`（第 61 則詞彙補充請求的新名）是給 tile 動畫與施法動畫共用的色盤轉換表；是否改名交命名一致性檢查（見「交出的事項」）。

## 型別、長度、邊界與依據

- 三個全域各 4 byte，位址 0x53A6D、0x53A71、0x53A75，全部只以 dword 存取（`tools/data_evidence/` access.tsv 的 22 筆全是 4 byte 的直接存取）。都是未初始化全域，大小不變，不影響相鄰全域的排列。
- 色盤轉換表的資源：+0 `LMI1`、+4 uint16 表數 23、+6 起 24 個 uint32 位移、0x66 起 23 張 256 byte 表，總長 0x1766（實檔）。讀者用到的最大表號是 `PALETTE_REMAP_WHITE_RAMP + 3` = 0x16（0x2B33D-0x2B350，畫格最多 3），在 23 張以內。
- 對話區備份緩衝區長 0x1440 = 0x48 × 0x48（0x175CC）。
- 字模資源長 58368 = 1824 × 32（`resource_info/fdother.md`）。
- 列舉常數都只用在對 uint32 區域變數的指定（0x2B688、0x2B69F、0x2B6B3、0x2A75E、0x2A812、0x2A82F），不參與有號比較。

### 改成指標後的建置比對

以 build_fd2 的正式設定（`tools/fd2_build/build_fd2.py` 的 `build()`，不跑 asm_align 關卡），在 src/ 的複本上建置後與未修改的複本比較 FD2.EXE 與每個 .obj（.obj 中 68 byte 的時間戳與路徑差異不算）。未修改複本的 FD2.EXE sha256 是 `b8f58d21…fac314`，與 `tools/src_refine/data/baseline_hash.txt` 相同。每一行的寫法依 object2_00053a4d「改成指標後的讀取寫法」決定：位移以常數開頭、要解參考的讀取直接用 `uint8 *` 做指標運算；以變數開頭的加法與整數參數寫 `(uint32)NAME`。

**A. 0x53A6D 改成 `uint8 *` 的試建（不採用）。** 依上述規則逐行寫：

| 位置 | 寫法 | 結果 |
| --- | --- | --- |
| src/anim/anicine.c 1140-1142（0x2B778-0x2B786） | `(uint32)NAME + *(int32 *)((uint32)NAME + remap_idx * 4 + 6)`（內層以變數開頭） | 相同；內層改成 `NAME + remap_idx * 4 + 6` 時 ANICINE.OBJ 改變、函式短 0x10 byte |
| src/anim/anispell.c 801-803（0x2B346-0x2B350） | 內層 `NAME + 6 + (shine_table_offset + i) * 4` 不轉型，外層原有的 `(int32)NAME` 不改 | 相同 |
| src/gfx/blittile.c 121-122（0x12170-0x1217C） | `(uint32)NAME + *(int *)(NAME + 6 + ...)` | 相同 |
| src/gfx/rndscene.c 1533-1536（0x12B8C 一帶） | `*(int32 *)(NAME + 6 + ...) + (uint32)NAME` | 相同 |
| src/spell/spellcin.c 447-448（0x21CE3-0x21CE8） | `(uint32)NAME + *(int *)(NAME + 0x12)`（內層以常數開頭，不轉型） | 相同 |
| src/spell/spellcin.c 211、538、555、824、884、985（0x21922、0x21F19、0x21FAD、0x225B7、0x22672、0x24696） | `*(uint32 *)(NAME + 6 + frame_iter * 4) + (uint32)NAME` | **改變**：六處都變成先 `MOV EDX,[全域]` 再 `MOV EAX,EBX`（每處 8 byte 換序，函式長度不變） |
| src/life/main.c 85-88 | `(uint8 *)fd2_load_dat_resource(..., (uint32)NAME, 3)` | 相同 |

spellcin.c 那六處另外試了 7 種寫法（其他各行維持上表）：外層寫成 `(uint32)(NAME + *(uint32 *)(NAME + 6 + i * 4))`、`(uint32)(*(uint32 *)(NAME + 6 + i * 4) + NAME)`、`... + *(uint32 *)&NAME`，結果與上表相同（換序）；內層寫成 `(uint32)NAME + 6 + i * 4`、`(uint32)NAME + i * 4 + 6`、`NAME + i * 4 + 6`、`((uint32 *)(NAME + 6))[i]`，FD2.EXE 都改變；只有內層寫成 `*(uint32 *)&NAME + 6 + i * 4`（把指標全域當整數重讀）時 FD2.EXE 與未修改的逐 byte 相同。換序來自內層的指標運算本身，與外層寫法無關；要保持原樣就得在六處把指標全域當整數重讀，等於沒有改型別，所以 0x53A6D 維持 `uint32`。

**B. 本設計的寫法（採用）。** 0x53A6D 維持 `uint32`，0x53A71、0x53A75 改成 `uint8 *`，加上 `palette_remap_ramp` 與六處常數，即「套用」第 1～6 項的程式碼部分。逐行：

| 位置 | 寫法 | 依據的規則 |
| --- | --- | --- |
| fd2_backup_cross_menu_area_to_buffer（0x175B5-0x175BC） | `NAME != NULL` | 與 0 比較 |
| fd2_backup_cross_menu_area_to_buffer（0x175BE-0x175C4） | `free(NAME)` 不改 | 整個指標當 `void *` |
| fd2_backup_cross_menu_area_to_buffer（0x175CC-0x175D9） | `NAME = (uint8 *)malloc(CROSS_MENU_AREA_BACKUP_SIZE)` | `void *` 回傳值轉成全域的型別 |
| fd2_backup_cross_menu_area_to_buffer（0x17616-0x1762C） | `NAME + row * CROSS_MENU_AREA_BACKUP_WIDTH` | `uint8 *` 的指標運算，元素 1 byte，與整數加法編出相同的指令 |
| fd2_restore_cross_menu_area_from_buffer（0x17689-0x1769D） | `NAME + row * CROSS_MENU_AREA_BACKUP_WIDTH` | `uint8 *` 的指標運算，元素 1 byte；指標先載入 `EAX` 再加上列位移（0x17694、0x17699），指令與原版逐條相同 |
| fd2_display_dialog_scene（0x16113、0x16471） | `fd2_blit_glyph_1bpp_with_outline((uint32)NAME, ...)` | 整數參數 |
| main（0x25CCB-0x25CE0） | `NAME = (uint8 *)fd2_load_dat_resource(..., (uint32)NAME, 4)` | 整數參數、回傳值轉成指標 |

結果：FD2.EXE 與未修改的複本逐 byte 相同（sha256 `b8f58d21…fac314`），全部 .obj 除時間戳與路徑外相同，編譯 0 warning、0 error。套用者仍以 `apply.py gate` 判定。

## 全域型別

| 位址 | 全域 | 型別 | 依據 |
| --- | --- | --- | --- |
| 00053a6d | data_fd2_graphics_palette_remap_tables_base | uint32 | 00025cb3-00025cc6, 00021920-0002192c, 0002b778-0002b786, 0002b346-0002b350, 00012170, 00021ce3 |
| 00053a71 | data_fd2_cross_menu_area_backup_buffer | uint8 * | 000175b5-000175c4, 000175cc-000175d9, 00017623-0001762c, 00017694-0001769d |
| 00053a75 | data_fd2_chinese_font_sheet | uint8 * | 00025ccd-00025ce0, 00016113, 00016471, 0004ea2e-0004ea31 |

## 後續事項

followups.tsv 沒有分派給本單位的第 1 階段線索。已 commit 與正在設計的紀錄中，提到本單位位址的有兩項：

1. object2_00053a4d「交出的事項」給編排者（共用型別）的一則：列出 0x53A6D 也是「+6 起每項 4 byte 位移表」的資源指標、讀法都是 `base + *(int32 *)(base + 6 + idx * 4)`，若要訂 struct 應由一個單位整批訂；並說明 0x53A4D 維持 `uint32`，因為改成指標後 fd2_blit_24x24_at_window_relative_pos 編不回 0x12779／0x1277F 的指令順序，同類全域改型別時很可能遇到相同限制、要逐一建置比對。讀法核對成立：11 個讀者都是 `起點 + *(int32 *)(起點 + 6 + i × 4)`（0x21920-0x2192C、0x2B778-0x2B786、0x12170、0x21CE3 等）。改型別的限制對 0x53A6D 也成立：本單位逐一建置比對後，spellcin.c 六處在全域是指標時編不回原版的指令順序（見「改成指標後的建置比對」A），所以 0x53A6D 同樣維持 `uint32`。那一則說的檔頭「uint16 寬、高、數量」對 0x53A6D 不成立，見第 2 則。
2. object2_00053a5d「交出的事項」給編排者（共用型別）的一則與「後續事項」第 7 則（0x53A6D）：問以 `base + *(int32 *)(base + 6 + idx * 4)` 讀取的緩衝區開頭 6 byte 是否也和 `tile_sheet_header` 一樣是寬、高、數量，並建議把 `tile_sheet_header` 當共用檔頭。對 0x53A6D 不成立：它所指的 FDOTHER.DAT 第 3 項 +0 是 4 byte 簽名 `LMI1`、+4 是 uint16 表數 23（實檔核對），不是寬、高、圖塊數；而且 11 個讀者都不讀這 6 byte，只從 +6 起取位移（例如 0x2B778 `MOV EDX,[0x53a6d]`、0x2B782 `MOV EAX,[EDX+EAX*4+0x6]`、0x2B786 `ADD EAX,EDX`；0x2B34C、0x12176、0x21CE8 同樣只讀 `+6 + i × 4` 或 `+0x12`）。所以 0x53A6D 不能套 `tile_sheet_header`；位移表起點雖同為 +6，檔頭的意義不同，共用型別若要涵蓋它，檔頭只能是「6 byte、內容依資源而異」，不能是寬、高、數量（已寫進「交出的事項」給編排者）。

## 重大翻案

- `src/life/main.c` 與 `resource_info/fdother.md` 把 FDOTHER.DAT 第 3 項叫做「tile 動畫表」，`src/spell/spellcin.c` 的函式標頭更把它的位移表叫做 sprite 表、把取出的位址叫做 `sprite_addr`；實際上它是 23 張 256 byte 的色盤轉換表，取出的位址都當轉換表傳給 blit 函式（0x2B778-0x2B786、0x24694-0x246A0、0x12170-0x1217C），tile 動畫與施法動畫共用。
- `src/table/gfxtab.c` 的註解說這是「每章一份」的表；實際上它只在 main 啟動時載入一次（0x25CB1-0x25CC6，程式中沒有別的寫入）。

## 交出的事項

- 給編排者（全域名稱）：`data_fd2_graphics_palette_remap_tables_base` 所指的是色盤轉換表（tile 動畫與施法動畫共用），名稱只說了 tile 動畫、且以 base 結尾；本單位沒有改名，是否改名交命名一致性檢查決定。依據 0x25CB1-0x25CC6、0x2B778-0x2B786。
- 給編排者（共用型別）：object2_00053a4d 與 object2_00053a5d 交出的「+6 起位移表」資源緩衝區整批訂型別時，0x53A6D 不能併進 `tile_sheet_header`（寬、高、圖塊數）：它的 6 byte 檔頭是簽名 `LMI1` 加 uint16 表數 23（FDOTHER.DAT 第 3 項實檔），且沒有讀者讀這 6 byte（0x2B778-0x2B786、0x2B34C、0x12176、0x21CE8 只讀 `+6 + i × 4` 或 `+0x12`）。各緩衝區的檔頭意義要逐一依讀者與實檔決定。另外 0x53A6D 和 0x53A4D 一樣不能改成指標：src/spell/spellcin.c 六處（0x21922、0x21F19、0x21FAD、0x225B7、0x22672、0x24696）在全域是指標時編不回原版的指令順序，只有 `*(uint32 *)&` 整數重讀能回到原樣（本紀錄「改成指標後的建置比對」A）；整批訂型別的單位若要讓全域指向 struct，要先解決這個 codegen 限制。
- 給編排者（知識庫）：`resource_info/fdother.md` 第 0x03 項的用途「tile 動畫表」改成「23 張色盤轉換表（LMI1 簽名、uint16 表數，+6 起位移表）」，內容見本紀錄「設計」第 1 項。依據 0x25CB1-0x25CC6、0x2B778-0x2B786。
- 給第 36 張（逐函式改寫）：`src/spell/spellcin.c` fd2_animate_warp_light_rise、fd2_animate_warp_light_fade_out 等函式標頭中的「Sprite table」與區域變數 `sprite_addr`，以及 fd2_play_spell_cast_sequence（`src/anim/anispell.c`）的 `shine_remap` 等，取出的都是色盤轉換表的位址，名稱與註解應改成轉換表；`src/table/gfxtab.c` 註解中的「per-chapter tile-anim table」改成啟動時載入一次的色盤轉換表。依據 0x225B5-0x225C1、0x22670-0x2267C、0x25CB1-0x25CC6。
- 給持有 0x1440 與 0x48 立即數紀錄的單位（rest_dialog_dialog 或 param_malloc、param_memmove）：fd2_backup_cross_menu_area_to_buffer 的 `malloc(0x1440)` 是 0x48 × 0x48 的對話區像素塊，每列 0x48 byte，適合訂成由寬、高組成的常數。依據 0x175CC、0x17616-0x1762C、0x17689-0x1769D。
- 給 param_fd2_load_dat_resource：I:00025cb1:0、I:00025ccb:0（FDOTHER.DAT 資源編號 3、4）退回，見「決定」。

## 套用

src/ 的修改是新增一個列舉、兩個全域改型別、改寫三段定義註解與兩行 extern 註解、把六個字面值換成值相同的常數。每一行的寫法都已在 src/ 複本上建置比對，FD2.EXE 與套用前逐 byte 相同（「改成指標後的建置比對」B）；套用者照下列各項逐字修改，以 `apply.py gate` 確認 `identical`。函式標頭註解一律不動。行號以本紀錄寫成時的 src/ 為準，已移動時以原文定位。

1. `src/include/gfx.h`：
   - 在 `enum palette_cycle { ... };` 之後、`#pragma pack(1)` 之前加入（前後各空一行）：

```c
/* Palette-remap tables: FDOTHER.DAT resource 3, pointed to by
 * data_fd2_graphics_palette_remap_tables_base. A 6-byte header ("LMI1", uint16 table
 * count 23) is followed at +6 by 4-byte offsets from the start of the
 * buffer; entry i locates 256-byte remap table i (palette index to palette
 * index). Tables 0..0x0A brighten toward white; 0x0B..0x0E tint toward red,
 * 0x0F..0x12 toward blue and 0x13..0x16 toward white. Each group runs from
 * strongest to weakest. */
enum palette_remap_ramp {
    PALETTE_REMAP_RED_RAMP   = 0x0B, /* first (strongest) of the 4 red-tint tables */
    PALETTE_REMAP_BLUE_RAMP  = 0x0F, /* first (strongest) of the 4 blue-tint tables */
    PALETTE_REMAP_WHITE_RAMP = 0x13  /* first (strongest) of the 4 white-tint tables */
};
```

   - `extern uint32 data_fd2_graphics_palette_remap_tables_base;                            /* 0x53A6D */` 改成 `extern uint32 data_fd2_graphics_palette_remap_tables_base;                            /* 0x53A6D  palette-remap tables (enum palette_remap_ramp) */`（型別不變，只加註解）。
2. `src/include/dialog.h`：
   - `extern void  *data_fd2_cross_menu_area_backup_buffer;                       /* 0x53A71 */` 改成 `extern uint8 *data_fd2_cross_menu_area_backup_buffer;                       /* 0x53A71  0x48 x 0x48 pixel patch */`。
   - `extern uint32 data_fd2_chinese_font_sheet;                              /* 0x53A75 */` 改成 `extern uint8 *data_fd2_chinese_font_sheet;                              /* 0x53A75  1bpp glyphs, 32 bytes each */`。
3. `src/life/main.c` 的定義：
   - 從 ` * data_fd2_graphics_palette_remap_tables_base @ 0x53A6D -- base pointer of the tile animation` 所在註解的 `/*` 起、到 `uint32 data_fd2_graphics_palette_remap_tables_base;` 為止，換成：

```c
/*
 * data_fd2_graphics_palette_remap_tables_base @ 0x53A6D -- the palette-remap tables
 * (FDOTHER.DAT resource 3; layout at enum palette_remap_ramp). Zero-init
 * (BSS), loaded once at startup in main(). Every reader takes table i as
 *   base + *(int32 *)(base + 6 + i * 4)
 * and passes it to a blitter as a 256-byte palette-remap table: the battle
 * tile animation and the spell-cast animations share it.
 *
 * Kept as uint32 although it addresses a byte buffer: declared as a pointer,
 * the six table lookups in spellcin.c no longer compile to the original
 * instruction order.
 */
uint32 data_fd2_graphics_palette_remap_tables_base;
```

   - 從 ` * data_fd2_chinese_font_sheet @ 0x53A75 -- base pointer of the Chinese glyph` 所在註解的 `/*` 起、到 `uint32 data_fd2_chinese_font_sheet;` 為止，換成：

```c
/*
 * data_fd2_chinese_font_sheet @ 0x53A75 -- the Chinese glyph sheet
 * (FDOTHER.DAT resource 4: 1bpp 16x16 glyphs, 32 bytes each). Zero-init
 * (BSS), written once at startup in main(). Game-mutable (not const).
 *
 * Passed as the font_data argument to fd2_blit_glyph_1bpp_with_outline, which
 * indexes into the sheet by glyph id to render each character (the dialog VM
 * fd2_display_dialog_scene uses it for both the literal-number path and the
 * general text path).
 */
uint8 *data_fd2_chinese_font_sheet;
```

4. `src/dialog/dialog.c` 的定義：在 ` * data_fd2_cross_menu_area_backup_buffer @ 0x53A71` 所在的註解中，` * Single heap pointer (void *) for the dialog "save under" snapshot.` 改成 ` * Single heap pointer (uint8 *) for the dialog "save under" snapshot.`；註解後的 `void *data_fd2_cross_menu_area_backup_buffer;` 改成 `uint8 *data_fd2_cross_menu_area_backup_buffer;`。這個全域的其他使用處（dialog.c 698、699、701、708、786）一字不改（逐行寫法見「改成指標後的建置比對」B）。
5. `data_fd2_chinese_font_sheet` 的使用處（共 4 處修改，逐行已建置比對）：
   - `src/life/main.c` 第 89-92 行：`data_fd2_chinese_font_sheet =` 下一行的 `fd2_load_dat_resource(` 改成 `(uint8 *)fd2_load_dat_resource(`；第 92 行 `data_fd2_chinese_font_sheet, 4);` 改成 `(uint32)data_fd2_chinese_font_sheet, 4);`。
   - `src/dialog/dialog.c` 152、305：`fd2_blit_glyph_1bpp_with_outline(data_fd2_chinese_font_sheet,` 改成 `fd2_blit_glyph_1bpp_with_outline((uint32)data_fd2_chinese_font_sheet,`（兩處相同）。
   - 做完後這個名稱在程式碼中只剩宣告、定義、main.c 的指定左邊與上述三個已轉型的引數；註解中的出現不改。
6. 常數：
   - `src/anim/anicine.c` fd2_play_figani_animation_loop：`remap_idx = 0x0B;` 改成 `remap_idx = PALETTE_REMAP_RED_RAMP;`；`remap_idx = 0x13;` 改成 `remap_idx = PALETTE_REMAP_WHITE_RAMP;`；`remap_idx = 0x0F;` 改成 `remap_idx = PALETTE_REMAP_BLUE_RAMP;`。
   - `src/anim/anispell.c` fd2_play_spell_cast_sequence：`shine_table_offset = 0xb;` 改成 `shine_table_offset = PALETTE_REMAP_RED_RAMP;`；`shine_table_offset = 0x13;` 改成 `shine_table_offset = PALETTE_REMAP_WHITE_RAMP;`；`shine_table_offset = 0xf;` 改成 `shine_table_offset = PALETTE_REMAP_BLUE_RAMP;`。同函式 509 行區域變數宣告的註解 `/* portrait_load_idx_offset, init 0x0B */` 不動（函式內容屬於逐函式改寫）。
7. `data_fd2_graphics_palette_remap_tables_base` 的使用處（main.c 85-88、anicine.c 1140-1142、anispell.c 801-803、blittile.c 121-122、rndscene.c 1533-1536、spellcin.c 的 14 處）一字不改：全域型別不變。`tests/` 中只有註解提到這三個名稱，不改。
8. Ghidra 資料定義缺陷：ghidra.tsv 的 22 筆 `undef:` 缺陷都是三個位址沒有定義資料、4 byte 存取落在預設 1 byte 單位之外。`ghidra_apply.py` 依「全域型別」表在三個位址定義 4 byte 的型別（0x53A6D 是 `uint32`，另兩個是 `uint8 *`）後全部消失；沒有需要寫例外的缺陷。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 00053a6d | data_fd2_graphics_palette_remap_tables_base | 同名 | | 00025cc6 |
| 00053a71 | data_fd2_cross_menu_area_backup_buffer | 同名 | | 000175d9 |
| 00053a75 | data_fd2_chinese_font_sheet | 同名 | | 00025ce0 |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_play_figani_animation_loop:remap_idx | 0xb | 1 | PALETTE_REMAP_RED_RAMP | 0002b688, 0002b77e-0002b786 | 預設的起始表號，直接取這一張 |
| local:fd2_play_figani_animation_loop:remap_idx | 0xf | 1 | PALETTE_REMAP_BLUE_RAMP | 0002b6a9-0002b6b3, 0002b77e-0002b786 | 法術編號大於 3 或等於 0x23 |
| local:fd2_play_figani_animation_loop:remap_idx | 0x13 | 1 | PALETTE_REMAP_WHITE_RAMP | 0002b690-0002b69f, 0002b77e-0002b786 | 法術 8、0x20、0x21 |
| local:fd2_play_spell_cast_sequence:iVar8 | 0xb | 1 | PALETTE_REMAP_RED_RAMP | 0002a75e, 0002b33d-0002b350 | 預設的起始表號，收尾畫格取它後面的 1～3 張 |
| local:fd2_play_spell_cast_sequence:iVar8 | 0xf | 1 | PALETTE_REMAP_BLUE_RAMP | 0002a81f-0002a82f, 0002b33d-0002b350 | 法術編號大於 3（8 以外） |
| local:fd2_play_spell_cast_sequence:iVar8 | 0x13 | 1 | PALETTE_REMAP_WHITE_RAMP | 0002a802-0002a812, 0002b33d-0002b350 | 法術 8 |
| param:fd2_load_dat_resource#2 | 0x3 | 1 | - | 00025cb1-00025cc6 | → param_fd2_load_dat_resource FDOTHER.DAT 的資源編號，歸 fd2_load_dat_resource 參數的單位（與 object2_00053a4d 退回資源編號 1 相同） |
| param:fd2_load_dat_resource#2 | 0x4 | 1 | - | 00025ccb-00025ce0 | → param_fd2_load_dat_resource FDOTHER.DAT 的資源編號，歸 fd2_load_dat_resource 參數的單位（與 object2_00053a4d 退回資源編號 1 相同） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00025cb1:0 | - | → param_fd2_load_dat_resource FDOTHER.DAT 的資源編號，歸 fd2_load_dat_resource 參數的單位（與 object2_00053a4d 退回資源編號 1 相同） |
| I:00025ccb:0 | - | → param_fd2_load_dat_resource FDOTHER.DAT 的資源編號，歸 fd2_load_dat_resource 參數的單位（與 object2_00053a4d 退回資源編號 1 相同） |
| I:0002a75e:1 | PALETTE_REMAP_RED_RAMP | 預設的起始表號，收尾畫格取它後面的 1～3 張 |
| I:0002a812:1 | PALETTE_REMAP_WHITE_RAMP | 法術 8 |
| I:0002a82f:1 | PALETTE_REMAP_BLUE_RAMP | 法術編號大於 3（8 以外） |
| I:0002b688:1 | PALETTE_REMAP_RED_RAMP | 預設的起始表號，直接取這一張 |
| I:0002b69f:1 | PALETTE_REMAP_WHITE_RAMP | 法術 8、0x20、0x21 |
| I:0002b6b3:1 | PALETTE_REMAP_BLUE_RAMP | 法術編號大於 3 或等於 0x23 |
