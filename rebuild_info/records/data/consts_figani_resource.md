# consts_figani_resource
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

FIGANI.DAT（檔名字串 `data_fd2_string_resource_filename_figani_dat`，0x52388）的資源編號，以及每筆資源（姿勢精靈表）的檔頭與姿勢資料塊的欄位。本單位沒有全域、沒有 Ghidra 資料項目；設計是三個 enum（`figani_sheet_slot`、`anim_frame_kind`、`anim_frame_flag`）與兩個 struct（`anim_sheet`、`anim_frame`），全部放在 `src/include/anim.h`（讀這些欄位的函式幾乎都在 src/anim/，FIGANI 的播放函式 fd2_play_figani_animation_loop、fd2_step_figani_pose_animation 也在這裡），Ghidra category `/fd2/anim`。

FIGANI.DAT 的資源與 FDOTHER.DAT 中交給 fd2_blit_indexed_sprite（0x2935B）的精靈表是同一種版面：8 byte 檔頭、+0x08 起的位移表、每張精靈一個 9 byte 資料塊檔頭加 RLE 圖像。asm 中讀這個版面的指令分兩類（逐項依據見下面兩張欄位表與「一般版面與 FIGANI 專屬欄位的裁決」）：

- 多種資源共用的欄位：檔頭 +0x00（總數）、+0x08（位移表），資料塊 +0x00、+0x02（繪製位移）、+0x06（停留數）、+0x09（圖像）。FIGANI.DAT 與 FDOTHER.DAT 的精靈表都有指令讀。
- 只有 FIGANI.DAT 資源的讀取者讀的欄位：檔頭 +0x01、+0x02、+0x04，資料塊 +0x04、+0x05、+0x07。

因為是同一塊位元組版面，而且每一張 FIGANI 姿勢表都會原樣交給 fd2_blit_indexed_sprite，所以只訂一組型別，名稱不帶 FIGANI：`anim_sheet`（動畫精靈表檔頭）與 `anim_frame`（畫格資料塊檔頭）；只有 FIGANI 讀取者使用的欄位在註解標明。FIGANI 的「姿勢」就是 FIGANI 精靈表的畫格。名稱不用 `sprite_sheet`：src/ 已有 `data_fd2_menu_dialog_box_sprite_sheet_ptr` 等名稱指另一種版面（開頭是每項 0xC byte 的索引表，0x198AF、0x19CEA），+0x06 起位移表的精靈集（0x15F27）也是另一種版面；本版面的特徵是每張精靈帶停留數，所以叫 `anim_sheet`。

### enum figani_sheet_slot：一個形態的三筆資源

FIGANI.DAT 的資源編號是「形態編號（`runtime_char.form_id`，+0x07）× 3 + 組內位置」。檔名字串 0x52388 的引用共 19 筆，分屬 7 個函式：fd2_execute_special_attack_skill（0x279F0、0x27A0F、0x27A7C）、fd2_execute_summon_spell_cast（0x280EE、0x28107）、fd2_play_figani_char_intro_animation（0x28858、0x28871）、fd2_play_full_combat_cinematic（0x28C67、0x28C88、0x28C9F、0x28D1E）、fd2_play_class_promotion_cinematic（0x2A385、0x2A3A3）、fd2_play_spell_cast_sequence（0x2A9E9、0x2AA08、0x2AA4F、0x2AA98）、fd2_play_final_chapter_30_ending（0x2C63A、0x2C650）。這 19 個載入處的資源編號算式都讀過 asm（乘 3 一律是 `SHL r,2` 後 `SUB` 回原值）：

| 常數 | 值 | 內容與依據 |
| --- | --- | --- |
| `FIGANI_SHEET_IDLE` | 0 | 待機姿勢表：當防守方、法術與必殺技的目標、轉職演出的角色與登場滑入的單位使用，姿勢循環播放（播到 `frame_count` 回到 0）。載入處：0x2884C-0x2885D、0x28C5B-0x28C6C（防守方）、0x28C7C-0x28C8D（攻擊方）、0x279E1-0x279F5、0x27A69-0x27A81（目標）、0x2A9DA-0x2A9EE、0x2AA8C-0x2AA9D（目標）、0x280E4-0x280F3、0x2A37C-0x2A38A、0x2A39A-0x2A3A8、0x2C64B-0x2C655。循環播放：0x299FC-0x29A19、0x2B8FE-0x2B90E（fd2_play_figani_animation_loop 對第 4 個參數 EDI 的循環；必殺技 0x27AFE 與法術演出 0x2AB30 傳入的是第一個目標的待機姿勢表，召喚法術 0x2817F-0x28180 傳入的卻是施法者的攻擊姿勢表，那時循環播放的不是待機姿勢表）、0x2A68C-0x2A6AE（fd2_cycle_sprite_anim_with_bg_frames：只有 fd2_play_class_promotion_cinematic 的 0x2A498、0x2A54A 兩處呼叫，第 1 個參數分別是 0x2A494 `PUSH dword ptr [ESP+0x10]` 與 0x2A546 `PUSH dword ptr [ESP+0xc]`，兩次 `PUSH` 後即框架 [ESP+0x8] 與 [ESP+0x4]，也就是 0x2A38A-0x2A392、0x2A3A8-0x2A3B0 載入的轉職角色與目標形態的待機姿勢表） |
| `FIGANI_SHEET_ATTACK` | 1 | 攻擊姿勢表：戰鬥特寫的攻擊方（0x28C99 `INC EBX`）與反擊的防守方（0x28D18 `INC EAX`）、角色登場演出（0x2886D `INC EBX`）、召喚法術的施法者（0x28103 `INC EBX`；0x2817F、0x28180 連續兩次 `PUSH EBX`，同一張表同時當 fd2_play_figani_animation_loop 的第 3、第 4 個參數，所以它也被 0x2B8FE-0x2B90E 循環播放）、第 30 章結局（0x2C634 `INC EAX`），以及施法姿勢表是空資源時的替代（0x2AA4C `INC EDI`） |
| `FIGANI_SHEET_CAST` | 2 | 施法姿勢表：法術演出（0x2A9FD `LEA EAX,[EDI+0x2]`）與必殺技（0x27A04 `ADD EBX,0x2`）的施法者 |
| `FIGANI_SHEETS_PER_FORM` | 3 | 每個形態佔的資源數（資源編號的乘數） |

- 「待機、攻擊、施法」三個名稱是依使用處取的：asm 能證明的是「哪個函式把哪一筆交給哪個播放流程」，資源內的圖像內容沒有 asm 證據，名稱屬於推論。
- 施法姿勢表可以是空資源：fd2_play_spell_cast_sequence 載入第 2 筆後，0x2AA45 `MOVSX EAX,word ptr [EBX]`、0x2AA48 `TEST EAX,EAX`、0x2AA4A `JNZ 0x2aa63`，開頭 16 bit 是 0 時在 0x2AA4C-0x2AA5C 改載入第 1 筆（攻擊姿勢表）到同一個緩衝區。fd2_execute_special_attack_skill 載入第 2 筆後（0x27A04-0x27A1C）沒有這個檢查，直接交給 fd2_load_figani_sfx_bank（0x27A23-0x27A24）。
- 位置 1 的加法在 asm 都是 `INC`，沒有立即數，所以沒有第 1 階段紀錄；位置 2 有兩筆（0x27A04、0x2A9FD）。位置 0 沒有加法，src/ 不寫 `+ FIGANI_SHEET_IDLE`。
- 乘數 3 在 asm 是 `SHL 2` 加 `SUB` 的分解，第 1 階段歸為 stride_part（非必要紀錄，說明沒有引用名稱），本單位不認領；src/ 的 `* 3` 改寫成 `* FIGANI_SHEETS_PER_FORM`。

### struct anim_sheet：動畫精靈表檔頭

FIGANI.DAT 的每筆資源（姿勢精靈表）與 FDOTHER.DAT 中以 fd2_blit_indexed_sprite 繪製的精靈表共用的檔頭。「讀取者」一欄：「共用」表示 FIGANI.DAT 以外的精靈表也有指令讀，「FIGANI」表示只有持有 FIGANI.DAT 資源的指令讀。

| 位移 | 欄位 | 型別 | 讀取者 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0x00 | `frame_count` | uint8 | 共用 | 畫格（精靈）總數；FIGANI 表即姿勢總數。FIGANI 表：當迴圈上界 0x29409、0x29708、0x28960、0x27CB3；當循環播放的折返點 0x29A12、0x2B907、0x2BA12、0x2A6A2；取最後一個姿勢的索引 0x2AC02-0x2AC05、0x2BA4C-0x2BA55（fd2_animate_spell_hit_cinematic 的第 3 個參數是 0x2B044 `PUSH dword ptr [ESP+0x114]` 推入的施法姿勢表，五次 `PUSH` 後即框架 [ESP+0x100]）。FDOTHER.DAT 的召喚精靈表（0x2811A-0x28131 以資源編號 [ESP+0x50]+0x21 從 0x51A4D 載入到 EDI）：0x282D0 `MOVZX EAX,byte ptr [EDI]` 當迴圈上界、0x283A5 `MOVZX EDX,byte ptr [EDI]` 減 2 取最後兩張。全部是 `MOVZX r32,byte ptr` |
| +0x01 | `lead_in_scene` | uint8 | FIGANI | 非 0 表示戰鬥特寫要把第一段姿勢（姿勢 0～`first_part_frame_count`−1）當成獨立的一幕先播：0x29510-0x29516 為 0 時跳過 0x295C3、0x2969F 兩個第一段迴圈、直接進以 `frame_count` 為上界的主迴圈（這時 +0x02 完全不被讀）；0x28CB0 存起來決定背景的載入方式；0x29A52-0x29A5A 非 0 時防守方不做縱向震動；0x29B66-0x29B6D 等於 1 時在下一輪攻擊前重播背景轉場。全部是 `MOVZX r32,byte ptr`，只在攻擊姿勢表上讀 |
| +0x02 | `first_part_frame_count` | uint8 | FIGANI | 第一段的姿勢數：姿勢 0～`first_part_frame_count`−1 是第一段，其餘到 `frame_count`−1 是第二段。asm 的用法：(1) fd2_play_figani_animation_loop 以它當施法者姿勢迴圈的上界（0x2B6E2-0x2B6EE），這個迴圈本身就處理 `kind` 等於 1 的姿勢（0x2B73C-0x2B74E 呼叫 fd2_deduct_caster_mp 後閃光），所以第一段不是單純的準備動作；(2) fd2_execute_special_attack_skill 在上述迴圈之後接著播第二段（0x27C98 讀它當起始索引、0x27CB3 以 `frame_count` 當上界）；(3) fd2_play_spell_cast_sequence 在上述迴圈之後對第二段只取最後一張（0x2AC02-0x2AC05、0x2BA4C-0x2BAB3）；(4) 戰鬥特寫只有 `lead_in_scene` 非 0 時才讀它（0x295C3、0x2969F 當第一段迴圈的上界，主迴圈 0x29708 接著同一個計數 EDI 播到 `frame_count`）；(5) 第 30 章結局只播攻擊姿勢表的第一段（0x2C777）。全部是 `MOVZX r32,byte ptr`。檔案內容：`lead_in_scene` 為 0 的資源這個值幾乎都等於 `frame_count`（整張表就是第一段、沒有第二段），見「FIGANI.DAT 的檔案內容」 |
| +0x03 | `reserved_03` | uint8 | 無 | 沒有任何指令讀寫 |
| +0x04 | `sfx_bank_id` | uint8 | FIGANI | 只有 fd2_load_figani_sfx_bank（0x2BC9A）讀；它的四個呼叫處傳入的都是 FIGANI 姿勢表或 0：0x288CE `PUSH ESI`（攻擊姿勢表）、0x28E3E `PUSH dword ptr [ESP+0x1c]`（攻擊方的攻擊姿勢表）、0x28E4F `PUSH dword ptr [ESP+0x20]`（防守方的攻擊姿勢表，沒載入時是 0，0x2BCB9 `TEST EAX,EAX` 擋掉）、0x27A23（施法姿勢表）。音效庫編號，1 起算，0 表示沒有：0x2BCBD `CMP byte ptr [EAX+0x4],0x0`、0x2BCC3 `MOVZX`，0x2BCC7 以 [ESP+EAX−1] 查 6 byte 對照表（0x2BCB1-0x2BCB7 從 0x525D6 複製到堆疊）得 FDOTHER.DAT 的資源編號 |
| +0x05 | `reserved_05[3]` | uint8[3] | 無 | 沒有任何指令讀寫 |
| +0x08 | `frame_offsets[]` | int32[] | 共用 | 每個畫格一項：從檔頭起點到該畫格資料塊的 byte 位移。讀法都是 `[表起點 + 索引×4 + 0x8]` 的 32 bit 讀取後加上表起點。FIGANI 表：0x29413、0x295CD-0x295D1、0x296A9、0x29716、0x299DA、0x27CDB、0x2B703、0x2B8E3、0x28969、0x2C70A、0x2B9E4、0x2A68E。任何精靈表：fd2_blit_indexed_sprite 的 0x29375。FDOTHER.DAT 的法術效果精靈表：fd2_tick_sprite_animation_step 的 0x2677B |

- 欄位爭議的裁決（後續事項 309）：知識庫把 +0x00 與 +0x02 都寫成 uint16「pose_count」，+0x02「通常等於 +0x00」。asm 中 +0x00、+0x01、+0x02 各自以 byte 讀取、用途不同（上表），所以是三個 uint8 欄位；+0x02 是第一段的姿勢數 `first_part_frame_count`，不是另一個姿勢總數；知識庫「通常等於 +0x00」的觀察與檔案內容相符（264 筆非空資源中 246 筆相等），原因是多數資源整張表都是第一段，見下面「`first_part_frame_count` 的名稱」與「FIGANI.DAT 的檔案內容」。唯一的 16 bit 讀取是 0x2AA45（`MOVSX EAX,word ptr [EBX]`，只判斷是否為 0），它一次涵蓋 `frame_count` 與 `lead_in_scene` 兩個 byte，用途是判斷空資源，不代表 +0x00 是 16 bit 欄位。
- `first_part_frame_count` 的名稱：asm 能證明的只有「它是第一個姿勢迴圈的上界、第二段的起始索引」（0x2B6E6、0x295C3、0x2969F、0x2C777、0x27C98），不能證明第一段是「接近／詠唱」這類準備動作：fd2_play_figani_animation_loop 的第一段迴圈自己就處理 `kind` 等於 1 的姿勢（0x2B73C-0x2B74E），一般法術的施法者動畫整段在這個迴圈播完。檔案內容也顯示多數資源沒有第二段（+0x02 等於 `frame_count`），而且第一段內含 `kind` 等於 1 的姿勢。所以名稱用不暗示「後面一定有主段」的 `first_part_frame_count`（第一段姿勢數），不用 `lead_in_frame_count`。
- `lead_in_scene` 的名稱保留：這個旗標只在戰鬥特寫的攻擊姿勢表上被讀（0x28CB0、0x29510、0x29A52、0x29B66），非 0 時第一段才會當成主迴圈之前獨立的一幕播放（0x29516-0x29705），這正是「lead-in」的意思；檔案中 `lead_in_scene` 為 1 的 12 張攻擊姿勢表，`kind` 等於 1 的姿勢全部落在第二段（這一點是檔案內容，不是 asm 結論）。
- `lead_in_scene` 的取值：asm 只有「是否非 0」與「是否等於 1」兩種判斷，沒有其他值的證據，不為它建列舉；0x29B6A 的比較值 1 保留字面。檔案中只有 0 與 1。
- `frame_offsets` 的元素數是 `frame_count`，長度不固定；C 宣告成 `frame_offsets[1]`（Watcom 9.5a 沒有彈性陣列成員），`ASSERT_SIZE` 是 12（8 byte 檔頭加一項）。位移加到基底時沒有號性判斷（`ADD`），沿用第 1 階段與 src/ 的 `int32`。

### struct anim_frame：畫格資料塊檔頭

`frame_offsets` 指到的區塊（FIGANI 表的一個姿勢），前 9 byte 是資料塊檔頭，+0x09 起是 RLE 圖像。「讀取者」一欄的意義同上表。

| 位移 | 欄位 | 型別 | 讀取者 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0x00 | `draw_x` | uint16 | 共用 | 繪製位置的 x 位移（byte）：0x2937A `MOVZX EDX,word ptr [EDX]`、0x2938E 推入成為 fd2_rle_blit_sprite 的第 2 個參數，0x4E656、0x4E667 把它加到目的位址 |
| +0x02 | `draw_y` | uint16 | 共用 | 繪製位置的 y 位移（列）：0x2937D `MOVZX EBX,word ptr [EAX+0x2]`、0x2938D 推入成為第 3 個參數，0x4E659-0x4E665 乘上列距後加到目的位址 |
| +0x04 | `kind` | uint8 | FIGANI | 姿勢種類，取值 `enum anim_frame_kind`。非 0 的姿勢算一次命中（0x29417-0x29420 計數、0x2971C-0x29726 遞增並扣 HP），而且 [ESP+0x18] 為 0 時啟動震動（0x2977D-0x29789：`MOV ESI,0x5`；ESI 是 0x2980F、0x29AE3、0x29A4A 查兩張位移表的索引，0x29A21-0x29A25 每次重繪減 1 直到 0），與 `kind` 是否等於 1 無關；等於 1 的姿勢觸發效果（0x29882-0x29889、0x27CF9-0x27D00、0x2B73C-0x2B743） |
| +0x05 | `sfx_index` | uint8 | FIGANI | 這個姿勢要播的音效在音效庫中的索引，0 表示不播：先 `CMP byte ptr [..+0x5],0x0`，非 0 時 `MOVZX` 後當 fd2_play_sfx_with_handle 的第 2 個參數（0x295D3-0x295EB、0x296AF-0x296C7、0x29791-0x297C0、0x27CDE-0x27CF1、0x2B71D-0x2B730、0x2896F-0x28982） |
| +0x06 | `hold_count` | uint8 | 共用 | 畫格停留的長度。FIGANI 表：當 fd2_wait_n_bios_ticks 的 tick 數（0x295B5-0x295BA、0x29691-0x29696、0x28952-0x28957、0x2C765-0x2C76A），或當「每次重繪等 1 tick」迴圈的次數上界（0x29A3C-0x29A44、0x299DD-0x299F2、0x27D82-0x27D88、0x2B8E7-0x2B8F7、0x2B922-0x2B928、0x2B9E8-0x2B9FC、0x2A692-0x2A6A0）。FDOTHER.DAT 的法術效果精靈表：fd2_tick_sprite_animation_step 的 0x26785 `MOVZX EAX,byte ptr [EAX+0x6]`，與每次呼叫加 1 的計數相等時換下一個畫格（0x26780-0x26790） |
| +0x07 | `flags` | uint8 | FIGANI | 位元旗標，取值 `enum anim_frame_flag`；只有 bit 0 被讀（0x297D5、0x29839、0x29AA9、0x29B0D，都是 `TEST byte ptr [EBX+0x7],0x1`） |
| +0x08 | `reserved_08` | uint8 | 無 | 沒有任何指令讀寫 |

- `draw_x`／`draw_y`：src/gfx/blitspr.c 的註解與知識庫把這兩個 word 寫成寬與高。fd2_rle_blit_sprite 的寬高是 RLE 圖像自己開頭的兩個 word（0x4E643-0x4E650 的兩次 `LODSW`，來源是第 1 個參數，即資料塊 +0x09），資料塊 +0x00、+0x02 是加到目的位址的位移。

### 一般版面與 FIGANI 專屬欄位的裁決

- **共用欄位**（FIGANI.DAT 以外的精靈表也有指令讀）：`anim_sheet.frame_count`（+0x00）、`anim_sheet.frame_offsets`（+0x08）、`anim_frame.draw_x`（+0x00）、`anim_frame.draw_y`（+0x02）、`anim_frame.hold_count`（+0x06），以及圖像在資料塊 +0x09（`sizeof(anim_frame)`）。依據：
  - fd2_blit_indexed_sprite（0x2935B）對任何傳入的精靈表讀 +0x08 位移表（0x29375）、資料塊 +0x00（0x2937A）、+0x02（0x2937D），並把資料塊 +0x09（0x2938F `ADD EAX,0x9`）當 RLE 圖像交給 fd2_rle_blit_sprite。它有 30 個呼叫者，傳入的精靈表除了 FIGANI 姿勢表，還有 FDOTHER.DAT 的資源（例如 fd2_execute_summon_spell_cast 0x2823E、0x28290、0x282F3、0x283B3 的 `PUSH EDI`）。
  - fd2_execute_summon_spell_cast 的 EDI 是 FDOTHER.DAT（0x51A4D）資源 [ESP+0x50]+0x21 的召喚精靈表（0x2811A-0x28131），0x282D0、0x283A5 讀它的 +0x00 當精靈總數。
  - fd2_tick_sprite_animation_step（0x2673F）的第 5 個參數是精靈表（0x26761 推給 fd2_blit_indexed_sprite 當第 1 個參數），0x2677B 讀 [表+索引×4+0x8]、0x26785 讀資料塊 +0x6。唯一的呼叫者 fd2_tick_summon_spell_animation_state 在 0x26601、0x2666E `PUSH EBP` 推入自己的第 2 個參數（0x26539 `MOV EBP,dword ptr [ESP+0x1c]`）；這個函式只經 0x523B9 的處理表被呼叫（對它的引用只有 0x523C1 的資料引用），fd2_play_spell_cast_sequence 呼叫處理表時第 2 個參數都是框架 [ESP+0x114]（例如 0x2AC17 `PUSH dword ptr [ESP+0x120]`，三次 `PUSH` 之後），它是 0x2AAD3-0x2AAE8 從 FDOTHER.DAT（0x51A4D）載入的法術效果精靈表。
- **FIGANI 專屬欄位**（全部讀取指令持有的都是 FIGANI.DAT 資源）：`anim_sheet.lead_in_scene`（+0x01）、`first_part_frame_count`（+0x02）、`sfx_bank_id`（+0x04）、`anim_frame.kind`（+0x04）、`sfx_index`（+0x05）、`flags`（+0x07）。讀取指令在 fd2_play_figani_char_intro_animation、fd2_play_full_combat_cinematic、fd2_execute_combat_hit_cinematic、fd2_execute_special_attack_skill、fd2_play_figani_animation_loop、fd2_load_figani_sfx_bank、fd2_play_final_chapter_30_ending，各處持有的緩衝區都追到 0x52388（FIGANI.DAT）的載入，位址見兩張欄位表與「個別決定」。FDOTHER.DAT 的精靈表在這些位移放什麼，沒有 asm 證據（沒有指令讀）；兩種檔案的資源是同一種檔案格式是由共用欄位的位移一致得出的推論。
- **查證範圍**：fd2_blit_indexed_sprite 的 30 個呼叫者中，本單位逐行讀過 asm 的是上面點名的函式加上 fd2_step_figani_pose_animation、fd2_cycle_sprite_anim_with_bg_frames、fd2_play_class_promotion_cinematic、fd2_play_spell_cast_sequence、fd2_animate_spell_hit_cinematic、fd2_tick_summon_spell_animation_state、fd2_tick_sprite_animation_step、fd2_execute_summon_spell_cast。其餘呼叫者（fd2_animate_bg_scroll_right_transition、fd2_animate_bg_scroll_left_transition、fd2_chapter_event_handler_3d__ch26_ward_recruit、fd2_play_chapter_21_hidden_stage_unlock_cinematic、fd2_play_char_intro_slide_in_anim、fd2_play_game_ending_cinematic、fd2_play_game_over_sequence、fd2_render_summon_aura_sprite_ring、fd2_tick_summon_anim_variant_a～e、fd2_tick_summon_spell_main／minor_animation_state、fd2_tick_summon_spell_setup_pre_animation_8slot）只查了第 1 階段紀錄：它們沒有直接讀精靈表檔頭或資料塊的記憶體存取紀錄，精靈表只原樣交給 fd2_blit_indexed_sprite。
- **型別與名稱**：同一塊位元組版面只訂一組型別。若另訂 FIGANI 專屬的 struct，每張 FIGANI 姿勢表交給 fd2_blit_indexed_sprite、fd2_cycle_sprite_anim_with_bg_frames 時都要轉型，而且共用欄位會有兩套名稱；所以 struct 與共用欄位用不帶 FIGANI 的名稱（`anim_sheet`、`anim_frame`、`frame_count`、`frame_offsets`、`hold_count`），FIGANI 專屬欄位留在同一個 struct，註解寫明只有 FIGANI.DAT 資源的讀取者使用。`enum anim_frame_kind`、`enum anim_frame_flag` 依欄位命名，取值的意義來自 FIGANI 讀取者。資源編號的 `enum figani_sheet_slot` 是 FIGANI.DAT 專屬，名稱保留 FIGANI。

### enum anim_frame_kind

| 常數 | 值 | 意義 |
| --- | --- | --- |
| `ANIM_FRAME_KIND_PLAIN` | 0 | 一般姿勢 |
| `ANIM_FRAME_KIND_IMPACT` | 1 | 觸發效果的姿勢：戰鬥特寫中，本輪命中數達到總數時（0x29886-0x29897）的兩段調色盤閃光（0x2989D-0x299BE：寫 VGA DAC 埠 0x3C8、0x3C9 後延遲，兩段各由 [ESP+0x20]、[ESP+0x1c] 兩個旗標開關；沒有震動，震動屬於「非 0」的姿勢，見 `kind` 欄位）；必殺技的扣 HP 與剪影閃爍（0x27CFD-0x27D6A）；法術演出的扣 MP（0x2B740-0x2B74E 呼叫 0x1CA89）與閃光 |

asm 對 `kind` 有「非 0」與「等於 1」兩種判斷（0x2941C `TEST`、0x2971C `CMP ..,0x0` 對 0x29886、0x27CFD、0x2B740 `CMP EAX,0x1`），所以 1 以外的非 0 值在程式上有不同的結果（算命中、啟動震動，但不觸發閃光等效果）；檔案內容：FIGANI.DAT 全部 2118 個姿勢的 `kind` 只有 0 與 1，沒有這種值（見「FIGANI.DAT 的檔案內容」）。

### enum anim_frame_flag

| 常數 | 值 | 意義 |
| --- | --- | --- |
| `ANIM_FRAME_FLAG_LAYER_ORDER` | 0x01 | 攻擊方與防守方兩張精靈的繪製先後。攻擊方 `team` 為 0 時：位元為 0 先畫攻擊方（0x297D5 `JNZ` 跳過）、位元為 1 在防守方之後畫攻擊方（0x29839 `JZ` 跳過）；攻擊方 `team` 非 0 時相反（0x29AA9 `JZ`、0x29B0D `JNZ`） |

### FIGANI.DAT 的檔案內容

本節是檔案內容的統計，不是 asm 結論；用來核對欄位說明，並回答知識庫「+0x02 通常等於 +0x00」的觀察。做法：依 resource_info/overview.md 的 LLLLLL 資源檔格式讀 fd2_game_files/FIGANI.DAT 的索引（408 筆資源，136 個形態），逐筆列出檔頭與每個姿勢資料塊的 +0x04、+0x07、+0x08。

- 空資源：144 筆（待機 11、攻擊 14、施法 119），內容都是 3 byte `00 00 0A`；開頭 16 bit 是 0，與 0x2AA45 的空資源判斷相符。非空資源 264 筆（待機 125、攻擊 122、施法 17）。
- `lead_in_scene`（+0x01）：只有 0 與 1。等於 1 的有 15 筆：攻擊姿勢表 12 筆（資源 25、40、70、121、136、175、190、217、262、265、268、343）、施法姿勢表 3 筆（資源 56、98、104）；施法姿勢表的 +0x01 沒有任何指令讀。
- `first_part_frame_count`（+0x02）與 `frame_count`（+0x00）的關係：
  - `lead_in_scene` 為 0 而兩者相等：246 筆（待機 125 筆全部、攻擊 108 筆、施法 13 筆）。這些資源整張表都是第一段，沒有第二段。
  - `lead_in_scene` 為 1 的 15 筆全部是 +0x02 小於 +0x00（例如資源 25：19 個姿勢、第一段 14 個）。
  - `lead_in_scene` 為 0 而兩者不相等：3 筆。資源 59（形態 19 的施法姿勢表：19 個姿勢、+0x02 是 7）、資源 292（形態 97 的攻擊姿勢表：8 個姿勢、+0x02 是 4）、資源 355（形態 118 的攻擊姿勢表：10 個姿勢、+0x02 是 18，大於 `frame_count`）。攻擊姿勢表在 `lead_in_scene` 為 0 時，戰鬥特寫不讀 +0x02（0x29516）；資源 355 若交給以 +0x02 為上界的迴圈（0x2B6E6、0x2C777）會讀到位移表之外，程式沒有檢查，這個形態實際上會不會走到那些路徑沒有查證。
- `kind` 等於 1 的姿勢落在哪一段：`lead_in_scene` 為 0 的攻擊姿勢表，第一段 155 個、第二段 1 個（資源 292）；`lead_in_scene` 為 1 的攻擊姿勢表，第一段 0 個、第二段 26 個；施法姿勢表，第一段 17 個、第二段 11 個（`lead_in_scene` 為 1 的 3 筆各是第一段 1 個、第二段 1 個；資源 59 是第一段 1 個、第二段 8 個）；待機姿勢表沒有。也就是第一段內含 `kind` 等於 1 的姿勢是常態，只有 `lead_in_scene` 為 1 的攻擊姿勢表的第一段才完全沒有這種姿勢。
- `anim_frame.kind`（+0x04）：2118 個姿勢只有 0 與 1。`anim_frame.flags`（+0x07）：只有 0 與 1（1 的有攻擊姿勢表 94 個、施法姿勢表 29 個）。`anim_frame.reserved_08`（+0x08）：全部是 0。
- `sfx_bank_id`（+0x04）：只有 0～6。待機姿勢表全部是 0；攻擊姿勢表全部是 1～6；施法姿勢表 0 的有 9 筆，其餘是 1、2、3、6。與 6 項的對照表（0x2BCB1-0x2BCC7）相符。
- `reserved_03`（+0x03）：263 筆是 0，資源 13（形態 4 的攻擊姿勢表）是 3；`reserved_05`（+0x05～+0x07）：全部是 0。沒有指令讀這些 byte，資源 13 的 3 有沒有意義沒有證據。

## 型別、長度、邊界與依據

- `anim_sheet`：`#pragma pack(1)`，位移 0、1、2、3、4、5、8，`ASSERT_SIZE` 12（含 `frame_offsets[1]`）。`frame_count`、`lead_in_scene`、`first_part_frame_count`、`sfx_bank_id` 全部以 `MOVZX` 或 byte `CMP` 讀取，沒有有號擴展，宣告成 `uint8`。
- `anim_frame`：`#pragma pack(1)`，位移 0、2、4、5、6、7、8，`ASSERT_SIZE` 9（RLE 圖像從 +0x09 開始：0x2938F `ADD EAX,0x9`）。`draw_x`、`draw_y` 以 `MOVZX r32,word ptr` 讀取，宣告成 `uint16`；其餘以 `MOVZX r32,byte ptr`、byte `CMP`、byte `TEST` 讀取，宣告成 `uint8`。
- 與 `frame_count` 比較的迴圈都是有號跳躍（0x2940F `JGE`、0x2970E `JGE`、0x28965 `JGE`、0x27CBD `JLE`、0x2BA17 `JL`），但被比較的值來自 `MOVZX`（0～255），欄位本身無號；跳躍的號性是使用處運算式的事，套用時不改運算式。
- 邊界：`sfx_bank_id` 的對照表只有 6 項（0x2BCB6-0x2BCB7 複製 6 byte），程式不檢查上限（0x2BCC3-0x2BCC7）；檔案中的值只有 0～6。`frame_offsets` 的索引也沒有檢查。
- 列舉常數都沒有宣告成列舉型別的儲存：資源編號是 32 bit 的運算結果（傳給 fd2_load_dat_resource 的第 3 個參數），`kind` 與 `flags` 是 `uint8` 欄位，在宣告的同一行註明 `/* enum anim_frame_kind */`、`/* enum anim_frame_flag */`（獨立的一個註解，位移與說明寫在另一個註解）。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

- 309：成立。fd2_play_figani_animation_loop 的第 3 個參數在 [ESP+0x3C]（0x2B663-0x2B667 四次 `PUSH` 加 `SUB ESP,0x20`），0x2B6E2-0x2B6EE 讀它的 +0x2（`MOVZX EAX,byte ptr [EAX+0x2]`）當施法者姿勢迴圈的上界；第 4 個參數在 EDI（0x2B66E），0x2B907 讀它的 +0x0（`MOVZX EDX,byte ptr [EDI]`）當第 4 個參數那張姿勢表循環播放的折返點（第 4 個參數：必殺技 0x27AFE 與法術演出 0x2AB30 傳入第一個目標的待機姿勢表，召喚法術 0x2817F-0x28180 傳入施法者的攻擊姿勢表）。兩個是不同的欄位：+0x2 是第一段的姿勢數 `anim_sheet.first_part_frame_count`（檔案中多數資源等於姿勢總數，見「FIGANI.DAT 的檔案內容」），+0x0 是姿勢總數 `anim_sheet.frame_count`，都是 uint8（第 1 階段寫的「uint16 的低 byte」不成立，高 byte 是各自獨立的欄位或沒有被讀）。
- 362：成立。fd2_execute_special_attack_skill 載入的兩筆是形態×3（0x279E1-0x279FD，待機姿勢表 `FIGANI_SHEET_IDLE`）與形態×3+2（0x27A04-0x27A1C，施法姿勢表 `FIGANI_SHEET_CAST`）。施法姿勢表的第一段（姿勢 0～`first_part_frame_count`−1）由 fd2_play_figani_animation_loop 播放（0x27B11 呼叫），第二段由本函式後段播放：0x27C98 讀 +0x2 當起始索引、0x27CB3-0x27CBD 以 +0x0 當上界。三筆資源的意義統一成 `enum figani_sheet_slot`；src/ 註解的「intro 與 per-hit 動畫資料」改寫交第 36 張（見「交出的事項」）。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「決定」退回的一組（位置 `m:f:runtime_char.form_id`，值 0x2，1 筆，位址 0x27A04）：讀過 asm，是資源編號的組內位置 2，寫成 `FIGANI_SHEET_CAST`，見「決定」。其他已提交的設計紀錄的「交出的事項」沒有點名本單位或這個位址的項目。

## 重大翻案

- 知識庫 resource_info/figani.md 把資源檔頭的 +0 與 +2 寫成兩個 16 bit 的「姿勢數」；程式其實把 +0、+1、+2 當三個各 1 byte 的欄位：姿勢總數、「戰鬥特寫要不要把第一段當獨立一幕先播」的旗標、第一段的姿勢數（0x29409、0x29510、0x295C3、0x2B6E6、0x27C98）。第三個數字在大多數資源等於姿勢總數（實際檔案 264 筆非空資源中 246 筆），表示整張表都由「以它為上界」的迴圈播完；只有少數資源（旗標為 1 的 15 筆與另外 2 筆）比姿勢總數小、後面還有第二段，另有 1 筆比姿勢總數大。「等於姿勢總數」是檔案內容，欄位怎麼用是 asm 結論。
- 同一份文件說每個角色的第 3 筆資源「多半是空的佔位」而沒說用途；它是施法與必殺技的姿勢表，空的時候法術演出會改用第 2 筆（攻擊姿勢表）代替（0x2A9FD-0x2AA5C），必殺技則不檢查（0x27A04-0x27A24）。
- 同一份文件的呼叫者表有三處不對：必殺技載入的是第 0 筆與第 2 筆（不是第 0、1 筆，0x27A04）；召喚法術載入的是第 0 筆與第 1 筆（0x280EB、0x28103）；轉職演出載入的是兩個形態各自的第 0 筆（0x2A37C-0x2A3A8），不是「法術編號×3」。
- 姿勢資料塊開頭的兩個 16 bit 數字，知識庫與 src/gfx/blitspr.c 的註解寫成圖像的寬與高；它們其實是圖像畫到畫面時的 x、y 位移，真正的寬高在後面的 RLE 圖像裡（0x2937A-0x29393、0x4E643-0x4E667）。
- src/anim/anicine.c 中 fd2_animate_spell_hit_cinematic 的註解把第 3 個參數說成法術動畫的精靈表；它其實是施法者的施法姿勢表，函式每個畫格畫它的最後一張（0x2B044、0x2BA4C-0x2BAB3）。
- src/spell/spellcin.c 中 fd2_execute_special_attack_skill 的註解把載入的兩筆資源說成「開場動畫與每次命中的動畫」；實際是施法者的待機姿勢表與施法姿勢表，後者的第一段交給 fd2_play_figani_animation_loop、第二段在函式後段播放（0x279E1-0x27A1C、0x27C98-0x27CBD）。

## 交出的事項

- **第 36 張（逐函式改寫）**：下列函式以「位址加位移再轉型」讀 FIGANI 檔頭與姿勢資料塊，改寫時改成 `anim_sheet`、`anim_frame` 的欄位存取，持有這些緩衝區的參數與區域變數改成對應的指標型別：fd2_play_figani_char_intro_animation（0x28952-0x28977）、fd2_play_full_combat_cinematic（0x28CB0）、fd2_execute_combat_hit_cinematic（0x29409-0x29B66）、fd2_execute_special_attack_skill（0x27C98-0x27D82）、fd2_play_spell_cast_sequence（0x2AA45、0x2AC02）、fd2_play_figani_animation_loop（0x2B6E6-0x2B922）、fd2_step_figani_pose_animation（0x2B9E4-0x2BA12）、fd2_load_figani_sfx_bank（0x2BCBD、0x2BCC3）、fd2_play_final_chapter_30_ending（0x2C70A-0x2C777）、fd2_cycle_sprite_anim_with_bg_frames（0x2A68E、0x2A692、0x2A6A2；第 1 個參數是待機姿勢表）、fd2_animate_spell_hit_cinematic（0x2BA4C；第 3 個參數是施法姿勢表）。FDOTHER.DAT 精靈表的讀取者同樣改成這兩個 struct：fd2_blit_indexed_sprite（0x29375-0x2938F）、fd2_tick_sprite_animation_step（0x2677B、0x26785）、fd2_execute_summon_spell_cast（0x282D0、0x283A5）。每筆存取對應的欄位見本紀錄的「紀錄對應」。
- **第 36 張（逐函式改寫）**：名稱與註解與 asm 不符的地方，改寫時一併處理：src/anim/anicine.c fd2_play_full_combat_cinematic 的區域變數 `split_screen_flag`（存的是 `anim_sheet.lead_in_scene`，0x28CB0-0x28CB4）、`def_silhouette`／`att_silhouette`（待機姿勢表，0x28C5B-0x28C95）；src/anim/anispell.c fd2_play_spell_cast_sequence 的 `caster_figani_a`／`caster_figani_b` 與 src/spell/spellcin.c 的 `pCaster_figani_a`／`pCaster_figani_b`（待機與施法姿勢表）、`portrait_x3`、`figani_idx_x3`；src/anim/anispell.c fd2_play_class_promotion_cinematic 的參數 `target_class_id`（乘 3 後當 FIGANI.DAT 資源編號，是形態編號，0x2A396-0x2A3A8）；src/spell/spellcin.c fd2_execute_special_attack_skill 標頭註解中 FIGANI 兩筆資源的說明（0x279E1-0x27A1C）；src/anim/anicine.c fd2_play_figani_animation_loop 標頭註解只提 +2 的地方補上 +0（0x2B6E6、0x2B907），參數 `target_figani` 的說明補上「召喚法術傳入的是施法者的攻擊姿勢表，與 `caster_figani` 是同一張」（0x2817F-0x28180；另兩個呼叫處 0x27AFE、0x2AB30 傳入第一個目標的待機姿勢表）。
- **第 36 張（逐函式改寫）**：src/gfx/blitspr.c fd2_blit_indexed_sprite 標頭註解的「ushort[0] = width、ushort[1] = height」改成繪製位置的 x、y 位移（0x2937A-0x2938E、0x4E656-0x4E667）。
- src/anim/anicine.c fd2_animate_spell_hit_cinematic 的參數：第 3 個參數 `anim_sheet *cast_pose_sheet` 是施法者的施法姿勢表（0x2B044），函式畫它的最後一格（畫格總數減 1，0x2BA4C）；第 4 個參數 `anim_sheet *target_idle_sheet` 是目前目標的待機姿勢表（0x2B040 `PUSH dword ptr [ESP+EAX*4+0x10]`，四次 `PUSH` 後即目標姿勢表陣列的第「目前目標」項）；第 7 個參數 `anim_sheet *next_target_idle_sheet` 是下一個目標的待機姿勢表（0x2B034 `PUSH dword ptr [ESP+EAX*4+0x8]`，一次 `PUSH` 後即第「目前目標 +1」項）；第 2 個參數 `spell_effect_sheet` 是 FDOTHER.DAT 的法術效果精靈表（0x2B04B）。
- **一般精靈表版面的紀錄已由本單位認領，下列單位不要為同一個版面另訂名稱**（型別一律用 `anim_sheet`、`anim_frame`，見「個別決定」）：
  - **rest_gfx_blitspr**：fd2_blit_indexed_sprite 的 M:00029375:R（0x29375，`anim_sheet.frame_offsets`）、M:0002937a:R（0x2937A，`anim_frame.draw_x`）、M:0002937d:R（0x2937D，`anim_frame.draw_y`）、I:0002938f:1（0x2938F，`sizeof(anim_frame)`）。第 1 個參數（S:0002936d:R、S:00029371:R）是 `anim_sheet` 的位址。
  - **rest_spell_spellcin**：fd2_execute_summon_spell_cast 的 M:000282d0:R（0x282D0）、M:000283a5:R（0x283A5），都是 FDOTHER.DAT 召喚精靈表的 `anim_sheet.frame_count`。
  - **rest_anim_anisummn**：fd2_tick_sprite_animation_step 的 M:0002677b:R（0x2677B，`anim_sheet.frame_offsets`）、M:00026785:R（0x26785，`anim_frame.hold_count`）。第 5 個參數與 fd2_tick_summon_spell_animation_state 的第 2 個參數（S:00026539:R）是 `anim_sheet` 的位址（FDOTHER.DAT 的法術效果精靈表）。
  - **rest_anim_anispell**：fd2_cycle_sprite_anim_with_bg_frames 的 M:0002a68e:R（0x2A68E，`anim_sheet.frame_offsets`）、M:0002a692:R（0x2A692，`anim_frame.hold_count`）、M:0002a6a2:R（0x2A6A2，`anim_sheet.frame_count`）。第 1 個參數（S:0002a5e1:R）是 FIGANI 的待機姿勢表（`FIGANI_SHEET_IDLE`），依據是兩個呼叫處 0x2A494、0x2A546。
  - **rest_anim_anicine**：fd2_animate_spell_hit_cinematic 的 M:0002ba4c:R（0x2BA4C，`anim_sheet.frame_count`）。
- **持有 fd2_blit_indexed_sprite 其餘呼叫者紀錄的單位**（rest_anim_anicine、rest_anim_aniend、rest_anim_anispell、rest_anim_anisummn、rest_spell_spellcin、rest_gfx_rndscene、param_fd2_blit_indexed_sprite 等）：交給 fd2_blit_indexed_sprite（0x2935B）第 1 個參數的緩衝區都是 `anim_sheet`；之後若發現某個函式直接讀它的檔頭或資料塊，沿用本紀錄的欄位名稱，欄位表沒有涵蓋的位移以詞彙補充請求提出。
- **知識庫翻新（resource_info/figani.md）**：依「重大翻案」前三項與 `anim_sheet`、`anim_frame` 的欄位表改寫「idx 公式」「Frame format」「Caller 分布」三節；資源檔頭 +0x04 是 1 byte 的音效庫編號（0x2BCBD-0x2BCC7），姿勢資料塊補上 +0x07 的繪製先後位元（0x297D5）。
- **consts_spell_id**（法術編號的常數）：fd2_play_figani_animation_loop 中 0x2B70A `CMP ESI,0x18`、0x2B70F `CMP ESI,0x1b`、0x2B714 `CMP ESI,0x1f` 的 ESI 是第 2 個參數（法術編號，0x2B66A 讀入），這三個值是法術編號的比較，不是 FIGANI 的常數，本單位沒有認領。其中 0x2B70A（I:0002b70a:1，值 0x18）已由 rebuild_info/records/data/base_work_area_geometry.md 的「決定」（位置 param:fd2_play_figani_animation_loop#1）退回給法術編號單位，不重複分派；這裡交出的是 0x2B70F 與 0x2B714 兩處。

## 套用

只新增宣告、把字面值換成常數名，FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準；已移動時以「函式名加原文」定位，只換本紀錄指明的字面值。任何一項使 FD2.EXE 改變時，依該項寫的替代寫法處理；沒有替代寫法或替代後仍改變，就還原那一項並回報，不自行改寫。

### 1. src/include/anim.h

在 `/* Types, constants, globals and prototypes of the src/anim/ subsystem. */` 那一行之後、`/* ---- globals ---- */` 那一行之前插入（前後各空一行）：

```c
/* FIGANI.DAT resource index = runtime_char.form_id * FIGANI_SHEETS_PER_FORM
 * + slot. Each resource is one anim_sheet whose frames are the poses. */
enum figani_sheet_slot {
    FIGANI_SHEET_IDLE      = 0, /* idle poses: defender, spell target, promotion show, intro slide-in; played as a loop */
    FIGANI_SHEET_ATTACK    = 1, /* attack poses: combat close-up, intro show, summon caster; fallback when the cast sheet is empty */
    FIGANI_SHEET_CAST      = 2, /* cast poses: spell cast and special attack; may be an empty resource (first word 0) */
    FIGANI_SHEETS_PER_FORM = 3  /* resources per form */
};

/* Values of anim_frame.kind (FIGANI.DAT sheets). Any non-zero kind counts as
 * a hit pose. */
enum anim_frame_kind {
    ANIM_FRAME_KIND_PLAIN  = 0,
    ANIM_FRAME_KIND_IMPACT = 1  /* the pose that triggers the effect: hit flash, HP tick, caster MP cost; the game file holds only 0 and 1 */
};

/* Bits of anim_frame.flags (FIGANI.DAT sheets). */
enum anim_frame_flag {
    ANIM_FRAME_FLAG_LAYER_ORDER = 0x01 /* draw order of attacker vs defender in the combat close-up; attacker team 0: set = attacker drawn after the defender, clear = before; reversed for any other attacker team */
};

#pragma pack(1)

/* Header of an animated sprite sheet, the format fd2_blit_indexed_sprite
 * draws from: every FIGANI.DAT resource (a pose sheet) and the FDOTHER.DAT
 * sheets of summons and spell effects. frame_offsets has frame_count entries.
 * The fields marked "FIGANI.DAT only" are read only by code that holds a
 * FIGANI.DAT resource. There, frames 0 .. first_part_frame_count-1 are the
 * first part and the rest up to frame_count-1 the second part. In the game
 * file most sheets have first_part_frame_count == frame_count (no second
 * part); almost only sheets with lead_in_scene == 1 have a second part. */
typedef struct {
    uint8  frame_count;            /* +0  number of frames */
    uint8  lead_in_scene;          /* +1  FIGANI.DAT only: non-zero = the combat close-up plays the first part as a separate lead-in scene before the rest; when zero it plays frames 0 .. frame_count-1 in one loop and ignores first_part_frame_count */
    uint8  first_part_frame_count; /* +2  FIGANI.DAT only: number of frames in the first part: bound of the caster pose loop of fd2_play_figani_animation_loop, start index of the second part */
    uint8  reserved_03;            /* +3  never accessed */
    uint8  sfx_bank_id;            /* +4  FIGANI.DAT only: 1-based SFX bank id (0 = none), see fd2_load_figani_sfx_bank */
    uint8  reserved_05[3];         /* +5  never accessed */
    int32  frame_offsets[1];       /* +8  byte offset from the sheet start to each anim_frame; frame_count entries */
} anim_sheet;

ASSERT_OFFSET(anim_sheet, frame_count,            0);
ASSERT_OFFSET(anim_sheet, lead_in_scene,          1);
ASSERT_OFFSET(anim_sheet, first_part_frame_count, 2);
ASSERT_OFFSET(anim_sheet, reserved_03,            3);
ASSERT_OFFSET(anim_sheet, sfx_bank_id,            4);
ASSERT_OFFSET(anim_sheet, reserved_05,            5);
ASSERT_OFFSET(anim_sheet, frame_offsets,          8);
ASSERT_SIZE(anim_sheet, 12);

/* Header of one frame block of an anim_sheet; the RLE image
 * (fd2_rle_blit_sprite format) follows at +9. */
typedef struct {
    uint16 draw_x;      /* +0  x offset of the image inside the destination, in bytes */
    uint16 draw_y;      /* +2  y offset of the image inside the destination, in rows */
    uint8  kind;        /* +4  FIGANI.DAT only */ /* enum anim_frame_kind */
    uint8  sfx_index;   /* +5  FIGANI.DAT only: index of the SFX to start with this frame (0 = none) */
    uint8  hold_count;  /* +6  how long the frame stays: BIOS ticks, or one-tick redraw passes */
    uint8  flags;       /* +7  FIGANI.DAT only */ /* enum anim_frame_flag */
    uint8  reserved_08; /* +8  never accessed */
} anim_frame;

ASSERT_OFFSET(anim_frame, draw_x,      0);
ASSERT_OFFSET(anim_frame, draw_y,      2);
ASSERT_OFFSET(anim_frame, kind,        4);
ASSERT_OFFSET(anim_frame, sfx_index,   5);
ASSERT_OFFSET(anim_frame, hold_count,  6);
ASSERT_OFFSET(anim_frame, flags,       7);
ASSERT_OFFSET(anim_frame, reserved_08, 8);
ASSERT_SIZE(anim_frame, 9);

#pragma pack()
```

### 2. src/anim/anicine.c

- fd2_play_figani_char_intro_animation 第 241 行：`(uint32)portrait_id * 3);` → `(uint32)portrait_id * FIGANI_SHEETS_PER_FORM);`
- 同函式第 244 行：`(uint32)portrait_id * 3 + 1);` → `(uint32)portrait_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);`
- fd2_play_full_combat_cinematic 第 450 行：`defender_portrait * 3);` → `defender_portrait * FIGANI_SHEETS_PER_FORM);`
- 同函式第 453 行：`attacker_portrait * 3);` → `attacker_portrait * FIGANI_SHEETS_PER_FORM);`
- 同函式第 456 行：`attacker_portrait * 3 + 1);` → `attacker_portrait * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);`
- 同函式第 471 行：`defender_portrait * 3 + 1);` → `defender_portrait * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);`
- fd2_execute_combat_hit_cinematic 第 938、963 行：`if ((*(uint8 *)(frame_entry + 7) & 1) == 0) {` → `if ((*(uint8 *)(frame_entry + 7) & ANIM_FRAME_FLAG_LAYER_ORDER) == 0) {`
- 同函式第 947、953 行：`if ((*(uint8 *)(frame_entry + 7) & 1) != 0) {` → `if ((*(uint8 *)(frame_entry + 7) & ANIM_FRAME_FLAG_LAYER_ORDER) != 0) {`
- 同函式第 971 行：`if ((*(int8 *)(frame_entry + 4) == 1)` → `if ((*(int8 *)(frame_entry + 4) == ANIM_FRAME_KIND_IMPACT)`。FD2.EXE 改變時改寫成 `== (int)ANIM_FRAME_KIND_IMPACT`。
- fd2_play_figani_animation_loop 第 1135 行：`if (*(int8 *)(pose_entry + 4) == 1) {` → `if (*(int8 *)(pose_entry + 4) == ANIM_FRAME_KIND_IMPACT) {`。FD2.EXE 改變時改寫成 `== (int)ANIM_FRAME_KIND_IMPACT`。
- 不改：第 1025 行的 `*(int8 *)(attacker_figani + 1) == 1`（`lead_in_scene` 的比較值保留字面）、第 803 行的 `!= 0`、其餘位址加位移的存取（交第 36 張）。

### 3. src/anim/aniend.c，fd2_play_final_chapter_30_ending

- 第 835 行：`figani_idx = (uint32)portrait_id * 3;` → `figani_idx = (uint32)portrait_id * FIGANI_SHEETS_PER_FORM;`
- 第 839 行：`(uint32)pose_data, figani_idx + 1);` → `(uint32)pose_data, figani_idx + FIGANI_SHEET_ATTACK);`

### 4. src/anim/anispell.c

- fd2_play_class_promotion_cinematic 第 306 行：行尾的 `.form_id * 3);` → `.form_id * FIGANI_SHEETS_PER_FORM);`
- 同函式第 309 行：`target_class_id * 3);` → `target_class_id * FIGANI_SHEETS_PER_FORM);`
- fd2_play_spell_cast_sequence 第 601 行：行尾的 `.form_id * 3;` → `.form_id * FIGANI_SHEETS_PER_FORM;`
- 同函式第 605 行：`caster_anim_base + 2);` → `caster_anim_base + FIGANI_SHEET_CAST);`
- 同函式第 615 行：`caster_figani_b, caster_anim_base + 1);` → `caster_figani_b, caster_anim_base + FIGANI_SHEET_ATTACK);`
- 同函式第 623 行：行尾的 `.form_id * 3);` → `.form_id * FIGANI_SHEETS_PER_FORM);`
- 不改：第 612 行的 `*(int16 *)caster_figani_b == 0`（交第 36 張）。

### 5. src/spell/spellcin.c

- fd2_execute_special_attack_skill 第 1156 行：`portrait_x3 = (uint32)caster_char->form_id * 3;` → `portrait_x3 = (uint32)caster_char->form_id * FIGANI_SHEETS_PER_FORM;`
- 同函式第 1162 行：`pCaster_figani_b, portrait_x3 + 2);` → `pCaster_figani_b, portrait_x3 + FIGANI_SHEET_CAST);`
- 同函式第 1173 行：`.form_id * 3);` → `.form_id * FIGANI_SHEETS_PER_FORM);`
- 同函式第 1222 行：`if (*(int8 *)(frame_entry + 4) == 1) {` → `if (*(int8 *)(frame_entry + 4) == ANIM_FRAME_KIND_IMPACT) {`。FD2.EXE 改變時改寫成 `== (int)ANIM_FRAME_KIND_IMPACT`。
- fd2_execute_summon_spell_cast 第 1418 行：`figani_idx_x3 = (uint32)caster_char->form_id * 3;` → `figani_idx_x3 = (uint32)caster_char->form_id * FIGANI_SHEETS_PER_FORM;`
- 同函式第 1424 行：`figani_idx_x3 + 1);` → `figani_idx_x3 + FIGANI_SHEET_ATTACK);`

### 6. src/gfx/blitspr.c，fd2_blit_indexed_sprite

- 第 1920 行：`fd2_rle_blit_sprite(sprite_data + 9, (int32)*(uint16 *)sprite_data,` → `fd2_rle_blit_sprite(sprite_data + sizeof(anim_frame), (int32)*(uint16 *)sprite_data,`。FD2.EXE 改變時改寫成 `sprite_data + (uint32)sizeof(anim_frame)`。
- 不改：同函式其餘位址加位移的存取與標頭註解（交第 36 張）。

### 7. 其他

- 上述 `.c`（含 src/gfx/blitspr.c）都 include `fd2.h`，由它帶入 `anim.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的三個 enum（`figani_sheet_slot`、`anim_frame_kind`、`anim_frame_flag`）與兩個 struct（`anim_sheet`、`anim_frame`），都在 `/fd2/anim`，由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改（把函式參數與區域變數改成 `anim_sheet *`、`anim_frame *` 屬於逐函式改寫，已交第 36 張）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.form_id | 0x2 | 1 | FIGANI_SHEET_CAST | 000279e1-00027a1c, 00027c98-00027cbd | 資源編號的組內位置 2：必殺技施法者的施法姿勢表（形態×3+2） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:0002a9fd:1 | FIGANI_SHEET_CAST | 資源編號的組內位置 2：法術演出施法者的施法姿勢表（0x2A9FD `LEA EAX,[EDI+0x2]`，EDI 是形態×3） |
| M:00028cb0:R | anim_sheet.lead_in_scene | 攻擊姿勢表（0x28C99-0x28CAC 載入）+0x1，存到區域變數 |
| M:00028952:R | anim_frame.hold_count | 當 fd2_wait_n_bios_ticks 的 tick 數（0x28952-0x28957） |
| M:00028960:R | anim_sheet.frame_count | ESI 是攻擊姿勢表（0x2886D-0x2887E）；迴圈上界 |
| M:00028969:R | anim_sheet.frame_offsets | 第 EDI 項，0x2896D 加上表起點得姿勢資料塊 |
| M:0002896f:R | anim_frame.sfx_index | 與 0 比較 |
| M:00028977:R | anim_frame.sfx_index | 當 fd2_play_sfx_with_handle 的索引 |
| M:00029409:R | anim_sheet.frame_count | EBP 是第 3 個參數（0x293B1）；計數命中姿勢的迴圈上界 |
| M:00029413:R | anim_sheet.frame_offsets | 第 EDI 項 |
| M:00029417:R | anim_frame.kind | 非 0 時命中姿勢數加 1（0x2941C-0x29420） |
| M:00029510:R | anim_sheet.lead_in_scene | 為 0 時跳過第一段的兩個迴圈、直接進主迴圈（0x29516） |
| M:000295b5:R | anim_frame.hold_count | 第一段：fd2_wait_n_bios_ticks 的 tick 數 |
| M:000295c3:R | anim_sheet.first_part_frame_count | 第一段迴圈的上界（攻擊方 team 非 0 的路徑：0x29532-0x2953C 讀攻擊方 runtime_char 的 team，`JNZ 0x295c3`；迴圈結束後 0x2961A 呼叫 0x29C90；只在 `lead_in_scene` 非 0 時執行） |
| M:000295cd:R | anim_sheet.frame_offsets | 第 EDI 項 |
| M:000295d3:R | anim_frame.sfx_index | 與 0 比較 |
| M:000295df:R | anim_frame.sfx_index | 音效索引 |
| M:00029691:R | anim_frame.hold_count | 第一段：fd2_wait_n_bios_ticks 的 tick 數 |
| M:0002969f:R | anim_sheet.first_part_frame_count | 第一段迴圈的上界（攻擊方 team 為 0 的路徑：0x2953C 不跳，0x29542 `JMP 0x2969f`；迴圈結束後 0x296FD 呼叫 0x29DED；只在 `lead_in_scene` 非 0 時執行） |
| M:000296a9:R | anim_sheet.frame_offsets | 第 EDI 項 |
| M:000296af:R | anim_frame.sfx_index | 與 0 比較 |
| M:000296bb:R | anim_frame.sfx_index | 音效索引 |
| M:00029708:R | anim_sheet.frame_count | 主迴圈的上界 |
| M:00029716:R | anim_sheet.frame_offsets | 第 EDI 項 |
| M:0002971c:R | anim_frame.kind | 與 0 比較：非 0 是命中姿勢 |
| M:00029791:R | anim_frame.sfx_index | 與 0 比較 |
| M:00029799:R | anim_frame.sfx_index | 音效索引 |
| M:000297a0:R | anim_frame.sfx_index | 與 0 比較（未命中的路徑，改播索引 0） |
| M:000297ac:R | anim_frame.sfx_index | 與 0 比較（非命中姿勢的路徑） |
| M:000297b4:R | anim_frame.sfx_index | 音效索引 |
| M:000297d5:R | anim_frame.flags | `TEST byte ptr [EBX+0x7],0x1` |
| I:000297d5:1 | ANIM_FRAME_FLAG_LAYER_ORDER | 繪製先後位元的遮罩 |
| M:00029839:R | anim_frame.flags | `TEST byte ptr [EBX+0x7],0x1` |
| I:00029839:1 | ANIM_FRAME_FLAG_LAYER_ORDER | 繪製先後位元的遮罩 |
| M:00029882:R | anim_frame.kind | 與 1 比較 |
| I:00029886:1 | ANIM_FRAME_KIND_IMPACT | `kind` 的值 1：命中數達到總數時觸發兩段調色盤閃光的姿勢（0x2989D-0x299BE） |
| M:000299da:R | anim_sheet.frame_offsets | 第 4 個參數（防守方待機姿勢表，[ESP+0xAC]）的第（防守方姿勢索引）項 |
| M:000299dd:R | anim_frame.hold_count | 防守方姿勢的重繪次數上界 |
| M:00029a12:R | anim_sheet.frame_count | 防守方姿勢索引到 `frame_count` 時歸 0 |
| M:00029a3c:R | anim_frame.hold_count | 攻擊方姿勢的重繪次數上界 |
| M:00029a52:R | anim_sheet.lead_in_scene | 非 0 時縱向震動位移設為 0 |
| M:00029aa9:R | anim_frame.flags | `TEST byte ptr [EBX+0x7],0x1` |
| I:00029aa9:1 | ANIM_FRAME_FLAG_LAYER_ORDER | 繪製先後位元的遮罩 |
| M:00029b0d:R | anim_frame.flags | `TEST byte ptr [EBX+0x7],0x1` |
| I:00029b0d:1 | ANIM_FRAME_FLAG_LAYER_ORDER | 繪製先後位元的遮罩 |
| M:00029b66:R | anim_sheet.lead_in_scene | 與 1 比較 |
| I:00029b6a:1 | 1 | `lead_in_scene` 的比較值 1，保留字面：asm 對這個欄位只有「非 0」與「等於 1」兩種判斷，沒有其他取值的證據，不建列舉 |
| M:00027c98:R | anim_sheet.first_part_frame_count | 施法姿勢表（[ESP+0xB4]，0x27A1C 存入）+0x2：第二段迴圈的起始索引 |
| M:00027cb3:R | anim_sheet.frame_count | 第二段迴圈的上界 |
| M:00027cdb:R | anim_sheet.frame_offsets | 第 j 項（0x27CC3-0x27CDB） |
| M:00027cde:R | anim_frame.sfx_index | 與 0 比較 |
| M:00027ce6:R | anim_frame.sfx_index | 音效索引 |
| M:00027cf9:R | anim_frame.kind | 與 1 比較 |
| I:00027cfd:1 | ANIM_FRAME_KIND_IMPACT | `kind` 的值 1：觸發扣 HP 的姿勢 |
| M:00027d82:R | anim_frame.hold_count | 重繪次數上界 |
| M:0002aa45:R | anim_sheet.frame_count | 16 bit 讀取（`MOVSX EAX,word ptr [EBX]`），一次涵蓋 `frame_count` 與 `lead_in_scene`，只判斷是否為 0（空資源）；src/ 維持以 `int16` 讀檔頭開頭的寫法 |
| M:0002ac02:R | anim_sheet.frame_count | 施法姿勢表（[ESP+0x100]）的姿勢總數，0x2AC05 減 1 得最後一個姿勢的索引 |
| M:0002b6e6:R | anim_sheet.first_part_frame_count | 第 3 個參數（[ESP+0x3C]）+0x2：施法者姿勢迴圈的上界 |
| M:0002b703:R | anim_sheet.frame_offsets | 第 3 個參數的第（姿勢計數）項 |
| M:0002b71d:R | anim_frame.sfx_index | 與 0 比較 |
| M:0002b725:R | anim_frame.sfx_index | 音效索引 |
| M:0002b73c:R | anim_frame.kind | 與 1 比較 |
| I:0002b740:1 | ANIM_FRAME_KIND_IMPACT | `kind` 的值 1：觸發扣 MP 與閃光的姿勢 |
| M:0002b8e3:R | anim_sheet.frame_offsets | 第 4 個參數（EDI）的第（姿勢索引）項。第 4 個參數：必殺技與法術演出時是第一個目標的待機姿勢表（0x27AFE、0x2AB30），召喚法術時是施法者的攻擊姿勢表（0x2817F-0x28180） |
| M:0002b8e7:R | anim_frame.hold_count | 第 4 個參數那張姿勢表目前姿勢的重繪次數上界 |
| M:0002b907:R | anim_sheet.frame_count | 第 4 個參數那張姿勢表的姿勢索引到 `frame_count` 時歸 0 |
| M:0002b922:R | anim_frame.hold_count | 施法者姿勢的重繪次數上界 |
| M:0002b9e4:R | anim_sheet.frame_offsets | 第 1 個參數（EBX）的第（`data_fd2_graphics_figani_pose_anim_pose_idx`）項 |
| M:0002b9e8:R | anim_frame.hold_count | 姿勢要持續的呼叫次數 |
| M:0002ba12:R | anim_sheet.frame_count | 姿勢計數到 `frame_count` 時歸 0 |
| M:0002bcbd:R | anim_sheet.sfx_bank_id | 與 0 比較 |
| M:0002bcc3:R | anim_sheet.sfx_bank_id | 1 起算的音效庫編號，查 6 byte 對照表 |
| M:0002c70a:R | anim_sheet.frame_offsets | 攻擊姿勢表（[ESP+0x18]，0x2C634-0x2C647 載入）的第 s 項 |
| M:0002c765:R | anim_frame.hold_count | fd2_wait_n_bios_ticks 的 tick 數 |
| M:0002c777:R | anim_sheet.first_part_frame_count | 只播第一段：迴圈上界 |
| M:0002a68e:R | anim_sheet.frame_offsets | fd2_cycle_sprite_anim_with_bg_frames 第 1 個參數（EDI，待機姿勢表：呼叫處 0x2A494、0x2A546）的第（姿勢索引 ESI）項 |
| M:0002a692:R | anim_frame.hold_count | 同一個姿勢要重繪的次數：與停留計數 EBP 相等時換下一個姿勢（0x2A697-0x2A6A0） |
| M:0002a6a2:R | anim_sheet.frame_count | 姿勢索引到 `frame_count` 時 `XOR` 歸 0，循環播放（0x2A6A5-0x2A6AE） |
| M:0002ba4c:R | anim_sheet.frame_count | fd2_animate_spell_hit_cinematic 第 3 個參數（施法姿勢表：呼叫處 0x2B044）的畫格總數，0x2BA55 減 1 得最後一張的索引 |
| M:000282d0:R | anim_sheet.frame_count | EDI 是 FDOTHER.DAT 的召喚精靈表（0x2811A-0x28131）；召喚動畫迴圈的上界 |
| M:000283a5:R | anim_sheet.frame_count | 同一張召喚精靈表；減 2 加（計數 & 1）在最後兩張之間交替（0x283A8-0x283B0） |
| M:0002677b:R | anim_sheet.frame_offsets | fd2_tick_sprite_animation_step 第 5 個參數（FDOTHER.DAT 的法術效果精靈表）的第（畫格索引）項 |
| M:00026785:R | anim_frame.hold_count | 畫格要停留的呼叫次數：與遞增後的計數相等時換下一個畫格（0x26780-0x26790） |
| M:00029375:R | anim_sheet.frame_offsets | fd2_blit_indexed_sprite 第 1 個參數的第（第 2 個參數）項，加上表起點得畫格資料塊 |
| M:0002937a:R | anim_frame.draw_x | 推入成為 fd2_rle_blit_sprite 的第 2 個參數（0x2938E） |
| M:0002937d:R | anim_frame.draw_y | 推入成為 fd2_rle_blit_sprite 的第 3 個參數（0x2938D） |
| I:0002938f:1 | sizeof(anim_frame) | 畫格資料塊檔頭的大小 9：`ADD EAX,0x9` 得 RLE 圖像的位址，當 fd2_rle_blit_sprite 的第 1 個參數 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0002677b:R | anim_sheet.frame_offsets | fd2_tick_sprite_animation_step 第 5 個參數（FDOTHER.DAT 的法術效果精靈表）的第（畫格索引）項 |
| M:00026785:R | anim_frame.hold_count | 畫格要停留的呼叫次數：與遞增後的計數相等時換下一個畫格（0x26780-0x26790） |
| I:00027a04:1 | FIGANI_SHEET_CAST | 資源編號的組內位置 2：必殺技施法者的施法姿勢表（形態×3+2） |
| M:00027c98:R | anim_sheet.first_part_frame_count | 施法姿勢表（[ESP+0xB4]，0x27A1C 存入）+0x2：第二段迴圈的起始索引 |
| M:00027cb3:R | anim_sheet.frame_count | 第二段迴圈的上界 |
| M:00027cdb:R | anim_sheet.frame_offsets | 第 j 項（0x27CC3-0x27CDB） |
| M:00027cde:R | anim_frame.sfx_index | 與 0 比較 |
| M:00027ce6:R | anim_frame.sfx_index | 音效索引 |
| M:00027cf9:R | anim_frame.kind | 與 1 比較 |
| I:00027cfd:1 | ANIM_FRAME_KIND_IMPACT | `kind` 的值 1：觸發扣 HP 的姿勢 |
| M:00027d82:R | anim_frame.hold_count | 重繪次數上界 |
| M:000282d0:R | anim_sheet.frame_count | EDI 是 FDOTHER.DAT 的召喚精靈表（0x2811A-0x28131）；召喚動畫迴圈的上界 |
| M:000283a5:R | anim_sheet.frame_count | 同一張召喚精靈表；減 2 加（計數 & 1）在最後兩張之間交替（0x283A8-0x283B0） |
| M:00028952:R | anim_frame.hold_count | 當 fd2_wait_n_bios_ticks 的 tick 數（0x28952-0x28957） |
| M:00028960:R | anim_sheet.frame_count | ESI 是攻擊姿勢表（0x2886D-0x2887E）；迴圈上界 |
| M:00028969:R | anim_sheet.frame_offsets | 第 EDI 項，0x2896D 加上表起點得姿勢資料塊 |
| M:0002896f:R | anim_frame.sfx_index | 與 0 比較 |
| M:00028977:R | anim_frame.sfx_index | 當 fd2_play_sfx_with_handle 的索引 |
| M:00028cb0:R | anim_sheet.lead_in_scene | 攻擊姿勢表（0x28C99-0x28CAC 載入）+0x1，存到區域變數 |
| M:00029375:R | anim_sheet.frame_offsets | fd2_blit_indexed_sprite 第 1 個參數的第（第 2 個參數）項，加上表起點得畫格資料塊 |
| M:0002937a:R | anim_frame.draw_x | 推入成為 fd2_rle_blit_sprite 的第 2 個參數（0x2938E） |
| M:0002937d:R | anim_frame.draw_y | 推入成為 fd2_rle_blit_sprite 的第 3 個參數（0x2938D） |
| I:0002938f:1 | sizeof(anim_frame) | 畫格資料塊檔頭的大小 9：`ADD EAX,0x9` 得 RLE 圖像的位址，當 fd2_rle_blit_sprite 的第 1 個參數 |
| M:00029409:R | anim_sheet.frame_count | EBP 是第 3 個參數（0x293B1）；計數命中姿勢的迴圈上界 |
| M:00029413:R | anim_sheet.frame_offsets | 第 EDI 項 |
| M:00029417:R | anim_frame.kind | 非 0 時命中姿勢數加 1（0x2941C-0x29420） |
| M:00029510:R | anim_sheet.lead_in_scene | 為 0 時跳過第一段的兩個迴圈、直接進主迴圈（0x29516） |
| M:000295b5:R | anim_frame.hold_count | 第一段：fd2_wait_n_bios_ticks 的 tick 數 |
| M:000295c3:R | anim_sheet.first_part_frame_count | 第一段迴圈的上界（攻擊方 team 非 0 的路徑：0x29532-0x2953C 讀攻擊方 runtime_char 的 team，`JNZ 0x295c3`；迴圈結束後 0x2961A 呼叫 0x29C90；只在 `lead_in_scene` 非 0 時執行） |
| M:000295cd:R | anim_sheet.frame_offsets | 第 EDI 項 |
| M:000295d3:R | anim_frame.sfx_index | 與 0 比較 |
| M:000295df:R | anim_frame.sfx_index | 音效索引 |
| M:00029691:R | anim_frame.hold_count | 第一段：fd2_wait_n_bios_ticks 的 tick 數 |
| M:0002969f:R | anim_sheet.first_part_frame_count | 第一段迴圈的上界（攻擊方 team 為 0 的路徑：0x2953C 不跳，0x29542 `JMP 0x2969f`；迴圈結束後 0x296FD 呼叫 0x29DED；只在 `lead_in_scene` 非 0 時執行） |
| M:000296a9:R | anim_sheet.frame_offsets | 第 EDI 項 |
| M:000296af:R | anim_frame.sfx_index | 與 0 比較 |
| M:000296bb:R | anim_frame.sfx_index | 音效索引 |
| M:00029708:R | anim_sheet.frame_count | 主迴圈的上界 |
| M:00029716:R | anim_sheet.frame_offsets | 第 EDI 項 |
| M:0002971c:R | anim_frame.kind | 與 0 比較：非 0 是命中姿勢 |
| M:00029791:R | anim_frame.sfx_index | 與 0 比較 |
| M:00029799:R | anim_frame.sfx_index | 音效索引 |
| M:000297a0:R | anim_frame.sfx_index | 與 0 比較（未命中的路徑，改播索引 0） |
| M:000297ac:R | anim_frame.sfx_index | 與 0 比較（非命中姿勢的路徑） |
| M:000297b4:R | anim_frame.sfx_index | 音效索引 |
| I:000297d5:1 | ANIM_FRAME_FLAG_LAYER_ORDER | 繪製先後位元的遮罩 |
| M:000297d5:R | anim_frame.flags | `TEST byte ptr [EBX+0x7],0x1` |
| I:00029839:1 | ANIM_FRAME_FLAG_LAYER_ORDER | 繪製先後位元的遮罩 |
| M:00029839:R | anim_frame.flags | `TEST byte ptr [EBX+0x7],0x1` |
| M:00029882:R | anim_frame.kind | 與 1 比較 |
| I:00029886:1 | ANIM_FRAME_KIND_IMPACT | `kind` 的值 1：命中數達到總數時觸發兩段調色盤閃光的姿勢（0x2989D-0x299BE） |
| M:000299da:R | anim_sheet.frame_offsets | 第 4 個參數（防守方待機姿勢表，[ESP+0xAC]）的第（防守方姿勢索引）項 |
| M:000299dd:R | anim_frame.hold_count | 防守方姿勢的重繪次數上界 |
| M:00029a12:R | anim_sheet.frame_count | 防守方姿勢索引到 `frame_count` 時歸 0 |
| M:00029a3c:R | anim_frame.hold_count | 攻擊方姿勢的重繪次數上界 |
| M:00029a52:R | anim_sheet.lead_in_scene | 非 0 時縱向震動位移設為 0 |
| I:00029aa9:1 | ANIM_FRAME_FLAG_LAYER_ORDER | 繪製先後位元的遮罩 |
| M:00029aa9:R | anim_frame.flags | `TEST byte ptr [EBX+0x7],0x1` |
| I:00029b0d:1 | ANIM_FRAME_FLAG_LAYER_ORDER | 繪製先後位元的遮罩 |
| M:00029b0d:R | anim_frame.flags | `TEST byte ptr [EBX+0x7],0x1` |
| M:00029b66:R | anim_sheet.lead_in_scene | 與 1 比較 |
| I:00029b6a:1 | 1 | `lead_in_scene` 的比較值 1，保留字面：asm 對這個欄位只有「非 0」與「等於 1」兩種判斷，沒有其他取值的證據，不建列舉 |
| M:0002a68e:R | anim_sheet.frame_offsets | fd2_cycle_sprite_anim_with_bg_frames 第 1 個參數（EDI，待機姿勢表：呼叫處 0x2A494、0x2A546）的第（姿勢索引 ESI）項 |
| M:0002a692:R | anim_frame.hold_count | 同一個姿勢要重繪的次數：與停留計數 EBP 相等時換下一個姿勢（0x2A697-0x2A6A0） |
| M:0002a6a2:R | anim_sheet.frame_count | 姿勢索引到 `frame_count` 時 `XOR` 歸 0，循環播放（0x2A6A5-0x2A6AE） |
| D:0002a9fd:1 | FIGANI_SHEET_CAST | 資源編號的組內位置 2：法術演出施法者的施法姿勢表（0x2A9FD `LEA EAX,[EDI+0x2]`，EDI 是形態×3） |
| M:0002aa45:R | anim_sheet.frame_count | 16 bit 讀取（`MOVSX EAX,word ptr [EBX]`），一次涵蓋 `frame_count` 與 `lead_in_scene`，只判斷是否為 0（空資源）；src/ 維持以 `int16` 讀檔頭開頭的寫法 |
| M:0002ac02:R | anim_sheet.frame_count | 施法姿勢表（[ESP+0x100]）的姿勢總數，0x2AC05 減 1 得最後一個姿勢的索引 |
| M:0002b6e6:R | anim_sheet.first_part_frame_count | 第 3 個參數（[ESP+0x3C]）+0x2：施法者姿勢迴圈的上界 |
| M:0002b703:R | anim_sheet.frame_offsets | 第 3 個參數的第（姿勢計數）項 |
| M:0002b71d:R | anim_frame.sfx_index | 與 0 比較 |
| M:0002b725:R | anim_frame.sfx_index | 音效索引 |
| M:0002b73c:R | anim_frame.kind | 與 1 比較 |
| I:0002b740:1 | ANIM_FRAME_KIND_IMPACT | `kind` 的值 1：觸發扣 MP 與閃光的姿勢 |
| M:0002b8e3:R | anim_sheet.frame_offsets | 第 4 個參數（EDI）的第（姿勢索引）項。第 4 個參數：必殺技與法術演出時是第一個目標的待機姿勢表（0x27AFE、0x2AB30），召喚法術時是施法者的攻擊姿勢表（0x2817F-0x28180） |
| M:0002b8e7:R | anim_frame.hold_count | 第 4 個參數那張姿勢表目前姿勢的重繪次數上界 |
| M:0002b907:R | anim_sheet.frame_count | 第 4 個參數那張姿勢表的姿勢索引到 `frame_count` 時歸 0 |
| M:0002b922:R | anim_frame.hold_count | 施法者姿勢的重繪次數上界 |
| M:0002b9e4:R | anim_sheet.frame_offsets | 第 1 個參數（EBX）的第（`data_fd2_graphics_figani_pose_anim_pose_idx`）項 |
| M:0002b9e8:R | anim_frame.hold_count | 姿勢要持續的呼叫次數 |
| M:0002ba12:R | anim_sheet.frame_count | 姿勢計數到 `frame_count` 時歸 0 |
| M:0002ba4c:R | anim_sheet.frame_count | fd2_animate_spell_hit_cinematic 第 3 個參數（施法姿勢表：呼叫處 0x2B044）的畫格總數，0x2BA55 減 1 得最後一張的索引 |
| M:0002bcbd:R | anim_sheet.sfx_bank_id | 與 0 比較 |
| M:0002bcc3:R | anim_sheet.sfx_bank_id | 1 起算的音效庫編號，查 6 byte 對照表 |
| M:0002c70a:R | anim_sheet.frame_offsets | 攻擊姿勢表（[ESP+0x18]，0x2C634-0x2C647 載入）的第 s 項 |
| M:0002c765:R | anim_frame.hold_count | fd2_wait_n_bios_ticks 的 tick 數 |
| M:0002c777:R | anim_sheet.first_part_frame_count | 只播第一段：迴圈上界 |
