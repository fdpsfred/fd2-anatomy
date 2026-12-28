# rebuild_info/ail/omf_emit_rules.md

判斷者：agent
commit：a9440f727

## L1-9 7:f12dfa31cc28

commit：c3610b4c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工具把 AIL 寫成 OMF 目的檔，要遵守這些規約 | repo tools/ail_extract/bin_to_omf.py:1-36 | 保留 |  |
| 連結器只回報找不到的符號；改動後以 `verify_lib.py` 比對 | repo tools/ail_extract/verify_lib.py:1-22；repo rebuild_info/verification.md；run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，結束碼 0 | 修改 | 原寫違反任何一條都沒有警告，並列出三種執行時的症狀；少了 PUBDEF 時連結器會警告，三種症狀沒有紀錄可查 |
| 兩種模式，不給參數時是 per-item | repo tools/ail_extract/bin_to_omf.py:918-924；repo tools/ail_extract/_index.md | 修改 | 原來沒有說規約屬於哪一種模式 |
| per-item 模式中不另外產生目的檔的兩種資料 | repo tools/ail_extract/bin_to_omf.py:163-224,969-972；ghidra 0x535F4 data_ail_isr_private_stack_gap_8b；ghidra 0x535FC data_ail_isr_saved_caller_ss | 修改 | 原來沒有寫這兩種例外 |

## L11-23 9:8b75cb2ceef8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| modules 模式各區段的名稱、類別、對齊、內容 | repo tools/ail_extract/bin_to_omf.py:829-842；run `python tools/ail_extract/test_modules.py`，8 項通過；run 用腳本解析六個目的檔的每一筆紀錄：`_TEXT` 的對齊是 3（paragraph），其餘是 5（dword） | 保留 |  |
| 後三個列進 `DGROUP`；與遊戲、CRT 的同名區段接在一起 | run 用腳本解析六個目的檔的每一筆紀錄：GRPDEF 的內容；run 讀 fd2.map 的 Module Segments，六個模組的區段都排在遊戲與 CRT 的同名區段之間；ghidra 0x502F4；ghidra 0x54158 | 修改 | 原寫自訂的段名會落入獨立的 selector，使 DS 的位址不對。沒有證據，目的檔的 fixup 也都以 `FLAT` 為準，改寫成查得到的理由 |
| per-item 模式只用 `_TEXT`、`_DATA`，對齊 dword，沒有初值的資料寫成 0 | repo tools/ail_extract/bin_to_omf.py:393,636-637,670-683；repo tools/ail_extract/omf_writer.py:219-235；run `python tools/ail_extract/test_modules.py`，8 項通過 | 修改 | 原來沒有說表格只適用於 modules 模式 |

## L25-29 4:d641dadbe325

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `_BSS` 不寫 LEDATA、列進 `DGROUP` | repo tools/ail_extract/bin_to_omf.py:841,896-898；run `python tools/ail_extract/test_modules.py`，8 項通過 | 保留 |  |
| 由 `_cstart_` 清成 0，範圍是 `_edata` 到 `_end` | ghidra 0x3CB52-0x3CB6C；ext Watcom 9.5a 的 SRC/STARTUP/386/CSTART3S.ASM 第 485～486 行 | 保留 |  |
| 沒有列進 `DGROUP` 的區段會被放進另一個物件 | infer 原版的 object 3 只由手寫組語函式引用，看來是沒有歸入 DGROUP 的區段，沒有以連結器實測 | 修改 | 原寫會成為獨立的 selector，使 dos4gw 不斷配置記憶體而讓 DOSBox-X 卡死。這個現象沒有留下任何紀錄，改成標明推論的說法 |

## L31-36 4:b8e2349a4447

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FIXUPP32 的 4 byte 要填 0 | repo tools/ail_extract/bin_to_omf.py:899-901；run 用腳本解析六個目的檔的每一筆紀錄：location type 全是 9，3015 筆 fixup 的位置都是 0 | 保留 |  |
| 連結器把目標位址加到原有的值上；自我相對的再減下一個 byte 的位址 | run 用腳本比對遊戲目的檔的 fixup 與 FD2.EXE：149 筆存有非 0 值的絕對 fixup，結果都是符號位址加該值，存 0 的 5182 筆自我相對與 4673 筆絕對 fixup 也都符合 | 保留 |  |

## L38-43 4:501f36d56440

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指到函式或資料中間時用 `L_<名稱>_alt_<位移>`，要有同名的 PUBDEF | repo tools/ail_extract/bin_to_omf.py:344-359,872-891；run 用腳本解析六個目的檔的每一筆紀錄：26 個用到的標籤都有 PUBDEF；ghidra 0x40334 data_ail_dig_driver_configure_format_swap_jump_table | 保留 |  |
| 命名的寫法 | repo tools/ail_extract/bin_to_omf.py:262-263,279-280；run 用腳本解析六個目的檔的每一筆紀錄，標籤沒有大寫的位移，也沒有補 0 | 保留 |  |
| 函式的標籤有三個來源，資料的有兩個 | repo tools/ail_extract/bin_to_omf.py:226-249,309-315 | 修改 | 原寫三個來源同時適用於函式與資料；資料的標籤不取自 midfn |

## L47-52 5:893f4008e629

commit：c3610b4c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩端都算在內 | ghidra 0x3629D-0x3629F VMM_lock_range；src src/ail/dllload.c:296-299 VMM_lock | 修改 | 原稱這個位址是「不含在內的終點」；函式計算長度時加 1，終點也會鎖到 |
| 直接以它鎖定資料的有兩處，都以下一個位址當 `p2`；那裡有資料時用那筆的名稱 | run 用腳本列出程式庫中目標是 0x36284 的 10 個 `CALL` 與它們的參數：兩處鎖資料，八處鎖程式碼；ghidra 0x3F0F6-0x3F100 AIL_internal_register_state_globals；repo tools/ail_extract/bin_to_omf.py:339-359 | 修改 | 原寫呼叫者以起點加大小當 `p2`；原版寫的是固定的位址 |
| mixer 的例子 | ghidra 0x49604-0x4960E AIL_internal_register_mix_globals；ghidra 0x538C0 data_crt_math_function_name_ptr_table；run 用腳本解析六個目的檔的每一筆紀錄：這是唯一用到的結尾標籤 | 修改 | 原來沒有舉例 |
| 條件包含等號 | repo tools/ail_extract/bin_to_omf.py:269-282 | 保留 |  |

## L54-59 4:54a155ab6fbd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內部函式也要有 PUBDEF，因為別的目的檔會呼叫 | repo tools/ail_extract/bin_to_omf.py:877-878；run 用腳本解析六個目的檔的每一筆紀錄：423 個函式都有 PUBDEF，跨目的檔呼叫的 161 個函式中有 116 個是內部函式 | 保留 |  |
| 少了 PUBDEF 時連結器會警告，建置失敗 | ext Watcom 9.5a 的 WLINK.EXE 內的訊息「%S is an undefined reference」；repo tools/fd2_build/test_build_fd2.py:206-217；repo tools/fd2_build/build_fd2.py:274-293,397-421 | 修改 | 原寫連結器不會提示，執行檔留下錯的位移；連結器有這個警告 |
| `ailv3.h` 只宣告公開函式 | repo tools/ail_extract/gen_ailv3_h.py:199-204；repo libs/ailv3/ailv3.h | 保留 |  |

## L61-80 14:c537fd7005fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個區段是原版那一段的原樣 | run `python tools/ail_extract/verify_lib.py`，結束碼 0：2091 筆絕對、1395 筆自我相對的引用，差異 0，次序、對齊與填充的差異 0；run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，結束碼 0 | 保留 |  |
| `_TEXT` 開頭補 0，除以 16 的餘數相同 | repo tools/ail_extract/bin_to_omf.py:838,902-903；run 用腳本解析六個目的檔的每一筆紀錄：`ail_api` 從 0x3783C 開始，前面補 12 byte | 保留 |  |
| 程式碼怎麼切；填充是指令或 0 | repo tools/ail_extract/bin_to_omf.py:769-798；run 用腳本列出各塊之間的填充：模組內 93 處都不是全 0，第四、五個模組之間的 9 byte 全是 0；ghidra 0x41DB7-0x41DBF | 保留 |  |
| 資料放哪個區段由物件表判定 | repo tools/ail_extract/bin_to_omf.py:251-254,301-302,822-823；run `python tools/ail_extract/test_modules.py`，8 項通過 | 保留 |  |
| 資料怎麼切，得出三個區段；沒有 `CONST2` 的資料 | repo tools/ail_extract/bin_to_omf.py:800-820；run `python tools/ail_extract/test_modules.py`，8 項通過；run 用腳本列出程式庫指向 0x51804～0x51A0B 的 fixup，只有 CRT 的 `_IsTable` | 保留 |  |
| 數目不同或 `_BSS` 對不上時失敗 | repo tools/ail_extract/bin_to_omf.py:795-796,813-818 | 修改 | 原來漏了 `_BSS` 的檢查 |
| 0x53604 由兩個相鄰的模組引用 | ghidra 0x3F0F6 AIL_internal_register_state_globals；ghidra 0x3F217-0x3F25B AIL_internal_driver_timer_isr；run 用腳本列出它的 6 筆 fixup：`ail_low` 1 筆、`ail_drv` 5 筆；run 讀 fd2.map，兩個模組的 `_DATA` 相接 | 保留 |  |
| per-item 不保證次序 | repo tools/ail_extract/bin_to_omf.py:21-25 | 保留 |  |

## L82-87 4:0a693e750b13

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模組內的 rel32 保留數值，跨模組的用 fixup | repo tools/ail_extract/bin_to_omf.py:850-862；run `python tools/ail_extract/test_modules.py`，8 項通過；run 用腳本解析六個目的檔的每一筆紀錄 | 保留 |  |
| 沒有判定的跨模組 rel32 會失敗 | repo tools/ail_extract/bin_to_omf.py:858-862 | 修改 | 原來沒有寫 |
| fixup 不可跨兩筆 LEDATA | repo tools/ail_extract/bin_to_omf.py:905-917；run 用腳本解析六個目的檔的每一筆紀錄，沒有跨越的；run 用腳本檢查 per-item 模式的切點，也沒有跨越的 | 保留 |  |

## L89-97 6:39233837398e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器合併相同的結尾；例子 | ghidra 0x37D15 AIL_set_preference；ghidra 0x38E12-0x38E25 AIL_install_DIG_INI；repo tools/ail_extract/ail_fixups_midfn.jsonl | 修改 | 原寫是 Watcom 9.5a 的最佳化；程式庫由原廠編譯，用哪個編譯器沒有證據 |
| modules 模式直接寫成數值 | run 用腳本核對 244 筆跳到函式中間的 rel32，兩端都在同一個模組（`ail_api` 243 筆、`ail_mdi` 1 筆） | 修改 | 原來沒有說正式的程式庫不用這個做法 |
| per-item 模式以標籤連接 | repo tools/ail_extract/bin_to_omf.py:445-447,461-478 | 保留 | 原稱「方法 B」，命名規約與 R-4 重複，合併到 R-4 |
| FIXUPP32 的目標方法與 frame | repo tools/ail_extract/bin_to_omf.py:581-586,910-914；run 用腳本解析六個目的檔的每一筆紀錄：每筆都是目標方法 6、frame 為 `FLAT` | 保留 |  |

## L99-104 4:5f628b185012

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫 CRT 的都是 `E8`；名稱與 lookup 相同，都在 CLIB3S 中 | repo tools/ail_extract/ail_fixups_synth.jsonl；repo rebuild_info/crt/lookup_9.5a.json；run 用腳本核對 301 筆，全是 `E8`，名稱與 lookup 逐筆相同，19 個函式與 `_IsTable` 都是 CLIB3S.LIB 的公開符號 | 修改 | 原寫名稱由 lookup 查出；程式用的是判定檔中的名稱 |
| 原版的 CRT 是 9.5a | repo rebuild_info/crt/fid_match.md | 改成連結 | 原來直接寫結論，沒有連到正本 |
| CRT 資料的名稱換法，只用到 `_IsTable` | repo tools/ail_extract/bin_to_omf.py:369-376；ghidra 0x51840 data_crt_IsTable；run `python tools/ail_extract/test_modules.py`，8 項通過 | 保留 |  |

## L106-112 6:094d14bc40fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由 src/ 定義的不放進目的檔，改用 EXTDEF | repo tools/ail_extract/bin_to_omf.py:360-364；repo tools/ail_extract/src_pool.py:1-32；run 用腳本解析六個目的檔的每一筆紀錄：用到其中 12 個名稱 | 保留 |  |
| 名稱找不到或重複時失敗 | repo tools/ail_extract/bin_to_omf.py:118-149 | 保留 |  |
