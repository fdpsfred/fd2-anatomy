# AIL calling convention 與 ABI

AIL vendor library 在 FD2.LE 中的 calling convention 例外和 client header
對策。完整 function inventory 見 `inventory.md`。

## `__watcall` 例外（少數 fn）

部分 AIL function 違反 Watcom 9.5a `__cdecl` EBX preservation 約定（內部用
EBX 為 loop counter，prologue 無 `push ebx` / epilogue 無 `pop ebx`），且
整個 fn 簽名用 register-pass convention（args 在 EAX/EDX/EBX 而非 stack）。
client C declaration 應標 `__watcall` 而非 `__cdecl`。

Watcom 9.5a **不認** `__watcall` 為 inline keyword（OpenWatcom 才加），
所以 `ailv3.h` 對 `__watcall` fn 不 emit cc keyword（用 Watcom default
register-cc）；對 `__cdecl` fn emit `__cdecl` keyword。

`__watcall` fn 清單透過 Ghidra MCP 即時取得：
```
search_functions(name_pattern="^AIL_")  # 過濾 cc == __watcall
```

## Caller-saved 暫存器 clobber convention

AIL 的 helper 內部 clobber EBX 卻不 push/pop（vendor optimizer 移除了 wrapper
不用到的 push），而且身為一般呼叫，也會破壞 volatile 的 EAX/ECX/EDX。client 端
是否出錯，取決於它用哪種 calling convention：

- `-3r`（register-cc，`test_audio.c` 採用）：EAX/EBX/ECX/EDX 本來就是
  傳引數的 volatile 暫存器，編譯器一定把跨呼叫存活的值放到 ESI/EDI/EBP（AIL 有
  保留），所以即使只標 `modify [ebx]` 也安全。
- `-3s`（stack-cc，**FD2 遊戲採用**；`tau.c` 的 FD2 usage-scenario 自我測試亦以 -3s 編譯）：
  EBX 預設是 callee-saved，編譯器會把跨呼叫
  存活的值放進它，AIL 破壞 EBX → 該值損毀。**而且 Watcom 把 modify list 當「精確
  集合」解讀**——只寫 `modify [ebx]` 反而會讓編譯器誤以為 EAX/ECX/EDX 被保留，
  污染只是從 EBX 搬到 EDX/ECX，沒有真正修好（已用三個 pragma 變體實測證實）。

**Fix**：`gen_ailv3_h.py` 對每個 public AIL fn emit：

```c
extern <ret> __cdecl AIL_<fn>(<args>);
#pragma aux AIL_<fn> "*" modify [eax ebx ecx edx];
```

- `"*"` 抑制 cdecl 預設的 `_` prefix/suffix 對 PUBDEF 名（讓 lib EXTDEF 對得上）
- `modify [eax ebx ecx edx]` 列出全部四個 caller-saved 暫存器，在 `-3r` 與 `-3s`
  下都正確；少列任何一個在 `-3s` 下都會把污染轉移到沒列的那顆暫存器
- cc keyword 的選擇依前節 `__watcall` / `__cdecl` 區分（`__watcall` fn 不 emit
  keyword，用 Watcom register-cc 預設），`modify` clobber list 則不分 cc 一律套用

FD2 遊戲端的 `src/include/audio.h` 直接 `#include "ailv3.h"`，所以這份 clobber
資訊對遊戲所有 AIL 呼叫生效（`fd2_play_sfx_with_handle` 把 sample offset 跨
`AIL_init_sample` 存活，正是靠它才不被破壞、避免 SFX 靜音）。

## Handle 與 buffer-pointer 型別

`ailv3.h` 定義 7 個 opaque handle typedef（Miles SDK convention）：

| Typedef | 底層型別 | 來源 API |
|---|---|---|
| `HDIGDRIVER` | `void *` | `AIL_install_DIG_*` |
| `HMDIDRIVER` | `void *` | `AIL_install_MDI_*` |
| `HSAMPLE` | `void *` | `AIL_allocate_sample_handle` |
| `HSEQUENCE` | `void *` | `AIL_allocate_sequence_handle` |
| `HTIMER` | `unsigned int` | `AIL_register_timer` |
| `HDRIVER` | `void *` | `AIL_install_driver` |
| `HWAVESYNTH` | `void *` | `AIL_create_wave_synthesizer` |

多數 handle 底層都是 `void *`：Ghidra 確認 AIL 內部把 handle 當指標
dereference（`AIL_allocate_sample_handle` 回傳 slot 指標；worker
`AIL_internal_set_sample_address_inner @ 0x41250` 對 sample handle 寫
`[handle+8]=address`）。遊戲端對應的 handle 全域
（`data_fd2_audio_sfx_sample_handle_0/1`、driver / sequence handle）因此也用
`void *`。`HTIMER` 例外用 `unsigned int`——它在 Miles 是 timer-slot 索引而非
指標；Watcom 32-bit flat model 下 `int` 與 `void *` 都是 32-bit，底層表示可
互換。

buffer-pointer 型參數（如 `AIL_init_sequence` 的 XMI data、`AIL_set_sample_address`
的 sample 位址）則在 `ailv3.h` 用 `unsigned int` 而非 `void *`：FD2 的 resource
層（`fd2_load_dat_resource`）一律用 32-bit 值（`uint32`）表示載入緩衝的指標，
client 照此傳遞，配 `unsigned int` 才不噴 W113，也不必把 `void *` 擴散進整個
resource 層。handle 用 `void *`、data buffer 用 `uint32`，這個區分是刻意的。

## 由 src/ 定義的符號

`ailv3.lib` 引用、但不在程式庫內的符號有兩組，都由 FD2 的 src/ 以 C 定義；程式庫對它們的引用（rel32 與 LE fixup）
在 `.obj` 中是外部符號。名單的正本是 `tools/ail_extract/src_pool.py`。

| 定義檔 | 符號 | 說明 |
|---|---|---|
| `src/ail/dllload.c` | `MEM_use_malloc`、`MEM_use_free`、`MEM_alloc_lock`、`MEM_free_lock`、`MEM_alloc_DOS`、`MEM_free_DOS`、`VMM_lock_range`、`VMM_unlock_range`、`VMM_lock`、`VMM_unlock`、`DLL_size`、`DLL_load`、`FILE_error`、`FILE_size`、`FILE_read`、`FILE_write`、`FILE_append`，以及資料 `MEM_alloc`、`MEM_free` | 程式庫隨附的支援模組 `DLLLOAD.C` 的 17 個公開函式與兩個配置函式指標（static 的 `DLL_read` 模組外無法引用）。各函式的行為見 `program_info/ail.md` |
| `src/crt/crt.c` | `crt_equivalent_get_eflags`、`crt_equivalent_get_eflags_thunk` | 讀 EFLAGS 並關中斷（`PUSHFD; POP EAX; CLI; RET`）與跳到它的 5 byte `JMP`；CRT 等價論證見 `../crt/symbol_inventory.md` |

程式庫實際引用的是其中的 `MEM_alloc_lock`、`MEM_free_lock`、`MEM_alloc_DOS`、`MEM_free_DOS`、`VMM_lock_range`、
`VMM_unlock_range`、`VMM_lock`、`VMM_unlock`、`FILE_size`、`FILE_read`、資料 `MEM_alloc`、`MEM_free`，以及兩個 `crt_equivalent_get_eflags*`。

連結 `ailv3.lib` 的程式（FD2 本身，或獨立的測試程式）要自己編譯這兩個 C 檔：

- `MEM_alloc`、`MEM_free` 在 `dllload.c` 以 CRT 的 `malloc`、`free` 為初值，不需要在 `AIL_startup` 之前另外設定。
- `DLLLOAD.C` 的函式以 `cdecl` 的方式被程式庫呼叫（堆疊傳參、呼叫者清除、被呼叫者可以改動 `EBX`）；`src/include/ail.h` 的原型
  各帶一行 `#pragma aux <函式> modify [eax ebx ecx edx];`，符號名稱不加底線。編譯設定（關掉堆疊探測、`-4s`）與依據見
  `../original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」。
- 兩個 `crt_equivalent_get_eflags*` 不能帶堆疊探測，原因見 `../link/wlink_settings.md`。
