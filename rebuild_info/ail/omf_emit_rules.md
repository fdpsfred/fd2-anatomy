# OMF emit 規約

`bin_to_omf.py` emit `.obj` 時必須遵守的規約。違反會造成 wlink 後 silent
corruption（無 warning 但 runtime wild jump / dos4gw hang / hardware probe fail）。

## R-1: Segment 名用 Watcom default

AIL .obj SEGDEF 名必須是 `_TEXT` (CODE) / `_DATA` (DATA)，不可用自訂名
如 `AIL_CODE`。自訂段名會落入獨立 selector，DS implicit 訪問的 imm32
base 不對 → wild access fault。

## R-2: BSS items emit 成 file-backed zero-init `_DATA`

`segment="bss"` 的 data 不走 OMF BSS class SEGDEF。改 emit `_DATA` class
+ `LEDATA32` 全零。standalone BSS selector 會觸發 dos4gw unbounded page
commit → DOSBox-X hang。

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

## R-7: 資料放在原版所在的物件，程式碼區段保留原版的排列

原版在程式碼物件中的 data item（函式的跳躍表、查表 `data_ail_dig_pitch_bend_freq_scale_table`、mixer 的兩張 dispatch table）
emit 進 `_TEXT`，其他的進 `_DATA`。屬於哪一邊由 FD2.LE 的物件表判定（executable 旗標），不看名稱。

程式庫以「從一個符號到另一個符號」指定要鎖定的記憶體（`VMM_lock_range`），所以 `_TEXT` 的內容必須照原版的位址順序：
`ail_code.obj` 是一個區段，函式的每段 body 與程式碼物件中的 data item 依原版位址排列，每一塊的位址除以 16 的餘數與原版相同
（區段本身對齊 paragraph），中間以 0 補齊。原版各塊之間是不會執行到的對齊填充或別的模組的函式，不屬於程式庫。

per-item mode 只保證區段，不保證順序，因為模組在 `_TEXT` 中的次序由 wlink 決定。

## R-8: 同一區段內的 rel32 直接寫成 literal

consolidated mode 的 `ail_code.obj` 中，兩端都在 `_TEXT` 的 rel32 直接填好位移，不 emit fixup；包括同一函式中跳到另一段 body 的
跳躍。R-3 只適用於有 fixup 的位置。一筆 fixup 的 4 byte 不可跨兩筆 LEDATA。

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
