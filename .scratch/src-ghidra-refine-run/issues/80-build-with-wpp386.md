# 80: 規劃並把建置改用 WPP386

Status: resolved
Blocked by: 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97

## What to build

[第 79 張](79-original-compiler-verification.md)驗證出原版帶堆疊探測的遊戲函式是 Watcom C++ 編譯器 WPP386 的輸出，原始碼是 C 風格（`rebuild_info/original_compiler.md`）。重建版以 C 編譯器 WCC386 建置，所以同一種寫法在重建版與原版有系統性的指令差別。使用者決定改用 WPP386 建置，先規劃再實作；[第 35 張](35-phase3-pilot-one-function.md)在本票完成前維持暫停。

本票先完成規劃並交使用者看過，再實作。規劃至少要回答：

1. **src/ 改成 WPP386 接受的寫法**：17 個檔、42 處，改法已記在 `tools/compiler_id/data/cpp_fixes.json`（只改宣告與型別；`crt/crt.c` 有一處把函式定義移到引用它的 `#pragma aux` 之前）。逐處決定正式的寫法，並確認 WCC386 與 WPP386 是否都要維持可編譯。
2. **enum 常數**：WPP386 給值都在一個位元組內的 enum 常數一個位元組的型別，以 enum 常數寫的遮罩會先擴成 32 位元再測試，與原版的指令不同（原版的指令對應字面常數或 `#define`）。這與 `rebuild_info/src_conventions.md` 的 enum 規定衝突，要決定規定怎麼改（例如遮罩與數值常數改回 `#define`、或加轉型），以及已經照舊規定寫的 src/ 怎麼處理。
3. **符號名稱**：WPP386 的符號是修飾過的名稱（`W?name$...`），wlink map 的名稱隨之改變；`tools/asm_align/`、`tools/code_compare/`、`tools/wgd/`、`tools/emu/`、`tools/timing/`、`tools/func_io/`、`tools/shared_cache/` 等以名稱讀 map 的工具，以及 `#pragma aux` 字串、AIL 與 CRT 的連結，都要盤點；決定以 `extern "C"`、名稱轉換或其他做法處理。
4. **資料區段**：WPP386 把多數 `const` 全域放在 `_DATA`、不合併重複的字串常數；確認這對連結、DGROUP 排列與既有的資料比對工具的影響。
5. **建置與驗證**：`tools/fd2_build/`、`tools/fd2_play/build_replay.py`、`tools/code_emit/build_test.py` 的旗標要一起改；baseline、golden、整局差分的涵蓋名單、區塊涵蓋名單、主線建置快取都要重新產生；已合併並對齊的 14 個第 3 階段單位要重新驗證。排出順序與每一步的驗證關卡。
6. **知識庫與規則**：`rebuild_info/link/wlink_settings.md`、`rebuild_info/quickstart.md`、`rebuild_info/verification.md`、`rebuild_info/build_test/toolchain_quirks.md`、`rebuild_info/equivalence/rules.md`、ADR 0001、src/ 註解中寫「wcc386」的地方要同步。
7. **第 3 階段的流程**：改用之後，改寫者的對照與 `tools/rewrite_run/` 的提示要怎麼改；第 35 張從哪裡續跑。

## Acceptance criteria

- [x] 規劃涵蓋上列 7 項，每一項有做法、要改的檔與驗證方式，並已交使用者看過
- [x] 正式建置、replay 建置與單元測試建置都以 WPP386 編譯並通過各自的關卡
- [x] baseline 與各種名單已重新產生；已合併的第 3 階段單位已重新驗證
- [x] 逐函式比較（`tools/compiler_id/survey.py`）在改用後重跑，數字更新到 `rebuild_info/original_compiler.md`
- [x] 知識庫、ADR 與工具的 `_index.md` 中關於建置編譯器的記載已同步

依據：[第 79 張](79-original-compiler-verification.md) Comments 的使用者決定、`rebuild_info/original_compiler.md`。

## Comments

- 第 83 張的發現：`util/dpmi.c` 是音效程式庫另外編譯的模組，原版是 C 編譯器 WCC386 加 `-4s` 的輸出（WPP386 加 `-4s` 的配置函式差 16 條）。改用 WPP386 時這個檔要留在 WCC386；個別檔案的旗標在 `tools/fd2_build/build_fd2.py` 的 `FILE_CF`，編譯器的選擇要另外設計。依據：`rebuild_info/original_compiler.md`「沒有堆疊探測的函式」。
- 使用者的決定（第 85 張之後）：本票改用 WPP386 時，編譯參數要與原版相同，依[第 85 張](85-mf-scope-and-adoption-cost.md)的結論設定。
- 第 85 張的結論對本票的影響（`rebuild_info/original_compiler.md`「記憶體模型」）：
  - 原版的遊戲函式是 flat 記憶體模型（`-mf`，兩個編譯器不給 `-m` 選項時的預設），`-ms` 是重建版自己加的。所以遊戲檔改用 WPP386 時要拿掉 `-ms`。
  - 第 85 張建議重建版維持 `-ms`，唯一的理由是 WCC386 在 flat 模型下把 `const` 資料與區域陣列的初值放進程式碼段；WPP386 兩種模型的資料擺放相同（小型測試實測），這個理由在改用 WPP386 後不存在。「記憶體模型」一節最後的「重建版用 `-ms`」那一段，以及 `rebuild_info/link/wlink_settings.md` 與 `tools/fd2_build/build_fd2.py` 中同樣的說法，到時要改寫。
  - 兩種模型的指令差別是字串指令之前有沒有 `MOV EAX,DS`／`MOV ES,EAX`；拿掉 `-ms` 後，src/ 中以結構複製或帶初值的區域陣列寫成的地方才會編出原版那種不載入 `ES` 的指令。
  - `src/ail/dllload.c` 原廠也是 flat 模型。它留在 WCC386（見下），所以改成 flat 時 `cword` 的兩份初值（8 byte）會進程式碼段，`tools/wgd/blockcov.py` 的 `check_unreached`、`tools/code_compare/`、`tools/compiler_id/` 的 `cid.object_functions` 要先修改，改法與試做結果在第 85 張 Comments 的 (A)；不改工具的做法是只讓這一個檔留著 `-ms`。兩者擇一要在規劃中決定。
- 第 81～84 張的結論在改用 WPP386 後是否仍然成立（依票與知識庫判斷，沒有以 WPP386 重建驗證）：
  - 第 81 張：成立。68 個手寫組語函式的判定是以原版對兩個編譯器驗證的；43 個宣告的實驗兩個編譯器都做過、結果相同。票與 `original_compiler.md` 中的距離數字是 WCC386 的，改用後要重量（本票的驗收條件已包含重跑 `survey.py`）。
  - 第 82 張：成立。`delay` 是 CRT 函式是原版的事實，src/ 直接呼叫它。
  - 第 83、84 張：成立。`DLLLOAD.C` 模組是 WCC386 加 `-4s` 的輸出，不是 WPP386；整個檔以 WPP386 也編不過。上一則 Comment 寫的 `util/dpmi.c` 已由第 84 張併入 `src/ail/dllload.c`，要留在 WCC386 的是這個檔。
- 第 83、84 張帶進本票的兩件設計工作：
  - `build_fd2.py` 的 `FILE_CF` 只能替個別檔案加旗標，不能換編譯器；「個別檔案用哪一支編譯器」要另外設計，正式建置、replay 建置、單元測試建置（`tests/genbuild.py` 產生的 `tests/build.bat`）與 `tools/compiler_id/` 都要跟著用。
  - 遊戲檔以 WPP386 編譯後，呼叫 `MEM_*`、`VMM_*`、`DLL_*`、`FILE_*` 時引用的是修飾過的符號名稱，而 `dllload.c` 的目的檔與 `ailv3.lib` 引用的都是未修飾的名稱；`src/include/ail.h` 的宣告（含各函式的 `#pragma aux … modify`）要納入第 3 項「符號名稱」的盤點。
- 尚未驗證、規劃時要實測的事：
  - WPP386 的 flat 目的檔與 WCC386 的目的檔（`dllload.c`、`ailv3.lib`、CRT）混合連結有沒有警告。第 85 張只測過 WCC386 的 `-ms` 與 `-mf` 目的檔混合，零警告。
  - 整份 src/ 以 WPP386 加 flat 建置後，各個驗證工具的反應。第 85 張實測的是 WCC386 的 flat（資料會進程式碼段）；WPP386 的 flat 沒有資料進程式碼段，推論不會有同樣的問題，但沒有實測。


### 規劃（待使用者看過；看過之前不動 src/、tools/ 與知識庫）

規劃依據的實測都在暫存區進行（試做腳本在 session 的暫存資料夾，建置在 `workspace/wpp386_plan/`），repo 沒有改動。試做版的組成：src/ 套用 `cpp_fixes.json` 的副本，遊戲檔以 WPP386 9.5a 編譯、不給 `-m` 選項（flat），`ail/dllload.c` 以 WCC386 加 `-4s` 編譯。

**實測結果**

| 編號 | 實測 | 結果 |
|---|---|---|
| T1 | 64 個檔以上述方式編譯 | 全部編得過 |
| T2 | 不處理名稱就連結 | 失敗：17 個未定義符號（16 個 `_AIL_*` 與 C++ 名稱的 `VMM_lock`）；`libs/ailv3/ailv3.h` 中 `__cdecl` 加 `#pragma aux … "*"` 的宣告每個都報 W211（每個檔 103 個），WPP386 不套用那一行 `#pragma`，名稱變成 `_AIL_*` |
| T3 | `ailv3.h` 拿掉 `__cdecl` 關鍵字（保留 `#pragma aux`），以現行的 WCC386 建置 | `FD2.EXE` 與現行建置逐 byte 相同 |
| T4 | T3 加上 `fd2.h` 以 `extern "C"` 包住全部子系統 header | 7 張函式指標表（`table/anitab.c`、`btltab.c`、`chtab.c`）報 E042：header 宣告的是「指向 C 連結函式的指標」，定義不在 `extern "C"` 內時型別不同。把這三個檔的定義也包進 `extern "C"` 後，編譯與連結 0 警告、0 未定義，`FD2.EXE` 340453 byte |
| T5 | 加與不加 `extern "C"` 的兩份目的檔逐函式比較 | 624 個遊戲函式的機器碼（fixup 欄位除外）全部相同：`extern "C"` 只改名稱 |
| T6 | T4 的 map | 公開符號都是 C 的名稱（與現在相同）。剩下 3 個是 C++ 寫法（例如 `char unsigned near * near g_ani_cursor`）：兩個檔內 static 資料（`anim/anidec.c` 的 `g_ani_cursor`、`table/chtab3.c` 的 `cutscene_event_script_data`，static 不受 `extern "C"` 影響）與 header 沒有宣告的 `crt_equivalent_matherr_default_return_zero`。組語逐條比對關卡讀到這種行就停下（`unknown symbol line`） |
| T7 | 把上述 3 個符號處理掉後跑組語逐條比對關卡 | 7 個函式全部 PASS |
| T8 | 以試做版跑整局差分 `ch01_end_turn`、`ch01_macro_1`、`ch01_new_game`（原版取共用快取） | 判定的 49 個檢查點全部與原版一致（7/7、39/41、3/3，未判定的 2 個是兩邊都還沒穩定） |
| T9 | 與原版的逐函式距離（帶堆疊探測的 541 個函式） | 現行建置：143 個相同、距離總和 24378。試做版：164 個相同、距離總和 20951 |
| T10 | 試做版對現行建置 | 624 個函式中 340 個的指令序列不同 |
| T11 | 區段大小（現行 → 試做版） | `CONST` 0x2E0 → 0x338（重複的字串不合併），`CONST2` 0x3F60 → 0x104，`_DATA` 0x345C → 0x717C，`_BSS` 0x8C8 → 0x920，`_TEXT` 0x3AB53 → 0x3B497。程式碼段沒有資料（每個目的檔的 `_TEXT` 都以公開符號開頭，`cid.object_functions` 全部讀得過）。兩種建置的目的檔都沒有 communal 變數 |
| T12 | `dllload.c` 也用 flat（WCC386、`-4s`、不給 `-m`）與 WPP386 的 flat 目的檔混合連結 | 0 警告、0 未定義，`FD2.EXE` 340445 byte，組語逐條比對關卡通過 |
| T13 | tests/ 的 `.c` 以 WPP386 編譯 | `testmain.c`、`battle/btlrng.c`、`save/savecsum.c`、`table/table.c` 編得過；`testglob.c` 18 個錯誤，分三類：自己的 `AIL_*` 替身帶 `__cdecl` 與改過的 `ailv3.h` 衝突（16）、函式指標表的定義不在 `extern "C"` 內（1）、沒有宣告就用 `memcpy`（1） |
| T14 | replay 的 `tests/play/capture.c`、`replay.c`，與 4 個含 `FD2_REPLAY` 區段的 src 檔加 `-DFD2_REPLAY`、加 `-ep -DFD2_COV -DFD2_PORTABLE_C` | 全部編得過、沒有警告 |
| T15 | enum 常數的小型測試（WPP386、flat，39 個函式，每種用法各以字面常數、`#define`、具名 enum、不具名 enum、含 0x7FFFFFFF 成員的 enum、`(int)`／`(uint8)`／`(unsigned)` 轉型、一元 `+` 寫一次） | 與字面常數產生不同指令的只有兩種用法：位元組以 enum 常數遮罩後測試（`if (x & FLAG)`，三種 enum 都是 `MOVZX` 再測試），以及值都在一個位元組內的 enum 常數當作運算式的值（`c ? A : B` 以 `AL` 產生再擴展）。兩種用法寫成 `(int)FLAG` 就與字面常數相同（遮罩的 `(uint8)`、`(unsigned)`、一元 `+` 也可以）。比較、`\|=`、`&= ~`、指定、乘法、當引數、與有號數比較（`x < FLAG`）在 WPP386 下 enum 常數與字面常數相同 |
| T16 | 已合併的 15 個第 3 階段單位在試做版與原版的距離 | 3 個不是原版的遊戲函式名稱（已改名或併入 `dllload.c`）。其餘 12 個：4 個機器碼不變；3 個變遠（`fd2_blit_animated_tile_at_pos` 20 → 22、`fd2_blit_money_digit_sprite` 7 → 16、`fd2_compute_equipped_stats_with_item_preview` 50 → 65）；4 個變近（其中 `fd2_mark_char_as_dead` 6 → 0）；1 個指令不同而距離相同 |

**1. src/ 改成 WPP386 接受的寫法**

- 做法：`cpp_fixes.json` 的 42 處照記錄的改法寫進 src/（`void *fp` 改 `FILE *fp`、`offsetof` 帶索引改成成員位移加索引、補 `#include`、`malloc` 結果加轉型、`crt/crt.c` 把函式定義移到引用它的 `#pragma aux` 之前）。另外依 T2～T6 增加：`libs/ailv3/ailv3.h` 拿掉 `__cdecl`；`fd2.h` 以 `#ifdef __cplusplus`／`extern "C"` 包住；三個函式指標表的檔把定義包進 `extern "C"`；`crt_equivalent_matherr_default_return_zero` 在 `crt.h` 補宣告。
- 檔名維持 `.c`（WPP386 直接指定檔名時照樣編譯；改副檔名會動到知識庫與工具中大量的路徑，而原版的副檔名無從得知）。
- 兩個編譯器是否都要維持可編譯：建議只保證 WPP386。上述改法 WCC386 也都接受（修正後的副本以 WCC386 編譯與 src/ 逐函式相同），所以 `tools/compiler_id/` 的 WCC386 對照建置暫時還能用，但不設關卡保證。
- 驗證：這一步在還沒換編譯器時先做，以現行 WCC386 建置過 `hash_check.py`；`crt.c` 搬動定義若改變函式順序，改走機器碼比對（預期只有位置不同）。`cpp_fixes.json` 與 `fixes.py` 在改完後不再需要，`compile.py` 的來源 `F` 併回 `S`。

**2. enum 常數**

- 做法（建議）：ADR 0002「整數常數一律是 enum 常數」不變，`src_conventions.md` 改兩條：新增「enum 常數用在位元組的遮罩測試、或當作運算式的值而原版是 32 位元常數時，寫成 `(int)FLAG`」；現有的「用在有號比較時要轉型」依 T15 在 WPP386 下不再需要，改換編譯器後以 `src/gfx/blittile.c` 的 0x2FC07、0x2FC53 實測確認再刪（已有的轉型留著不影響指令）。另一個選項是遮罩常數改回 `#define`：不必寫轉型，但 `tools/ghidra_align/` 的 `define-int` 檢查與 Ghidra 的 enum 對應都要跟著改。
- 已經照舊規定寫的 src/：不整批改。兩種寫法行為相同，差別只在指令與原版的距離；哪一處該加轉型要看該處的原版 asm，屬於第 3 階段逐函式改寫的判斷。
- 驗證：T15 的測試檔收進 `tools/compiler_id/micro/`，由 `test_compiler_id.py` 的 `Dosbox` 測試固定這條規則的依據。

**3. 符號名稱**

- 做法（建議）：以 `fd2.h` 的 `extern "C"` 讓全部公開符號維持 C 的名稱。依 T5 這不改變任何函式的機器碼，map 的公開符號與現在相同，所以讀 map 的工具（`asm_align`、`code_compare`、`wgd`、`emu`、`timing`、`func_io`、`shared_cache`）、自己產生目的檔並以名稱引用符號的工具（`tools/fd2_diff/make_pro_obj.py`、`tools/wgd/blockcov.py`）、`dllload.c` 與 `ailv3.lib` 的連結、`#pragma aux` 字串都不用改。另一個選項是保留 C++ 修飾名稱：map 的每一行變成完整的原型（`void near fd2_rle_blit_sprite( long unsigned, … )`），上述工具全部要改讀法，產生目的檔的工具還要自己組出修飾名稱。
- 剩下的兩個 static 資料符號（T6）：讀 map 的共用讀法加上「static 符號的 C++ 寫法」一種行格式（取最後一個識別字），不為了 map 把 static 拿掉。
- `ail.h` 中 `DLLLOAD.C` 模組的 17 個原型在 `extern "C"` 之內，T4 的連結已證明遊戲檔對它們的呼叫接得上。
- 驗證：建置 0 警告、0 未定義；新增一項建置後檢查「map 中 C++ 寫法的符號只有名單上的 static」，避免以後新增的全域漏了 header 宣告而變成修飾名稱。

**4. 資料區段**

- 現象（T11）：`const` 表從 `CONST2` 搬到 `_DATA`、重複的字串不再合併，DGROUP 內的排列整個改變；程式碼段沒有資料。
- 影響：連結沒有警告。以區段名稱為前提的工具只有 `tools/compiler_id/datalay.py`（本來就在比兩個編譯器）；`code_compare` 比的是兩次建置的資料內容，換編譯器那一次全部不同是預期的，之後照常。`wgd` 以 LE 物件內容投票定位、以 map 取符號位置，T8 已實測可用。`equivalence/rules.md` 的相鄰性不變式不受影響（兩種建置都沒有 communal 變數）。
- 做法：不加任何連結指示去調整排列。知識庫中寫到 `CONST2` 的段落（`link/le_layout.md`、`link/wlink_settings.md`、`equivalence/rules.md`）改寫成 WPP386 的排列。
- 驗證：整局差分的完整案例集（第 5 項）。

**5. 建置與驗證的順序**

每一步各自一個 commit，前一步的關卡通過才做下一步。

1. **原始碼準備**（第 1 項；編譯器還是 WCC386）。關卡：`hash_check.py`，或機器碼比對確認只有位置不同。`tests/testglob.c` 的三類錯誤一併修正，單元測試建置照舊通過。
2. **工具準備**（編譯器還是 WCC386，`FD2.EXE` 不變）：
   - `build_fd2.py`：新增「個別檔案用哪一支編譯器」的表與 `file_cc()`（預設 WPP386，`ail/dllload.c` 是 WCC386），與 `FILE_CF`／`file_cf()` 並列；兩支編譯器的旗標分別經 `WCC386`、`WPP386` 兩個環境變數傳入。`build_replay.py`、`tests/genbuild.py`（重產 `tests/build.bat`、`tests/dosbox.conf`）、`tools/code_emit/build_test.py` 的檢查、`tools/compiler_id/compile.py` 都改用它。這一步先讓表的內容全部是 WCC386。
   - map 讀法接受 static 符號的 C++ 寫法（第 3 項）。
   - `dllload.c` 改 flat 需要的三個工具修改（第 85 張 Comments (A) 的第 2～4 點：`blockcov.py` 的 `check_unreached`、`code_compare` 的函式範圍、`cid.object_functions`），各附測試。
   - 關卡：`hash_check.py` 通過，各工具自己的測試通過。
3. **換編譯器**：遊戲檔改 WPP386 並拿掉 `-ms`，`dllload.c` 留在 WCC386 加 `-4s`、不給 `-m`。340 個函式的指令改變（T10），等同一次里程碑，照 `verification.md`「里程碑」整套跑：
   - 建置（含組語逐條比對）、單元測試建置（`build_test.py`）。
   - 區塊涵蓋率版跑全部 143 個案例並重產 `tests/wgd/blocks/`，再以正式建置跑全部案例；全部一致才通過。
   - golden 全部場景加傷害公式 oracle（`run_all.py --cov --build`），重產 `tests/play/functions/`。行為沒有改變，golden 應該不用重新凍結；有場景不符時照「發現差異時」追到函式，不直接重新凍結。
   - 全部的時序規格（`tests/timing/` 10 份）、輸入輸出差分規格（`tests/func_io/` 6 份）、模擬差分規格（`records/emulation/` 3 份）重跑。風險在時序敏感的一般 C 函式：它們的關卡是「指令數等於原版」，換編譯器後指令數可能改變；不符的函式要當場依原版 asm 改寫到相符，不能放寬關卡。
   - 通過後更新 `baseline_hash.txt`、`baseline_eq.json`，主線建置存進共用快取。
4. **已合併的第 3 階段單位重新驗證**：以 `tools/rewrite_run/problems.py` 記一筆問題（「建置編譯器由 WCC386 改為 WPP386」），對 T16 中機器碼改變的 8 個單位逐一 `revisit`，由改寫流程依 WPP386 的輸出重看；機器碼不變的 4 個記 `verified`。靜態 review 紀錄（`records/review/`）以 `rollcall.py --overlap --transcribed` 點名。
5. **數字與知識庫**（第 6 項）、`survey.py` 重跑並把數字更新到 `original_compiler.md`。

**6. 知識庫與規則**

要改的檔（`rg -i wcc386` 的結果加上 T 項牽涉到的）：`rebuild_info/original_compiler.md`（「重建版以 WCC386 建置」、「重建版用 `-ms`」兩段改寫，數字重量）、`link/wlink_settings.md`（旗標表、`-ms` 的說明）、`link/le_layout.md`、`link/omf_386.md`、`link/_index.md`、`quickstart.md`、`verification.md`（W106 等以 WCC386 為主詞的句子）、`build_test/toolchain_quirks.md`、`build_test/playtest_bugs.md`、`equivalence/rules.md`、`crt/fid_match.md`、`rebuild_info/_index.md`、`src_conventions.md`（第 2 項的兩條，加上「個別檔案的編譯器」）、`GLOSSARY.md`、ADR 0001、src/ 註解中寫 wcc386 的 3 個檔、`build_fd2.py` 與 `build_replay.py` 的註解、相關工具的 `_index.md`。逐檔讀過再改，只寫結論；`toolchain_quirks.md` 中 WCC386 特有的行為逐條以 WPP386 重測，仍成立的留下、不成立的刪掉。

**7. 第 3 階段的流程**

- 改寫者對照的仍是原版 asm；改用後編譯器與原版相同，`original_compiler.md`「兩個編譯器的差別」從「要預期的系統性差異」變成「寫法對照表」（例如原版是 `CMP byte [mem], 0` 時寫 `if (x)` 而不是 `x != 0`）。`tools/rewrite_run/` 的提示（`rewrite.wf.js` 與工作包）中提到 WCC386 或「兩個編譯器的差別要容忍」的句子改成指向這張表與第 2 項的 enum 規定。
- 第 35 張從頭續跑它的試跑（試跑的函式照它原來的選法），前提是上面第 3、4 步完成；已合併單位的重看（第 4 步）排在第 35 張之前。

**要請使用者決定的事**

1. 符號名稱用 `extern "C"`（建議）還是保留 C++ 修飾名稱。
2. enum 的遮罩常數用 `(int)` 轉型（建議）還是改回 `#define`。
3. `ail/dllload.c` 改成 flat（與原廠相同，要先改三個工具，其中 `check_unreached` 是安全檢查；建議，因為使用者已決定編譯參數與原版相同）還是只有這個檔留著 `-ms`（不改工具）。
4. 第 5 項的五步在本票內依序做（每步一個 session），還是拆成五張票。

### 使用者的決定（規劃看過之後）

- 「要請使用者決定的事」四點都照建議：符號名稱用 `extern "C"`；enum 的遮罩常數用 `(int)` 轉型；`ail/dllload.c` 改成 flat、先改三個工具；實作拆票。
- 拆票：使用者要求拆成多張票、換編譯器那一步再細拆，讓每張票在一個 session 的 context 內做得完。工具準備也因此拆成兩張。本票成為總票，驗收條件由下列各票完成，最後由第 96、97 張把本票設為 resolved：

| 票 | 內容 | 規劃的步驟 |
|---|---|---|
| [86](86-wpp386-source-prep.md) | src/ 與測試改成 WPP386 接受的寫法 | 第 1 步 |
| [87](87-wpp386-per-file-compiler.md) | 建置工具支援個別檔案的編譯器；map 讀法 | 第 2 步 |
| [88](88-wpp386-tools-for-flat-dllload.md) | 三個工具接受程式碼段開頭的資料 | 第 2 步 |
| [89](89-wpp386-switch-compiler.md) | 換編譯器、建置層的關卡、baseline | 第 3 步 |
| [90](90-wpp386-wgd-block-coverage.md) | 整局差分：區塊涵蓋率版全部案例、重產名單 | 第 3 步 |
| [91](91-wpp386-wgd-production-build.md) | 整局差分：正式建置全部案例 | 第 3 步 |
| [92](92-wpp386-golden-and-unit-tests.md) | golden、傷害公式 oracle、單元測試 | 第 3 步 |
| [93](93-wpp386-timing-specs.md) | 時序規格 | 第 3 步 |
| [94](94-wpp386-funcio-and-emu-specs.md) | 輸入輸出差分與模擬差分規格 | 第 3 步 |
| [95](95-wpp386-revisit-merged-units.md) | 已合併的第 3 階段單位重新驗證 | 第 4 步 |
| [96](96-wpp386-numbers-and-knowledge-base.md) | 逐函式比較的數字、知識庫、ADR、src/ 註解 | 第 5 步 |
| [97](97-wpp386-quirks-and-phase3-prompts.md) | 編譯器特性重測、第 3 階段的提示 | 第 5 步 |

- 第 86～98 張全部完成，本票的驗收條件由它們達成：建置、replay 建置與單元測試建置都以 WPP386 編譯（第 86～92 張），baseline 與各種名單已重新產生、已合併的單位已重新驗證（第 89～95 張），逐函式比較的數字與知識庫已同步（第 96 張），編譯器特性逐條重測、第 3 階段的提示已改寫（第 97 張）。
