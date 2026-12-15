# rest_anim_anispell
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 6 筆必要候選都在 `src/anim/anispell.c`：1 筆在 `fd2_play_ani_file_animation_sequence`（0x20421），5 筆在 `fd2_play_spell_cast_sequence`（0x2A6BD）。設計是一個 struct 與三組常數，全部新增在 `src/include/anim.h`（兩個函式都在 src/anim/），Ghidra category `/fd2/anim`。

### 1. ANI.DAT 動畫串流的檔頭：struct `ani_stream_header`（M:000204ea:R）

- 0x204CC-0x204D1 以位移表第 0 項 fseek 到串流起點，0x204D9-0x204E2 `fread(ESI, 1, 0xAD, fp)` 把整個檔頭讀進 ESI（0x2046E-0x20478 的 `malloc(0xFA00)` 緩衝區），0x204EA `MOV AX,word ptr [ESI+0xA5]` 讀它 +0xA5 的 word 存到 [ESP+0x10]，0x204FF `MOVSX EAX,word ptr [ESP+0x10]`、0x20504 `CMP ESI,EAX`／0x20506 `JGE` 當畫格迴圈的有號上限。所以 +0xA5 是 `int16` 的畫格數，檔頭其餘 byte 遊戲都不讀。
- 讀過遊戲檔 `fd2_game_files/ANI.DAT`：位移表有 9 段動畫與一個結尾位移，9 段串流的前 0xA1 byte 全部相同，是「AFM - Animation File Manager Version 1.00」的版本與版權文字，接著一段以空白補齊的標題；+0xA5 的 int16 是各段的畫格數（96、51、26、28、12、35、12、17、12）；+0xA7、+0xA9、+0xAB 在每一段都是 uint16 的 0x140、0xC8、0xFA00。這些值與 320 × 200 畫面一致，但遊戲不讀，「它們是畫格寬、高與大小」只是推論，所以不拆成具名欄位。
- 版面是 0xAD byte 的檔頭中只有一個被讀的欄位，以 struct 表達「從緩衝區讀檔頭欄位」比位移常數清楚，也與 consts_figani_resource 把精靈表檔頭寫成 `anim_sheet` 一致：

| 位移 | 欄位 | 型別 | 依據 |
| --- | --- | --- | --- |
| +0x00 | `reserved_00[0xA5]` | uint8 陣列 | 遊戲只以 0x204E2 的 fread 整塊讀入，沒有指令讀它 |
| +0xA5 | `frame_count` | int16 | 0x204EA 以 word 讀，0x204FF MOVSX、0x20506 有號 JGE |
| +0xA7 | `reserved_a7[6]` | uint8 陣列 | 同 +0x00 |

大小 0xAD 等於 0x204DA `PUSH 0xad` 的讀取長度，HEAD 的 `src/include/anim.h` 已把它訂成 `enum ani_stream_layout` 的 `ANI_STREAM_HEADER_SIZE`（`fd2_play_ani_file_animation_sequence` 的 `fread(frame_data, 1, ANI_STREAM_HEADER_SIZE, fp);`）。兩者描述同一個檔頭，分工是：`ANI_STREAM_HEADER_SIZE` 是串流版面中檔頭的長度（讀取長度照舊用它），`ani_stream_header` 是檔頭的欄位版面，以 `ASSERT_SIZE(ani_stream_header, ANI_STREAM_HEADER_SIZE)` 綁定兩者，長度的數字只寫在 enum 一處。struct 放在 `enum ani_stream_layout` 之後，該 enum 上方註解中「+0xA5 的 word 是畫格數」改成指向 `ani_stream_header` 的 `frame_count`，畫格數的位置只由 struct 表達。+0xA5 不另加成 `ani_stream_layout` 的位移成員：讀的是緩衝區中的欄位，struct 欄位比位移常數清楚，再加位移常數會讓同一個知識寫兩次。0x204EA 讀的是 `ani_stream_header.frame_count`，src/ 寫成 `((ani_stream_header *)frame_data)->frame_count`。

### 2. 法術命中時目標的疊色色帶：enum `spell_hit_tint_ramp`（I:0002a753:1、I:0002a807:1、I:0002a824:1）

- [ESP+0xEC]（src/ 的 `palette_op_base`）在 0x2A753 設成 0x20；法術編號（EBP）等於 8 時 0x2A807 改成 0xB0，大於 3（有號，0x2A81F `CMP EBP,0x3`／0x2A822 `JLE`）時 0x2A824 改成 0xB0。同一組分支把 [ESP+0xDC] 設成 0x0B／0x13／0x0F（0x2A75E、0x2A812、0x2A82F，已是 `PALETTE_REMAP_RED_RAMP`、`PALETTE_REMAP_WHITE_RAMP`、`PALETTE_REMAP_BLUE_RAMP`）。
- 用處只有一個：命中且不是 miss 的畫格，0x2AE4A-0x2AE54 以 `[ESP+0x120] << 8` 加上 [ESP+0xEC]（兩次 PUSH 之後的位移）組成第 2 個引數，0x2AE5B 推入後 0x2AE60 呼叫 `fd2_step_figani_pose_animation`（0x2B9A1），即它的 `palette_op`；不是 `FIGANI_POSE_ANIM_REWIND` 的值原樣交給 `fd2_blit_indexed_sprite`。[ESP+0x120] 從 8 開始（0x2A70F），每畫格減 1、等於 1 時回到 8（0x2AE68-0x2AE79），所以 bit 8～15 是 2～8，低 16 位元一定大於 0xFF。依 `enum rle_palette_op` 的註解（`fd2_rle_blit_sprite` 的分支，`src/gfx/blitspr.c` 第 540-543 行），這是疊色：每個像素變成 ((來源 + bit 8～15) & 7) + bit 0～7，也就是從 bit 0～7 起的 `TINT_RAMP_COLOR_COUNT`（8）個色盤項目組成的色帶。0x20、0xB0 是色帶的第一個色盤索引。
- 三筆的第 1 階段說明都是「疊色繪製模式的基底色號」，意義相同；兩筆 0xB0（法術 8 與法術 4 以上）是同一個值、同一個用途，用同一個常數。名稱依選用它的法術編號範圍取，不描述顏色：兩條色帶在戰鬥色盤中是什麼顏色沒有 asm 證據（第 1 階段說明的「火系法術」也是推論）。

| 常數 | 值 | 使用的法術編號 |
| --- | --- | --- |
| `SPELL_HIT_TINT_RAMP_EARLY_SPELLS` | 0x20 | 0～3（0x2A753 的初值，0x2A81F-0x2A822 不改） |
| `SPELL_HIT_TINT_RAMP_LATER_SPELLS` | 0xB0 | 4 以上（0x2A807 法術 8、0x2A824 其他大於 3 的法術） |

本函式只對 0x00～0x17、0x19～0x1B 走這段（0x2A7B3-0x2A7E3 把 0x20 以上與 0x18、0x1C～0x1F 轉給別的函式），所以「4 以上」的範圍寫成「4 and up」，不寫成 4～9。

### 3. 目標 FIGANI 姿勢表的堆疊槽數：enum `spell_cast_figani_slots`（I:0002a87a:1）

- 0x2A86E-0x2A87D：`XOR EDI,EDI`，`MOV dword ptr [ESP+EDI*4],0` 後 `INC EDI`，`CMP EDI,0x1E`／`JL`（有號）。[ESP+0]～[ESP+0x77] 正好 30 個 dword，下一個區域陣列從 [ESP+0x78] 開始（0x2A732 把 4 個 dword 的 shake_y 表複製到 [ESP+0x78]）。這 30 格是各目標的 FIGANI 姿勢表（0x2AA94-0x2AAA5 以 `[ESP+EDI*4]` 存入 `fd2_load_dat_resource` 的回傳值），src/ 是 `figani_buf[30]`。
- 0x1E 等於陣列的長度，具名 `SPELL_CAST_FIGANI_SLOT_COUNT = 30`，同時用在陣列宣告與清空迴圈。載入迴圈（0x2AA6C-0x2AAB0）以 `target_count` 為上限，沒有任何指令拿 `target_count` 與 30 比較，所以註解不說它是目標數上限。

### 4. 法術演出的畫面視窗位移：enum `spell_cast_view`（I:0002ac4a:1）

- 0x2A95F-0x2A96C 配置 `COMPOSITE_AREA_PITCH * 270` byte 的合成區（ESI）。0x2AC4A `MOV dword ptr [ESP+0x128],0x4BA0` 之後，前段（0x2AC5E-0x2AC65、0x2ACE9-0x2ACF0）、命中段（0x2AD7C-0x2AD83、0x2ADAA-0x2ADB1、0x2ADF7-0x2ADFE、0x2AE9E-0x2AEA5、0x2AFA6-0x2AFAD、0x2B00C-0x2B013）與結尾段（0x2B17F-0x2B186、0x2B211-0x2B218）都以「[ESP+0x128] + ESI」當繪製目的與複製到畫面的來源，列距 0x280（0x2ACA2、0x2AFA1、0x2B1CA 等以來源列距 0x280、0x140 × 0xC8 複製到 0xA0000）。所以基底加 0x4BA0 是 320 × 200 畫面視窗在合成區中的左上角。
- 0x4BA0 = 30 × 0x280 + 0xA0：第 30 列、第 160 欄（base_composite_area 交出的拆法）。命中畫格把目標往上最多 3 列（0x2AE28-0x2AE40：shake_y 表 {−3,−2,−1,0} × 0x280）、左右最多 6 欄（0x2AE12-0x2AE20：shake_x 表 {6,4,2,0} 乘方向 −1～1，方向由 0x2AF40-0x2AF58 的 `1 − 亂數 % 3` 算出）繪製，法術 3、7、9 每隔一格把背景往上一列複製（0x2AD59、0x2AD85-0x2AD96）；視窗四周因此需要餘裕。「第 30 列第 160 欄是為震動預留的邊界」是推論，只有算術與上述位移依據。
- 這個位移在 src/ 出現 21 次，都以「基底 + 具名位移」寫成 `(uint32)work + SPELL_CAST_VIEW_OFFSET`；enum 常數的值寫成列與欄的算式：`SPELL_CAST_VIEW_OFFSET = 30 * COMPOSITE_AREA_PITCH + SCREEN_WIDTH / 2`。不用 `PIXEL_ADDR`：它是函式型巨集，不能當 enum 成員的值（ghidra_apply.py 算不出），而 21 處各寫一次 `PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 30)` 也看不出它們是同一個視窗。

## 型別、長度、邊界與依據

- `ani_stream_header` 在 `#pragma pack(1)` 下 +0xA5 是奇數位移的 int16，照宣告順序擺放；Watcom 對 `((ani_stream_header *)frame_data)->frame_count` 產生 `MOV AX,word ptr [ESI+0xA5]`，與原版 0x204EA 相同。`frame_count` 宣告成 int16：0x204FF 以 MOVSX 擴展、0x20506 有號跳躍。沒有任何全域或參數宣告成這個型別，Ghidra 只建型別。
- `SPELL_HIT_TINT_RAMP_*` 只指派給 uint32 區域變數（0x2A753、0x2A807、0x2A824 `MOV dword ptr`），之後以加法組成 palette_op（0x2AE54），沒有比較，號性不影響指令。
- `SPELL_CAST_FIGANI_SLOT_COUNT` 用在陣列宣告（值 30，框架版面不變）與 0x2A87A 的 `CMP EDI,0x1E`／0x2A87D `JL`：有號比較，src/ 的迴圈條件寫成 `i < (int)SPELL_CAST_FIGANI_SLOT_COUNT`；這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。
- `SPELL_CAST_VIEW_OFFSET` 的值 30 × 640 + 320 / 2 = 19200 + 160 = 0x4BA0；只加到 uint32 位址上（0x2AC4A 存入、0x2AC65 等 `ADD`），沒有比較。`(uint32)work + SPELL_CAST_VIEW_OFFSET` 與 `(uint32)work + 0x4ba0` 是相同的常數運算式，FD2.EXE 應逐 byte 不變。
- 本單位沒有全域，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有內容。已 commit 或已審核的其他設計紀錄「交出的事項」中點名本單位的各項：

1. `rebuild_info/records/data/params_library.md` 給 rest_anim_anispell 的一項：(a) 0x204B1 `ADD EAX,0x6` 的 6 寫 `DAT_OFFSET_TABLE_POS`——HEAD 的 `src/anim/anispell.c` 第 69 行已是這個寫法，沒有要做的事。(b) 0x204EA 讀的 +0xA5——成立，本單位以 struct `ani_stream_header` 的 `frame_count` 認領 M:000204ea:R，並以 `ASSERT_SIZE(ani_stream_header, ANI_STREAM_HEADER_SIZE)` 與 HEAD 的 `enum ani_stream_layout` 綁定（設計第 1 項，分工與不加位移成員的理由寫在那裡）。(c) 畫格檔頭 +0、+2 的 word（0x2051B `MOVZX EAX,word ptr [ESP+0x4]`、0x2052D `MOVZX EAX,word ptr [ESP+0x6]`，各在一次、兩次 PUSH 之後，即 0x2050D 讀入的 [ESP+0x8] 區塊的 +0、+2）——讀過 asm，意義與 src/ 相同（+0 是接著讀的原始 byte 數，0x20520 推入 fread 的長度；+2 交給 0x20533 解碼函式）。這兩處是堆疊框架的存取，沒有逐筆歸類紀錄，不是本單位的候選；HEAD 的宣告是 `uint8 frame_header[ANI_FRAME_HEADER_SIZE];`（第 53 行），兩個 word 以 `*(uint16 *)frame_header`、`*(uint16 *)(frame_header + 2)` 讀（第 77、78 行），`ani_stream_layout` 的註解也已寫出 +0、+2 的意義；改成 struct 要改區域變數的宣告與讀法，屬於逐函式改寫（見「交出的事項」）。
2. `rebuild_info/records/data/params_anim_anispell.md` 第 42-46 行：與上一項同一批事項，結論相同。
3. `rebuild_info/records/data/param_fd2_load_dat_resource.md` 給 rest_anim_anispell 的一項：6 寫 `DAT_OFFSET_TABLE_POS` 已在 HEAD。區域表 `intro_sfx_bank` 與施法者底座精靈表是 FDOTHER.DAT 的資源編號——成立：0x2AA28 `MOVZX EAX,byte ptr [ESP+EBP+0xA4]`（0x2A7A3-0x2A7B1 從 0x525CC 複製的表）推入後，0x2AA33 推 0x51A4D（`data_fd2_string_resource_filename_fdother_dat`，與 0x2044A 相同）呼叫 `fd2_load_dat_resource`；0x2AAC1／0x2AACB 依施法者 `team`（0x2AAB9）讀 [ESP+EBP+0xB0]（0x525C2 的表）或 [ESP+EBP+0xBC]（0x525B9 的表），0x2AADB 同樣推 0x51A4D 後載入。但這 29 個值（三張表各 10、9、10 項）沒有逐筆歸類紀錄（它們是 .rodata 表的內容，src/ 是區域陣列的初值），三張表的 Ghidra 標籤由 object2_00052539 處置；為它們取名要有法術編號的詞彙（src/ 還沒有 `SPELL_<名稱>` 常數，consts_figani_resource 也把法術編號比較交給 consts_spell_id），逐項命名每個法術的音效庫與效果精靈表是另一個設計工作。本單位不處理，交給編排者（見「交出的事項」）。
4. `rebuild_info/records/data/base_composite_area.md` 給持有 `fd2_play_spell_cast_sequence` 紀錄的單位兩項：(a) 0x2A95F `PUSH 0x2a300` 等於 `COMPOSITE_AREA_PITCH * 270`——HEAD 的第 593 行已是 `malloc(COMPOSITE_AREA_PITCH * 270)`（不在本單位候選中），沒有要做的事。(b) 0x2AC4A 的 0x4BA0 = `30 * COMPOSITE_AREA_PITCH + SCREEN_WIDTH / 2`——成立，採用這個拆法訂 `SPELL_CAST_VIEW_OFFSET`（設計第 4 項）；列與欄的用途仍是推論。
5. `rebuild_info/records/data/base_screen_dimensions.md`：0x29D92、0x29E59、0x2AB5F、0x2ABB7、0x2B29F 的 `LEA ...+0x140` 已由該單位認領為 `SCREEN_WIDTH`，本單位不必處理。
6. `rebuild_info/records/data/consts_figani_resource.md`：fd2_cycle_sprite_anim_with_bg_frames 的 M:0002a68e:R、M:0002a692:R、M:0002a6a2:R 已由該單位自己在「紀錄對應」認領（`anim_sheet.frame_offsets`、`anim_frame.hold_count`、`anim_sheet.frame_count`），不在本單位候選中，不重複認領。同節交給「fd2_blit_indexed_sprite 其餘呼叫者」的一項：本單位的候選沒有直接讀精靈表檔頭的指令（0x2AA45、0x2AC02 讀 FIGANI 檔頭的兩處沒有列為本單位候選，該紀錄已交給第 36 張），沒有要沿用或補充的欄位名稱。

## 重大翻案

無

## 交出的事項

- 給編排者（新單位）：`fd2_play_spell_cast_sequence` 的三張區域表 `intro_sfx_bank`（0x525CC，10 項，0x2AA28-0x2AA38）、`enemy_team_sprite_id`（0x525C2，10 項，0x2AAC1、0x2AAD3-0x2AAE0）、`player_team_sprite_id`（0x525B9，9 項，0x2AACB、0x2AAD3-0x2AAE0）的值都是 FDOTHER.DAT 的資源編號（法術開場音效庫與依施法者陣營選的法術效果精靈表），`src/anim/anispell.c` 第 485-487 行以數字初值寫出。param_fd2_load_dat_resource 建議加進 `enum fdother_resource`；這需要法術編號的詞彙（每項是哪個法術），而且這些值沒有逐筆歸類紀錄，不屬於任何單位的候選。請決定是否另開單位（建議名稱 `consts_fdother_spell_resource`，與 consts_spell_id 協調），其中第 7 項 88 = 0x58 已是 `FDOTHER_EARTHQUAKE_SFX_BANK`。依據：0002a7a3-0002a7b1, 0002aa28-0002aa38, 0002aab2-0002aae0。
- 給第 36 張（逐函式改寫）：`fd2_play_ani_file_animation_sequence` 的區域 `uint8 frame_header[ANI_FRAME_HEADER_SIZE]`（`src/anim/anispell.c` 第 53 行）以 `*(uint16 *)frame_header`、`*(uint16 *)(frame_header + 2)` 讀兩個 word（0x2051B 是接著讀的原始 byte 數、0x2052D 是交給 0x20533 解碼函式的 chunk 數），改寫時可訂一個 8 byte 的畫格檔頭 struct（+4～+7 遊戲不讀）。這兩處是堆疊存取，沒有逐筆歸類紀錄。依據：00020508-00020512, 0002051b, 0002052d-00020533。

## 套用

src/ 修改（加一個 struct、三個 enum，把字面值換成名稱並改三行註解；FD2.EXE 應逐 byte 不變，`apply.py gate` 應為 identical）。行號以 HEAD 為準；每一行都以寫出的整行原文定位，只換該行。沒有前置單位。

1. `src/include/anim.h`：在 `enum figani_pose_anim_op {` 這個 enum 的結尾（`    FIGANI_POSE_ANIM_REWIND = 0` 下一行的 `};`）之後，空一行插入下面整段（段後也留一個空行，接原本的下一段註解）。檔中已有這一段就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Low byte of the palette_op fd2_play_spell_cast_sequence passes to
 * fd2_step_figani_pose_animation for a struck target on a hit frame: the
 * first of the TINT_RAMP_COLOR_COUNT palette entries of the tint ramp.
 * Bits 8-15 hold the shake step (8 down to 2), so the op is always a tint
 * (enum rle_palette_op). */
enum spell_hit_tint_ramp {
    SPELL_HIT_TINT_RAMP_EARLY_SPELLS = 0x20, /* spell_id 0..3 */
    SPELL_HIT_TINT_RAMP_LATER_SPELLS = 0xB0  /* spell_id 4 and up */
};

/* Stack slots fd2_play_spell_cast_sequence holds the targets' FIGANI pose
 * sheets in; all are cleared before the sheets of target_count targets
 * are loaded (target_count is not checked against it). */
enum spell_cast_figani_slots {
    SPELL_CAST_FIGANI_SLOT_COUNT = 30
};

/* Offset, in the COMPOSITE_AREA_PITCH-wide buffer of 270 rows of
 * fd2_play_spell_cast_sequence, of the 320x200 window its cast phases draw
 * in and copy to the screen: column SCREEN_WIDTH / 2 of row 30. Hit frames
 * draw the struck target up to 3 rows higher and up to 6 columns to either
 * side, and spells 3, 7 and 9 copy the backdrop one row higher on every
 * other frame. */
enum spell_cast_view {
    SPELL_CAST_VIEW_OFFSET = 30 * COMPOSITE_AREA_PITCH + SCREEN_WIDTH / 2
};
```

2. `src/include/anim.h`：在 `enum ani_stream_layout {` 這個 enum 的結尾（`    ANI_FRAME_HEADER_SIZE  = 8` 下一行的 `};`）之後，空一行插入下面整段（段後也留一個空行，接原本的 `/* ---- globals ---- */`）。檔中已有這一段就確認逐字相同後跳過，不同就停下回報 blocked：

```c
#pragma pack(1)

/* Header at the start of every animation stream of ANI.DAT.
 * fd2_play_ani_file_animation_sequence reads it whole and uses only
 * frame_count; the frames follow it. In ANI.DAT, +0x00..+0xA0 hold the
 * "AFM - Animation File Manager" version text and a title padded with
 * spaces, and +0xA7..+0xAC the uint16 values 0x140, 0xC8 and 0xFA00 in
 * every stream; the game reads none of them. */
typedef struct {
    uint8  reserved_00[0xA5];  /* +0x00  never read individually */
    int16  frame_count;        /* +0xA5  number of frames that follow the header */
    uint8  reserved_a7[6];     /* +0xA7  never read individually */
} ani_stream_header;

ASSERT_OFFSET(ani_stream_header, reserved_00, 0x00);
ASSERT_OFFSET(ani_stream_header, frame_count, 0xA5);
ASSERT_OFFSET(ani_stream_header, reserved_a7, 0xA7);
ASSERT_SIZE(ani_stream_header, ANI_STREAM_HEADER_SIZE);

#pragma pack()
```

3. `src/include/anim.h`：`enum ani_stream_layout` 上方的註解只換一行：` * ANI_STREAM_HEADER_SIZE-byte header whose word at +0xA5 is the frame count,` 改成 ` * ANI_STREAM_HEADER_SIZE-byte ani_stream_header (frame count in frame_count),`。註解的其他行與 enum 本身不動。

4. `src/anim/anispell.c`（`fd2_play_ani_file_animation_sequence`）：
   - 第 73 行 `    frame_count = *(int16 *)((uint8 *)backbuf + 0xa5);` 改成 `    frame_count = ((ani_stream_header *)backbuf)->frame_count;`。
   - 標頭註解第 32 行 ` * 0xAD-byte header whose [0xA5] word is the frame count; each frame is an` 改成 ` * 0xAD-byte ani_stream_header whose frame_count is the frame count; each frame is an`（第 31、33 行不動）。
   - 第 72 行 `    fread(backbuf, 1, ANI_STREAM_HEADER_SIZE, fp);` 與第 76-78 行不動。
5. `src/anim/anispell.c`（`fd2_play_spell_cast_sequence`）：
   - 第 490 行 `    uint32  figani_buf[30];` 改成 `    uint32  figani_buf[SPELL_CAST_FIGANI_SLOT_COUNT];`。
   - 第 508 行 `    uint32  palette_op_base;   /* portrait_load_idx_x100, init 0x20 */` 改成 `    uint32  palette_op_base;   /* enum spell_hit_tint_ramp */`。
   - 第 531 行 `    palette_op_base = 0x20;` 改成 `    palette_op_base = SPELL_HIT_TINT_RAMP_EARLY_SPELLS;`。
   - 第 548 行與第 551 行（兩行都是 `        palette_op_base = 0xb0;`）都改成 `        palette_op_base = SPELL_HIT_TINT_RAMP_LATER_SPELLS;`。
   - 第 560 行 `    for (i = 0; i < 0x1e; i++) {` 改成 `    for (i = 0; i < (int)SPELL_CAST_FIGANI_SLOT_COUNT; i++) {`。
   - 把檔中全部 21 處的 `0x4ba0` 換成 `SPELL_CAST_VIEW_OFFSET`（每處都是 `(uint32)work + 0x4ba0`，在第 664、667、670、673、675、676、697、699、703、706、710、712、719、729、752、770、773、776、779、781、782 行，每行一處；換前 `grep -o "0x4ba0" src/anim/anispell.c | wc -l` 應得 21，換後是 0）。其餘文字不動。
   - 第 535 行 `(int)spell_id >= 0x20`（法術編號，不屬於本單位）與第 466 行註解不動。
6. tests/ 沒有引用這些字面值或名稱，不用改（套用時以 `grep -rn "ani_stream_header\|spell_hit_tint_ramp\|SPELL_HIT_TINT_RAMP\|spell_cast_figani_slots\|SPELL_CAST_FIGANI_SLOT_COUNT\|spell_cast_view\|SPELL_CAST_VIEW_OFFSET" src tests` 確認只出現在上述位置、沒有撞名）。

Ghidra 的 enum `spell_hit_tint_ramp`、`spell_cast_figani_slots`、`spell_cast_view` 與 struct `ani_stream_header`（都在 `/fd2/anim`，Ghidra 中現在都沒有同名型別）由 `ghidra_apply.py` 依 header 建立；三個 enum 都沒有被 `/* enum X */` 註明在參數、欄位或全域上（第 508 行是區域變數的註解，腳本不處理），以放得下的最小大小建立即可。

### 手動

- 無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_play_spell_cast_sequence:palette_y_loop_counter | 0xb0 | 2 | SPELL_HIT_TINT_RAMP_LATER_SPELLS | 0002a802-0002a807, 0002a81f-0002a824, 0002ae4a-0002ae60 | 法術 4 以上（含法術 8）命中畫格疊色色帶的第一個色盤索引 |
| local:fd2_play_spell_cast_sequence:iVar8 | 0x1e | 1 | SPELL_CAST_FIGANI_SLOT_COUNT | 0002a86e-0002a87d, 0002aa94-0002aaa5 | 目標 FIGANI 姿勢表堆疊陣列的項數；有號比較，寫 (int) 轉型 |
| local:fd2_play_spell_cast_sequence:palette_y_loop_counter | 0x20 | 1 | SPELL_HIT_TINT_RAMP_EARLY_SPELLS | 0002a753, 0002a81f-0002a822, 0002ae4a-0002ae60 | 法術 0～3 命中畫格疊色色帶的第一個色盤索引 |
| stack:fd2_play_spell_cast_sequence | 0x4ba0 | 1 | SPELL_CAST_VIEW_OFFSET | 0002ac4a, 0002ac5e-0002ac65, 0002aca7-0002acb2 | 合成區中 320 × 200 畫面視窗的位移（第 30 列第 160 欄） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:000204ea:R | ani_stream_header.frame_count | ANI 串流檔頭 +0xA5 的 int16 畫格數，MOVSX 後當有號迴圈上限 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:000204ea:R | ani_stream_header.frame_count | ANI 串流檔頭 +0xA5 的 int16 畫格數，MOVSX 後當有號迴圈上限 |
| I:0002a753:1 | SPELL_HIT_TINT_RAMP_EARLY_SPELLS | 法術 0～3 命中畫格疊色色帶的第一個色盤索引 |
| I:0002a807:1 | SPELL_HIT_TINT_RAMP_LATER_SPELLS | 法術 4 以上（含法術 8）命中畫格疊色色帶的第一個色盤索引 |
| I:0002a824:1 | SPELL_HIT_TINT_RAMP_LATER_SPELLS | 法術 4 以上（含法術 8）命中畫格疊色色帶的第一個色盤索引 |
| I:0002a87a:1 | SPELL_CAST_FIGANI_SLOT_COUNT | 目標 FIGANI 姿勢表堆疊陣列的項數；有號比較，寫 (int) 轉型 |
| I:0002ac4a:1 | SPELL_CAST_VIEW_OFFSET | 合成區中 320 × 200 畫面視窗的位移（第 30 列第 160 欄） |
