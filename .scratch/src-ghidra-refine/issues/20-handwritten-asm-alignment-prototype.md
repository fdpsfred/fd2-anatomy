# 手寫組語對齊的可行性試做

Type: prototype
Status: resolved
Blocked by: 19

## Question

[手寫組語函式的時序對齊方式](19-handwritten-asm-timing-alignment.md) 定案以整個本體寫成 `#pragma aux` 的內嵌組語對齊原版，但目前只證明「寫得出、編得出、指令逐條相同」，還沒證明對齊後的執行計數與時序真的一致。以試做驗證（改動只為驗證可行性，不交付成正式 src/）：

- 對象：`fd2_tile_blit_24x24_passthrough`、`fd2_rle_blit_sprite`、一個 `fd2_ani_decoder_chunk_*`、存檔校驗 `fd2_save_compute_checksum`。每個都改成「預設組語、`FD2_PORTABLE_C` 選 C」的兩份實作，拿掉 `__CHK`。
- 逐函式計數：以 `proto_speed_emu.java` 在第 0 章戰場待命快照上比較 `fd2_composite_battle_frame(0)` 與 `fd2_walk_step_down(0)` 中這些函式的指令數與字串重複次數，必須分別等於原版。
- 時序：以 `proto_speed_timeline.py --stream` 在固定 7800 cycles 下確認走路一步回到與原版相同的 tick 數（第 18 張實測原版 19 tick），並列出其餘仍不同的鍵與原因。
- 片頭 ANI：依第 19 張第 4 節的拆開量測法，確認解碼函式對齊前後與原版的計數，證實或推翻第 18 張「片頭變慢來自解碼函式」的推論。
- callee-saved 暫存器：原版存檔校驗改寫 EBX 不保存。實測在宣告端加 `#pragma aux fd2_save_compute_checksum modify [ebx]` 時，9.5a 是否讓呼叫端在呼叫前後不依賴 EBX、本體不多出 PUSH／POP；對照原版呼叫端的 asm。若不可行，提出替代做法並更新 `docs/adr/0001-handwritten-asm-functions-as-inline-asm.md`。
- C 版：以函式級模擬差分確認 C 版與原版功能等價，並確認兩份實作的切換旗標在兩支 build script 中同開同關可行。

## Answer

**可行。** 整個本體寫成 `#pragma aux` 的組語版，16 個函式實際執行的指令與原版逐條相同（其中 2 個尾端多一個走不到的 `RET`，見第 1 節）；在相同輸入下，每次呼叫的指令數與字串重複次數都等於原版；7800 cycles 下走路一步回到原版的 19 tick；片頭 51 格解碼的計數與輸出都與原版相同。但 9.5a 有三個會靜默產生錯誤程式碼的限制（見第 2 節），所以「逐條指令比對」必須當成組語版的建置關卡，不能只看計數。長本體的寫法另開 [長手寫組語本體的寫法](21-long-asm-body-encoding.md) 決定。試做只在 workspace 的 src 複本上改，src/ 沒有動。

### 1. 試做範圍與做法

- `tools/src_ghidra_refine/proto_asmalign_build.py` 把 src/ 複製到 `workspace/src_ghidra_refine/asmalign/src_<變體>/`，在複本裡把目標函式包成 `#ifdef FD2_PORTABLE_C`（現有 C）／`#else`（整個本體的 aux），再沿用 `tools/fd2_build/build_fd2.py`（或 `tools/fd2_play/build_replay.py`）建置。
- 對象擴大為 16 個函式：題目列的 `fd2_tile_blit_24x24_passthrough`、`fd2_rle_blit_sprite`、`fd2_save_compute_checksum`；ANI 解碼整組（分派函式 `fd2_ani_decoder_decode_frame_bytes` 加 10 個 `fd2_ani_decoder_chunk_*`）；另加 `fd2_tile_blit_24x24_remap` 與 `fd2_apply_palette_remap_run`。
  - **ANI 解碼只能整組對齊**：分派函式把串流游標放在 ESI，每個處理函式讀、推進同一個 ESI，C 版則改用 `g_ani_cursor`。分派函式是組語時，所有處理函式都必須是組語，所以「單獨對齊一個 `fd2_ani_decoder_chunk_*`」做不到。處理函式在宣告上標 `#pragma aux <函式> modify [eax ebx ecx edx esi edi]`，否則編譯器會在包裝函式補 PUSH／POP。
  - **`fd2_tile_blit_24x24_remap` 加入**：它和 `passthrough` 一樣是畫戰場圖塊的手寫組語，負責畫移動範圍內的格子（一般待命畫面不會呼叫它，見 [待命快照重繪量差異的原因與計時用快照](23-idle-frame-cost-discrepancy.md)）。加入時依據的「待命一格 267 萬條指令幾乎全在它身上」是在錯誤狀態的快照上量到的，見第 3 節。
  - `fd2_apply_palette_remap_run` 是為了歸因剩下的時序差異而加入（見第 4 節，結果它不是原因）。
- 逐條比對：`proto_asmalign_insncmp.java` 在原版與試做版（攤平後匯入 Ghidra）各自輸出目標函式的每條指令（相對入口的位移、長度、運算元，全域位址換成符號名、函式內跳躍換成相對位移），`proto_asmalign_insncmp.py` 逐條比對。16 個函式實際執行的指令全部相同，只有 reg,reg 的編碼（`89`／`8B` 一組）不同；`fd2_ani_decoder_chunk_palette_load_rle` 與 `_row_decode_rle` 的本體以 `ret` 結尾、編譯器又補一個 `RET`，各多一個走不到的尾端 byte，這個比對依控制流建函式本體所以沒有發現，由 [長手寫組語本體的寫法](21-long-asm-body-encoding.md) 的 capstone 關卡找出。

### 2. 9.5a 的限制（全部以探測案例實測，`proto_asmalign_probe.py`）

- **單一 aux 區段最多 127 bytes，超過不一定報錯**：128 個 1-byte 指令被靜默丟成 0 byte、129 個變 1 byte、255 個讓編譯器當掉；帶全域 fixup 的區段在更短時就報 `E1142 Too many bytes specified in #pragma`。原版 `fd2_rle_blit_sprite` 本體 443 bytes 拆成 6 段、`fd2_tile_blit_24x24_remap` 140 bytes 拆成 2 段，C 函式本體依序呼叫各段。
- **標籤只在同一區段內有效、往前的條件跳躍一律編成短跳**：`near`／`near ptr` 被忽略，`fd2_rle_blit_sprite` 開頭往前 0xEA bytes 的 `JA` 放不進短跳；跨區段的跳躍也無法用標籤。這些跳躍都以 `db` 寫出原版的編碼與位移（位移 = 目標 − 跳躍指令結尾，由原版位址算出；中間各指令長度與原版相同，位移因此不變）。試做共有 21 個這樣的跳躍（`fd2_rle_blit_sprite` 15 個、`fd2_tile_blit_24x24_remap` 6 個）。
- **同一個原始檔裡逐 byte 相同的尾段會被合併**：`fd2_ani_decoder_chunk_row_decode_rle` 與 `fd2_ani_decoder_chunk_palette_load_rle` 開頭之後的程式碼在原版就逐 byte 相同，編譯器把前者的後段換成一條跳進後者的 `JMP`，指令從 33 條變 5 條。試做把前者的組語版放到獨立的原始檔才恢復。
- 可以直接用的：全域變數的讀寫、`DEC word ptr`、`MOVZX` 與「`[ebx+全域表]` 間接呼叫」都產生正確的 fixup（`全域表[ebx]` 寫法報 `E1091`）；`Far` 這類保留字不能當標籤。

### 3. 逐函式計數

- 兩邊從同一份送鍵排程拍快照，本意是第 0 章戰場待命；但排程用依 tick 定時送鍵（`+60 esc*6 +36 up +18 enter +300 g*40`，非 `--stream`），48 鍵在遊戲還在片頭時就送完，讀檔沒有發生，兩張快照實際停在片頭標題畫面（戰場地圖、圖塊圖形、圖塊屬性等指標都是 0）。下面的計數都是在這個狀態下呼叫 `fd2_composite_battle_frame(0)`／`fd2_walk_step_down(0)` 得到的，只能當「兩邊輸入相同時計數相同」的證據，不代表遊戲中的工作量。兩張快照的整格計數起初不同，原因有兩個，都不是對齊問題：
  - **動畫相位**：組語版其他仍是 C 的函式比原版慢，tick 推進的動畫（游標、調色盤循環）停在不同相位，所以 `fd2_rle_blit_sprite` 畫的精靈不完全相同。
  - **地圖指標為 0 時從低位記憶體讀圖塊**：因為戰場地圖指標是 0，`fd2_composite_battle_tile_map` 把真實模式中斷向量表當地圖、從中算出圖塊來源，`remap` 有 64 次以來源指標 0 被呼叫（把中斷向量表與 BIOS 資料區當 RLE 串流讀，每次約 3.6 萬條指令），另有來源 `0xA0A0000` 與 `0xEE0070`。這是模擬時狀態錯誤造成的，遊戲中不會發生。兩張快照低位 8 KB 只有 BIOS tick 計數（`0x46C`～`0x46D`）不同，所以這些呼叫的工作量隨 tick 變；把組語版快照的這 2 bytes 換成原版的值後，`remap` 104 次的計數全部相同。
- 因此比較方式改成「逐次呼叫」：`proto_speed_emu.java` 新增逐次呼叫紀錄（每次呼叫的指令數、字串重複次數與輸入指紋：判斷者為每個參數選「取值／雜湊指向的 256 或 1024 bytes／忽略」），`proto_speed_calls_cmp.py` 比對同一函式、同一指紋的呼叫：
  - 片頭狀態下的一格（`fd2_composite_battle_frame(0)`）：`passthrough` 2 次、`remap` 104 次、輸入相同的 `rle` 3 次，全部相同；整格的 `remap` 合計兩邊都是 2,653,072 條 + 176,832 次重複。只出現在一邊的指紋都是 `rle` 的不同精靈（上述相位差）。
  - 走路一步（`fd2_walk_step_down(0)`，6 格）：`remap` 702 次全部相同；每格總數原版 2,995,544 + 213,919、組語版 2,995,343 + 213,920，剩下的差在一般 C 函式（雙向、量小），其中原版 `fd2_tick_walk_step_footstep_sfx` 內嵌字串指令，重建版改呼叫 CRT `memcpy`（一般 C 函式的 codegen 差異，交給第 09 張）。
- 這一步驟用到的另一個比對工具 `proto_snap_symdiff.py` 逐一比較兩張快照所有共同 `data_fd2_` 全域，找出了上面的狀態差異來源（除指標外只有少數殘值）。

### 4. 時序（固定 7800 cycles、`--stream`、第 18 張的 12 個行動巨集）

- 走路一步（第 271 鍵）兩邊都是 **19 tick**（第 18 張時重建版 25 tick）。
- 390 鍵中不同的從第 18 張的 137 鍵／+249 tick 降到 **23 鍵／+65 tick**：多數是「原版 4 tick、試做版 9 tick」，出現在每個行動確認目標、選單關閉之後；另有幾個 ±1。加入 `fd2_apply_palette_remap_run` 後結果完全不變，所以它不是原因。**推論**（未驗證）：是選單／對話框流程裡其他仍是 C 的手寫組語函式（例如 `dialog.c` 使用的畫面區塊存取、對話框底圖）；±1 是一般 C 函式的 codegen 與相位。這要等全部手寫組語函式對齊後重量，交給 [三層驗證的最終規格](09-verification-spec.md)。

### 5. 片頭 ANI（`proto_ani_decode_emu.java`）

不需要在片頭拍快照：直接讀真實的 `fd2_game_files/ANI.DAT`，照 `fd2_play_ani_file_animation_sequence` 的流程把第 1 號動畫（片頭，51 格）每一格的資料寫進快照的空閒記憶體、設好目標全域，只模擬 `fd2_ani_decoder_decode_frame_bytes`，每格記錄計數與輸出（畫面 64000 bytes 與調色盤 768 bytes 的雜湊）。

| 版本 | 51 格合計 |
|---|---|
| 原版 | 1,381,903 條 + 441,897 次重複 |
| 組語版 | 1,381,903 + 441,897（逐格相同） |
| C 版 | 6,459,514 + 146,667（CRT `memcpy`／`memset`／`__STOSB`／`__STOSD` 與逐 byte C 迴圈） |

三個版本 51 格的輸出逐格相同。第 18 張「片頭變慢來自解碼函式」的推論**成立**：C 版解碼的指令數是原版的 4.7 倍。

### 6. 改寫 callee-saved 暫存器的函式

- 只宣告 `#pragma aux fd2_save_compute_checksum modify [ebx]` **不可行**：`modify` 會取代預設的可改寫集合，編譯器反而在本體補 `PUSH ECX`／`PUSH EDX`，呼叫端還把值留在 ECX 跨過呼叫。
- 宣告 `modify [eax ebx ecx edx]`（預設集合加上 EBX）**可行**：本體與原版逐條相同、沒有多的 PUSH／POP，參數仍由呼叫端推入與清除，函式名稱不變；探測的呼叫端與重建版的 4 個實際呼叫端在呼叫後都不依賴 EBX。原版 4 個呼叫端在呼叫後第一次碰 EBX 都是寫入，與此一致。
- 宣告放在 `protos.h`、兩份實作共用，所以 C 版也照這個慣例自由使用 EBX（實測 C 版結束時 EBX 也等於總和）。ADR 0001 已更新。

### 7. C 版與切換旗標

- 函式輸入輸出差分（`proto_func_io_cases.py` → `proto_func_io_diff.java` → `proto_func_io_cmp.py`）：從原版快照取實際呼叫用到的輸入（圖塊串流、重映射表、3 個 RLE 精靈各跑三種調色盤模式、真實 `FD2.SAV`），在三個版本的相同位址放入相同資料各呼叫一次，比較輸出區塊、callee-saved 暫存器、堆疊、全域與回傳值。16 個案例：組語版全部相同（連指令數）；C 版輸出、暫存器、堆疊、全域全部相同，校驗的回傳值相同，唯一不同的是 void 函式結束時殘留的 EAX（沒有回傳值，不算差異）。ANI 解碼的 C 版等價見第 5 節。
- 由 asm 讀出的邊界差異：ANI 的 `sparse_*` 與 `palette_load_run_pairs` 在筆數為 0 時，原版的 `LOOP`／`DEC; JNZ` 會跑 2^32 次，C 版什麼都不做。真實片頭資料沒有出現，交給逐函式處理時由判斷者決定（[逐函式處理的執行編排](10-execution-orchestration.md)）。
- 切換旗標：`-DFD2_PORTABLE_C` 加在兩支 build script 的 `CF` 都能建置（`build_replay.py --cov` 時 `set WCC386=` 一行 118 字元，仍在 DOS 命令列長度內），C 版物件引用 `memset`／`memcpy`、組語版沒有，證實旗標確實生效。

### 試做工具

`tools/src_ghidra_refine/`：新增 `proto_asmalign_build.py`、`proto_asmalign_insncmp.java`／`.py`、`proto_snap_symdiff.py`、`proto_speed_calls_cmp.py`、`proto_ani_decode_emu.java`、`proto_func_io_cases.py`、`proto_func_io_diff.java`、`proto_func_io_cmp.py`；`proto_speed_emu.java` 加逐次呼叫紀錄；`proto_asmalign_probe.py` 加全域引用、表格間接呼叫、`modify`、近跳、區段長度的探測案例。沿用 `proto_keyinj_run.py`、`proto_snapmap.py`、`proto_le_flatten.py`、`proto_apply_map.java`、`proto_speed_timeline.py`、`proto_wgd_macro.py`。試做版匯入 Ghidra 專案 `/refine_proto/`（最終版 `FD2ASM4.BIN`、C 版 `FD2C.BIN`）。輸出在 `workspace/src_ghidra_refine/asmalign/` 與 `stall/aa_*`。
