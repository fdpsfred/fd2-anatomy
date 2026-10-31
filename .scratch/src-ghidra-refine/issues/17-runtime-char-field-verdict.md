# runtime_char +0x3C／+0x4E 欄位語意裁決

Type: prototype
Status: out-of-scope
Blocked by: 10, 16

## Question

`runtime_char` +0x3C（src/ 的 `exp_carry` 與 Ghidra 的 `bMovement_order`）和 +0x4E（src/ 的 `stat4_current`）的語意，要以 asm 證據裁決。依原則，判斷者要先確認**所有**可能存取這兩個位置的指令才能定案。已找到的證據見 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 4 節，但那只是回溯候選清單，不是完整的引用。

「所有引用」的範圍包括：

- 經暫存器的記憶體存取（`M:`）：任何一筆在判斷者歸類之前都可能指向 runtime_char，要確定所有引用，等於要歸類幾乎整個全集。
- 欄位選擇器（位移由參數決定）與跨欄位的寬存取（例如 0x210D8 的 word 加法從 +0x3B 碰到 +0x3C）。
- 區塊範圍引用：`memmove` / `memset` / `fread` / `fwrite` 與字串指令，要展開起點與長度（見 [全集補上 LEA 位移與其他漏收的指令常數](14-universe-lea-and-uncovered-constants.md)）。
- 堆疊存取（`S:`）與實際寫入堆疊的 `M:`：runtime_char 有沒有堆疊實體，由判斷者歸類這些 key 時逐筆看到（見 [堆疊上的結構與陣列實體是否收進全集](15-stack-instances-in-universe.md)）。堆疊實體也可能只以 `MOV reg,ESP` 取位址傳給 callee，擁有者函式裡沒有任何 key、元素只在 callee 以 `M:` 被存取（實例見 [全集加入堆疊存取 key 與框架位移證據](16-universe-stack-keys-and-frame-offsets.md) 第 4 節的 `drops_buf`），所以要追到 callee 的 `M:` key 指回 caller 的堆疊。

做法取決於 [逐函式處理的執行編排](10-execution-orchestration.md) 對「詞彙在何時、以多少證據定案」的決定。第 10 張決定後再看這張票是在試做階段做，還是併入執行階段、移出本地圖的範圍。

## Comments

- 列為範圍外（由 [逐函式處理的執行編排](10-execution-orchestration.md) 決定）：詞彙定案改為「先全部歸類、再設計詞彙」，這兩個欄位的裁決要等執行階段第 1 階段把全集歸類完，在第 2 階段詞彙設計時由負責 `runtime_char` 的判斷者完成，不在規劃階段試做。
