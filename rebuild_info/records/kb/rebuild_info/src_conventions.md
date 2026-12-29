# rebuild_info/src_conventions.md

判斷者：agent
commit：428cceaf3

## L3-3 1:bc7fcf12a064

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文的範圍與「現有程式碼還有不符合之處」 | repo rebuild_info/src_conventions.md；src src/gfx/blittile.c:1807-1861；src src/battle/battle.c:949-952 | 保留 |  |

## L5-5 1:af8aa3f991c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 語意判斷由判斷者決定；struct、enum 等在資料物件紀錄設計，新增走詞彙補充請求 | repo GLOSSARY.md；repo rebuild_info/records/_index.md:149-168,304-313 | 保留 |  |

## L9-11 3:e1bf93845b8b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱以 src/ 為準、行為以原版為準；由 ghidra_align 比對 | repo tools/ghidra_align/_index.md；run `python tools/ghidra_align/ghidra_align.py`：遊戲函式差異 0，型別、常數與全域只有 `global-no-src`（src/ 沒有同名全域的 Ghidra 標籤），沒有其他 kind | 保留 |  |
| 一律英文、例外與檢查工具 | repo tools/english_check/_index.md；repo tools/english_check/english_check.py；repo rebuild_info/records/language/non_english_text.md | 保留 |  |
| 知識庫用繁體中文 | repo CLAUDE.md | 保留 |  |

## L15-18 4:387a55b7d188

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 小寫底線、不加匈牙利前綴與 `_t` | repo tools/ghidra_align/kinds.md；run 搜尋 src/：沒有以 `_t` 結尾的型別名，`dllload.c` 與 `ail.h` 以外沒有帶型別前綴的識別字 | 保留 |  |
| 各類常數前綴、CH01–CH30、成員旁寫中文原名 | src src/include/common.h:54-60,118,412-457,534-535,584-586,605；repo assets/proper_nouns.md | 保留 |  |
| 其他前綴與 8.3 檔名見 src_map.md | repo rebuild_info/src_map.md:8-17 | 保留 |  |

## L22-22 1:78662b9ef9f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標頭的位置，兩份實作共用一份 | repo tools/ghidra_align/src_side.md；src src/save/save.c:70-152 fd2_save_compute_checksum；run `python tools/ghidra_align/ghidra_align.py --src-only`：差異 0 | 保留 |  |

## L23-23 1:fd5583d4be8c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 被 C 呼叫的手寫組語函式的 `modify` 宣告與說明的位置 | src src/include/anim.h:535-541；src src/include/gfx.h:685-776；src src/include/util.h:127-136；src src/include/table.h:445-471；src src/include/battle.h:339-343；src src/include/input.h:75-79；src src/include/save.h:132-143；run 列出每個 header 的 `#pragma aux`：說明只在第一個之前 | 保留 |  |
| 另外改寫暫存器的函式註明原因 | src src/include/gfx.h:715-737 | 保留 |  |
| dllload.c 用同一行宣告並註明是編譯出來的函式 | src src/include/ail.h:198-238；src src/ail/dllload.c:60-61 | 保留 |  |

## L24-24 1:0f87635c7494

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FILE_CF、FILE_CC 的內容；檔頭註明關掉堆疊探測的原因 | repo tools/fd2_build/build_fd2.py:91-153；src src/ail/dllload.c:17-26,50 | 保留 |  |

## L25-25 1:7e8842564bcb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| plate 與標頭同一份文字，可附 Callers | repo tools/ghidra_align/kinds.md；run `python tools/ghidra_align/ghidra_align.py`：遊戲函式差異 0，型別、常數與全域只有 `global-no-src`（src/ 沒有同名全域的 Ghidra 標籤），沒有其他 kind | 保留 |  |

## L29-31 3:5eefd182507d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全域標頭與 extern 註解的寫法 | repo tools/ghidra_align/kinds.md；src src/util/pathfnd.c:7-117；run `python tools/ghidra_align/ghidra_align.py --data`：差異 0 | 保留 |  |

## L32-36 5:e0bbe4d215d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 資料位址只有 PLATE，各類資料寫不寫 | repo tools/ghidra_align/kinds.md；repo tools/ghidra_align/ghidra_align.py:1707-1708；run `python tools/ghidra_align/ghidra_align.py --data`：差異 0 | 保留 |  |

## L37-39 3:aac996657ffd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 行長 90、不超過 100；不寫流程；檢查工具 | run 量 324 個全域標頭：5 個有超過 100 字元的行，屬 src/ 還沒符合規則之處；repo tools/ghidra_align/kinds.md | 保留 |  |

## L43-43 1:c1af14cc16b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩份實作與三個實例 | src src/save/save.c:113-152 fd2_save_compute_checksum；src src/util/pathfnd.c:178-234 fd2_init_movement_range_floodfill；src src/gfx/blitspr.c:1076-1118 fd2_decode_dialog_pixel_byte；src src/gfx/blitspr.c:2365-2432 fd2_blit_sprite_with_decoded_pixels；src src/gfx/blitspr.c:2471-2530 fd2_dialog_sprite_blit_normal；src src/gfx/blitspr.c:2576-2636 fd2_dialog_sprite_blit_mirrored | 保留 |  |

## L45-45 1:c6fc0d969c94

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 組語版的排列與區段 `#pragma aux` 的位置 | src src/save/save.c:113-152 fd2_save_compute_checksum；src src/util/pathfnd.c:208-234 fd2_init_movement_range_floodfill；src src/util/pathfnd.c:460-520 | 保留 |  |

## L46-53 7:83e1910450ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標頭各項與次序 | src src/save/save.c:70-112；src src/util/pathfnd.c:119-177,331-392 | 保留 |  |
| 手寫組語一段的開頭 | run 統計 src/ 的標頭：47 個以 `(no __CHK stack probe)` 開頭，11 個接著寫 `and no stack frame`，10 個引用入口函式 | 修改 | 補上沒有堆疊框架的函式的寫法，原來只寫一種開頭 |
| 經暫存器傳遞的函式寫 `Args (portable C version)` | src src/util/pathfnd.c:271,383；src src/gfx/blitspr.c:1069 | 保留 |  |

## L54-54 1:eaa11040fc38

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 區段名稱 | run 以腳本列出 src/ 全部 `#pragma aux` 區段（名稱、標籤、`modify`、`value`、`ret`、`db`）；src src/util/pathfnd.c:214-216 | 保留 |  |

## L55-55 1:ad02ba926052

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 大小寫、十六進位、名稱與寬度的寫法 | src src/save/save.c:200-222；src src/gfx/blitspr.c:732；commit 3615eb532 | 保留 |  |
| 段內往前的 JMP 以 `db` 寫 | src src/gfx/blittile.c:512-532；commit 3615eb532 | 保留 |  |
| `[ebp+eax]` 與 `[eax+ebp]` 的兩種編碼 | ghidra 0x4DCF6, 0x4DD82；ghidra 0x4E47A, 0x4E5DC；src src/gfx/blittile.c:952；src src/gfx/blitspr.c:1301 | 保留 |  |
| `lea` 寫 `dword ptr`，否則 E605 | src src/table/table.c:52；commit a16fe2291 | 保留 |  |
| 框架指令照樣寫進區段 | src src/anim/anidec.c:116-126 | 保留 |  |

## L56-56 1:0b017a0006ea

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標籤的字母與數字 | run 以腳本列出 src/ 全部 `#pragma aux` 區段（名稱、標籤、`modify`、`value`、`ret`、`db`）：只有 fd2_tile_blit_24x24_dimmed_grayscale 用兩個字母（GF、GC），屬 src/ 還沒符合規則之處 | 保留 |  |
| 標籤單獨一個字串的情形 | src src/util/pathfnd.c:1063-1068；run 以腳本列出 src/ 全部 `#pragma aux` 區段（名稱、標籤、`modify`、`value`、`ret`、`db`） | 修改 | 原寫只有後面是 `db` 時；標籤在區段最後、指向編譯器補的 `RET` 時（fd2_pathfind_record_destination_xy 的 P1）也是單獨一個字串 |

## L57-57 1:0577dc82b5a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 返回的寫法，走不到的 `RET` 記進 flow_exceptions.tsv | repo tests/asm_align/flow_exceptions.tsv；run 以腳本列出 src/ 全部 `#pragma aux` 區段（名稱、標籤、`modify`、`value`、`ret`、`db`） | 保留 |  |

## L58-58 1:a370af8382b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩處 rel32 條件跳躍進入 0x4E1A4 | ghidra 0x4E34D, 0x4E39C fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E1A4-0x4E1A5 fd2_flood_fill_neighbor_step；src src/util/pathfnd.c:1397,1429 | 保留 |  |
| 夾在中間的函式同檔、同順序 | ghidra 0x4E1A6 fd2_pathfind_to_destination；ghidra 0x4E27C fd2_pathfind_recursive_with_direction；src src/util/pathfnd.c:393,662,791,931 | 保留 |  |
| 一個位址配到兩個位址算序列不同 | repo tools/asm_align/_index.md:43-49 | 保留 |  |

## L59-59 1:0296cb158fe6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一函式各區段的 `modify` 相同，且在原型的集合之內 | run 以腳本列出 src/ 全部 `#pragma aux` 區段（名稱、標籤、`modify`、`value`、`ret`、`db`）；repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md | 保留 |  |
| `ebp` 不能列進 `modify` | repo tools/fd2_build/test_build_fd2.py:216-228；commit d6fc72239；src src/include/gfx.h:726-728 | 保留 |  |
| 回傳值的 `value` | run 以腳本列出 src/ 全部 `#pragma aux` 區段（名稱、標籤、`modify`、`value`、`ret`、`db`）：另有 fd2_pathfind_count_unique_directions 用 `value [al]` | 修改 | 補上 8 位元的寫法 |

## L60-60 1:a8202120c488

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 10 個 ANI 區塊處理函式的宣告寫在 .c、C 版的游標是 static 變數 | src src/anim/anidec.c:17-43；src src/include/anim.h:490；commit 142c4491b | 保留 |  |

## L61-61 1:7bfb34011760

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩份實作共用 C 原型，兩個例子 | src src/include/gfx.h:734；src src/include/util.h:116-117；src src/gfx/blitspr.c:2395-2430 | 保留 |  |

## L62-62 1:0024b3c33600

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 可攜 C 版照一般寫法，邊界行為見 rules.md | repo rebuild_info/equivalence/rules.md；src src/save/save.c:113-129 fd2_save_compute_checksum | 保留 |  |

## L66-66 1:8cc0cb8dcb54

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 相鄰 byte 拆成具名欄位；奇數位移的 word 欄位 | src src/include/common.h:664-700；ghidra /fd2/common/runtime_char；repo tools/compiler_id/test_compiler_id.py:1482-1624 | 修改 | 原例 `status_flags_block[5]`、`combat_aux_block[21]` 在 src/ 已不存在，換成現在的欄位 |

## L67-67 1:729965a5147a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 多欄位記錄宣告成 struct 陣列 | src src/include/common.h:646-653,675；ghidra /fd2/common/inventory_slot | 修改 | 原例 `inventory_slots[16]` 已不存在，換成現在的宣告 |

## L68-68 1:7d15db28506c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個 struct 都有 ASSERT_OFFSET、ASSERT_SIZE；巨集的展開 | src src/include/common.h:15-24,702-737；run 比對各 header：struct 與 union 的個數等於 `ASSERT_SIZE` 的個數；run `python tools/header_split/assert_probe.py`：PASS（位移或大小改錯就 E035） | 保留 |  |

## L72-74 2:4f19268c2acb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依據 ADR 0002；常數名只屬於一個 enum | repo docs/adr/0002-enum-names-fixed-width-storage.md；repo tools/ghidra_align/kinds.md；run `python tools/ghidra_align/ghidra_align.py`：遊戲函式差異 0，型別、常數與全域只有 `global-no-src`（src/ 沒有同名全域的 Ghidra 標籤），沒有其他 kind | 保留 |  |

## L75-80 6:fcbcc912b212

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 儲存型別與註解的位置 | repo docs/adr/0002-enum-names-fixed-width-storage.md；repo tools/ghidra_align/src_side.md；src src/include/common.h:671-672 | 保留 |  |

## L81-85 5:87f5e4b09b35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個 enum 只註明在一種寬度 | repo tools/ghidra_align/kinds.md；repo docs/adr/0002-enum-names-fixed-width-storage.md；run `python tools/ghidra_align/ghidra_align.py --src-only`：差異 0 | 保留 |  |
| `--src-only` 用在送件 | repo rebuild_info/verification.md:243-248；repo tools/ghidra_align/_index.md | 修改 | 原寫「第 3 階段送件時」；階段編號是流水帳，改成說明是哪個時機並指到關卡 |

## L86-86 1:22f13377311c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標用遮罩、bitfield 的例外與工具限制 | repo docs/adr/0002-enum-names-fixed-width-storage.md；repo tools/ghidra_align/src_side.md；run 搜尋 src/：沒有 bitfield | 保留 |  |

## L87-87 1:e9058a5e0567

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 整數常數用 enum，`#define` 的範圍 | src src/include/battle.h:294；src src/include/spell.h:119-128；run `python tools/ghidra_align/ghidra_align.py`：遊戲函式差異 0，型別、常數與全域只有 `global-no-src`（src/ 沒有同名全域的 Ghidra 標籤），沒有其他 kind | 保留 |  |
| 不是常數的巨集不受限 | src src/include/common.h:783-801；src src/include/input.h:67-68 | 修改 | 原文只容許帶參數的巨集與非整數常數，漏掉記憶體位置與全域別名的巨集 |

## L88-93 5:3ec1485a1222

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種要轉型的用法與產生的指令 | repo tools/compiler_id/micro/enums.c；repo tools/compiler_id/test_compiler_id.py:1192-1251,1748-1790 | 保留 |  |
| 其他用法不必轉型 | repo tools/compiler_id/test_compiler_id.py:1192-1251 | 修改 | 原寫「不到 32 位元的值比大小」也有實測；小型測試只測了 `int`，這一種改標成推論並寫出理由 |

## L94-94 1:082c71e9bb7e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種寫法的差別與固定的方式 | ghidra 0x12B2A-0x12B7E fd2_blit_animated_tile_at_pos；src src/gfx/blittile.c:109-125 fd2_blit_animated_tile_at_pos；commit f5bde37ff；repo tests/timing/blit_animated_tile_at_pos.md | 修改 | 原寫「兩種會差一條指令的寫法」卻列了三項；第二項只是兩條加法的先後不同，條數相同，計數也驗不到 |

## L95-97 3:a45851693eaf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 16 位元遮罩後擴展 | ghidra 0x12B47-0x12B4D fd2_blit_animated_tile_at_pos；src src/gfx/blittile.c:114 fd2_blit_animated_tile_at_pos；commit f5bde37ff | 保留 |  |
| 成員位移最後才加 | ghidra 0x12B3C-0x12B44 fd2_blit_animated_tile_at_pos；src src/gfx/blittile.c:109-113 fd2_blit_animated_tile_at_pos；commit 49ae18404 | 保留 |  |
| 起點寫在加號右邊 | ghidra 0x12B74-0x12B7E fd2_blit_animated_tile_at_pos；src src/gfx/blittile.c:122-125 fd2_blit_animated_tile_at_pos；commit f5bde37ff | 保留 |  |

## L98-98 1:46807f80342c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依原版指令選擇的其他寫法，清單在 original_compiler.md | repo rebuild_info/original_compiler.md:541-595 | 保留 |  |

## L102-102 1:ced1f402824f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄位選擇器的寫法 | src src/spell/spelleff.c:215-243 fd2_apply_item_stat_modifier_with_anim；src src/spell/spelleff.c:84-92；ghidra 0x210BB-0x210D8 fd2_apply_item_stat_modifier_with_anim | 保留 |  |

## L106-107 2:1add9e73e737

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| PIXEL_ADDR、基底與 pitch 常數、緩衝區大小 | src src/include/gfx.h:9-58 | 保留 |  |

## L111-111 1:7b8705383725

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 文字 ID 的寫法 | src src/include/dialog.h:9-20；src src/include/rsrc.h:154-157 | 修改 | 原寫「哪一頁、哪一筆」次序顛倒；FDTXT.DAT 先分筆（資源），每筆再分頁 |

## L115-116 2:e8d91fb4cdfc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指標全域與整數全域 | src src/include/gfx.h:638,674；repo rebuild_info/equivalence/rules.md | 保留 |  |

## L117-117 1:3ee0c32b5ab4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個維持 `uint32` 的全域與原版的讀取順序 | ghidra 0x12779-0x12783 fd2_blit_24x24_at_window_relative_pos；ghidra 0x2B778-0x2B782 fd2_play_figani_animation_loop；src src/include/gfx.h:634,678；repo rebuild_info/records/data/object2_00053a4d.md；repo rebuild_info/records/data/object2_00053a6d.md:47-55 | 保留 |  |

## L118-118 1:09ff32e590fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔頭依資源而異 | ghidra 0x139B1-0x139EC fd2_convert_battle_tiles_to_24px；data FDOTHER.DAT[1]；data FDSHAP.DAT[0]；data FDOTHER.DAT[3]；data FDOTHER.DAT[5]；data FDOTHER.DAT[6] | 保留 |  |
| 位移表項的讀取寬度 | ghidra 0x12783 fd2_blit_24x24_at_window_relative_pos；ghidra 0x2B782 fd2_play_figani_animation_loop；ghidra 0x1664F fd2_play_dialog_open_animation；ghidra 0x16C12 fd2_close_dialog_panels_then_slide_out_to_cursor | 保留 |  |

## L122-122 1:719d89ac8e74

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有寫入的全域一律 `const` | run 以 Ghidra 腳本列出沒有寫入引用的 `data_fd2_` 全域，再對照 src/ 的宣告：不帶 `const` 的純量只有三個例外，其餘是位址被取用的陣列 | 保留 |  |

## L123-123 1:119491851ce4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 非陣列 `const` 物件進程式碼段、值被折進指令 | repo tools/compiler_id/micro/model.c；repo tools/compiler_id/test_compiler_id.py:1292-1348；run 搜尋 src/：沒有不是陣列的 `const` 全域 | 保留 |  |

## L124-131 7:da137699ca48

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| double 字面值夾在字串之間 | ghidra 0x50144；ghidra 0x5018D；ghidra 0x501F0-0x5021F；ghidra 0x5022B-0x5023A；src src/include/spell.h:119-128 | 保留 |  |
| 複製到框架的三種短的形式 | ghidra 0x1E1EE fd2_show_miss_indicator；ghidra 0x2CAF7 fd2_chapter_transition_menu；ghidra 0x250FA-0x250FF fd2_chapter_27_end；repo tools/compiler_id/test_compiler_id.py:1325-1337 | 保留 |  |
| 更長的形式 | ghidra 0x2310A-0x2310D fd2_chapter_03_end；ghidra 0x16F71 | 修改 | 原寫一律是 `REP MOVSD`；原版也有連續 `MOVSD` 再接 `MOVSW`、`MOVSB` 的 |
| 相鄰各段分開定義；直接讀的純量不帶 `const` | ghidra 0x1271A, 0x1273B fd2_blit_24x24_at_window_relative_pos；repo rebuild_info/records/data/object2_000514ca.md:82-87 | 保留 |  |

## L133-133 1:08a0807ddcc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個純量例外 | ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles；ghidra 0x51A93 data_fd2_graphics_forced_tile_anim_frame；repo rebuild_info/records/data/object2_000514ca.md:82-87 | 保留 |  |

## L134-134 1:73148a2fb82c

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連結後檢查程式碼物件中的符號 | repo tools/fd2_build/wlink_map.py；repo tools/fd2_build/build_fd2.py:318-413；repo tools/fd2_play/build_replay.py:240；run 以 `code_object_data_problems` 檢查正式建置的 map：0 筆，不略過 `ail/dllload.c` 時 3 筆 | 修改 | 函式名稱的樣式刪去 `crt_equivalent_*`，`src/` 已沒有這種函式 |

## L138-138 1:80e235268a2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個子系統一份 header，放在 src/include/ | repo src/include；run 比對 src/ 的資料夾與 header 主幹：16 個子系統全部對應，另有 `common.h`、`fd2.h` | 保留 |  |

## L139-139 1:fc06224d3e94

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原型、全域與分派表的歸屬 | src src/include/anim.h:485-490；src src/include/field.h:271-274；src src/include/spell.h:135；repo src/table/chtab.c；repo src/life/main.c | 保留 |  |
| 共用 header 不放全域與原型 | src src/include/common.h:785-801；repo tests/play/replay.c:91 | 修改 | 補上唯一的例外 `fd2_replay_tick` |

## L140-141 2:8ec093afc88c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 子系統 header 的次序與自己的 include | run 以腳本查每個 header 用到的型別：沒有缺少直接 include 的；src src/include/anim.h:519,534；src src/include/fd2.h:23-43 | 保留 |  |
| `.c` 只 include `fd2.h` | src src/save/save.c:5-9；run 搜尋 src/ 的 `.c`：沒有 include 其他專案 header | 修改 | 原文沒有說標準 header 仍由各檔自己 include，與後面「呼叫之前要有宣告」矛盾 |

## L142-144 3:04f119d2518d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra category 與 header 一對一；pack 由 header 自己設 | run 以 Ghidra 腳本列出 `/fd2` 下的 category：名稱都是 header 主幹；repo tools/ghidra_align/src_side.md；src src/include/common.h:640-739 | 保留 |  |

## L148-148 1:e637e12640b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| WPP386 零錯誤零警告，唯一例外 dllload.c | repo tools/compiler_id/wppcheck.py；repo tools/compiler_id/test_compiler_id.py:1171-1178；repo tools/fd2_build/build_fd2.py:98-112 | 保留 |  |

## L150-152 3:2d7a468db234

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `extern "C"` 只在 fd2.h；每個非 static 都要宣告；檢查 map | repo src/include/fd2.h；repo tools/fd2_build/wlink_map.py；run 以 `cxx_public_problems` 檢查正式建置的 map：0 筆 | 修改 | 刪去已移除的例子 |
| replay harness 的宣告 | repo tests/play/playharn.h:15-35；repo tests/play/replay.c:128-138 | 保留 |  |
| 函式指標表前後各加一行 | src src/table/chtab.c:74；commit 495ccbd7d | 保留 |  |

## L153-155 3:8b4a305947e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 轉型、標準 header 與 `offsetof` | src src/save/save.c:5-9,389-392；src src/battle/btl_aisc.c:131；commit 495ccbd7d | 保留 |  |

## L156-156 1:ab003fbb6425

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 被字串呼叫的函式先定義，否則 E229 | repo tools/compiler_id/micro/auxlate.c；repo tools/compiler_id/micro/auxearly.c；repo tools/compiler_id/test_compiler_id.py:1625-1646 | 保留 |  |

## L157-157 1:bf23a88e417b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 字串引用的同檔全域先定義，否則 E042 | src src/util/pathfnd.c:7-117,460-520；src src/battle/battle.c:12-21；commit 7d2958b82 | 保留 |  |

## L158-159 2:5b4bb7fefa2c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不用匿名 struct | repo tools/compiler_id/test_compiler_id.py:1605-1624；repo tools/compiler_id/micro/anonst.c | 保留 |  |
| ailv3.h 不寫 `__cdecl` | repo libs/ailv3/ailv3.h:1-15；repo tools/ail_extract/gen_ailv3_h.py:1-20；commit 495ccbd7d | 保留 |  |

## L163-167 4:d640beb83673

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 標籤的三種處置與點名 | repo rebuild_info/records/_index.md:170-200；repo tools/data_rollcall/_index.md；run `python tools/data_rollcall/data_rollcall.py`：exit 0，不通過 0 筆，1058 個標籤都有處置 | 保留 |  |
