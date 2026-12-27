# 108: 重新檢討白光柱特效當機的原因與修法

Status: resolved
Blocked by: 105

## What to build

使用者要求（2026-12-27）：重新檢討這個舊 bug 是否與有沒有連結 387 模擬器有關，以及當時的修法是否正確。

舊 bug：重建版在 86Box-macOS（Apple Silicon，開 recompiler）播放白光柱法術特效時當機，原版在同一環境正常，DOSBox-X 與 86Box 的 interpreter 也正常。紀錄在 `rebuild_info/build_test/playtest_bugs.md` F 類、`rebuild_info/equivalence/rules.md`「math intrinsic 呼叫形式」、`rebuild_info/link/wlink_settings.md`；修正是 commit `15d32073d`（2026-07-08，在三個 `.c` 檔於 `<math.h>` 之前定義 `__NO_MATH_OPS`），使用者事後實機確認不再當機。

需要重新檢討的理由：

- 當時的建置沒有連結 387 模擬器（`-fpi87`），原版有；第 105 張才改成 `-fpi`。當時沒有考慮這個差異。
- 「86Box 的 dynarec 誤執行 `__@DSQRT` 的 FTST／FSTSW／SAHF 路徑、`sqrt` 回傳 0.0」是由當機現場的暫存器推出的，紀錄中沒有直接量到。
- 當時的編譯器是 WCC386；現在遊戲檔以 WPP386 編譯，紀錄說定不定義 `__NO_MATH_OPS` 都一樣。

## Acceptance criteria

- [x] 從 git 還原三個版本（修正前、修正後、現在），各自列出：浮點選項、編譯器、連結了哪些浮點模組、`sqrt`／`sin`／`cos` 的呼叫形式，與原版對照
- [x] 逐條追出 `sqrt`、`__@DSQRT` 與錯誤處理路徑在執行時讀寫的全部狀態（FPU 控制字與狀態字、`__8087`／`__real87` 等 CRT 變數、模擬器安裝的中斷向量與 CR0 位元），附 asm 位址；每一項寫明有沒有連結模擬器會不會不同。由此回答：這個 bug 與模擬器有沒有關係，證據是什麼
- [x] 隔離兩個變因：以修正前的 src/ 做出「有／沒有模擬器」×「有／沒有 `__NO_MATH_OPS`」四種建置，比對機器碼與連結結果；在本機能用的環境實際執行並記錄 `sqrt` 的回傳值與 `count`。本機重現不了當機時照實寫，不把沒有當機當成證明
- [x] 原本的根因說法逐句分成「有直接證據」「推論」「不成立」；86Box 的缺陷要有可查的出處（86Box 的原始碼或問題紀錄），找不到就標明是推論
- [x] 判定修法是否正確：現在的 `FD2.EXE` 中三個函式的呼叫形式與原版逐指令對照；`__NO_MATH_OPS` 在現在的建置有沒有作用、該保留還是移除，附理由。原版的迴圈在 `count` 為 0 時會不會同樣失控也要寫明
- [x] 需要使用者在 86Box 上確認才能定論的部分，準備好可直接執行的檔案與步驟，寫在 Comments 交給使用者；不必等結果才結案
- [x] 上述文件、`src/` 的註解與 `tools/fd2_build/build_fd2.py` 的註解改成查證後的結論；改到 src/ 時依 `rebuild_info/verification.md` 過關

依據：[spec](../spec.md)。

## Comments

### 兩個問題的答案

1. **與有沒有連結 387 模擬器無關。** 修正前的程式不論有沒有連結模擬器，機器碼相同、進入 `main` 時浮點單元狀態相同，錯誤條件成立時都得到 count 0。造成差別的是 `sqrt` 的呼叫形式。
2. **當時的修法正確。** 它讓三個檔的呼叫形式與原版相同，不是繞過問題。現在的遊戲檔由 WPP386 編譯，不需要 `__NO_MATH_OPS` 就呼叫具名函式；它在現在的建置沒有任何作用，留著只會讓人以為呼叫形式靠它維持，所以已移除。移除後重新建置，`FD2.EXE` 與 baseline 逐 byte 相同（`hash_check.py`，sha256 `3c9da15b…`），所以不需要跑 runtime 的關卡。

沒有在 86Box 上直接量到的部分仍是推論（見「根因說法逐句」）。

### 三個版本與原版

| | 修正前 `395221d7c` | 修正後 `15d32073d` | 現在 | 原版 |
|---|---|---|---|---|
| 遊戲檔編譯器 | WCC386 9.5a | WCC386 9.5a | WPP386 9.5a | C++ 編譯器（`original_compiler.md`） |
| 浮點選項 | `-fp5 -fpi87` | `-fp5 -fpi87` | `-fp5 -fpi` | `-fpi` 或不給選項 |
| `sqrt387`、`trig387`、`chk8087`、`init8087`、`math87e` | 有 | 有 | 有 | 有 |
| 387 模擬器（`386inite`、`emu387`） | 無 | 無 | 有 | 有 |
| `sqrt`／`sin`／`cos` 的呼叫 | `IF@DSQRT`／`IF@DSIN`／`IF@DCOS` | 具名 | 具名 | 具名（0x3C6FC／0x3C898／0x3C885） |

`395221d7c` 的前一個 commit 沒有 `-fp` 選項，建出來有連結模擬器、同樣呼叫 `IF@DSQRT`。`395221d7c` 的註解已經記載這個當機，並以為改成 `-fpi87` 就會修好；之後仍然當機，才有 `15d32073d`。
這表示有、沒有模擬器時都當機過，但只是由 commit 的文字得知，沒有當時的紀錄可查。

現在的 `FD2.EXE` 與原版逐指令對照（`tools/compiler_id/fndiff.py`）：`fd2_render_circle_anim_row`（`sqrt`）、`fd2_scatter_sprite_around_origin_with_random_offset`（`cos`、`sin`）、`fd2_tick_cast_anim_thunderclap`（`cos`、`sin`）的呼叫都是
兩個 `PUSH` 推入 double、`CALL` 具名函式、從 EDX:EAX 取回結果，指令相同；浮點呼叫附近的差別只有堆疊位置與重定位。

### 執行時讀寫的狀態

| 狀態 | 誰讀寫 | 有沒有連結模擬器會不會不同 |
|---|---|---|
| 引數的正負 | `sqrt` 以整數指令檢查（0x3C6FC～0x3C710）；`__@DSQRT` 以 `FTST`（0x3C73B）、`FNSTSW`（0x3C741）、`XCHG`（0x3C745）、`SAHF`、`JAE` | 不會 |
| 控制字 | 啟動時由 0x5391C 載入，值是 0x127F（53 位元精度、例外全部遮蔽）；`sqrt` 路徑不改，`__CHP`（0x377A4）改捨入方向後還原 | 不會，實測兩種都是 0x127F |
| 狀態字、標籤字 | `__chk8087`（0x460D5，其中的 `FNINIT` 在 0x460EA）與 `__init_80x87`（0x4CBEF～0x4CBF3）最後重設 | 不會，實測兩種都是 0000／FFFF。模擬器先推入的四個 0 被這次重設清掉 |
| `__8087`（0x527F4）、`__real87`（0x527F5） | 啟動時寫入；0x527F4 由 `__chk8087`、`IF@SIN`、`IF@COS`、`IF@TAN` 讀，0x527F5 由 `__init_8087`、`_fpreset` 讀；`sqrt` 與 `__@DSQRT` 都不讀 | 不會，實測都是 3 |
| INT 7 向量、CR0 | 只有模擬器安裝時才改（0x45E67 起、`__hook387` 0x498D6）；有浮點硬體時跳過（0x45E41～0x45E49） | 不會，實測兩種相同 |
| 錯誤路徑 | `__math87_err`（0x45CC3）→ `__math1err`（0x49660）→ `__math2err`（0x4968A）→ `_matherr`（0x4CCEE）：呼叫 0x539A8 的處理函式、印訊息到 stderr、設 `errno`，傳回 0.0 | 不會 |

以上 CRT 函式的機器碼，在修正前、修正後、兩種加上模擬器的建置與現在的建置中，都與原版相同（重定位的欄位除外）。

### 兩個變因的四種建置

修正前的 src/，64 個目的檔：有沒有模擬器只差要求的預設程式庫，以及 6 個檔多引用 `__init_387_emulator`；機器碼、公開符號與 fixup 相同；有沒有 `__NO_MATH_OPS` 只有 `rndscene`、`spellcin`、`anisummn` 不同，差在呼叫的符號與參數傳法。

| 模擬器 | `__NO_MATH_OPS` | 正常的浮點單元：count | `FTST` 結果改成「無法比較」 |
|---|---|---|---|
| 無 | 無（`IF@DSQRT`） | 與算式相同 | 呼叫 `__math87_err`，count 0 |
| 有 | 無（`IF@DSQRT`） | 與算式相同 | 呼叫 `__math87_err`，count 0 |
| 無 | 有（具名） | 與算式相同 | 不執行 `FTST`，count 34 |
| 有 | 有（具名） | 與算式相同 | 不執行 `FTST`，count 34 |

這張表是以 CPU 模擬器（unicorn）執行連結好的 `fd2_render_circle_anim_row`；正常的部分每種掃過 4 萬多列（圓心 x 取呼叫者會用的 12、156、300），最小 count 是 2，原版與現在的 `FD2.EXE` 結果與「具名」相同。原版與沒有巨集的兩種可用 `tools/t108_86box/ftst_fault.py` 重做。改過的那一次用圓心 y=111、半徑 11、第 112 列。
在 DOSBox-X（normal 與 dynamic_x86 兩種核心）以檢查程式執行四種建置：`sqrt` 對 1～121 的整數各呼叫 20000 次全部正確，畫圓函式 4200 列的長度全部正確。**本機重現不了自然發生的當機**；本機沒有當機不能證明任何事，上面的 count 0 是人為改變 `FTST` 的結果得到的。

### count 變成 0 的其他來源

- 半徑與比例：圓內每一列的半寬至少是 1，呼叫者的半徑都大於 0。
- 圓心的 x 在視窗外夠遠時 count 會是 0 或負數。逐一看過呼叫者，x 都在視窗內（第幾格 ×24＋12）；y 可以在視窗外（第 27 章結尾是 -8），但不影響 count。重建版與原版的算法相同，就算發生也不會只有重建版當機。
- 原版的迴圈（0x4DB9C）沒有檢查 0，count 是 0 時同樣會失控。

### 根因說法逐句

| 原本的說法 | 判定 |
|---|---|
| WCC386 把 `sqrt()` 編成 `IF@DSQRT` 的呼叫，引數留在 ST(0)，以 `FTST`／`FSTSW`／`SAHF` 檢查 | 有直接證據（目的檔與 asm） |
| 原版從未執行這條路徑 | 有直接證據：0x3C736 與 0x3C738 沒有任何引用 |
| `IF@DSQRT` 就是 `__@DSQRT`（0x3C738） | 不成立：`IF@DSQRT` 與 `IF@SQRT` 同是 0x3C736，執行 `MOV AL,3` 後才進入 0x3C738 |
| `sin`／`cos` 的真名是 `IF@SIN`／`IF@COS`，不是 `IF@DSIN`／`IF@DCOS` | 不成立：是同一個位址的兩個名稱 |
| 86Box 的 recompiler 會算錯這條路徑 | 有出處：`FTST` 的缺陷在 86Box 的 commit [`c2d835ede6`](https://github.com/86Box/86Box/commit/c2d835ede6e5f40591f87362728373eb50d8a8b9)（PR [#8350](https://github.com/86Box/86Box/pull/8350)，2026-10-16）修正，修正前的 v4.0～v6.0 都有。把它產生的 ARM64 指令照原始碼重組後以 unicorn 執行（一次性的檢查，腳本沒有保留），暫存器裡留著無限大或 NaN 時，正數得到 4500（無法比較），修正後得到 0000 |
| 使用者當機那次就是這個缺陷，`sqrt` 傳回 0.0 | 推論：條件與現象都相符，但沒有在 86Box 上量到，也不知道暫存器裡的無限大或 NaN 從哪裡來 |
| `-fpi` 使 `sqrt` 經過模擬器的分派函式（`395221d7c` 的註解） | 不成立：`-fpi` 與 `-fpi87` 的呼叫相同 |

### 請使用者在 86Box 上確認

檔案在 `workspace/t108_86box/`（不進版控；重新產生：`python tools/t108_86box/build.py`，約一分鐘）。

1. 用當初會當機的 86Box（v6.0 或更早、recompiler 開啟；2026-10-16 之後的開發版已修正，測不出來），把 `CHECKA.EXE`、`CHECKB.EXE`、`RUN.BAT` 複製到有 `DOS4GW.EXE` 的遊戲資料夾，執行 `RUN.BAT`，把產生的 `CHECK.TXT` 交回，並附上 86Box 的版本。若當掉而沒有執行第二個，重開機後單獨執行 `CHECKB.EXE`。
   - A（沒有模擬器）與 B（有模擬器）結果相同：證實與模擬器無關。
   - `FTST scratch=infinity` 那一行的錯誤次數接近 20000、`last status` 是 4500：證實這台 86Box 有這個缺陷。
2. 只有第 1 步全部是 0 時才需要：把遊戲的 `FD2.EXE` 備份後，依序換成 `GAMEA.EXE`、`GAMEB.EXE`（修正前的遊戲，沒有／有模擬器），各施放幾次治療術。兩個都當機表示與模擬器無關；當機前後畫面上出現 `Domain error in sqrt`，表示 `sqrt` 確實走了錯誤路徑。

### 後續票要知道的事

- src/ 不再定義 `__NO_MATH_OPS`。用到 `<math.h>` 的檔若要改用 WCC386 編譯，必須先定義（`equivalence/rules.md`「math intrinsic 呼叫形式」）。
