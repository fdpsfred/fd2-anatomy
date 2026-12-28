# FD2.LE 的 LE binary layout

FD2.LE 是原版 `FD2.EXE` 中的 DOS 32-bit Linear Executable 模組（346,650 byte，不含外層 stub），由 DOS/4GW
在 386 以上的處理器以保護模式執行。本文件是它靜態結構的正本：LE header、object table、各 object 的內部排列、
page map、fixup section、外層 `FD2.EXE` 的包裝，以及 DOS/4GW 執行時把各 object 載入到哪裡。

重建版的連結設定見 [`wlink_settings.md`](wlink_settings.md)；從進入點到遊戲主迴圈的流程見
[`overview.md`](../../program_info/overview.md)；原版的編譯器見 [`original_compiler.md`](../original_compiler.md)。

## LE Header

| 欄位 | 值 | 說明 |
|---|---|---|
| signature | `'LE'` | Linear Executable（不是 LX）。Watcom 9.5a 的 wlink 在 `system dos4g` 之下指定的格式 |
| cpu_type | 2 | i386 |
| os_type | 1 | OS/2；DOS/4GW 的模組也標這個值 |
| module_flags | `0x00000200` | bits 17:15 = 0：可執行程式；bits 9:8 = 2：與 PM 相容。重建版的 wlink 不加任何選項也產生同一個值 |
| page_size | 0x1000 (4096) | |
| num_pages | 71 | 檔內 70 個完整的 page 加 1 個 0x4D2 byte 的尾 page |
| last_page_size | 0x4D2 (1234) | object 3 尾 page 的有效 byte 數 |
| autodata_obj | 2 | DGROUP = object 2 |
| EIP_obj / EIP | 1 / 0x2C964 | 進入點 = 0x10000 + 0x2C964 = `0x3C964`（`_cstart_`）|
| ESP_obj / ESP | 2 / 0x56B0 | 初始 ESP = 0x50000 + 0x56B0 = `0x556B0`（object 2 的結尾）|
| stack_size | 0 | 沒有使用；stack 是 DGROUP 內的一個區段，見「Stack 與命令列字串重疊」|
| heap_size | 0 | 沒有使用；在 DOS/4GW 下，CRT 的 heap 以 DPMI 的 INT 31h AX=0501h 配置（`crt_dpmi_alloc_memory` 的 0x3D465）|
| data_pages_off | 0x10E00 | 從 `FD2.EXE` 的檔頭起算，等於從 LE header 起算的 0xE548。`fd2_game_files/FD2.LE` 這個單獨的檔案中寫的是 0xE548，這是它與 `FD2.EXE` 的 LE 部分唯一的不同 |
| import_mod_count | 0 | 沒有 import |
| resource_table_count | 0 | 沒有 resource |
| resident_name | `"f2"` (ordinal 0) | 模組名稱，見下文 |
| entry_table | 空 | 沒有 export |
| debug_info | 0 | 沒有除錯資料 |
| nonresident_name | 0 | 沒有 |

模組名稱 `f2` 與檔名 FD2 不同。wlink 取輸出檔的主檔名當模組名稱，與第一個目的檔的名稱無關：重建版以 `lifemain.obj`
為第一個目的檔，輸出 `FD2.EXE` 時名稱是 `FD2`，輸出 `FD2RP.EXE` 時是 `FD2RP`。由此推論原版連結時的輸出檔叫 `f2`，之後才改名；
1995 年初版的模組名稱也是 `f2`。

## Object Table（3 objects）

| obj | base | virtual_size | flags | 內容 |
|---|---|---|---|---|
| 1 | `0x10000` | `0x3EBD9`（256,985 byte）| 可讀、可執行、preload、32-bit | 程式碼（`BEGTEXT` 與 `_TEXT`）|
| 2 | `0x50000` | `0x56B0`（22,192 byte）| 可讀寫、preload、32-bit | DGROUP：`_NULL`、`CONST`、`CONST2`、`_DATA`、`XI`、`YI`、`_BSS`、`STACK` |
| 3 | `0x60000` | `0x34D2`（13,522 byte）| 可讀寫、preload、32-bit | 不屬於 DGROUP 的遊戲資料 |

三個 object 的範圍就是 Ghidra 的 `.object1`（0x10000..0x4EBD8）、`.object2`（0x50000..0x556AF）與 `.object3`
（0x60000..0x634D1）。每個 object 從 64 KB 的邊界開始，所以 object 2 與 object 3 之間有 0xA950 byte 沒有使用的位址。

### Object 1（程式碼，0x10000..0x4EBD8）

開頭 16 byte 是 CRT 啟動模組的 `BEGTEXT`，其餘是 `_TEXT`。各類函式的位置如下，類別的定義與判別規則見
[`pool_classification.md`](../equivalence/pool_classification.md)：

| 範圍 | 內容 |
|---|---|
| 0x10010..0x360FE | 遊戲函式 |
| 0x360FF..0x36AE6 | 音效程式庫隨附的 `DLLLOAD.C` 模組（開頭 8 byte 是它的資料）|
| 0x36AE7..0x36CCE | 遊戲函式（ANI 解碼器）|
| 0x36CCF..0x4DB83 | 程式庫：CRT 與 Miles AIL 的模組互相交錯，中間有對齊填充 |
| 0x4DB84..0x4EBD8 | 遊戲函式，全部是手寫組語函式 |

遊戲函式只出現在三段連續的範圍內，但 CRT 與 AIL 不能用位址範圍分開：例如 0x3783C..0x3C6F8 是 AIL，
0x3C6FC..0x3E721 是 CRT，0x3E724 起又是 AIL。判斷一個函式屬於哪一類，要看它的名稱與內容，不要只看位址。

object 1 不全是指令，另有常數表、跳躍表、字串與對齊填充；逐段的內容見 [`code_coverage.md`](code_coverage.md)。

### Object 2（DGROUP, 0x50000..0x556AF）

從低位址到高位址：

```
0x50000..0x50003    _NULL     CRT 啟動模組的 __nullarea
0x50004..0x51803    CONST     字串與浮點常數：
                                0x50004..0x502EC  遊戲（"rb"、"wb"、"FD2.SAV"、"Out of Memory !!!" 等）
                                0x502F0..0x502F2  DLLLOAD.C 模組的 "LX"
                                0x502F4..0x516CB  Miles AIL
                                0x516CC..0x51803  CRT
0x51804..0x51A0B    CONST2    0x208 byte，全部是 CRT 的唯讀資料：asctime 的月份與星期名稱、_IsTable、
                              __diyr、__dilyr、_HugeValue、_BigPow10Table 等
0x51A0C..0x539AF    _DATA     帶初值的資料：
                                0x51A0C..0x52752  遊戲的全域與唯讀表
                                0x52754..0x5275F  DLLLOAD.C 模組的三個變數
                                0x52760..0x52791  遊戲（ANI 解碼器）
                                0x52794..0x539AF  CRT 與 AIL，互相交錯
0x539B0..0x539DF    XI        CRT 的初始化常式表，8 筆
0x539E0..0x539EB    YI        CRT 的結束常式表，2 筆
0x539EC..0x546AF    _BSS      3268 byte，遊戲、CRT 與 AIL 沒有初值的資料；啟動時清成 0（0x3CB52-0x3CB6C）
0x546B0..0x556AF    STACK     4096 byte；初始 ESP 是結尾的下一個位址 0x556B0
```

遊戲的唯讀表在 `_DATA` 而不在 `CONST2`，與可寫的全域排在一起，因為原版的編譯器 WPP386 把 `const` 陣列放進 `_DATA`
（[`original_compiler.md`](../original_compiler.md)「記憶體模型」）。各範圍的內容逐一記在 [`records/data/`](../records/data/_index.md) 的 `object2_*` 紀錄；
初始化與結束常式表的各筆見 [`symbol_inventory.md`](../crt/symbol_inventory.md)。

檔案中有 object 2 的 4 個 page（0x4000 byte），其餘 0x16B0 byte（5808 byte）由 LE loader 填 0。`_BSS` 的前段
0x539EC..0x53FFF 在檔案內，內容全是 0；0x54000..0x556AF（`_BSS` 的後 1712 byte 與 4096 byte 的 stack）不在檔案內。

#### Stack 與命令列字串重疊

`data_crt_program_stack_4kb @ 0x546B0` 是 4 KB 的程式 stack（0x546B0..0x556AF）。`_cstart_` 把 PSP 中的命令列與環境區塊之後的
程式路徑複製到 stack 的最底端，並把字串之後的位址存進 0x52814（0x3CB46）；`__STK` 拿它當 stack 的下限（0x36CF2），所以
有 stack 檢查的函式不會長到覆蓋這兩個字串。之後 `__Init_Argv` 以 `malloc` 配置一塊記憶體（0x46149），把命令列複製過去並拆成 argv
（0x46157-0x46189）；這個模組的連結條件見 [`symbol_inventory.md`](../crt/symbol_inventory.md)「由編譯結果帶進來的模組」。

4 KB 就是 CRT 啟動模組自己定義的 `STACK` 區段大小（Watcom 9.5a 的 `CSTART3S.ASM`，`STACK_SIZE` 是 1000h）。重建版不下
`option stack`，wlink 產生的也是 4096 byte，所以原版的大小不需要額外的連結選項就能得到。

### Object 3（0x60000..0x634D1）

object 3 全部是遊戲的資料，大部分是唯讀的資料表，另有少量執行期的狀態：

| 範圍 | 內容 |
|---|---|
| `0x60000..0x6017C` | 色盤循環動畫的狀態與顏色表、路徑搜尋的狀態、一個繪圖函式的寬度暫存 |
| `0x6017D..0x60180` | 沒有任何引用的 4 個 0（src/ 沒有對應的定義）|
| `0x60181..0x602AC` | `data_fd2_ui_password_answer_table`（100 筆 × 3 byte = 300 byte；存取函式沒有呼叫者）|
| `0x602AD..0x615FD` | `data_fd2_battle_item_effect_table`（215 × 23 = 4945 byte）|
| `0x615FE..0x61645` | `data_fd2_battle_class_promotion_data_table`（36 × 2 = 72 byte）|
| `0x61646..0x61889` | `data_fd2_battle_movement_cost_table`（29 × 20 = 580 byte）|
| `0x6188A..0x61954` | `data_fd2_battle_job_allowed_items_table`（29 × 7 = 203 byte）|
| `0x61955..0x619A8` | `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21`（21 × 4 = 84 byte）|
| `0x619A9..0x619FC` | `data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b`（84 byte，上一張表指向這裡）|
| `0x619FD..0x61AF8` | `data_fd2_battle_spell_effect_table`（36 × 7 = 252 byte）|
| `0x61AF9..0x61DA0` | `data_fd2_battle_enemy_data_table`（68 × 10 = 680 byte）|
| `0x61DA1..0x620A0` | `data_fd2_battle_character_base_table`（32 × 24 = 768 byte）|
| `0x620A1..0x6238C` | `data_fd2_battle_character_growth_table`（68 × 11 = 748 byte）|
| `0x6238D..0x626B2` | `data_fd2_chapter_town_metadata_table`（26 × 31 = 806 byte）|
| `0x626B3..0x627A2` | `data_fd2_battle_spell_learning_table`（20 × 12 = 240 byte）|
| `0x627A3..0x627D7` | 繪圖函式的暫存狀態（從 `data_fd2_graphics_glyph_blit_state` 起）、亂數種子 `data_fd2_shared_rng_seed @ 0x627B8`、`data_fd2_graphics_shimmer_offset_table_16b @ 0x627C8` |
| `0x627D8..0x6297F` | `data_fd2_chapter_cutscene_event_script_ptr_table_106`（106 × 4 = 424 byte）|
| `0x62980..0x634D1` | 106 段劇情動作的資料，依指標表的次序連續排放（共 2898 byte）|

表與表之間沒有對齊填充。

這些資料為什麼自成一個 object，可以由引用者推論：程式碼中指向 object 3 的 139 筆 fixup 全部在 0x4DB84 之後的手寫組語函式內，
沒有一筆在編譯器產生的函式內；C 的程式要用這些表時，都經過 `fd2_get_item_effect_entry` 這類組語寫的存取函式。所以 object 3 應該是這些
手寫組語原始檔自己的資料區段，它沒有歸入 DGROUP，wlink 就把它放進另一個 object。這是推論，執行檔中沒有留下區段名稱。
重建版不重現這個 object，遊戲資料全部在 DGROUP 內。

## 檔案中的排列

offset 從 LE header 起算：

| 區段 | offset | 大小 | 內容 |
|---|---|---|---|
| LE header | `0x00..0xC3` | 196 byte | 上表的欄位 |
| Object Table | `0xC4..0x10B` | 72 byte (3×24) | 3 個 object |
| Object Page Map | `0x10C..0x227` | 284 byte (71×4) | 每個 page 是 3 byte 的 big-endian page 編號加 1 byte 的旗標 |
| Resident Name Table | `0x228..0x22D` | 6 byte | `"f2"` (ordinal 0) 與結束記號 |
| Entry Table | `0x22E` | 1 byte | 結束記號 |
| Fixup Page Table | `0x22F..0x34E` | 288 byte (72×4) | 每個 page 的 fixup 紀錄從哪裡開始，最後一項是紀錄表的長度 |
| Fixup Record Table | `0x34F..0xE378` | 57,386 byte | object 1 佔 54,004、object 2 佔 2,493、object 3 佔 889 byte |
| Import 的兩張表 | `0xE379` | 1 byte | 沒有 import，只有一個 0；fixup section 到這裡結束 |
| 填充 | `0xE37A..0xE547` | 462 byte | 全是 0，讓 data page 從 `FD2.EXE` 的 0x10E00（512 的倍數）開始 |
| Data Pages | `0xE548..0x54A19` | 287,954 byte (70×4096 + 1234) | object 1 有 63 個 page，object 2 與 object 3 各 4 個 |

71 個 page 的旗標都是 0（一般的 page），編號依序是 1 到 71；沒有壓縮的 page，也沒有以旗標標成填 0 的 page。0x54000..0x556AF
會填 0，是因為 object 2 的 virtual_size 大於它在檔案中的 page。

## Fixup 統計

- 全部 7944 筆的 source type 都是 `0x07`（32-bit offset），沒有一筆紀錄帶多個 source。
- 全部都是模組內部的參照。
- 有 4 個 fixup 跨在兩個 page 的交界（0x10FFF、0x38FFD、0x3AFFD、0x48FFE），在兩個 page 各記一次，所以不同的位址是 7940 個。

| 來源 → 目標 | 筆數 | 內容 |
|---|---|---|
| object 1 → 2 | 6752 | 程式碼引用 DGROUP 的資料 |
| object 1 → 1 | 641 | 639 筆在 CRT 與 AIL 的範圍內，例如跳躍表與取函式位址的指令；2 筆是 `DLLLOAD.C` 模組讀它開頭 8 byte 的資料（0x3634E、0x3648C） |
| object 1 → 3 | 139 | 手寫組語函式引用 object 3 |
| object 2 → 1 | 249 | 函式指標：228 筆指向遊戲函式（分派表），21 筆指向 CRT |
| object 2 → 2 | 36 | CRT 資料中指向其他資料的指標 |
| object 3 → 3 | 127 | 劇情動作的指標表 106 筆、武器攻擊動畫的指標表 21 筆 |

Ghidra 的 relocation 表保有全部 7944 筆，可以用來判定指令中的立即數是不是位址：立即數佔指令的最後 4 byte，而且那個位置有
fixup，就是位址。VGA 顯示記憶體（`0xA0000` 起）與 BIOS 資料區（`0x41A`、`0x46C` 等）是實體位址常數，沒有 fixup。

## 入口點

進入點 `0x3C964` 是 Watcom CRT 的 `_cstart_`，不是遊戲的程式。它依序做下列事情：

1. 記下 stack 的頂端與 DOS 版本，判斷是哪一種 DOS extender（0x3C9FA-0x3CAB3），把結果存進
   `data_crt_dos_extender_variant_id @ 0x52832`。
2. 複製命令列與程式路徑，並在環境變數中找 `NO87=`。
3. 把 `_BSS` 清成 0。
4. 呼叫 `__InitRtns` 執行初始化常式表，再進入 `__CMain`，由它呼叫 `main`。

之後的流程見 [`overview.md`](../../program_info/overview.md)。

判斷 extender 的方式是先呼叫 INT 21h AH=30h（EBX 是 `'PHAR'`），看傳回的 EAX 高 16 位元，再視需要呼叫 INT 21h AX=FF00h、DX=78h：

| 條件 | Extender | 存進 0x52832 的值 |
|---|---|---|
| EAX 高 16 位元是 `'DX'`（0x4458）| Phar Lap | 版本號（BL 的 ASCII 數字減 0x30）|
| EAX 高 16 位元是 `'BC'`（0x4243）| Intel Code Builder | 9 |
| 都不是，而且 AX=FF00h 傳回的 AL 不是 0 | DOS/4G | 1 |
| 都不是，而且 AX=FF00h 傳回的 AL 是 0 | Ergo OS/386 | 0 |

原版走的是 DOS/4G 這一條：在 DOSBox-X 中以隨附的 `DOS4GW.EXE` 執行原版，記憶體快照中 0x52832 的值是 1。

## FD2.EXE 包裝

`fd2_game_files/FD2.EXE`（357,074 byte）= 10,424 byte 的 MZ 格式 stub 加 LE 模組，LE 模組從 offset 0x28B8 開始（MZ header 的 `e_lfanew`）。

- stub 是 Watcom 9.5a 附的 `WSTUB.EXE`（`system dos4g` 的設定中寫了 `stub=wstub.exe`）：程式本體逐 byte 相同，wlink 把 header 從
  64 byte 改成 96 byte 以寫入 `e_lfanew`，並在結尾補 6 個 0。重建版的 stub 與原版逐 byte 相同。
- stub 的行為（Watcom 附的原始碼 `WSTUB.C`）：先找 `dos4gw.exe`，找不到再找 `dos4g.exe`，兩者都依序查 `DOS4GPATH` 與 `PATH` 兩個環境變數；
  然後執行它，把 `FD2.EXE` 的路徑與原本的命令列當參數傳入。
- `DOS4GW.EXE`（244,716 byte）是獨立的檔案，不在 `FD2.EXE` 內；它載入 `FD2.EXE` 中的 LE 模組並切換到保護模式。
- MZ header：pages=21、last_page=178、header 6 個 paragraph（96 byte）、CS:IP=0000:0210、SS:SP=028B:0800、relocation 6 筆。
  stub 的 SHA-1 是 `b3abb6da8acecec47dae9b3a454aa5aad88c3d16`。

執行遊戲時，把 `FD2.EXE` 與 `DOS4GW.EXE` 放在同一個遊戲目錄即可。

### DOS/4GW 是什麼

DOS/4GW 是 Rational Systems 的 32-bit 保護模式 DOS extender，隨 Watcom C/C++ 附送；遊戲附的 `DOS4GW.EXE` 與 Watcom 9.5a 的
`BIN/DOS4GW.EXE` 是同一個檔案。它讓程式在單一的平坦位址空間中執行，並提供 DOS（INT 21h）與 DPMI（INT 31h）服務。
因此遊戲可以直接以線性位址讀寫 BIOS 資料區，例如鍵盤緩衝區的指標 0x41A（0x1062F、0x4E032）。

### DOS/4GW 把物件載入到哪裡

以下是在 DOSBox-X 中執行原版與重建版，從記憶體快照量得的結果：

- **程式碼 object**：DOS/4GW 把 LE header 之後的各張表整場留在記憶體中，程式碼 object 從這份複本結尾之後的第一個 4 KB 分頁開始。
  例如原版的表結束在 0x1C526A，程式碼 object 在 0x1C6000。fixup 紀錄增減而讓表的結尾跨過分頁邊界時，程式碼 object 就移動一個分頁，
  與程式碼本身的大小無關。例如重建版的一次建置中，表結束在 0x1C3FFA，程式碼 object 在 0x1C4000；同一份 src/ 的區塊涵蓋率版
  的表多 0x129 byte，結束在 0x1C4123，程式碼 object 在 0x1C5000。
- **資料 object**：在這份複本的下方（0x199000），或緊接在程式碼 object 結尾之後的第一個分頁。原版的 object 2（6 個分頁）在 0x199000，
  object 3（4 個分頁）在程式碼之後的 0x205000。重建版只有一個資料 object，9 個分頁時在 0x199000，10 個分頁時在 0x205000。
  這些結果與「下方剩下的空間放得下就放下方」相符，這條規則是推論，沒有另外驗證。

所以不同建置的實體位址不一定相同，heap 區塊的位址也跟著不同；`tools/wgd/` 的檢查如何處理這一點，見
[`blockcov.md`](../../tools/wgd/blockcov.md)「載入的位置」。

### 1995 年初版的檔案 offset

要在 1995 年初版的 `FD2.EXE`（509,158 byte，內含 DOS/4GW，不在本 repo）中找同一筆資料時，把 Ghidra 位址加上固定的差：

| Ghidra 位址 | 加上 | 說明 |
|---|---|---|
| 0x51A0C..0x52362 | 0x25014 | |
| 0x52363..0x52634 | 0x25121 | 在初版中比本版後移 0x10D byte |
| 0x52635..0x52741 | 0x24D42 | 在初版中比本版前移 0x2D2 byte |
| 0x52742..0x53FFF | 0x25014 | |
| 0x60000..0x634D1 | 0x19014 | 整個 object 3 與本版逐 byte 相同 |

object 2 中間的兩段在兩個版本中次序對調，所以差不是同一個數字；其餘的差來自兩個 object 在檔案中的起點。除了指向程式碼的指標，表中各範圍的
內容與本版相同。`CONST` 中 0x5022B..0x502C3 的字串與浮點常數排列不同，在初版中沒有固定的差。

本版 `FD2.EXE` 與 `FD2.LE` 的換算見 [`assets/tables/_index.md`](../../assets/tables/_index.md)「位址換算成檔案 offset」。
