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
