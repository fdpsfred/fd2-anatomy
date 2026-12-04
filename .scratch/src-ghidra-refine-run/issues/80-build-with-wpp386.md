# 80: 規劃並把建置改用 WPP386

Status: ready-for-agent
Blocked by: 81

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

- [ ] 規劃涵蓋上列 7 項，每一項有做法、要改的檔與驗證方式，並已交使用者看過
- [ ] 正式建置、replay 建置與單元測試建置都以 WPP386 編譯並通過各自的關卡
- [ ] baseline 與各種名單已重新產生；已合併的第 3 階段單位已重新驗證
- [ ] 逐函式比較（`tools/compiler_id/survey.py`）在改用後重跑，數字更新到 `rebuild_info/original_compiler.md`
- [ ] 知識庫、ADR 與工具的 `_index.md` 中關於建置編譯器的記載已同步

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

