# 音效程式庫目的檔的規約

`tools/ail_extract/bin_to_omf.py` 把原版的音效程式庫 AIL 寫成 OMF 目的檔（`.obj`）時，必須遵守這些規約。
連結器只會回報找不到的符號，不知道內容與排列對不對；錯了要到執行時才會跳到錯的位址或讀寫錯的資料。所以改動後要以 `verify_lib.py` 與原版逐項比對
（[`verification.md`](../verification.md)「改到 AIL 程式庫或連結的排列」）。

它有兩種模式：正式的 `ailv3.lib` 用 `--mode modules`，每個原版的模組一個目的檔；備用的 `--mode per-item`（不給參數時的預設）每個函式、每筆資料各一個目的檔，
只有落在另一筆資料裡的標籤，以及必須緊接在 `data_ail_isr_private_stack_gap_8b` 後面的 `data_ail_isr_saved_caller_ss`，放在那一筆資料的目的檔中。
沒有特別說明的規約兩種模式都適用。

## R-1: 區段用 Watcom 的名稱與類別

`--mode modules` 的區段：

| 區段 | 類別 | 對齊 | 內容 |
|---|---|---|---|
| `_TEXT` | `CODE` | paragraph（16 byte） | 函式，以及原版放在程式碼物件的資料 |
| `CONST`、`_DATA` | `DATA` | dword | 有初值的資料 |
| `_BSS` | `BSS` | dword | 沒有初值的資料，只有長度 |

後三個都列進群組 `DGROUP`。這些是 Watcom 的編譯器與 CRT 使用的名稱，連結器因此把程式庫的各個區段與遊戲、CRT 的同名區段接在一起，和原版一樣。

`--mode per-item` 只用 `_TEXT` 與 `_DATA`，都對齊 dword；沒有初值的資料也放在 `_DATA`，內容寫成 0。

## R-2: `_BSS` 要在 `DGROUP` 裡

沒有初值的資料放進類別 `BSS` 的 `_BSS`，不寫 LEDATA，並列進 `DGROUP`。連結器把它與遊戲、CRT 的 `_BSS` 接在一起，啟動時由 `_cstart_` 清成 0（0x3CB52～0x3CB6C）。
`_cstart_` 只清 `DGROUP` 中從 `_edata` 到 `_end` 的範圍。推論：沒有列進 `DGROUP` 的區段會被放進另一個物件，不在這個範圍內；
依據是原版的 object 3 看來就是這樣形成的（[`le_layout.md`](../link/le_layout.md#object-30x600000x634d1)「Object 3」）。

## R-3: 有 fixup 的位置，LEDATA 要填 0

每一筆 FIXUPP32（location type 9，4 byte）所指的 4 byte 都要在 LEDATA 中改寫成 `00 00 00 00`。

連結器把目標的位址加到 LEDATA 原有的值上，編譯器就是用這個值表示「符號加位移」。自我相對的 fixup 還要減去下一個 byte 的位址，欄位填 0 時結果剛好是正確的 rel32。
如果留著原版的位移或位址，它會再被加一次，結果指到錯的地方。

## R-4: 指向函式或資料中間的引用，兩邊的標籤要一致

原版的 fixup 指到函式的中間（例如 `switch` 的跳躍表）或資料的中間時，`resolve_le_target()` 產生外部符號 `L_<名稱>_alt_<位移>`，
目標所在的目的檔必須有同名的 PUBDEF。`<名稱>` 是函式或資料的名稱，`<位移>` 是從它的起點算起的十六進位，小寫、不加 `0x`、不補 0。

函式的標籤取自三個來源的聯集：`ail_fixups_midfn.jsonl`、LE fixup 與 `ail_fixups_synth.jsonl` 的目標；資料的標籤取自後兩者。

## R-5: 資料結尾的下一個位址也要有標籤

`VMM_lock_range(p1, p2)` 的兩端都算在鎖定的範圍內，但程式庫直接以它鎖定資料的兩處，都以最後一個變數結尾的下一個位址當 `p2`。
那裡有程式庫的資料時，引用就用那筆資料的名稱：`AIL_internal_register_state_globals` 的 `p2` 是 0x53604（0x3F0F6），
用 `data_ail_driver_timer_isr_reentry_guard`。沒有時用前一筆資料的標籤 `L_<資料>_alt_<大小>`：`AIL_internal_register_mix_globals` 的 `p2` 是
0x538C0（0x49604），那裡已經是 CRT 的資料，所以用 `L_ail_mix_pitch_int_plus_one_alt_4`。

因此 `_record_mid_data()` 的條件包含等號：`d_addr < tgt_addr <= d_addr + d_size`。

## R-6: 每個函式的進入點都要有 PUBDEF

不只公開函式，`AIL_internal_*` 也都要有 PUBDEF，因為函式會呼叫別的目的檔中的內部函式。少了 PUBDEF，連結器會以警告 1028（`undefined reference`）與
`undefined symbol` 回報；正式建置有任何一個未定義的符號就失敗。

哪些函式宣告在給使用者的標頭檔 `ailv3.h`，由 `gen_ailv3_h.py` 依名稱決定：`AIL_` 開頭、但不是 `AIL_internal_` 開頭的。

## R-7: 依原版的模組切成目的檔，模組內原樣保留

程式庫以兩個符號或起點加大小指定要鎖定的記憶體（[`inventory.md`](inventory.md#鎖定的記憶體)「鎖定的記憶體」），鎖到什麼取決於連結後的排列，
所以每個目的檔的每個區段都是原版那一段的原樣：函式與資料的次序、彼此的距離、中間的對齊填充都不變。`_TEXT` 開頭補 0，
使每個位址除以 16 的餘數與原版相同。

切分的依據全部在執行時從 FD2.LE 與 Ghidra 的函式清單得出（`bin_to_omf.py` 的 `modules()`）：

- 程式碼：兩個函式之間有不屬於程式庫的函式，或者填充全部是 0（連結器補的；編譯器與組譯器以指令填充），就是新的模組。
- 一筆資料放在程式碼還是資料區段，由 FD2.LE 的物件表判定（executable 旗標），不看名稱。
- 資料：連結器把各模組的同名區段依模組的次序接起來。所以沿位址往上，一筆資料屬於引用它的模組中、從前一筆的模組算起的第一個；
  引用者只有更前面的模組時，就是下一個區段的開始。這樣剛好得出三個區段，順序是 `CONST`、`_DATA`、`_BSS`；
  程式庫沒有 `CONST2` 的資料。

模組數或區段數與預期不同，或 `_BSS` 與沒有初值的資料對不上時，直接失敗。六個模組見 [`inventory.md`](inventory.md#原版的模組)「原版的模組」。

一筆資料被兩個相鄰的模組引用時（0x53604，`AIL_internal_driver_timer_isr` 的重入旗標；`ail_low` 以它當鎖定範圍的終點，`ail_drv` 讀寫它），
歸給哪一個沒有證據；兩個模組在 `_DATA` 相接，結果相同。

`--mode per-item` 只保證資料放在程式碼還是資料區段，不保證次序。

## R-8: 同一個模組內的 rel32 直接寫成數值

`--mode modules` 中，兩端都在同一個目的檔的 rel32 保留原版的位移，不產生 fixup；R-3 只適用於有 fixup 的位置。
跳到別的模組的（程式庫的、CRT 的、`src/` 的）用 EXTDEF 加 FIXUPP32，目標必須是有符號的位置；`ail_fixups_synth.jsonl` 沒有判定的這種 rel32 會讓程式直接失敗。

一筆 fixup 的 4 byte 不可跨兩筆 LEDATA。

## 跳到另一個函式中間的 rel32

編譯器會把幾個函式相同的結尾合併成一份，其他函式以 `JMP` 或條件跳躍跳過去。例如 `AIL_set_preference` 在 0x37D15 跳到
`AIL_install_DIG_INI` 中間的 0x38E12，那裡是呼叫 `fprintf` 寫 log 再返回的共用結尾。

- `--mode modules`：這種跳躍的兩端都在同一個模組，依 R-8 直接寫成數值。
- `--mode per-item`：兩端在不同的目的檔，用 R-4 的標籤連接。目標的目的檔除了進入點，每個標籤各有一個 PUBDEF；跳躍端有同名的 EXTDEF 與一筆 FIXUPP32。

兩種模式的 FIXUPP32 都以 EXTDEF 為目標、不帶位移（目標方法 6，P 是 1），frame 是空的群組 `FLAT`。

## 對 CRT 的引用

程式庫呼叫 CRT 函式的指令都是 `CALL rel32`（`E8`）。EXTDEF 的名稱是 Watcom 9.5a 的 CLIB3S 中的公開符號，記在 `ail_fixups_synth.jsonl`，與
`rebuild_info/crt/lookup_9.5a.json` 中該位址的名稱相同；原版的 CRT 就是這個版本（[`fid_match.md`](../crt/fid_match.md)），所以連結時直接解析。

對 CRT 資料的引用由 `resolve_le_target()` 把 Ghidra 的名稱 `data_crt_<名稱>` 換成 `_<名稱>`。程式庫只用到 `_IsTable`（0x51840）。

## 由 src/ 定義的符號的 EXTDEF

程式庫引用、而由 FD2 的 `src/` 定義的函式與資料（`tools/ail_extract/src_pool.py`；清單見
[`calling_convention.md`](calling_convention.md#由-src-定義的符號)「由 src/ 定義的符號」）不放進任何目的檔：rel32 或 LE fixup 的目標
是其中一個時，產生該符號名稱的 EXTDEF（`resolve_le_target()` 的 `AIL_to_src`、`AIL_to_src_data`，
rel32 判定檔的 `AIL_to_src`）。名稱是封閉的清單，位址在執行時取自 Ghidra 的匯出；清單中有名稱在 Ghidra 找不到、
或同時出現在程式庫的清單（`ail_inventory.json`）時，`bin_to_omf.py` 直接失敗。
