# 長手寫組語本體的寫法

Type: grilling
Status: resolved
Blocked by: 20

## Question

[手寫組語對齊的可行性試做](20-handwritten-asm-alignment-prototype.md) 證明整個本體寫成 `#pragma aux` 可以對齊原版，但 wcc386 9.5a 的單一 aux 區段最多 127 bytes（超過可能被靜默截斷）、標籤只在區段內有效、往前的條件跳躍一律編成短跳，所以長本體要拆成多段，跨段與遠距離的跳躍要用 `db` 寫出原版位移（試做裡 `fd2_rle_blit_sprite` 拆 6 段、15 個這種跳躍）；同一原始檔裡逐 byte 相同的尾段還會被編譯器合併。這讓組語版難讀、易錯，正確性完全靠逐條指令比對關卡。要決定：

- 長本體的寫法：維持「aux 分段 + `db` 跳躍」並規定拆段位置、跳躍的寫法與註解格式；或改用 9.5a 以外的組譯器（產生 OMF 物件給 wlink 連結）寫獨立的 `.asm`，評估是否違反「以 Watcom 9.5a 建置」的前提與建置流程的影響；或由腳本從原版 bytes 產生 aux（與「語意判斷不交給機械」及可讀性的關係）；或其他做法。是否需要修訂 `docs/adr/0001-handwritten-asm-functions-as-inline-asm.md`。
- 尾段合併的處理：獨立原始檔、檔內排列，或其他避開方式；判斷者如何事先知道哪些函式會被合併（逐條比對是事後偵測）。
- 逐條指令比對（`proto_asmalign_insncmp.java`／`.py`）列為組語版建置關卡的具體形式：比對對象、何時跑、與 `rebuild_info/verification.md` 關卡的關係（可與 [三層驗證的最終規格](09-verification-spec.md) 一起定）。

## Answer

**長本體維持手寫「aux 分段 + `db` 跳躍」，依下列規則寫；不用 9.5a 以外的組譯器，也不由腳本產生 aux。尾段合併不為關卡改變 src/ 的檔案組織：關卡改成沿控制流比對實際執行的指令序列，編譯器造成、但執行序列相同的版面差異由判斷者逐筆記錄例外。關卡是純 Python + capstone、以 bytes 判定為主，每次改動 src/ 後的建置都跑。「手寫組語函式」的範圍擴大到所有沒有堆疊探測開頭的遊戲函式，由判斷者逐一確認。** ADR 0001 已依此修訂。

### 1. 範圍

- 原版中符合舊定義（沒有 `PUSH n; CALL __CHK` 開頭，且使用字串指令、`LOOP` 或 `ROL`）的遊戲函式共 43 個，試做做過 16 個；超過一段上限、必須拆段的有 8 個（`fd2_rle_blit_sprite`、`fd2_tile_blit_24x24_remap`、`_with_tint_offset`、`_with_remap_table`、`_dimmed_grayscale`、`fd2_rle_blit_with_palette_remap`、`fd2_blit_glyph_1bpp_with_outline`、`fd2_blit_sprite_scaled_with_skip`）。原版用到往前 rel32 條件跳躍的只有 `fd2_rle_blit_sprite` 的 1 個；試做的 21 個 `db` 跳躍絕大多數是拆段後跨段才產生的。
- 這 43 個函式全部落在兩個位址連續的區塊：ANI 解碼段（0x36AE7 起）與程式最末段（0x4DB84 到結尾）。最末段裡每個函式都沒有 `__CHK` 開頭，包括沒有特徵指令的尋路 8 個函式與表格取值函式；抽看的兩個（`fd2_get_char_base_entry`、`fd2_pathfind_record_destination_xy`）寫法都不是 wcc386 的產出。**推論**：最末段原本是同一個手寫 `.asm` 物件。
- 因此範圍改為「沒有堆疊探測開頭的遊戲函式，由判斷者逐一讀 asm 確認不是編譯器產生的」，不再要求特徵指令（`GLOSSARY.md`「手寫組語函式」與 [手寫組語函式的時序對齊方式](19-handwritten-asm-timing-alignment.md) 第 2 節已改）。依新範圍，候選約 66 個；實際清單是判斷者的紀錄。沒有特徵指令的函式改寫成 C 後指令數同樣會變，第 20 張剩下的 23 個時序鍵是否與它們有關仍是**推論**，由 [三層驗證的最終規格](09-verification-spec.md) 在全部對齊後重量。

### 2. 不用其他組譯器、不由腳本產生

- 本機沒有任何組譯器（Watcom 9.5／9.5a／9.5b／9.5c 都沒附 WASM，PATH 上也沒有 nasm／jwasm／uasm／ml／tasm）；建置工具鏈維持 Watcom 9.5a 加 DOSBox-X。
- 由腳本從原版 bytes 產生 aux 沒有試做驗證過，不採用；手寫的寫法已由第 20 張實證可行。

### 3. 9.5a inline assembler 的實測行為（`proto_asmalign_auxsyntax_probe.py`、`proto_asmalign_tailmerge_probe.py`）

- **區段長度**：L = 實際 bytes + 每個 fixup 6 +（區段內有任何 fixup 時）0xFF byte 的個數。L ≤ 127 正常；L = 128 不報錯、區段變成 0 byte；L ≥ 129 時，有 fixup 報 `E1142`，沒有 fixup 則不報錯、只留下亂掉的部分 bytes（物件檔已損壞）。fixup 成本與指令長度、位置無關。`fd2_tile_blit_24x24_solid_color`（127 bytes，無 fixup，L = 126）可寫成單一區段，與原版逐 byte 相同。
- **註解**：只有 C 註解 `/* */` 安全——放在字串之後、行尾反斜線之前，或自成一行並保留反斜線（跨行亦可），bytes 不變。`//` 加行尾反斜線不報錯，但把後面整段（連同 `modify`）吃掉；字串內的 `;` 一律 `E1156`。
- **標籤**：必須單獨一個字串（`"L1:"`），與 `db` 同一字串報 `E1156`；不被引用的標籤不影響 bytes 與尾段合併。
- **尾段合併**：編譯器把 aux 程式碼在「帶全域符號 fixup 的指令」與「aux 區段邊界」切段；同一原始檔裡兩個函式的最後一段（含編譯器補的 `RET`）逐 byte 相同且至少 6 bytes 時，後面那個函式的這一段被換成跳進前面函式的 `JMP`；整個函式相同則兩個名字共用位址。標籤與跳躍目標不切段；中間隔其他函式、對調順序都照樣合併。沒有只關掉它的選項：`-ot`、`-od`、`-zm` 會改變整檔佈局或 codegen，函式宣告 `aborts` 會讓同檔呼叫端的呼叫變成 `jmp` 並刪掉之後的程式碼。
- 43 個函式中實際會合併的只有 `fd2_ani_decoder_chunk_row_decode_rle`／`_palette_load_rle`：相同尾段從各自讀完全域之後的 `CMP BX,DX` 到 `RET`，段內所有跳躍都落在段內，所以合併後執行的指令序列與結果和原版相同，只差每次呼叫多一條 `JMP`，符合「行為一致」。blittile.c 的 9 bytes 與 pathfnd.c／blitspr.c 的 8 bytes 相同尾段，因最後一段不同而不合併。

### 4. 長本體的寫法規則

1. **拆段**：每段 L ≤ 127。拆段位置由判斷者選在指令邊界，優先選原版自然的程式區塊邊界（迴圈開頭、分支匯合點）；每段 aux 依用途命名（如 `rle_blit_body`／`rle_blit_pass`）。靜默截斷由關卡抓，不另寫檢查。
2. **跳躍**：目標在同一段、且編碼與原版相同（往回，或往前的短跳）時用助記碼加標籤；跨段跳躍與原版為 rel32 的往前跳，才以 `db` 寫出原版的編碼與位移（位移 = 目標 − 跳躍指令結尾）。
3. **`db` 跳躍的註解**：字串後加 `/* JNZ P1 */`，寫出助記碼與目標標籤；目標位置在它所在的段裡定義該標籤（不被引用也可以）。
4. **禁止**：`//` 註解、字串內的 `;`；標籤單獨一個字串。除了 `db` 跳躍的註解，組語本體不加其他逐段註解。
5. 尾段合併不避開：同檔的函式照程式組織擺放（ANI 那一對留在 `anidec.c`），合併以第 5 節的例外紀錄處理。組語本體結尾若需要定義給跳躍用的結尾標籤而自帶 `ret`，編譯器補的 `RET` 會成為走不到的尾端 byte，同樣記為例外。

### 5. 關卡（`proto_asmalign_insncmp_cs.py`）

- **判定以 bytes 為主**：fixup 欄位比「符號名＋位移」（原版名稱與範圍執行時從 Ghidra 讀，重建版從 `fd2.map`；fixup 必須正好落在 capstone 的位移或立即數欄位上，否則報 `FIXUP-MISALIGNED`），相對跳躍欄位改比目標，其餘 bytes 必須逐一相同，只容許 reg,reg 的方向位元對（ModRM mod=3、reg 與 r/m 互換）。capstone 只負責切指令邊界、找跳躍欄位與產生報告；只比 capstone 文字會漏報（`F2`／`F3`／`2E`／`3E` 前綴在文字上消失），所以不採用。
- **沿控制流同步走訪**：兩邊從入口成對走；條件跳躍、`LOOP`、`JECXZ` 兩個後繼都走；相對 `JMP` 跟著走、跨函式也跟；`CALL` 不進入，只比目標同名；`RET` 與間接 `JMP` 結束該路徑；同一位址配到另一邊兩個不同位址算序列不同。一邊是無條件 `JMP`、另一邊不是時記一筆尾段合併並追到目標再配對；走完後函式範圍內沒被走到的 bytes 記為走不到的 bytes。
- **不自動接受任何差異**：序列不同一律失敗，不能以紀錄豁免；版面差異（尾段合併、走不到的 bytes）要與判斷者的例外紀錄完全吻合才通過，沒記錄的與過期的紀錄都失敗。紀錄是 TSV（函式、種類、哪一邊、相對入口位移、長度、目標符號＋位移或 bytes、asm 理由），理由空白、格式不合、重複時整檔拒絕。
- **誰寫例外紀錄**：關卡失敗時回報位置後停下，判斷者（讀過該筆 asm 的使用者或 agent）讀 asm 決定是錯誤（改 src/）或是執行序列與行為都相同的編譯器差異（新增紀錄附 asm 理由）；agent 可以自行新增，紀錄隨 commit 留存供使用者審查。
- **何時跑**：每次改動 src/ 後的建置都跑（改動同檔其他函式也可能觸發合併）；單次約 0.8～1.0 秒，不需攤平或匯入 Ghidra。
- **驗證**（逐案）：
  - 與 Ghidra 交叉對照：原版 102 個沒有 `__CHK` 開頭的遊戲函式 2230 條、試做組語版 559 條、C 版 695 條，bytes、指令邊界、fixup 落點不一致都是 0，其餘全是寫法差異（條件碼拼法、字串指令隱含運算元、REP 位置、`ptr` 大小、`PUSHAD`／`pushal`）。全程式 76823 條另有 CRT `__int7` 的跳躍表被 Ghidra 當成程式碼，不是 capstone 的錯。
  - 第 20 張組語版 16 個函式：14 個與原版逐條相同；`_palette_load_rle`（+0x42）與 `_row_decode_rle`（+0x45）各多一個走不到的 `RET`（本體以 `"%send: ret"` 結尾、編譯器又補一個；Ghidra 版比對依控制流建本體，所以沒看到）。沒有紀錄時正好點出這 2 處，加 2 筆紀錄後通過；位移錯 1 或多一筆不存在的紀錄都失敗。
  - 真實合併（`proto_asmalign_build.py --merge-rle`，ANI 那一對放同一檔）：`row_decode_rle` 在 +0x12 變成跳進 `palette_load_rle+0xF` 的 `JMP`；沒有紀錄時點出該 `JMP` 而失敗，加紀錄後通過。
  - 注入錯誤：rel8 位移、截斷、全域引用指錯符號、fixup 錯位、reg,reg 只翻方向位元、前綴順序互換、尾端多出的 bytes、合併尾段改 1 byte（即使有合併紀錄）、`JMP` 到別處但之後序列不同，全部失敗且位置正確；146 條 reg,reg 換編碼與未修改的對照組通過。C 版 16 個全部在入口就失敗。
- **已知限制**（交給 [三層驗證的最終規格](09-verification-spec.md) 定正式規格時處理）：本體不連續、入口不是最低位址的函式目前直接報錯（候選中有 `fd2_load_and_fade_in_cinematic_image`）；map 裡沒有的 static 符號以「鄰近符號＋位移」表示；不會返回的 `CALL`、`INT3`／`HLT`、遠跳躍當成會往下走；原版那一邊的尾段合併邏輯沒有實例可測；跳回函式入口的跳躍要求兩邊同名。這些都只會造成誤判為不同。

### 6. 交給其他票

- 正式關卡的實作、例外紀錄檔的位置、列入 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」與上述限制：[三層驗證的最終規格](09-verification-spec.md)。
- 依新範圍逐一確認手寫組語函式、依第 4 節規則改寫、例外紀錄的產生：[逐函式處理的執行編排](10-execution-orchestration.md)。

### 試做工具

`tools/src_ghidra_refine/`：新增 `proto_asmalign_tailmerge_probe.py`、`proto_asmalign_auxsyntax_probe.py`、`proto_asmalign_insncmp_cs.py`（`cmp`／`flow`／`flowtest`／`inject`／`xcheck`）、`proto_asmalign_insncmp_cs_dump.java`、例外紀錄範例 `proto_asmalign_flow_exceptions_asm.tsv`／`_merge.tsv`；`proto_asmalign_build.py` 加 `--merge-rle`。輸出在 `workspace/src_ghidra_refine/asmalign/{tailmerge,auxsyntax,insncmp_cs,build_asm_merge}/`。
