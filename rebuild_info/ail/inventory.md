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

## 沒有 log 的公開函式

下列公開函式不寫 log，直接轉到組語模組（下方「原版的模組」的 `ail_low`）裡名稱帶 `_inner` 的本體。除了 `AIL_restore_interrupts`
（推入參數、呼叫、返回，14 byte），都只有一條 5 byte 的 `JMP`。

| 位址 | 名稱 | 本體 | 行為 |
|---|---|---|---|
| 0x37D1A | `AIL_lock` | `AIL_internal_lock_inner`（0x3E724） | 計時器 callback 的鎖定計數加 1 |
| 0x37D1F | `AIL_unlock` | `AIL_internal_unlock_inner`（0x3E731） | 計數減 1 |
| 0x37F86 | `AIL_disable_interrupts` | `AIL_internal_disable_interrupts_inner`（0x3ED58） | 回傳 EFLAGS 並關中斷（`PUSHFD; POP EAX; CLI; RET`） |
| 0x37F8B | `AIL_restore_interrupts` | `AIL_internal_restore_interrupts_inner`（0x3ED5C） | 還原傳入的 EFLAGS |
| 0x3810E | `AIL_background` | `AIL_internal_background_inner`（0x3EEDA） | 回傳計時器中斷的重入計數，大於 0 表示正在中斷裡 |

名稱的依據是 AIL 3 的標頭檔 `AIL.H`（公開流傳的 3.03 版，<https://github.com/expenses/thief2_src/blob/master/h/ail.h>）的
「Low-level support services」一組。它的宣告次序與原版公開函式的位址次序相同，參數與行為也相符：

| 標頭檔的次序 | 原版的位址 |
|---|---|
| `AIL_lock`、`AIL_unlock` | 0x37D1A、0x37D1F |
| `AIL_get_real_vect`、`AIL_set_real_vect` | 0x37D24、0x37E0F |
| `AIL_set_USE16_ISR`、`AIL_restore_USE16_ISR` | 0x37E88、0x37F12 |
| `AIL_disable_interrupts`、`AIL_restore_interrupts` | 0x37F86、0x37F8B |
| `AIL_switch_stack`、`AIL_restore_stack` | 在這個位置沒有公開函式 |
| `AIL_call_driver`、`AIL_delay`、`AIL_background` | 0x37F99、0x380A1、0x3810E |

`AIL_disable_interrupts` 與它的本體是程式庫的函式，不是 CRT 的：除了上面的次序，0x37F86 沒有對齊到 4，與前後的程式庫函式之間沒有空隙，
所以屬於同一個目的檔；0x3ED58 夾在組語模組的中間，與前後的函式之間也沒有空隙；Watcom 9.5a 的程式庫裡找不到連續的 `9C 58 FA C3`。

原廠的檔名與本體的原廠名稱沒有證據，`_inner` 是這裡取的名稱。

## 原版的模組

原版程式碼中，程式庫的函式分成六段，段與段之間是 CRT 的函式，或連結器補的 0。每一段的函式與資料是一起連結的，
所以重建版的程式庫就分成這六個目的檔。目的檔的名稱是這裡取的；第四、第五段內各有兩組鎖定／解鎖函式，可能原本各是兩個檔案，
但中間沒有別的東西，分不分開結果都相同。

| 目的檔 | 程式碼 | 內容 |
|---|---|---|
| `ail_api` | 0x3783C～0x3C6F8 | 公開函式與 log |
| `ail_low` | 0x3E724～0x3F11A | 組語：計時器中斷、中斷向量、延遲 |
| `ail_drv` | 0x3F190～0x3FB0E | 驅動程式的載入、INI、初始化 |
| `ail_dig` | 0x3FDB0～0x41DB6 | 數位音效 |
| `ail_mdi` | 0x41DC0～0x45CC2 | XMIDI 與音色 |
| `ail_mix` | 0x47638～0x4962D | 組語：mixer 與它的兩張表 |

資料依同樣的先後分布在三個區段（`CONST`、`_DATA`、`_BSS`）。切分的方法見 `omf_emit_rules.md`「R-7」。

## 鎖定的記憶體

程式庫以 `VMM_lock_range`、`VMM_lock` 鎖定中斷期間會用到的程式碼與資料，解鎖函式用同樣的範圍。範圍以兩個符號、或起點加大小指定，
兩端都算在內（`program_info/ail.md`），所以多半會多鎖下一個變數的第一個 byte，實際鎖到什麼由連結後的排列決定。

重建版 80 個呼叫的範圍，內容與原版逐 byte 相同（指令與指標中隨連結改變的位址除外，指向的對象相同）：起點與終點落在同一個函式或變數的同一個位置，長度相同，中間的函式、資料與對齊填充
的次序相同。`tools/ail_extract/verify_lib.py --exe` 逐一列出並比對，是改動程式庫或連結排列時的關卡（`../verification.md`）。

`AIL_internal_register_mix_globals` 鎖定的 mixer 變數 0x538A0～0x538C0，最後一個 byte 是 CRT 的
`data_crt_math_function_name_ptr_table` 的第一個 byte。重建版也是如此，靠的是連結時取用程式庫模組的次序（`../link/wlink_settings.md`「`reference`」）。

程式庫以外的呼叫者是 `src/ail/dllload.c` 的 `MEM_alloc_lock`、`MEM_free_lock`、`MEM_alloc_DOS`，與 `src/audio/audio.c` 載入音樂時的
`fd2_set_bgm_track_with_fade`。它們鎖定當場配置的緩衝區；計算起點與長度的指令與原版相同，範圍與連結的排列無關。

DPMI 以 4 KB 的頁為單位鎖定，所以範圍頭尾兩頁中的其他內容也會一起鎖住，那些內容由載入位址決定。鎖定的呼叫合起來，兩邊都蓋到
程式碼物件的 17 頁與資料物件的 3 頁（以連結位址計算；載入時物件對齊到頁），但是同一段程式碼在頁中的位移不同，頭尾兩頁裡的鄰居也就不同。
與原版相同的是指定的範圍，不是整頁的內容；中斷中用到的程式庫函式與可寫變數都在指定的範圍內；
兩邊同樣沒有指定鎖定的是 `AIL_internal_sequence_timer_isr` 用到的一個錯誤訊息字串（0x514AC）與 CRT 的 `memmove`。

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
- 預設偏好設定（`AIL_internal_init_runtime_defaults`），最後以 `JMP` 接到計時器中斷的安裝（`AIL_internal_install_timer_isr`）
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

鎖定的範圍從 Table A 的起點到 `AIL_internal_register_mix_globals` 自己：兩張表在前，finaliser、inner mixer 與 dispatch 函式在中間。
執行期的依據是 `tools/ail_extract/sound_run.py`：開音效卡時，兩邊傳給 `VMM_lock_range` 的兩個位址都落在這兩處、範圍一樣大，
計時器中斷也都經 Table B 呼叫到 inner mixer。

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

data item 的涵蓋範圍取自 Ghidra 的 `data_ail_*` 與 `ail_*` 標籤。同一個模組的兩筆之間，原版的對齊填充照樣保留；
夾在兩個模組之間、屬於 CRT 的資料不進程式庫。

下列兩處緊鄰程式庫的資料或只被程式庫引用，但屬於 CRT，由 CLIB3S 的目的檔與引用它們的指令判定：

- 字元分類表 `_IsTable`（`data_crt_IsTable`，0x51840，257 byte）：與 CLIB3S 的 `istable` 模組逐 byte 相同。程式庫有五條指令
  讀它，重建版以外部符號引用。
- `data_ail_startup_asctime_buffer`（0x5417C，32 byte）之後的 0x5419C、0x5419D：`_nmalloc` 與 `_nfree` 寫入 0x5419C 的指令，在
  目的檔裡引用的是 `heapmod` 模組的 `__nheap_clean`；該模組的 `_BSS` 正好是這兩個 byte。

逐一比對後，程式庫的內容與排列沒有差異，連結後與原版不同的只有兩件事，都不影響鎖定的內容與執行結果，也不處理：

- 資料與 8 的倍數的相對位置：與 4 的倍數的相對位置每筆都和原版相同，與 8 的倍數的則不保證，由前面的遊戲與 CRT 資料的總長度決定。
  Watcom 的資料區段只對齊 4，程式庫也沒有要求 8 byte 對齊的指令。
- 程式庫的六個模組之間夾著的程式碼，次序與大小和原版不同。原版夾在這裡的都是 CRT 模組，沒有遊戲函式，次序可以由位址讀出。
  已決定不重現：它不影響鎖定範圍、遊戲機器碼或已知的行為，而專案只要求行為一致，不追求版面相同。依 wlink 取用模組的規則推算，
  在連結設定列出 28 個 `reference` 可以讓定位得出的模組次序與原版相同；這個推算沒有用 wlink 實測，而且
  `fltused` 與 `dosseg` 兩個模組沒有可供定位的程式碼或資料。現有的兩個 `reference` 是為了鎖定範圍（`../link/wlink_settings.md`）。
  鎖定範圍都不含這些模組；跨出一個模組的只有資料的五個呼叫，多出的一個 byte 屬於哪個變數已經與原版相同。

link 階段 extern 解析分工：

- AIL 對 AIL 的 rel32 與 mid-fn alt-entry label（`L_<fn>_alt_<off>`）在 `ailv3.lib` 內解析。
- AIL 對 `DLLLOAD.C` 模組的引用是外部符號，由連結程式庫的程式自己編譯的 `src/ail/dllload.c` 解析（清單見 `calling_convention.md`「由 src/ 定義的符號」）。
- AIL 對 CRT 的 extern 與 `data_crt_*` extern 留到 wlink 以 CLIB3S 9.5a 解析。

lib 打包腳本、workspace 輸出位置、module / dictionary symbol 清單與 pack
後自洽性檢查見 `tools/ail_extract/_index.md`。
