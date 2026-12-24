# _unowned_object1
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是程式碼物件 .object1（0x10000～0x4EBD8）內不屬於任何資料物件的零散項目：118 個標籤、1 個沒有名稱的位址、25 筆沒有 fixup 支持的引用與 1 個資料定義缺陷。範圍內沒有 src/ 的全域，也沒有候選紀錄，所以本單位不新增任何型別、常數或 src/ 宣告，只決定每個 Ghidra 項目的去留。全部項目分成下列幾類，每一類的判斷都逐項讀過 asm 或資料 byte。

### 1. `LE_PAGE_n`（42 個）：刪除

這組標籤的位址是 `0xE548 + (n − 1) × 0x1000`。0xE548 是 FD2.LE 的 LE 檔頭「data pages offset」欄位（檔頭 +0x80）的值，也就是第 n 個 LE page 在檔案裡的位移；它被直接當成記憶體位址貼上標籤。但 object 1 載入到 0x10000，第 n 個 page 在記憶體中的位址是 `0x10000 + (n − 1) × 0x1000`（例如第 3 頁在 0x12000，不在 `LE_PAGE_3` 的 0x10548）。所以這些標籤在記憶體空間裡不指向任何有意義的位置：本單位的 41 個落在指令中段（各列依據寫的是包住它的那條指令），`LE_PAGE_52`（0x41548）碰巧落在 AIL 跳躍表的起點。檔案位移與 page 的對應已由 overlay 空間 `.image` 的 `data_le_image` 表達，這裡的標籤全部刪除。

### 2. 重複或錯誤的標籤（4 個）：刪除

- `L_ifcos_constpool_3c7a3`（0x3C7A3）：落在 `data_crt_trig387_sin_octant_dispatch_table`（`pointer[8]`，0x3C796）第 4 個指標的第 2 個 byte。這張表是 `IF@SIN` 的八分圓跳躍表（0x3C83E `LEA EBX,[EBX*4+0x3c796]`、0x3C845 讀出、0x3C849 `JMP EAX`），表內 8 個值都是 0x3C84B～0x3C854 的程式位址，不是常數池；沒有任何引用指向 0x3C7A3。刪除後缺陷 `mid:0003c7a3:L_ifcos_constpool_3c7a3` 隨之消失，不需要例外。
- `L_AIL_min_sample_buf_switchtable_41548`（0x41548）、`ail_dig_mix_finalize_table`（0x47638）、`ail_dig_mix_sample_table`（0x47838）：同一位址上已有主要標籤（`data_ail_…`），這三個是非主要的重複名稱，src/、tools/、知識庫都沒有使用，刪除。

### 3. 外部函式庫的資料與對齊空白（72 個）：外部

其餘標籤都是 Watcom CRT（CLIB3S、MATH387、EMU387）或 Miles AIL 連結進來的資料，或函式之間的對齊空白，src/ 沒有對應，名稱維持不動（vendor／CRT／AIL 不適用遊戲命名規則）。每列的「src/ 寫法」寫出它是哪一種與判斷的事實。讀 byte 後確認的幾件與標籤名稱不完全相符的事實（名稱不改，以下列事實為準）：

- `data_ail_dig_pitch_bend_freq_scale_lookup_uint32_127`（0x45120）：這張表其實有 128 筆。`AIL_internal_dig_apply_pitch_bend` 在 0x4562A 把 EDX 設成 0x7F，0x45640 `MOV EDX,[EDX*4+0x45120]` 讀第 127 筆（0x4531C，值 0x6200，延續前一筆 0x5C80 的遞增序列）；0x45320 才是下一個函式 `AIL_internal_dpmi_lock_wave_synth` 的第一條指令。Ghidra 的資料項目只定義了 `uint[127]`，最後一筆成了沒有名稱的 `DAT_0004531c`。修正方式是把資料項目改成 `uint[128]`（「套用」的手動項目）；改完後 0x4531C 位在已定義的陣列內，不再是沒有名稱的位址，所以「Ghidra 標籤」表不為 `DAT_0004531c` 寫列（`取名` 會在陣列中段造出新的標籤，`刪除引用` 會刪掉一筆正確的引用，兩者都不對）。0x45640 讀這個位址的引用是對的，保留。標籤名稱中的 127 可讀成最大索引。
- `data_crt_emu387_int7_align_int3_padding_5b_at_4bf3b`（0x4BF3B，`CC CC CC FC 3F`）不是 INT3 填充，而是 EMU387 一個 10 byte 延伸精度常數（0x4BF36 起 `C1 AD EB 94 CC CC CC CC FC 3F`，值 +1/5）的後 5 byte；前 5 byte 被 Ghidra 反組譯成 0x4BF35 `MOV EDI,0x94ebadc1` 與 0x4BF3A `INT3`。它後面接著 −1/3（0x4BF40）與 1.0（0x4BF4A）。
- `data_crt_emu387_int7_mantissa_precision_mask_table_16dwords`（0x4BD47，128 byte）是 32 個 dword 的遮罩（0x7FFFFFFF 逐次右移到 0），以 `EBX*4` 索引（0x4BE08、0x4BE66）。
- `data_align_nop1_within_int7_at_4c2f5`（96 byte）與 `data_align_nop1_within_int7_at_4c569`（181 byte）只有第 1 個 byte 是 NOP：前者之後是 7 個 10 byte 延伸精度常數與 25 byte 被定義成資料的指令（0x4C33C～0x4C354，0x4C355 才恢復成指令），後者之後是 18 個 10 byte 延伸精度常數。
- `data_crt_emu387_int7_inline_dispatch_table_8ptrs_at_4a8f5`（37 byte）、`…_at_4aab5`（531 byte）、`…_at_4adda`（272 byte）、`…_at_4aef2`（129 byte）的前 32 byte 是 8 個指標的跳躍表，其餘是被定義成資料的 EMU387 指令（例如 0x4A915 的 `E9 9A F4 FF FF`）。`…_table_4b184_entry7_high_byte_at_4b1a3` 是 0x4B184 那張跳躍表（0x4B17C `JMP CS:[EBX*4+0x4b184]`）最後 1 個 byte；表的其餘 31 byte 被 Ghidra 反組譯成指令。
- 0x4C84C～0x4C873 是 4 個 10 byte 延伸精度常數 2^(1/16)、2^(1/8)、2^(1/4)、2^(1/2)；0x4C9E9 起的迴圈以 ESI 每次加 10（0x4CA22）逐一讀取（0x4CA05 讀 +8 的 word、0x4CA0A 讀 +4、0x4CA0E 讀 +0）。前兩個常數各被切成 dword／dword／word 三個資料項目、各有標籤，後兩個合成一個 `byte[20]`。

Ghidra 的 switch 分析替 AIL 跳躍表產生的 `switchdataD_00040344`、`switchdataD_0004180c`（來源 ANALYSIS、在 `switchD_…` namespace 內）也歸為外部：它們由分析自動產生，刪除後重新分析會再出現。

### 4. 沒有 fixup 支持的引用（25 筆）

判斷準則：運算元是數值、不是位址的，刪除；Ghidra 依暫存器的某一個可能值推出、而且取代了指令 fixup 所指的表起點的，刪除並補回對表起點的引用；目標確實是該指令會存取的位址、而且指令 fixup 所指的表起點引用仍在的，保留。

- 數值立即數（刪除）：0x103BE、0x110A3、0x29136、0x29149 的 `PUSH 0x32a00` 是 207360 byte 的大小（傳給 `fwrite`、`malloc`、`malloc`、`fread`）；0x17AD6 `ADD EAX,0x10000` 是 BIOS 計時 16 位元值倒轉時補上的 65536；0x3D493 `CMP [EBP+0x14],0x10000`、0x41973／0x41994 `MOV EBP,0x10000`（接著 `SUB EBP,EAX` 當除數）、0x493C9 `SUB EDX,0x10000`（16.16 定點數的 1.0）都是數值。
- 0x26178 `MOVSD`（刪除）：來源是 ESI = 0x523E1（0x26173），該處的 dword 是 0x00010000，沒有 fixup；Ghidra 把被複製的資料值當成指標，建了指向 0x10000 的引用。
- 0x4947C `CALL [EBP*4+0x47838]`（刪除）：EBP 是 0x49476 讀出的 [0x538A0]，由 0x4936D～0x493A8 與 0x49416 的多個旗標 OR 起來，執行時才決定；Ghidra 取了其中一種組合 0x6F，引用指向表的第 111 筆（0x479F4），而指令 fixup（0x4947F）所指的表起點 0x47838 反而沒有引用。刪除後補一筆指向 0x47838 的引用（手動項目）。
- 0x49F61、0x49FB3 `OR DH,CS:[EAX+0x49aa6]`（刪除）：EAX 是被呼叫函式的比較結果加 1（0x49F56、0x49FA8 `INC EAX`，各有 4 個跳入點），值 0～3 分別取 0x49AA6 起 4 個 byte（`01 40 00 45`，x87 狀態字的條件碼）；Ghidra 只取了其中一個值，引用指向 0x49AA7，而 fixup（0x49F64、0x49FB6）所指的 0x49AA6 沒有引用。刪除後各補一筆指向 0x49AA6 的引用（手動項目）。
- 0x3C845 `MOV EAX,CS:[EBX]`（保留）：EBX 是前一條 0x3C83E `LEA EBX,[EBX*4+0x3c796]` 算出的表內位址，這條指令確實讀 `data_crt_trig387_sin_octant_dispatch_table`。
- 0x45640（保留）：見上，讀表的第 127 筆。
- 0x4C70D `MOV CX,CS:[ECX*2+0x4c61e]`（保留）：0x4C703 `CMP CX,8`、0x4C709 `MOV CX,8` 把索引限制在 8 以下，落入的路徑上索引正是 8，讀 0x4C62E（表的第 9 個 word）；指向表起點 0x4C61E 的引用（有 fixup）仍在。
- 0x4C9F8、0x4CA05、0x4CA0A、0x4CA0E、0x4CA22（保留，共 9 筆）：上述 2^(1/16)、2^(1/8) 常數迴圈第 1、2 圈實際存取的位址。

## 型別、長度、邊界與依據

本單位沒有 src/ 的型別。Ghidra 資料項目只改一處：

| 位址 | 現況 | 改成 | 依據 |
| --- | --- | --- | --- |
| 0x45120 | `uint[127]`（508 byte） | `uint[128]`（512 byte，到 0x4531F 為止） | 0x4562A `MOV EDX,0x7f`、0x45640 `MOV EDX,[EDX*4+0x45120]` 讀索引 127；0x45320 是 `AIL_internal_dpmi_lock_wave_synth` 的入口 |

LE page 位置的依據：FD2.LE 檔頭 +0x80（data pages offset）= 0xE548、page size 0x1000、object 1 的基底 0x10000、佔 page 1～63（`rebuild_info/link/le_layout.md` 的 object table 與本次直接讀 `fd2_game_files/FD2.LE` 檔頭所得相同）。

## 後續事項

無。followups.tsv 沒有分派給本單位的事項；已 commit 的其他設計紀錄的「交出的事項」也沒有點名本單位或本單位範圍內的位址。

## 重大翻案

- AIL 的音高彎曲頻率表（0x45120）有 128 筆，不是 127 筆：知識庫 `rebuild_info/link/code_coverage.md` 第 19 列寫的「`uint[127]` 加未定義 4 byte `00 62 00 00`」，那 4 byte 其實是表的第 127 筆，由 0x45640 讀取（索引在 0x4562A 設成 0x7F）。
- `LE_PAGE_n` 標籤標的不是記憶體中 LE page 的起點，而是把檔案位移（0xE548 起每 0x1000）誤當成記憶體位址，所以大多落在指令中段（例如 `LE_PAGE_3` 在 0x10546 `PUSH dword ptr [0x00053a81]` 的中段）；全部刪除。
- Ghidra 標籤 `data_crt_emu387_int7_align_int3_padding_5b_at_4bf3b` 所稱的 INT3 填充其實是 EMU387 常數 +1/5 的後半（常數在 0x4BF36～0x4BF3F，前半被反組譯成 0x4BF35、0x4BF3A 兩條指令）。

## 交出的事項

- 其餘 `LE_PAGE_n` 標籤建議一併刪除，理由與本單位相同（位址是檔案位移，不是記憶體位址）：`LE_PAGE_1`（0xE548）、`LE_PAGE_2`（0xF548）屬於 `_unowned_below_image`；`LE_PAGE_66`（0x4F548）屬於 `_unowned_outside`；`LE_PAGE_67`～`LE_PAGE_71`（0x50548～0x54548）屬於涵蓋這些位址的 object 2 單位；另有 20 個落在 object 1 指令起點上的（0x1A548、0x1D548、0x1E548、0x20548、0x24548、0x2B548、0x2C548、0x2D548、0x2E548、0x33548、0x34548、0x35548、0x39548、0x3B548、0x3C548、0x3F548、0x42548、0x47548、0x49548、0x4B548）是程式碼標籤，不在資料點名範圍內，沒有任何單位會處理，需要編排者另外安排刪除（`tools/asm_align/asm_align.py` 第 98 行與 `tools/program_analysis/data_audit/build_worklist.py` 第 292 行有略過 `LE_PAGE_` 前綴的樣式，刪除後可一併移除）。
- 知識庫 `rebuild_info/link/code_coverage.md` 套用後要更新：第 19 列（0x45120 的表是 `uint[128]`，沒有未定義的 4 byte）；第 1 列列舉的 6 筆指向 0x10000 的無 fixup 引用與「遊戲函式中沒有 fixup 的參考」表中 0x17AD6、0x26178、0x103BE、0x110A3、0x29136、0x29149 六列（這些引用套用後已刪除；同表的 0x2C449、0x2C45A 指向 0x36B00，不在本單位的清單內，屬於目標位址所在的單位）。
- EMU387 `__int7`（0x49D98～0x4CBCD）內部的 Ghidra 資料定義與反組譯不準確，但都在 vendor 函式庫內、不是資料點名定義的缺陷，本單位不處理：指令被定義成 byte 陣列（0x4A915、0x4AAD5～0x4ACC7、0x4ADFA～0x4AEE9、0x4AF12～0x4AF72、0x4C33C～0x4C354），跳躍表被反組譯成指令（0x4AF7B、0x4B184），常數被反組譯成指令（0x4BF35、0x4BF3A），以及上文列出的名稱與內容不符的標籤（0x4BF3B、0x4BD47、0x4C2F5、0x4C569）。是否整理由編排者決定。

## 套用

src/、tests/ 不需要任何修改；FD2.EXE 不變。Ghidra 的標籤刪除與引用刪除由 `tools/data_design/ghidra_apply.py` 依「Ghidra 標籤」表執行。

缺陷 `mid:0003c7a3:L_ifcos_constpool_3c7a3` 的修正方式是刪除該標籤（「Ghidra 標籤」表 0x3C7A3 那一列），不寫例外。

### 手動

- 0x45120 `data_ail_dig_pitch_bend_freq_scale_lookup_uint32_127`：把資料項目由 `uint[127]` 改成 `uint[128]`（清掉 0x45120～0x4531F 現有的定義後在 0x45120 套用 `uint[128]`），標籤名稱不變。做完後 0x4531C 位在陣列內，`DAT_0004531c` 不再存在；0x45640 指向 0x4531C 的引用保留。
- 0x4947C：`ghidra_apply.py` 刪除指向 0x479F4 的引用後，新增一筆由 0x4947C 指向 0x47838（`data_ail_dig_mixer_per_sample_dispatch_table_b`）的 READ 引用（指令 fixup 0x4947F 存的就是 0x47838）。
- 0x49F61：`ghidra_apply.py` 刪除指向 0x49AA7 的引用後，新增一筆由 0x49F61 指向 0x49AA6 的 READ 引用（指令 fixup 0x49F64 存的就是 0x49AA6）。
- 0x49FB3：同上，新增一筆由 0x49FB3 指向 0x49AA6 的 READ 引用（指令 fixup 0x49FB6 存的就是 0x49AA6）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 00010000 | data_crt_obj1_head_int3_trap_nop_pad | 外部 | CRT：object 1 開頭 16 byte（CC EB FD 加 13 個 90），CLIB3S cstart.obj 的 BEGTEXT 段，在第一個函式 0x10010 之前；0x3C9D4 的 fixup 指向其中的 0x10003 | 00010000, 00010010, 0003c966 |
| 00010548 | LE_PAGE_3 | 刪除 | | 00010546 |
| 00011548 | LE_PAGE_4 | 刪除 | | 00011546 |
| 00012548 | LE_PAGE_5 | 刪除 | | 00012546 |
| 00013548 | LE_PAGE_6 | 刪除 | | 00013547 |
| 00014548 | LE_PAGE_7 | 刪除 | | 00014545 |
| 00015548 | LE_PAGE_8 | 刪除 | | 00015545 |
| 00016548 | LE_PAGE_9 | 刪除 | | 00016546 |
| 00017548 | LE_PAGE_10 | 刪除 | | 00017544 |
| 00018548 | LE_PAGE_11 | 刪除 | | 00018547 |
| 00019548 | LE_PAGE_12 | 刪除 | | 00019544 |
| 0001b548 | LE_PAGE_14 | 刪除 | | 0001b546 |
| 0001c548 | LE_PAGE_15 | 刪除 | | 0001c543 |
| 0001f548 | LE_PAGE_18 | 刪除 | | 0001f547 |
| 00022548 | LE_PAGE_21 | 刪除 | | 00022547 |
| 00023548 | LE_PAGE_22 | 刪除 | | 00023547 |
| 00025548 | LE_PAGE_24 | 刪除 | | 00025545 |
| 00026548 | LE_PAGE_25 | 刪除 | | 00026547 |
| 00027548 | LE_PAGE_26 | 刪除 | | 00027547 |
| 00028548 | LE_PAGE_27 | 刪除 | | 00028547 |
| 00029548 | LE_PAGE_28 | 刪除 | | 00029547 |
| 0002a548 | LE_PAGE_29 | 刪除 | | 0002a546 |
| 0002f548 | LE_PAGE_34 | 刪除 | | 0002f545 |
| 00030548 | LE_PAGE_35 | 刪除 | | 00030545 |
| 00031548 | LE_PAGE_36 | 刪除 | | 00031544 |
| 00032548 | LE_PAGE_37 | 刪除 | | 00032547 |
| 00036548 | LE_PAGE_41 | 刪除 | | 00036545 |
| 00036ccf | data_align_36ccf | 外部 | 對齊空白：1 byte 00，在 fd2_ani_decoder_decode_frame_bytes 結尾與 0x36CD0 的 CRT 函式之間，沒有引用 | 00036ccf, 00036cd0 |
| 00037548 | LE_PAGE_42 | 刪除 | | 00037547 |
| 000375b7 | data_align_375b7 | 外部 | 對齊空白：9 byte 00，在 delay（0x375B2）與 memset（0x375C0）之間，沒有引用 | 000375b7, 000375c0 |
| 000377a1 | data_align_377a1 | 外部 | 對齊空白：3 byte 00，在 CRT outp 與 __CHP（0x377A4）之間，沒有引用 | 000377a1, 000377a4 |
| 00038548 | LE_PAGE_43 | 刪除 | | 00038544 |
| 0003a548 | LE_PAGE_45 | 刪除 | | 0003a546 |
| 0003c6f9 | data_align_3c6f9 | 外部 | 對齊空白：3 byte 00，在 AIL_internal_dpmi_unlock_main_3c6d3 與 CRT sqrt（0x3C6FC）之間，沒有引用 | 0003c6f9, 0003c6fc |
| 0003c776 | data_crt_trig387_pi_extended_const_table | 外部 | CRT（MATH387 三角函式）：2 byte 00 加 3 個 10 byte 延伸精度常數 2π、π/2、π/4，在 __@DSQRT 與 IF@COS 之間 | 0003c776 |
| 0003c796 | data_crt_trig387_sin_octant_dispatch_table | 外部 | CRT（MATH387）：IF@SIN 的八分圓跳躍表，8 個指向 0x3C84B～0x3C854 的指標 | 0003c83e-0003c849 |
| 0003c7a3 | L_ifcos_constpool_3c7a3 | 刪除 | | 0003c796, 0003c83e-0003c849 |
| 0003c962 | data_align_3c962 | 外部 | 對齊空白：2 byte 00，在 CRT srand 與 _cstart_（0x3C964）之間，沒有引用 | 0003c962, 0003c964 |
| 0003c966 | data_crt_watcom_copyright_banner_with_sentinel_ptr | 外部 | CRT（cstart）：_cstart_ 內的 Watcom 版權字串、3 個 90 與指向 0x10003 的指標（fixup 0x3C9D4） | 0003c966 |
| 0003c9d8 | data_crt_initial_ds_selector_snapshot | 外部 | CRT（cstart）：_cstart_ 存下的 DS selector，__GETDS 讀回 | 0003caba, 0003cbc4 |
| 0003c9da | data_crt_dos_console_filename_string | 外部 | CRT（cstart）：字串 "con"，__exit_with_msg 取它的位址 | 0003cb95 |
| 0003cf6f | data_align_3cf6f | 外部 | 對齊空白：1 byte 00，在 CRT __set_binary 與 strcmp（0x3CF70）之間，沒有引用 | 0003cf6f, 0003cf70 |
| 0003d26f | data_align_3d26f | 外部 | 對齊空白：1 byte 00，在 crt_equivalent_fpe_default_handler 與 __MemAllocator（0x3D270）之間，沒有引用 | 0003d26f, 0003d270 |
| 0003d548 | LE_PAGE_48 | 刪除 | | 0003d545 |
| 0003dd08 | data_align_3dd08 | 外部 | 對齊空白：8 byte 00，在 CRT __delay 與 __STOSB（0x3DD10）之間，沒有引用 | 0003dd08, 0003dd10 |
| 0003e548 | LE_PAGE_49 | 刪除 | | 0003e546 |
| 0003e722 | data_align_3e722 | 外部 | 對齊空白：2 byte 00，在 CRT __prtf 與 AIL_internal_log_lock_acquire_3e724 之間，沒有引用 | 0003e722, 0003e724 |
| 0003fda5 | data_align_3fda5 | 外部 | 對齊空白：11 byte 00，在 CRT strcpy 與 AIL_internal_init_clock_globals（0x3FDB0）之間，沒有引用 | 0003fda5, 0003fdb0 |
| 00040334 | data_ail_dig_driver_configure_format_swap_jump_table | 外部 | AIL：AIL_internal_dig_driver_configure 的跳躍表，4 個指標 | 00040409 |
| 00040344 | data_ail_dig_driver_configure_channel_init_jump_table | 外部 | AIL：AIL_internal_dig_driver_configure 的跳躍表，4 個指標 | 000405d9 |
| 00040344 | switchdataD_00040344 | 外部 | AIL：同一張跳躍表上 Ghidra switch 分析自動產生的標籤（來源 ANALYSIS） | 000405d9 |
| 00040354 | data_align_40354_lea_nop_pad_12b | 外部 | 對齊空白：12 byte（兩條 LEA 形式的 NOP：8D 80 00000000、8D 92 00000000），在跳躍表與 AIL_internal_dig_driver_configure（0x40360）之間，沒有引用 | 00040354, 00040360 |
| 00040548 | LE_PAGE_51 | 刪除 | | 00040545 |
| 00041548 | LE_PAGE_52 | 刪除 | | 00041548, 00041574 |
| 00041548 | L_AIL_min_sample_buf_switchtable_41548 | 刪除 | | 00041548, 00041574 |
| 00041548 | data_ail_minimum_sample_buf_size_format_jump_table | 外部 | AIL：AIL_internal_minimum_sample_buffer_size_inner 的跳躍表，4 個指標 | 00041574 |
| 00041558 | data_align_41558_lea_nop_pad_8b | 外部 | 對齊空白：8 byte（8D 80 00000000、8B D2），在跳躍表與 AIL_internal_minimum_sample_buffer_size_inner（0x41560）之間，沒有引用 | 00041558, 00041560 |
| 0004180c | data_ail_voc_dispatcher_v2_chunk_type_jump_table | 外部 | AIL：AIL_internal_voc_dispatcher_v2 的 VOC 區塊類型跳躍表，10 個指標 | 0004185a |
| 0004180c | switchdataD_0004180c | 外部 | AIL：同一張跳躍表上 Ghidra switch 分析自動產生的標籤（來源 ANALYSIS） | 0004185a |
| 00041db7 | data_align_41db7 | 外部 | 對齊空白：8 byte 00，在 AIL_internal_dpmi_unlock_voc_dispatcher_41d91 之後，沒有引用 | 00041db7, 00041dc0 |
| 00041dbf | data_align_41dbf_inter_fn_zero_byte | 外部 | 對齊空白：1 byte 00，接在上一段之後、AIL_internal_init_mdi_state_arrays（0x41DC0）之前，沒有引用 | 00041dbf, 00041dc0 |
| 00043548 | LE_PAGE_54 | 刪除 | | 00043547 |
| 00044548 | LE_PAGE_55 | 刪除 | | 00044547 |
| 00045120 | data_ail_dig_pitch_bend_freq_scale_lookup_uint32_127 | 外部 | AIL：AIL_internal_dig_apply_pitch_bend 以 *4 索引的頻率比例表，128 個 dword（0x45120～0x4531F） | 0004562a-00045640 |
| 00045548 | LE_PAGE_56 | 刪除 | | 00045547 |
| 00045e35 | align_fill_45e35 | 外部 | 對齊空白：1 byte 00（未定義），在 CRT __setEFGfmt 與 __sys_init_387_emulator（0x45E36）之間，沒有引用 | 00045e35, 00045e36 |
| 0004651f | data_align_4651f | 外部 | 對齊空白：1 byte 00，在 CRT __brk 與 __int386x_（0x46520）之間，沒有引用 | 0004651f, 00046520 |
| 00046548 | LE_PAGE_57 | 刪除 | | 00046547 |
| 00046aa4 | data_crt_string_base36_digit_alphabet_46aa4 | 外部 | CRT：utoa 的數字字元表 "0123456789abcdefghijklmnopqrstuvwxyz" | 00046aee |
| 00046b4d | data_crt_string_base36_digit_alphabet_46b4d | 外部 | CRT：ultoa 的數字字元表（同上字串） | 00046b9a |
| 00047638 | ail_dig_mix_finalize_table | 刪除 | | 00047638, 000495c5 |
| 00047638 | data_ail_dig_mixer_format_finaliser_dispatch_table_a | 外部 | AIL：混音器的分派表，128 個指標，AIL_internal_mix_dispatch_format 以 *4 索引呼叫 | 000495c5, 0004961b |
| 00047838 | ail_dig_mix_sample_table | 刪除 | | 00047838, 0004947c |
| 00047838 | data_ail_dig_mixer_per_sample_dispatch_table_b | 外部 | AIL：混音器的分派表，128 個指標，AIL_internal_mix_dispatch_sample 以 [0x538A0] 的旗標組合 *4 索引呼叫 | 00049476-0004947c |
| 00048548 | LE_PAGE_59 | 刪除 | | 00048546 |
| 000499fa | data_align_499fa_inter_block_zero_word | 外部 | 對齊空白：2 byte 00，在 CRT __unhook387 結尾與 EMU387 emu387.obj 段起點 0x499FC 之間，沒有引用 | 000499fa |
| 000499fc | data_crt_emu387_default_state_word_at_off_6c | 外部 | CRT（EMU387）：__int7 的 FTST 以 CS: 讀出的 80 位元常數 0.0 的一段（dword） | 0004aa6e |
| 00049a00 | data_crt_emu387_default_state_word_at_off_70 | 外部 | CRT（EMU387）：__int7 的 FTST 以 CS: 讀出的 80 位元常數 0.0 的一段（dword） | 0004aa78 |
| 00049a04 | data_crt_emu387_default_state_word_at_off_74 | 外部 | CRT（EMU387）：__int7 的 FTST 以 CS: 讀出的 80 位元常數 0.0 的一段（word） | 0004aa82 |
| 00049a06 | data_crt_emu387_internal_constant_database_174b | 外部 | CRT（EMU387）：__int7 的常數與遮罩表，174 byte，以 CS: 加位移讀取 | 00049f61-00049f7a |
| 00049ab4 | data_crt_emu387_x87_opcode_dispatch_table_176ptrs | 外部 | CRT（EMU387）：__int7 的 x87 opcode 分派表，176 個指標 | 00049dfe |
| 00049d95 | data_align_49d95 | 外部 | 對齊空白：3 byte（87 DB 90，XCHG EBX,EBX 與 NOP），在 __int7_pl3 與 __int7（0x49D98）之間，沒有引用 | 00049d95, 00049d98 |
| 0004a548 | LE_PAGE_61 | 刪除 | | 0004a546 |
| 0004a8f5 | data_crt_emu387_int7_inline_dispatch_table_8ptrs_at_4a8f5 | 外部 | CRT（EMU387）：__int7 內的跳躍表，8 個指標（項目其餘 5 byte 是指令） | 0004a8ed |
| 0004aa34 | data_crt_emu387_int7_inline_dispatch_table_8ptrs_at_4aa34 | 外部 | CRT（EMU387）：__int7 內的跳躍表，8 個指標 | 0004aa2c |
| 0004aab5 | data_crt_emu387_int7_inline_dispatch_table_8ptrs_at_4aab5 | 外部 | CRT（EMU387）：__int7 內的跳躍表，8 個指標（項目其餘 byte 是指令） | 0004aaad |
| 0004acd0 | data_crt_emu387_int7_inline_dispatch_table_8ptrs_at_4acd0 | 外部 | CRT（EMU387）：__int7 內的跳躍表，8 個指標 | 0004acc8 |
| 0004adda | data_crt_emu387_int7_inline_dispatch_table_8ptrs_at_4adda | 外部 | CRT（EMU387）：__int7 內的跳躍表，8 個指標（項目其餘 byte 是指令） | 0004add2 |
| 0004aef2 | data_crt_emu387_int7_inline_dispatch_table_8ptrs_at_4aef2 | 外部 | CRT（EMU387）：__int7 內的跳躍表，8 個指標（項目其餘 byte 是指令） | 0004aeea |
| 0004b1a3 | data_crt_emu387_int7_inline_dispatch_table_4b184_entry7_high_byte_at_4b1a3 | 外部 | CRT（EMU387）：__int7 內 0x4B184 跳躍表（8 個指標）的最後 1 byte；表的其餘部分被反組譯成指令 | 0004b17c, 0004b1a3 |
| 0004b339 | data_crt_emu387_int7_inline_dispatch_table_8ptrs_at_4b339 | 外部 | CRT（EMU387）：__int7 內的跳躍表，8 個指標 | 0004b331 |
| 0004b99c | data_align_nop3_within_int7_at_4b99c | 外部 | 對齊空白：3 byte 90，在 __int7 內 0x4B99A 的 JMP 之後，沒有引用 | 0004b99a, 0004b99c |
| 0004bd47 | data_crt_emu387_int7_mantissa_precision_mask_table_16dwords | 外部 | CRT（EMU387）：__int7 的尾數遮罩表，32 個 dword，以 EBX*4 索引 | 0004be08, 0004be66 |
| 0004bf3b | data_crt_emu387_int7_align_int3_padding_5b_at_4bf3b | 外部 | CRT（EMU387）：__int7 內延伸精度常數 +1/5（0x4BF36～0x4BF3F）的後 5 byte | 0004bf35, 0004bf3a, 0004bf3b |
| 0004bf40 | data_crt_emu387_int7_atan_coeff_neg_one_third_at_4bf40 | 外部 | CRT（EMU387）：__int7 內的延伸精度常數 −1/3 | 0004bf40 |
| 0004bf4a | data_crt_emu387_int7_atan_coeff_one_at_4bf4a | 外部 | CRT（EMU387）：__int7 內的延伸精度常數 1.0 | 0004bf4a |
| 0004c2f5 | data_align_nop1_within_int7_at_4c2f5 | 外部 | CRT（EMU387）：__int7 內 0x4C2F4 的 RET 之後 1 byte NOP，接著是延伸精度常數與被定義成資料的指令，到 0x4C354 為止 | 0004c2f4, 0004c2f5 |
| 0004c548 | LE_PAGE_63 | 刪除 | | 0004c544 |
| 0004c569 | data_align_nop1_within_int7_at_4c569 | 外部 | CRT（EMU387）：__int7 內 0x4C568 的 RET 之後 1 byte NOP，接著是 18 個延伸精度常數 | 0004c568, 0004c569 |
| 0004c61e | data_crt_emu387_int7_word_lookup_table_9entries_at_4c61e | 外部 | CRT（EMU387）：sin／cos／tan 共用的 0x4C630 以 ECX*2 索引的 9 個 word | 0004c703-0004c70d |
| 0004c84b | data_align_nop1_within_int7_at_4c84b | 外部 | 對齊空白：1 byte 90，在 0x4C84A 的 RET 與常數 0x4C84C 之間，沒有引用 | 0004c84a, 0004c84b |
| 0004c84c | data_crt_emu387_int7_const_pow2_one_sixteenth_at_4c84c | 外部 | CRT（EMU387）：延伸精度常數 2^(1/16) 的低 dword，常數迴圈的起點 | 0004c9e9, 0004ca0e |
| 0004c850 | data_crt_emu387_int7_const_pow2_one_sixteenth_mantissa_high_at_4c850 | 外部 | CRT（EMU387）：同一常數的高 dword（+4） | 0004ca0a |
| 0004c854 | data_crt_emu387_int7_const_pow2_one_sixteenth_signexp_at_4c854 | 外部 | CRT（EMU387）：同一常數的符號與指數 word（+8） | 0004ca05 |
| 0004c856 | data_crt_emu387_int7_const_pow2_one_eighth_at_4c856 | 外部 | CRT（EMU387）：延伸精度常數 2^(1/8) 的低 dword | 0004ca0e, 0004ca22 |
| 0004c85a | data_crt_emu387_int7_const_pow2_one_eighth_mantissa_high_at_4c85a | 外部 | CRT（EMU387）：同一常數的高 dword（+4） | 0004ca0a |
| 0004c85e | data_crt_emu387_int7_const_pow2_one_eighth_signexp_at_4c85e | 外部 | CRT（EMU387）：同一常數的符號與指數 word（+8） | 0004ca05 |
| 0004c860 | data_crt_emu387_int7_const_pow2_one_quarter_at_4c860 | 外部 | CRT（EMU387）：延伸精度常數 2^(1/4) 與 2^(1/2)，共 20 byte，同一個迴圈每圈加 10 讀到 | 0004c860, 0004ca22 |
| 0004cbcf | align_fill_4cbcf | 外部 | 對齊空白：1 byte 00（未定義），在 crt_equivalent_linker_padding_4cbce 與 __init_80x87（0x4CBD0）之間，沒有引用 | 0004cbcf, 0004cbd0 |
| 0004d33d | data_align_4d33d | 外部 | 對齊空白：3 byte 00，在 CRT _dos_setvect 與 crt_equivalent_matherr_default_thunk（0x4D340）之間，沒有引用 | 0004d33d, 0004d340 |
| 0004d44f | data_align_4d44f | 外部 | 對齊空白：1 byte 00，在 CRT __Nan_Inf 與 fabs（0x4D450）之間，沒有引用 | 0004d44f, 0004d450 |
| 0004d461 | align_fill_4d461 | 外部 | 對齊空白：3 byte 00（未定義），在 CRT IF@DABS 與 IF@LOG（0x4D464）之間，沒有引用 | 0004d461, 0004d464 |
| 0004d548 | LE_PAGE_64 | 刪除 | | 0004d546 |
| 0004d7ba | data_align_4d7ba | 外部 | 對齊空白：2 byte 00，在 CRT __cvt 與 __ModF（0x4D7BC）之間，沒有引用 | 0004d7ba, 0004d7bc |
| 0004d939 | data_align_4d939 | 外部 | 對齊空白：3 byte 00，在 CRT __log87_err 與 __CmpBigInt（0x4D93C）之間，沒有引用 | 0004d939, 0004d93c |
| 0004da58 | data_crt_inline_pow10_table_inside_Bin2String_body | 外部 | CRT：__CmpBigInt 用的 10 的次方表（22 個 8 byte 整數，高位 dword 在前，0x4D94E、0x4D953），經 0x4D93E 的 CALL 取得位址；在 __Bin2String 的 RET（0x4DA52）之後，不屬於它 | 0004da58 |
| 0004db62 | data_align_4db62 | 外部 | 對齊空白：2 byte 00，在 CRT frexp 與 modf（0x4DB64）之間，沒有引用 | 0004db62, 0004db64 |
| 0004e548 | LE_PAGE_65 | 刪除 | | 0004e544 |
| 00032a00 | ref:000103be | 刪除引用 | | 000103be-000103cb |
| 00032a00 | ref:000110a3 | 刪除引用 | | 000110a3-000110a8 |
| 00010000 | ref:00017ad6 | 刪除引用 | | 00017ac4-00017ad6 |
| 00010000 | ref:00026178 | 刪除引用 | | 00026173-00026178 |
| 00032a00 | ref:00029136 | 刪除引用 | | 00029136-0002913b |
| 00032a00 | ref:00029149 | 刪除引用 | | 00029149-00029151 |
| 0003c796 | ref:0003c845 | 保留引用 | | 0003c83e-0003c849 |
| 00010000 | ref:0003d493 | 刪除引用 | | 0003d493-0003d49a |
| 00010000 | ref:00041973 | 刪除引用 | | 00041973-00041978 |
| 00010000 | ref:00041994 | 刪除引用 | | 00041994-000419a2 |
| 0004531c | ref:00045640 | 保留引用 | | 0004562a-00045640 |
| 00010000 | ref:000493c9 | 刪除引用 | | 000493c5-000493cf |
| 000479f4 | ref:0004947c | 刪除引用 | | 000493a8, 00049416, 00049476-0004947c |
| 00049aa7 | ref:00049f61 | 刪除引用 | | 00049f56-00049f61 |
| 00049aa7 | ref:00049fb3 | 刪除引用 | | 00049fa8-00049fb3 |
| 0004c62e | ref:0004c70d | 保留引用 | | 0004c703-0004c70d |
| 0004c84c | ref:0004c9f8 | 保留引用 | | 0004c9e9-0004c9f8 |
| 0004c856 | ref:0004c9f8 | 保留引用 | | 0004c9e9-0004ca25 |
| 0004c854 | ref:0004ca05 | 保留引用 | | 0004c9e9-0004ca05 |
| 0004c85e | ref:0004ca05 | 保留引用 | | 0004c9e9-0004ca25 |
| 0004c850 | ref:0004ca0a | 保留引用 | | 0004c9e9-0004ca0a |
| 0004c85a | ref:0004ca0a | 保留引用 | | 0004c9e9-0004ca25 |
| 0004c84c | ref:0004ca0e | 保留引用 | | 0004c9e9-0004ca0e |
| 0004c856 | ref:0004ca0e | 保留引用 | | 0004c9e9-0004ca25 |
| 0004c856 | ref:0004ca22 | 保留引用 | | 0004c9e9-0004ca22 |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
