# ail：音效程式庫的支援模組 DLLLOAD.C

`src/ail/dllload.c` 是音效程式庫（Miles AIL 3）隨附的支援模組 `DLLLOAD.C`，原廠 header 是 `DLL.H`
（"386FX file & DLL loader functions/equates"）。它是 vendor 的程式，不是遊戲原始碼：原廠以 C 原始碼提供、
由使用程式庫的程式自己編譯，所以重建版把它編進執行檔，而不是從 `ailv3.lib` 連結。函式、全域、參數與
區域變數都用原廠名稱（原廠含大寫的區域變數如 `LX_hdr` 寫成小寫），不套用 `fd2_`／`data_fd2_` 的命名規則。

本檔只記模組做什麼、遊戲與程式庫如何使用它。判定它是 `DLLLOAD.C` 的依據、原廠的編譯設定與逐函式和原版的
距離見 `rebuild_info/original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」；程式庫本體見 `rebuild_info/ail/`。

## 驗證對象

- src：`src/ail/dllload.c`（定義）、`src/include/ail.h`（型別、常數、全域與原型；`fd2.h` 已 include）。
- 遊戲端的呼叫者：`src/audio/audio.c` 的 `fd2_set_bgm_track_with_fade`（呼叫 `VMM_lock`），只有這一處。
- 全域（Ghidra 與 src/ 同名）：

| 名稱 | 位址 | 內容 |
|---|---|---|
| `disk_err`（static） | 0x52754 | 上一次 `FILE_*` 呼叫失敗的原因（`enum file_error`），`FILE_error` 回傳它 |
| `MEM_alloc` | 0x52758 | 程式庫與本模組配置記憶體用的函式指標，初值是 CRT 的 `malloc` |
| `MEM_free` | 0x5275C | 與 `MEM_alloc` 成對的釋放函式指標，初值是 CRT 的 `free` |

- 函式（原版 `0x36107`～`0x36AE6`，共 18 個，src/ 內的順序就是位址順序）：

| 函式 | 位址 | 作用 |
|---|---|---|
| `DLL_read`（static） | 0x36107 | 從檔案或記憶體中的模組映像讀一段資料 |
| `MEM_use_malloc` | 0x3615E | 換掉 `MEM_alloc`，回傳原本的函式指標 |
| `MEM_use_free` | 0x3616E | 換掉 `MEM_free`，回傳原本的函式指標 |
| `MEM_alloc_lock` | 0x3617E | 經 `MEM_alloc` 配置並鎖定分頁 |
| `MEM_free_lock` | 0x361A5 | 解除鎖定並經 `MEM_free` 釋放 |
| `MEM_alloc_DOS` | 0x361CC | 配置 DOS 常規記憶體（DPMI 功能 0x0100）並鎖定 |
| `MEM_free_DOS` | 0x36255 | 釋放 DOS 常規記憶體（DPMI 功能 0x0101） |
| `VMM_lock_range` | 0x36284 | 鎖定一段線性位址（DPMI 功能 0x0600） |
| `VMM_unlock_range` | 0x362F1 | 解除鎖定一段線性位址（DPMI 功能 0x0601） |
| `VMM_lock` | 0x36316 | 以起點加長度鎖定 |
| `VMM_unlock` | 0x3632D | 以起點加長度解除鎖定 |
| `DLL_size` | 0x36344 | 算出載入一個 LX 模組需要的記憶體大小 |
| `DLL_load` | 0x3647B | 把 LX 模組（音效驅動程式）載入記憶體並套用 fixup |
| `FILE_error` | 0x368FA | 回傳上一次 `FILE_*` 呼叫失敗的原因 |
| `FILE_size` | 0x36900 | 取得檔案長度 |
| `FILE_read` | 0x36955 | 把整個檔案讀進記憶體 |
| `FILE_write` | 0x36A02 | 把一段記憶體寫成檔案（建立或覆寫） |
| `FILE_append` | 0x36A71 | 把一段記憶體接在既有檔案之後 |

## 誰在使用

- **遊戲**只呼叫一個函式：`fd2_set_bgm_track_with_fade` 以 `fd2_load_dat_resource` 載入 `FDMUS.DAT` 的一首音樂之後，
  呼叫 `VMM_lock(緩衝區, 剛載入的資源長度)` 鎖住它的分頁，再交給 `AIL_init_sequence`。音樂資料會在計時器中斷中被讀取，
  鎖定是為了讓那時不會發生分頁錯誤（載入時序見 `audio.md`）。
- **程式庫**（`ailv3.lib`）引用 `MEM_alloc_lock`、`MEM_free_lock`、`MEM_alloc_DOS`、`MEM_free_DOS`、`VMM_lock_range`、
  `VMM_unlock_range`、`VMM_lock`、`VMM_unlock`、`FILE_size`、`FILE_read`，並直接經 `MEM_alloc`、`MEM_free` 兩個指標配置與釋放。
- `MEM_use_malloc`、`MEM_use_free`、`DLL_load` 在原版中沒有任何呼叫者；`DLL_size` 與 `DLL_read` 只被模組內的函式呼叫。
  `MEM_alloc` 唯一的寫入點是 `MEM_use_malloc`，所以配置函式整個執行期都是 `malloc`。

## 記憶體函式

- **`MEM_use_malloc(fn)`／`MEM_use_free(fn)`**：把 `fn` 寫進 `MEM_alloc`／`MEM_free`，回傳寫入前的函式指標；不檢查也不呼叫 `fn`。
- **`MEM_alloc_lock(size)`**：經 `MEM_alloc` 配置 `size` byte，成功時以 `VMM_lock` 鎖定（鎖定的結果不看）；回傳區塊，配置失敗回傳 `NULL`。
- **`MEM_free_lock(ptr, size)`**：`ptr` 不是 `NULL` 時先以 `VMM_unlock` 解除 `size` byte 的鎖定，再經 `MEM_free` 釋放；`size` 必須是配置時的大小。
- **`MEM_alloc_DOS(n_paras, protected_ptr, segment_far_ptr, selector)`**：以 DPMI 功能 0x0100 配置 `n_paras` 個 16 byte 的段落，
  供 real mode 的驅動程式存取。成功時寫出三個值：`*protected_ptr` 是線性位址（段值乘 16）、`*segment_far_ptr` 是 real mode 的
  far pointer（段值在高 16 位元、位移 0）、`*selector` 是保護模式的 selector；接著以 `VMM_lock_range` 鎖定整個區塊。
  成功回傳 1；DPMI 回報失敗（進位旗標）時回傳 0，三個輸出都不寫入。回傳值不反映鎖定的結果。
- **`MEM_free_DOS(protected_ptr, segment_far_ptr, selector)`**：以 DPMI 功能 0x0101 釋放，只用到 `selector`；
  前兩個參數是為了讓呼叫者把 `MEM_alloc_DOS` 給的三個值原樣傳回，函式不讀它們。DPMI 的結果不看。
- **`VMM_lock_range(p1, p2)`／`VMM_unlock_range(p1, p2)`**：以 DPMI 功能 0x0600／0x0601 鎖定／解除鎖定一段線性位址。
  `p1`、`p2` 是區域兩端的線性 byte 位址，兩端都含在內，順序不拘（以無號比較取小的當基底）；長度是「大的減小的再加 1」。
  基底放在 `BX:CX`、長度放在 `SI:DI`。DPMI 回報成功（進位旗標清除）回傳 1，否則 0。
  原版的 `VMM_unlock_range` 算完基底與長度、寫入功能號之後，跳進 `VMM_lock_range` 的 `0x362A7` 共用其餘的指令。
- **`VMM_lock(start, size)`／`VMM_unlock(start, size)`**：呼叫 `VMM_lock_range(start, start + size)`／`VMM_unlock_range(start, start + size)`
  並原樣回傳它的結果。因為範圍兩端都含在內，實際鎖定的是 `size + 1` byte。

這些函式都經 CRT 的 `int386` 發出 INT 31h。四個發出 DPMI 呼叫的函式只寫入該功能會讀的暫存器欄位，輸入暫存器區塊的其他欄位保持堆疊上原有的值。
DOS extender 本身提供的 DPMI host 與 LE heap 的配置屬於載入器與 CRT，見 `rebuild_info/link/le_layout.md`。

## LX 模組載入器

`DLL_size`、`DLL_load` 把一個 LX 格式的模組（程式庫的音效驅動程式）載入成一塊可以直接呼叫的記憶體。`DLL_load` 在原版中沒有呼叫者，所以這一組在遊戲中不會執行。

- 兩者的 `source` 與 `flags`（`enum dll_flags`）：`DLLSRC_MEM` 設定時 `source` 是記憶體中模組映像的位址，否則是檔名，以唯讀二進位模式開啟。
- **`DLL_read(src, srcoff, flags, dest, length)`**：`DLLSRC_MEM` 設定時以 `memcpy` 從 `src + srcoff` 複製 `length` byte 到 `dest`；
  否則 `src` 是檔案 handle，先 `lseek` 到 `srcoff` 再 `read`。兩個呼叫的結果都不檢查。回傳 `srcoff + length`，讓呼叫者接著讀下一段。
- **`DLL_size(source, flags)`**：回傳 `DLL_load` 的輸出區塊需要的 byte 數：所有物件的虛擬大小總和，加上每個物件 15 byte 的對齊餘裕。
  做法是讀 MZ 表頭 `0x3C` 的 LX 表頭位移（不檢查 MZ 簽章），讀 2 byte 與字串 `"LX"` 比較，再讀整個表頭與物件表的每一筆。
  檔案開不了或簽章不符時回傳 0；簽章不符時不看 `DLLSRC_MEM` 就呼叫 `close`，來源是記憶體時傳給 `close` 的是映像位址。
- **`DLL_load(source, flags, dll)`**：`flags` 的 `DLLMEM_ALLOC` 設定時忽略 `dll`，改經 `MEM_alloc` 配置 `DLL_size` 回傳的大小；否則 `dll` 是呼叫者準備的輸出區塊。
  步驟：
  1. 把輸出區塊清為 0，讀 LX 表頭。
  2. 逐一把每個物件的每一頁讀進輸出區塊。物件可讀又可寫、而且不是第一個物件時，在它的第一頁之前，若寫入位置不在 16 byte 邊界就往後移；
     移動量是 16 減去「輸出區塊位址」的低 4 位元，不是寫入位置的。每一頁讀入的長度取頁的資料長度與物件虛擬大小剩餘量中較小的一個。
     每個物件與每一頁的起點都記下來，物件起點存在 10 格的表中、以物件編號（從 1 起）為索引，所以最多 9 個物件；頁最多 100 頁。這兩個上限沒有檢查。
  3. 走訪 fixup 頁表，對有 fixup 紀錄的每一頁逐筆讀取：來源種類、目標旗標、16 位元的來源位移、8 位元的目標物件編號、16 位元的目標位移。
     把「目標物件的起點加目標位移」寫進「該頁起點加來源位移」的 dword；來源位移大於頁大小的紀錄略過。
     來源型別的低 3 個位元全為 0 的、帶有不是 32 位元加數的、帶來源清單的紀錄都讓載入以 `NULL` 結束。
  
  回傳輸出區塊；檔案開不了、配置失敗、簽章不符或遇到不支援的 fixup 時回傳 `NULL`。開檔之後的每一種失敗都會關檔（來源是檔案時），但這裡配置的區塊不會釋放。

LX 表頭、物件表與物件頁表的欄位（`lx_header`、`lx_object_table_entry`、`lx_object_page_table_entry`）與各旗標的值定義在 `src/include/ail.h`。

## 整檔讀寫

四個函式都先把 `disk_err` 設為 `FILE_NO_ERROR`，失敗時寫入原因，由 `FILE_error()` 取回。

| 函式 | 成功時回傳 | 失敗時回傳與原因 |
|---|---|---|
| `FILE_size(filename)` | 檔案長度 | −1：開不了是 `FILE_NOT_FOUND`，取不到長度是 `FILE_CANT_READ_FILE` |
| `FILE_read(filename, dest)` | 緩衝區 | `NULL`：`FILE_size` 失敗（含取不到長度）或開不了是 `FILE_NOT_FOUND`，配置失敗是 `FILE_OUT_OF_MEMORY`，讀到的 byte 數少於檔案長度是 `FILE_CANT_READ_FILE` |
| `FILE_write(filename, buf, len)` | 1 | 0：建立不了或寫入失敗是 `FILE_CANT_WRITE_FILE`，寫入的 byte 數少於 `len` 是 `FILE_DISK_FULL` |
| `FILE_append(filename, buf, len)` | 1 | 0：開不了是 `FILE_NOT_FOUND`，寫入失敗是 `FILE_CANT_WRITE_FILE`，寫入的 byte 數少於 `len` 是 `FILE_DISK_FULL` |

- `FILE_read` 的 `dest` 是 `NULL` 時經 `MEM_alloc` 配置一塊檔案長度的緩衝區，否則讀進 `dest`（呼叫者要保證放得下整個檔案）。
  第二次開檔失敗或讀取不足時，緩衝區會經 `MEM_free` 釋放，即使它是呼叫者提供的；讀取不足時檔案沒有關閉。
- `FILE_write` 建立檔案或清掉既有內容後寫入；`FILE_append` 只開啟既有的檔案。兩者在寫入失敗或寫入不足時都沒有關檔。

## 交叉引用

- 判定依據、原廠名稱的出處、編譯設定與逐函式距離：`rebuild_info/original_compiler.md`。
- 程式庫本體、`ailv3.lib` 的產生方式與它對本模組的外部引用：`rebuild_info/ail/`。
- BGM 的載入與播放流程：`audio.md`。
