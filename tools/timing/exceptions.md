# 容許的一條指令差別

計數必須完全相等，只有下面三種差別可以由判斷者的紀錄排除。規則相同：

- 規格要指名套用哪些函式的列（被追蹤的函式自己，或它呼叫到的函式）；沒有指名的函式每一條指令都計數。
- 每一列先與程式碼核對，不符就拒絕執行。核對的是多出那條指令的那一邊，另一邊不核對；只有 `fall` 列兩邊都核對。規格指名的函式在紀錄中沒有任何一列，也拒絕執行。核對過的那條指令照常執行但不計數，執行次數另外回報（`not counted … ran N times`）。扣掉之後兩邊仍須完全相等。
- 指名的函式有任何一列在這次跑的全部快照中一次都沒有被執行到（`NEVER RUN`）時，規格不通過：從規格刪掉那一行，或補上走得到它的驅動呼叫。用 `--chapters` 只跑一部分快照時也可能因此不通過，先跑完整的規格再判斷。
- 核對從函式入口沿直接的控制流程走，範圍到下一個函式入口為止。只能經由跳躍表到達的指令、入口之前或本體其他區段的指令，指到那裡的列會被拒絕。

前兩種的紀錄檔以 tab 分隔，檔尾要有換行；判斷者 `judge` 不能是 `script`，`note` 不能空白。

## 與別的函式共用的結尾

原版的編譯單位比 src/ 的檔案大得多（[`original_compiler.md`](../../rebuild_info/original_compiler.md#編譯單位)「編譯單位」），同一個編譯單位中不同函式相同的結尾會被合併成一份：函式以一條 `JMP` 進入另一個函式本體內的結尾，或不帶 `RET` 直接接上下一個函式。合併的對象在 src/ 不在同一個檔時，重建版無法這樣合併，兩邊因此差一條 `JMP`。

紀錄在 `tests/timing/shared_epilogue.tsv`（`func kind addr target judge note`，`note` 寫 asm 依據；位址是 8 位小寫十六進位，`fall` 的 `target` 寫函式名稱），規格寫 `epilogue 函式`：

- `jmp`：原版的 `func` 在 `addr` 有一條無條件 `JMP` 跳到函式本體以外的位址 `target`，重建版沒有這一條（通常是自己的結尾）；
- `fall`：原版的 `func` 在 `addr` 結束而沒有 `RET` 或 `JMP`，`addr` 就是函式 `target` 的入口；重建版以 `JMP target` 結束，而且本體中這樣的 `JMP` 正好一條。

## 多一條暫存器搬移

同一句 C 因整個函式的暫存器配置不同而差一條 `MOV`，行為相同。例如 `R = A + T` 一邊編成 `MOV R,[A]`／`ADD R,EAX`，另一邊只有 `ADD R,[A]`；也可能是一邊先把值複製到另一個暫存器再計算。成因見 [`original_compiler.md`](../../rebuild_info/original_compiler.md#暫存器配置造成的一條搬移)「暫存器配置造成的一條搬移」。

- **先試寫法**：先依 [`original_compiler.md`](../../rebuild_info/original_compiler.md#原版的指令對應的寫法)「原版的指令對應的寫法」試過，確認沒有自然的寫法能重現原版，才能記錄；不能為了指令相同寫出不自然或改變行為的程式。
- **紀錄**在 `tests/timing/register_move.tsv`（`func side at judge note`），規格寫 `allocation 函式`。`side` 是 `orig`（原版多那一條，`at` 是它的位址，8 位小寫十六進位）或 `build`（重建版多那一條，`at` 是 `K:mov ...`：函式中依位址順序第 K 個、從 1 起算、文字相同的指令，文字依 capstone 的寫法）。`note` 寫明兩邊各是哪幾條指令（原版附位址）與試過的寫法。只有 `MOV` 可以記。
- 函式再改寫後，`build` 列的 `at` 可能對不上而被拒絕，由判斷者重新確認後更新。

## 組語版的尾段合併

同一原始檔裡兩個函式最後一段的 bytes 相同時，WPP386 會把其中一個的這一段換成跳進另一個本體的 `JMP`（條件見 [ADR 0001](../../docs/adr/0001-handwritten-asm-functions-as-inline-asm.md)），組語版因此比原版多執行這一條。

紀錄就是組語逐條比對關卡已核對的 `tests/asm_align/flow_exceptions.tsv` 中的 `tailmerge` 列（欄位見 [`tests/asm_align/_index.md`](../../tests/asm_align/_index.md)），不另外記；規格寫 `tailmerge 函式`，函式是帶有那條 `JMP` 的那一個（`func` 欄）。`side` 為 `rebuild` 的列套用在原版以外的每一邊，`orig` 的列套用在原版。

工具核對函式入口加 `offset` 的位置是一條長度與目標都符合的無條件直接 `JMP`。src/ 改動使紀錄過期時（合併消失、位移或目標改變），正式建置的組語逐條比對關卡也會失敗，由判斷者依該關卡的報告更新紀錄。
