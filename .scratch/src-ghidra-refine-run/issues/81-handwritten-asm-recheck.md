# 81: 重新檢查全部手寫組語函式：是否誤判，以及它們在 C 這一邊的宣告

Status: ready-for-agent
Blocked by: (none)

## What to build

[第 79 張](79-original-compiler-verification.md)有兩項與手寫組語函式有關的發現（`rebuild_info/original_compiler.md`）：

- 原版的編譯器是 C++ 編譯器 WPP386，不是先前假設的 WCC386。「手寫組語函式」的判定（`rebuild_info/equivalence/rules.md`、`GLOSSARY.md`、ADR 0001）有一部分依據是「wcc386 從可攜 C 產不出這種指令」，這個依據沒有對 WPP386 驗證過。
- `fd2_update_palette_cycle_anim`、`fd2_rle_blit_sprite` 在 C 這一邊宣告成 `cdecl`（或等效的 `#pragma aux … modify [eax ebx ecx edx]`）時，34 個呼叫者中 29 個更接近原版、2 個變成完全相同。

使用者決定兩件事都做，對象是原版全部沒有堆疊探測開頭的遊戲函式（第 79 張的工具算出 100 個；清單在執行時由 `tools/compiler_id/cid.py` 的 `Original` 取得），逐一處理、不抽樣：

1. **是否誤判成手寫組語**：對每一個函式，判斷它是不是其實由 WPP386 編譯（例如以 `-s` 或 `#pragma off (check_stack)` 編譯的 C、或含內嵌組語的 C 函式）。已有的事實：原版帶堆疊探測的函式中 `LODS`／`STOS`／`LOOP` 是 0 條；WPP386 與 WCC386 以重建版旗標編譯 src/ 的可攜 C 也都是 0 條；`GLOSSARY.md` 記載的指令編碼（`MOV` 編成 `8B`、`ADD` 編成 `03` 只出現在沒有堆疊探測的函式）是另一條依據，要對 WPP386 的輸出驗證它是否仍然成立。做法由本票決定（例如把 src/ 的可攜 C 版以 WPP386 加 `-s` 編譯後與原版比距離、檢查指令編碼、檢查暫存器保存的方式），結果逐函式記錄：仍是手寫組語、其實是編譯器的輸出、或無法分辨，各附依據。
2. **C 這一邊的宣告**：對每一個確認是手寫組語、且被 C 函式呼叫的函式，以 `tools/compiler_id/asmdecl.py` 的做法實測哪一種宣告讓呼叫者最接近原版，逐函式記錄；確認之後把宣告改進 src/，照 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」驗證並更新 baseline。
3. 第 1 項判定為編譯器輸出的函式，後續怎麼處理（改回可攜 C、調整第 63 張的單位）在本票提出做法並交使用者決定。

與[第 80 張](80-build-with-wpp386.md)的關係：第 2 項改 src/ 的宣告會改變呼叫者的機器碼，兩張票的先後由開工時決定並記在兩張票的 `Blocked by`。

## Acceptance criteria

- [ ] 每一個沒有堆疊探測的遊戲函式都有判定（手寫組語／編譯器輸出／無法分辨）與依據，沒有抽樣
- [ ] 「編譯器產不出」的每一條依據都已對 WPP386 驗證或改寫
- [ ] 每一個被 C 呼叫的手寫組語函式都有宣告實驗的結果；確認的宣告已改進 src/ 並通過驗證關卡
- [ ] `rebuild_info/equivalence/rules.md`、`GLOSSARY.md`、ADR 0001、`rebuild_info/original_compiler.md` 與判斷者紀錄已依結果更新
- [ ] 判定改變的函式，後續的處理已由使用者決定並有去處

依據：[第 79 張](79-original-compiler-verification.md) Comments 的使用者決定、`rebuild_info/original_compiler.md`。
