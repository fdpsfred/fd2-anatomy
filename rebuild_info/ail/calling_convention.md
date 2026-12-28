# AIL 的呼叫慣例與標頭

使用 AIL 音效程式庫（`ailv3.lib`）的程式要遵守的二進位介面，以及標頭 `libs/ailv3/ailv3.h` 為什麼這樣宣告。
函式清單見 [`inventory.md`](inventory.md)。

## 原型不寫呼叫慣例關鍵字

110 個公開函式都從堆疊取引數、以不帶數字的 `RET` 返回，由呼叫者清除堆疊（`__cdecl`）。`ailv3.h` 的原型不寫 `__cdecl` 或其他呼叫慣例關鍵字，
原因見 [`src_conventions.md`](../src_conventions.md#c-編譯器接受的寫法)「C++ 編譯器接受的寫法」。

引用這份標頭的程式因此必須以堆疊傳遞的旗標編譯，預設的呼叫慣例才會正確：遊戲與 `tools/ail_extract/` 的測試程式 `tau.c` 用 `-3s`，
`src/ail/dllload.c` 用 `-4s`。以暫存器傳遞（`-3r`）編譯的程式不能用這份標頭。

## Caller-saved 暫存器 clobber convention

程式庫的函式保存 ESI、EDI、EBP，但會改動 EAX、ECX、EDX，多數也改動 EBX 而不還原：110 個公開函式中，81 個的本體有改寫 EBX 的指令，
另有 12 個經由它呼叫的程式庫函式改寫，其餘 17 個不改動。例如 `AIL_init_sample`（0x391D1）本身不碰 EBX，
它間接呼叫的 `AIL_internal_build_pan_volume_table` 在 0x3FEF6 覆寫 EBX。也有會保存 EBX 的內部函式，例如計時器的函式。

推論：這是 Watcom 的 `cdecl` 呼叫慣例的結果，它允許被呼叫者改動 EBX（見 [`watcom_abi.md`](../equivalence/watcom_abi.md#三種呼叫慣例)）。
公開流傳的 AIL 3.03 版標頭 `AIL.H` 把公開函式都宣告成 `cdecl`，與此相符。

以 `-3s` 編譯的程式預設認為被呼叫的函式會保留 EBX，可能把呼叫之後還要用的值留在裡面，所以 `ailv3.h` 的每個公開函式都帶一行 `#pragma aux`
（由 `tools/ail_extract/gen_ailv3_h.py` 產生）：

```c
extern <ret> AIL_<fn>(<args>);
#pragma aux AIL_<fn> "*" modify [eax ebx ecx edx];
```

- `"*"` 讓目的檔中的符號名稱與程式庫的公開符號完全相同，前後不加底線。
- `modify [eax ebx ecx edx]` 列出全部可能被改動的暫存器。`modify` 會取代預設的可改動集合，不是附加上去：只寫 `modify [ebx]` 時，
  編譯器會認為 EAX、ECX、EDX 不變，改把值留在那些暫存器，錯誤只是換了位置。

遊戲的 `src/include/audio.h` 引用 `ailv3.h`，所以遊戲的每個 AIL 呼叫都適用。例如 `fd2_play_sfx_with_handle`（0x25A96）先算好取樣的位址與長度，
再呼叫 `AIL_init_sample`，之後才傳給 `AIL_set_sample_address`；重建版與原版一樣把這兩個值放在堆疊上。
缺少這個宣告時音效全部靜音，見 [`playtest_bugs.md`](../build_test/playtest_bugs.md#a-跨程式庫呼叫的暫存器破壞音效全部靜音)。

## Handle 與 buffer-pointer 型別

`ailv3.h` 定義 7 個 handle 型別：

| 型別 | 底層型別 | 由哪些函式傳回 |
|---|---|---|
| `HDIGDRIVER` | `void *` | `AIL_install_DIG_INI`、`AIL_install_DIG_driver_file`、`AIL_install_DIG_driver_image` |
| `HMDIDRIVER` | `void *` | `AIL_install_MDI_INI`、`AIL_install_MDI_driver_file`、`AIL_install_MDI_driver_image` |
| `HSAMPLE` | `void *` | `AIL_allocate_sample_handle`、`AIL_allocate_file_sample` |
| `HSEQUENCE` | `void *` | `AIL_allocate_sequence_handle` |
| `HTIMER` | `unsigned int` | `AIL_register_timer` |
| `HDRIVER` | `void *` | `AIL_install_driver` |
| `HWAVESYNTH` | `void *` | `AIL_create_wave_synthesizer` |

前四個與 `HTIMER` 是 AIL 3.03 版標頭 `AIL.H` 的名稱；`HDRIVER` 與 `HWAVESYNTH` 是這裡取的，原廠標頭用的是 `AIL_DRIVER *` 與 `HWAVE`。

- **底層是 `void *` 的六個**都是結構的位址。例如 `AIL_allocate_sample_handle` 傳回一筆 0x894 bytes 的取樣結構的位址，
  `AIL_internal_set_sample_address_inner`（0x41250）把取樣的位址寫進它的 +8、長度寫進 +0x10。
  遊戲存放 handle 的全域（`data_fd2_audio_sfx_sample_handle_0` 等）因此也宣告成 `void *`。
- **`HTIMER` 不是位址**，是計時器在程式庫各個計時器陣列中的 byte 位移，也就是編號乘 4：0、4、…、0x38。
  沒有空的計時器時傳回 0xFFFFFFFF，而 0 是有效的 handle（`AIL_internal_register_timer_inner`，0x3EEE6）。

`AIL_set_sample_address` 的取樣位址與 `AIL_init_sequence` 的 XMIDI 資料位址宣告成 `unsigned int`，其他函式的緩衝區參數是 `void *`。
遊戲以 `uint32` 表示載入的資源的位址（`fd2_load_dat_resource` 的傳回值就是），這樣宣告時遊戲可以直接傳入。

## 由 src/ 定義的符號

程式庫隨附的支援模組 `DLLLOAD.C` 不在 `ailv3.lib` 內，由 `src/ail/dllload.c` 以 C 定義；程式庫對它的引用在目的檔中是外部符號。
模組的公開符號有 19 個，名單的正本是 `tools/ail_extract/src_pool.py`，各函式的行為見 [`program_info/ail.md`](../../program_info/ail.md)。
程式庫實際引用的是其中 12 個：

- 函式 `MEM_alloc_lock`、`MEM_free_lock`、`MEM_alloc_DOS`、`MEM_free_DOS`、`VMM_lock_range`、`VMM_unlock_range`、`VMM_lock`、`VMM_unlock`、
  `FILE_size`、`FILE_read`；
- 函式指標 `MEM_alloc`、`MEM_free`。

連結 `ailv3.lib` 的程式（遊戲本身，或獨立的測試程式）要自己編譯這個 C 檔：

- `MEM_alloc`、`MEM_free` 的初值就是 CRT 的 `malloc`、`free`，不需要在 `AIL_startup` 之前另外設定。
- 程式庫以 `cdecl` 的方式呼叫這些函式：引數在堆疊、由呼叫者清除，被呼叫者可以改動 EBX。`src/include/ail.h` 的原型
  各帶一行 `#pragma aux <函式> modify [eax ebx ecx edx];`，符號名稱不加底線。
- 編譯設定（C 編譯器、`-4s`、關掉堆疊探測）與依據見 [`original_compiler.md`](../original_compiler.md#音效程式庫的-dllloadc-模組)「音效程式庫的 `DLLLOAD.C` 模組」。
