# AIL library inventory

FD2 的音效系統使用 Sonic Foundry 的 **Miles Sound System** (AIL = Audio
Interface Library)，是 1990 年代 DOS 遊戲業界標準 (Warcraft II / Fallout /
Command & Conquer 等用同一套)。所有 `AIL_*` 函式從 AIL3DIG / AIL3MDI 靜態
library 連進 FD2.LE。

`SETSOUND.EXE`（FLAME2 目錄裡的工具）就是 AIL 的設定程式，把選好的
驅動程式寫進 `MDI.INI` 與 `DIG.INI`。

本檔記錄 FD2.LE 內 AIL ecosystem 的 inventory 分類規則、靜態鏈接 thunk
配對、命名規約、library 邊界、dead 判定方法。FD2 自寫的 game-side audio 層
（BGM dispatcher、SFX trigger）見 `program_info/audio.md`。

## 重建目標：完整 AIL library reproduction

ailv3.lib rebuild 的目標是**完整重現 Miles AIL3DIG / AIL3MDI vendor lib
功能**，而不是「functional-identical 到 FD2.LE binary」。這代表：

- **所有 Ghidra 內 `AIL_*` 命名的 function 都納入 lib**（含 FD2 game 沒呼叫
  的 vendor public API）
- **不做 dead-fn 排除**——即使某 fn entry/body 在 FD2.LE 內 0 xref，仍是
  vendor lib export surface 的一部分，client 可呼叫
- AIL data items 同原則：全部納入 vendor lib，不依 FD2 reachability 排除

## AIL function inventory（透過 Ghidra MCP 即時取得）

當前 AIL ecosystem 的完整 function set 透過 Ghidra MCP 即時 dump：

```
mcp__ghidra__search_functions(name_pattern="^AIL_")
```

不在 KB 中維護人寫的具體 count / 具體 fn name list — 任何具體列舉都會隨
Ghidra 後續 audit / rename / boundary fix 失效。命名前綴分群：

| 群組 | 命名規約 | 性質 |
|---|---|---|
| 公開 API | `AIL_*`（不含 `AIL_internal_` 前綴）| client 端 `extern` 可呼叫；多數含 self-print `fprintf(log, "AIL_xxx(...)\n", ...)` debug log gate |
| 內部 helper / inner worker | `AIL_internal_*` | vendor lib 內部，不出 public header；多數為 `AIL_xxx_inner` 對應某個 public wrapper 的實作 |
| DIG mixer dispatch table callbacks | `AIL_internal_mix_finalize_<idx_hex>` / `AIL_internal_mix_loop_<idx_hex>` | indirect dispatch via 兩個 pointer table（見下方 DIG mixer dispatch tables 段）|

`AIL_*` 命名涵蓋整個 vendor lib code (AIL3DIG + AIL3MDI 兩個靜態 .obj 合
集)。pool 歸屬透過 `tools/program_analysis/build_call_graph.py`
`categorise()` 機械決定。

## AIL 函式辨識方式（self-print log gate pattern）

每個 **AIL 公開 entry-point** 啟動時會走 `AIL_DEBUG` flag 檢查並印出
`"AIL_<name>(args)\n"` 的字串，binary 內這些 fprintf format strings 可精確
定位每個 entry function 的命名。vendor library 內部 helper 也有部分含 log
print（vendor-internal logged API），其 fmt string 含 `"AIL_xxx(...)\n"`
模式但 FD2 source 端不直接呼叫。

每個 entry-point 的命名取自它啟動時 `AIL_internal_log_print_timestamp_prefix(...)`
+ `fprintf` 印出的 debug 字串；當函式 body 含多個 AIL 字串引用時，以
entry-point 第一條 printf 為準。

AIL 內部 helper（ISR / timer / mixer / sequence worker 等沒有 debug printf
字串者）依 callees / data ref / 結構命名為 `AIL_internal_<descriptor>` 或
`AIL_internal_<X>_inner`，不留 `_helper_<addr>` 形式 placeholder。

逆向目標是辨認 AIL 層的邊界：看到 FD2 遊戲邏輯呼叫
`AIL_start_sequence(seq_handle)` 就理解意圖即可，AIL 內部邏輯不深究
(vendor SDK 文件可查)。

## Dead 判定方法（資訊性，不影響 lib 納入）

「dead」在本 KB 定義為「FD2.LE binary 內無任何 instruction / data fixup
引用該 function 的 entry 或 body」。以 Ghidra ReferenceManager 四軸判定：

| Axis | 來源 |
|---|---|
| entry xref | `get_function_xrefs(addr=entry)`，計入 call / jump / data / indirect |
| body inbound xref | `getReferencesTo(addr)` for addr ∈ (body − entry)，濾掉 fn 自身內部的來源 |
| mid-fn rel32 jump | mid-fn alt-entry 明細內 `target_within_fn == fn_name` 的項（明細重生見 `tools/ail_extract/_index.md`）|
| LE FIXUP data ref to fn ptr | LE fixup 表內 target 落在 fn body 的項（LE fixup 資料重生見 `tools/program_analysis/data_audit/_index.md`）|

四軸全 0 即 dead，任一軸 > 0 即 alive。此判定純屬資訊性：dead fn 仍納入
`ailv3.lib`（依「完整 lib reproduction」目標）。

## Alignment NOP fn boundary（Watcom 9.5a hot-fn alignment）

Watcom 9.5a 把某些 hot function（多為 ISR / driver entry）的 entry 對齊到
16-byte 邊界（`entry & 0xF == 0`），在前一個 fn 結束處與該 entry 之間插入
alignment NOP padding。這些 NOP block 建為獨立 function、歸 `binary_artifact`
pool（`binary_artifact_align_nop_<addr>`）；NOP encoding 表（6-byte
`8D 80 00 00 00 00` / 6-byte `8D 92 00 00 00 00` / 3-byte `8D 40 00` /
2-byte `8B C0` 等）見 `rebuild_info/equivalence/pool_classification.md`
「Compiler alignment NOP」段。

判定某段 byte 是否為 alignment NOP，須以 `read_memory` 的實際 byte 對照
encoding 表，**不可從 Ghidra mnemonic 推**——同 mnemonic 可能對應多種
encoding（2/3/6 byte），只有特定 encoding 才是 Watcom alignment NOP。

當 Ghidra 自動分析誤把 alignment NOP 併進 AIL fn body（使 entry 假性落在
padding 起點）時，須拆開 fn boundary、把 padding 各自建為 `binary_artifact`
fn；操作步驟見 `tools/ail_extract/_index.md`。

## Static-link thunk + body pairs

部分 AIL helper 因 AIL3DIG 與 AIL3MDI 兩個靜態 .obj 各帶一份而被連結兩次。
一個是 **5-byte JMP thunk**（指向另一個的位址），一個是**完整 body**
（PUSH/INC global/POP/RET）。兩份位於不同 address，bodies 不同
（thunk vs full impl）。當前已知的 thunk + body pair list 透過 Ghidra MCP
即時取得（搜尋 `AIL_internal_log_lock_*` / `AIL_internal_get_isr_lock_count*`
等系列即可看到 `_<addr>` 後綴的 body 與無後綴的 thunk）。

Body 端加 `_<addr>` 後綴是為了在 Ghidra 命名空間中區分 thunk 與 body
（兩者都歸 `AIL_internal_*` 而非公開 `AIL_*`，因為 vendor 內部 helper
性質）。emit pipeline 連結 Watcom AIL3DIG/AIL3MDI 後，這兩份依靜態 link
順序自然出現 in-binary，FD2 source 端不重 emit。

## Vendor-internal AIL public API (logged wrapper + inner pair)

AIL3DIG / AIL3MDI 靜態 library 內含大量「FD2 source 端不直接呼叫，但
vendor library 內部呼叫鏈會走到」的 logged public API，每個 wrapper 自
帶 `"AIL_<name>(args)\n"` log printf + 對應 `AIL_<name>_inner` 實作。

判定方式：搜尋 `AIL_*` 命名且 body 內含 `fprintf(log, "AIL_xxx(...)\n",
...)` 的 self-print pattern，即為 logged public API。其對應 inner 命名為
`AIL_<name>_inner`（如有獨立 inner function）或共享某個已命名 vendor
helper。

完整 pair list 透過 Ghidra MCP 即時 dump：

```
mcp__ghidra__search_functions(name_pattern="^AIL_.*_inner$")
```

外層 logged public wrapper 與 inner 配對由各自 plate comment 紀錄
（wrapper plate 標 fprintf 模板與 inner addr / inner plate 反向指向
wrapper）。emit pipeline 階段這些函式全由 vendor relink 解析，不需要
FD2 自寫實作。

## AIL 內部 helper 函式（命名分群）

AIL library 內部 helper、ISR / timer / mixer / sequence worker。命名以
「entry function 對應 worker → `_inner` 後綴」與「私有功能 → 動詞短語」
為原則。所有這些 helper 在 emit pipeline 階段不會以 FD2 source 形式重新
輸出，**Watcom linker 直接 link AIL3DIG / AIL3MDI** 即可解析。下列分類用
於閱讀導引，非 strict subsystem boundary（多數 helper 會被多個 entry-point
共用）。

### Public entry-point inner workers (`*_inner` 後綴)

每個 public AIL function 多半把實作切到一個 inner worker，public function
只負責 debug printf + 參數轉發。常見 pattern：

```c
ret_type AIL_xxx(args) {
    if (AIL_DEBUG) fprintf(log, "AIL_xxx(args)\n", ...);
    return AIL_xxx_inner(args);
}
```

涵蓋 sample / sequence / timer / driver / channel / preference / install
各類 setter / getter / lifecycle API 的 inner pair。

### Initialization & state globals

- once-only init guard `AIL_internal_init_globals_once`
- 預設偏好設定與計時器中斷的安裝（`AIL_internal_init_runtime_defaults`）
- 中斷期間用到的記憶體的 DPMI 鎖定（`AIL_internal_dpmi_lock_state_arrays` /
  `_dpmi_lock_mdi_state_arrays` / `_dpmi_lock_dig_mixer`）
- state global register helpers (`AIL_internal_register_state_globals` /
  `_register_mix_globals`)
- INI driver-config 解析路徑 (`AIL_API_read_INI` +
  `AIL_internal_API_read_INI_inner`)
- Timer-slot 配發 (`AIL_register_timer` + slot table)：slot 表宣告 16 格，但
  `AIL_internal_register_timer_inner @ 0x3eee6` 的分配迴圈 bound `< 0x3c` 只填 slot 0..14。
  slot 15（offset 0x3c）留給程式庫自己：`AIL_internal_timer_isr_master @ 0x3e73e` 的 accumulate 迴圈掃
  16 格（`< 0x40`）、dispatch 迴圈只掃 15 格（`< 0x3c`），`data_ail_timer_slot_pending_trigger_count_16
  @ 0x52B54` 的第 16 格（0x52B90）不為 0 時，ISR 減 1 後改跳到原本的 INT 8 處理常式（0x3E7FE-0x3E840）。

### Logging & ISR re-entry guard

- log lock acquire / release 對 (有 thunk + body pair，static-link 帶 2 份)
- log timestamp prefix / nesting decrement
- ISR re-entry counter

### Timer / PIT helpers

- 8254 PIT divisor 設定
- frequency → divisor 轉換 inner (`AIL_internal_set_timer_divisor_inner`)
- VGA vertical retrace 同步 busy-wait
- IRQ vector 還原

### DIG mixer / playback engine

- DIG driver 一次性設定 chain (`AIL_internal_dig_driver_setup_full` 等)
- per-sample runtime 控制 (pitch bend / volume / pan)
- DMA buffer 清 0
- pan + volume → 8-bit/16-bit lookup table 建表
- mixer dispatch (`AIL_internal_mix_dispatch_format` /
  `AIL_internal_mix_dispatch_sample`)

### DIG mixer dispatch tables + callbacks

兩個 function-pointer dispatch table 各 128 entries × 4 bytes，被
`AIL_internal_register_mix_globals` 用 `VMM_lock_range` lock 住整個
mix-loop code+data 區段（DPMI page-lock 保證 ISR ctx 不缺頁）。Layout：

| Table | base 標籤 | 角色 |
|---|---|---|
| A | `data_ail_dig_mixer_format_finaliser_dispatch_table_a` | 把 mix accumulator 寫到 driver 輸出 buffer 的 per-output-format finaliser；entry size 4B; 部分 entry NULL（不支援格式組合）|
| B | `data_ail_dig_mixer_run_dispatch_table_b` | 讀 source PCM、依 per-channel volume table 縮放、累加進 mix accumulator 的 inner mixer，每次呼叫處理一整段連續取樣；entry size 4B; 部分 entry NULL |

兩 table 共用 `data_ail_mix_format_flags` 為 7-bit index。

鎖定的範圍從 Table A 的起點到 `AIL_internal_register_mix_globals` 自己，靠的是這些內容在程式碼物件中的排列：兩張表在前，
finaliser、inner mixer 與 dispatch 函式在中間。重建版的程式庫保留同一個排列（`omf_emit_rules.md`「R-7」），所以範圍的內容與
原版相同。執行期的依據是 `tools/ail_extract/sound_run.py`：開音效卡時，兩邊傳給 `VMM_lock_range` 的兩個位址都落在這兩處、範圍一樣大，
計時器中斷也都經 Table B 呼叫到 inner mixer。

程式庫其他呼叫 `VMM_lock_range`、`VMM_lock` 與對應解鎖函式的地方，範圍的內容也都與原版相同
（`tools/ail_extract/verify_lib.py --exe` 逐一列出），除了下列兩處：

- `crt_equivalent_get_eflags_thunk`（0x37F86）與它跳到的 `crt_equivalent_get_eflags`（0x3ED58）。原版夾在程式庫的函式之間，
  分別在 `AIL_internal_init_globals_once` 與 `AIL_internal_register_state_globals` 鎖定的範圍內；重建版由 `src/crt/crt.c`
  定義（`calling_convention.md`「由 src/ 定義的符號」），連結在遊戲的程式碼中，不在任何鎖定的範圍內。
  `AIL_internal_audio_mix_isr` 與 `AIL_internal_driver_timer_isr` 在中斷中呼叫它們，所以依 asm 推論，只有 DPMI 主機會把記憶體
  換出到磁碟時才可能有影響，沒有實測。
- `AIL_internal_register_mix_globals` 另外鎖定 mixer 的變數 0x538A0 到 0x538C0，兩端都算在內，所以最後一個 byte 已在變數之後。
  原版那裡是 CRT 的 `data_crt_math_function_name_ptr_table`，重建版是程式庫的下一個變數 `data_ail_log_timer_handle`；
  中斷中的 mixer 不讀那個 byte。

程式庫以外的呼叫者（`src/ail/dllload.c` 的 `MEM_alloc_lock`、`MEM_free_lock`、`MEM_alloc_DOS`，與 `src/audio/audio.c` 載入音樂時）
鎖定的是當場配置的緩衝區，範圍由配置的位址與大小決定，與連結的排列無關。

callback 命名規約：

- Table A entry [idx]: `AIL_internal_mix_finalize_<idx_2digit_hex>`
- Table B entry [idx]: `AIL_internal_mix_loop_<idx_2digit_hex>`

每個 callback 的 plate comment 註明所屬 table / idx / dispatch 函式 /
DPMI lock 範圍。callback semantic 為 inline PCM format converter (XOR
0x80/0x8000 sign flip、saturation clip、stereo↔mono pack/unpack、
8↔16 bit 轉換、stereo volume table lookup + accumulate)。

### MDI / sequence engine

- MDI driver 設定 chain
- MIDI byte 送出 driver (`AIL_internal_midi_send_message` /
  `_midi_flush_pending`)
- sequence event 處理 (`AIL_internal_sequence_controller_write` /
  `_sequence_handle_midi_event`)
- channel state 操作 (silence / reset / restore / release inner)

### XMIDI 解析

- EVNT chunk 搜尋
- variable-length quantity 解
- meta-event (tempo / loop) 處理

## DOS-side driver 檔案

這些檔案隨遊戲附送，執行時由遊戲載入，不是程式庫的一部分：

- 驅動程式 `.MDI` 與 `.DIG` 的清單與用途見 `program_info/audio.md` 的「隨遊戲附的音效驅動程式」。
- 音色庫 `SAMPLE.AD`、`SAMPLE.OPL`、`SAMPLE.BNK`，以及 `AILDRVR.LST`、設定程式與 INI 檔，見 `resource_info/overview.md` 的「Miles 音效程式庫的檔案」。

## Library 邊界

AIL 函式在 `.object1` 內 **不是** 連續區段——Watcom linker 把 AIL code 與
FD2 game / Watcom CRT interleave，[[project_function_interleave]] 描述同
現象。分類只能靠命名前綴 + caller/callee + content evidence，**不能用
address range 判定**。具體 AIL fn 邊界透過 Ghidra MCP
`search_functions(name_pattern="^AIL_")` 即時取得。

程式庫隨附的支援模組 `DLLLOAD.C`（原版 `0x36107`～`0x36AE6` 的 18 個函式：`MEM_*`、`VMM_*`、`DLL_*`、
`FILE_*`，與全域 `MEM_alloc`、`MEM_free`、`disk_err`）不在這個邊界內。原廠以 C 原始碼提供它、由使用程式庫的程式
自己編譯，所以它不用 `AIL_` 前綴、不進 `ailv3.lib`，重建版以 `src/ail/dllload.c` 編譯
（模組做什麼見 `program_info/ail.md`，判定依據見 `../original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」）。

## ailv3.lib build artifact

AIL 重建打包成一份 static library `ailv3.lib`：所有 `AIL_*` function（含 FD2 未呼叫的 vendor public 與
internal stub）加上所有 AIL data item；`AIL_*` 與 `AIL_internal_*` 符號全 PUBDEF。

data item 的涵蓋範圍取自 Ghidra 的 `data_ail_*` 與 `ail_*` 標籤，沒有這兩種標籤的 byte 不進程式庫：
字串之間 1～3 byte 的對齊填充，以及夾在 AIL 資料之間、屬於 CRT 的 387 模擬器緩衝區
（`data_crt_387_emulator_sysreg_buffer` @ 0x53730，64 byte）。

link 階段 extern 解析分工：

- AIL 對 AIL 的 rel32 與 mid-fn alt-entry label（`L_<fn>_alt_<off>`）在 `ailv3.lib` 內解析。
- AIL 對 `DLLLOAD.C` 模組與 `crt_equivalent_get_eflags`、`crt_equivalent_get_eflags_thunk` 的引用是外部符號，
  由連結程式庫的程式自己編譯的 `src/ail/dllload.c`、`src/crt/crt.c` 解析（清單見 `calling_convention.md`「由 src/ 定義的符號」）。
- AIL 對 CRT 的 extern 與 `data_crt_*` extern 留到 wlink 以 CLIB3S 9.5a 解析。

lib 打包腳本、workspace 輸出位置、module / dictionary symbol 清單與 pack
後自洽性檢查見 `tools/ail_extract/_index.md`。
