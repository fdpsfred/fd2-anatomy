# OMF emit 規約

`bin_to_omf.py` emit `.obj` 時必須遵守的規約。違反會造成 wlink 後 silent
corruption（無 warning 但 runtime wild jump / dos4gw hang / hardware probe fail）。

## R-1: 區段用 Watcom 的名稱與類別

| 區段 | 類別 | 對齊 | 內容 |
|---|---|---|---|
| `_TEXT` | `CODE` | paragraph | 函式與原版放在程式碼物件的資料 |
| `CONST`、`_DATA` | `DATA` | dword | 有初值的資料 |
| `_BSS` | `BSS` | dword | 沒有初值的資料，只有長度 |

後三個都列進 `DGROUP`。自訂的段名（如 `AIL_CODE`）會落入獨立 selector，DS implicit 訪問的 imm32 base 不對 → wild access fault。

## R-2: `_BSS` 要在 `DGROUP` 裡

沒有初值的資料 emit 成類別 `BSS` 的 `_BSS`，不帶 LEDATA，並列進 `DGROUP`，wlink 就把它與 CRT 的 `_BSS` 接在一起，由 `_cstart_` 清成 0。
不在 `DGROUP` 裡的 BSS 會成為獨立的 selector，觸發 dos4gw unbounded page commit → DOSBox-X hang。

## R-3: LEDATA bytes 必須 zero at FIXUPP32 site

每筆 FIXUPP32（LOC=9）的 LEDATA 4 bytes 必須 overwrite 為 `00 00 00 00`。
wlink 用 **addend semantics**：`final = addend + target [- src - 4]`。
保留 binary-time disp32 會造成雙倍 offset → wild jump。

## R-4: mid-fn / mid-data PUBDEF 必須與 EXTDEF 對齊

`resolve_le_target()` 走 path 3（fn body 非 entry）或 path 4（data mid-array）
產生的 EXTDEF `L_<name>_alt_<off>`，target .obj **必須 emit 同名 PUBDEF**。
PUBDEF set 來自 3 個 source 的 union：midfn.jsonl + LE FIXUP + synth.jsonl。

## R-5: mid-data end-exclusive sentinel 也算 alt label

`VMM_lock_range(p1, p2)` 的呼叫者以 `start + size` 當 `p2`。
`d_addr + d_size` 是合法 alt-offset，emit PUBDEF `L_<data>_alt_<size>`。
`_record_mid_data` 條件含等號：`d_addr < tgt <= d_addr + d_size`。

## R-6: 全 fn entry 都 emit PUBDEF

不只 `AIL_*` public fn，所有 `AIL_internal_*` fn entry
都必須 PUBDEF — vendor binary 內 AIL fn 互相 cross-fn rel32 reference。
漏 PUBDEF → wlink silent unresolved → EXE 內 garbage offset → wild jump。

client header 暴露名單由 `gen_ailv3_h.py` 的 name filter 控制。

## R-7: 依原版的模組切成目的檔，模組內原樣保留

程式庫以兩個符號或起點加大小指定要鎖定的記憶體（`inventory.md`「鎖定的記憶體」），鎖到什麼取決於連結後的排列，
所以每個目的檔的每個區段都是原版那一段的原樣：函式與資料的次序、彼此的距離、中間的對齊填充都不變。`_TEXT` 開頭補 0，
使每個位址除以 16 的餘數與原版相同。

切分的依據全部在執行時從 FD2.LE 與 Ghidra 的函式清單得出（`bin_to_omf.py` 的 `modules()`）：

- 程式碼：兩個函式之間有不屬於程式庫的函式，或者填充全部是 0（連結器補的；編譯器與組譯器以指令填充），就是新的模組。
- 一筆資料放在程式碼還是資料區段，由 FD2.LE 的物件表判定（executable 旗標），不看名稱。
- 資料：連結器把各模組的同名區段依模組的次序接起來。所以沿位址往上，一筆資料屬於引用它的模組中、從前一筆的模組算起的第一個；
  引用者只有更前面的模組時，就是下一個區段的開始。這樣剛好得出三個區段，順序是 `CONST`、`_DATA`、`_BSS`；
  程式庫沒有 `CONST2` 的資料。

模組數或區段數與預期不同時直接失敗。六個模組見 `inventory.md`「原版的模組」。

一筆資料被兩個相鄰的模組引用時（0x53604，計時器 ISR 的重入旗標），歸給哪一個沒有證據；兩個模組在 `_DATA` 相接，結果相同。

per-item mode 只保證資料放在程式碼還是資料區段，不保證次序。

## R-8: 同一個模組內的 rel32 直接寫成 literal

兩端都在同一個目的檔的 rel32 保留原版的位移，不 emit fixup。跳到別的模組的（程式庫的、CRT 的、src/ 的）用 EXTDEF 加 FIXUPP32，
目標必須是有符號的位置。R-3 只適用於有 fixup 的位置。一筆 fixup 的 4 byte 不可跨兩筆 LEDATA。

## OMF FIXUPP32 方法 B（mid-fn jump-into-middle）

Watcom 9.5a optimizer 做 tail merging — 多個 fn 共用尾段。per-fn .obj 下
此類跨 .obj mid-fn reference 透過方法 B 處理：

| | target .obj | caller .obj |
|---|---|---|
| PUBDEF | entry + `L_<fn>_alt_<offset>` 各一條 | — |
| EXTDEF | — | `L_<fn>_alt_<offset>` |
| FIXUPP32 | — | TARGT=6, P=1 (no displacement) |

命名規約：`L_<target_fn_name>_alt_<offset_hex_lower>`（hex 不含 0x，不 zero-pad，字母小寫）。

## CRT EXTDEF

AIL fn body 內 E8 disp32 CALL 到 CRT 的 target 對應 CLIB3S 9.5a 真符號
（lookup 在 `rebuild_info/crt/lookup_9.5a.json`）。9.5a 與原 binary 同版，
symbol name byte-identical，EXTDEF 直接解析。

CRT data extern（`data_crt_*` → Watcom `_<name>`）同理。

## 由 src/ 定義的符號的 EXTDEF

程式庫引用、而由 FD2 的 src/ 定義的函式與資料（`tools/ail_extract/src_pool.py`；清單見
`calling_convention.md`「由 src/ 定義的符號」）不 emit 進任何 `.obj`：rel32 或 LE FIXUP 的 target
落在其中一個時，emit 該符號名稱的 EXTDEF（`resolve_le_target()` 的 `AIL_to_src`／`AIL_to_src_data`，
rel32 判定檔的 `AIL_to_src`）。名稱是封閉的清單，位址在執行時取自 Ghidra 的 dump；清單中有名稱在 Ghidra 找不到、
或同時出現在 AIL inventory 時，`bin_to_omf.py` 直接失敗。
