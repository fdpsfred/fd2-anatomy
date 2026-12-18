# rebuild_info/equivalence/

`src/` 是已可用 Watcom C/C++ 9.5a 編譯、通過遊玩測試的重建成品，是本專案的 ground
truth。本資料夾收錄維護 `src/` 時要守住的等價鐵則，以及從 Ghidra 把 FD2.LE 對映回
C source 所需的分類與 ABI 參考。等價目標是 Layer 2（functionally-exact），不追求
Layer 3（byte-exact）。

## 檔案

- `rules.md` — 等價鐵則與結構分類參考：三層等價 invariant（Layer 1/2/3）、時序敏感
  函式例外（逐次呼叫計數）、math intrinsic 例外、fall-through 的 6 種模式（A..F）、絕對位址引用改
  symbol、未初始化全域的 scalar-as-array、跨符號讀取不變式（折疊基底歸錯符號 / 宣告元素數
  短於索引定義域）、字串常數的份數、手寫組語函式的規則（ADR 0001 的兩份實作與驗收、C 這一邊的宣告、可攜 C 版的邊界行為、src/ 現況、可攜 C 比原版慢的實測）。
- `pool_classification.md` — 四 pool（ail / crt / fd2 / binary_artifact）的命名分類法，
  以及 binary_artifact pool 的 compiler-emit NOP 與 wlink alignment fill 事實。
- `watcom_abi.md` — Watcom 32-bit ABI 結論：三種 calling convention 差異、`__CHK`
  stack-probe 機制、Ghidra 堆疊框架資訊的可信度（ESP 深度可信、stack reference 不可當框架位移
  與各類不一致的成因、存的清除量未知的函式、間接呼叫清除量、帶框架被進入的片段與致命錯誤出口）、disasm signal-based 的 cc 判斷規則、function-pointer dispatch
  callee 的 signature 推導、shared epilogue / out-of-line tail fragment 完整清單、型別版面與常數的
  codegen（enum 的大小與兩個編譯器不同的號性、bitfield、奇數位移欄位、`offsetof` 與版面斷言、匿名 union 可用而匿名 struct 不行、`const` 全域）。

## 全程式 call graph

四 pool 分類的 source of truth 是 `tools/program_analysis/build_call_graph.py` 的 `categorise()`，
emit_action 則由同檔的 `emit_action_for()` 產生（重生步驟見 `tools/program_analysis/_index.md`）。
call graph 不在本資料夾常駐，要用時即時重生 —— 重生步驟與輸出位置見
`tools/program_analysis/_index.md`。
