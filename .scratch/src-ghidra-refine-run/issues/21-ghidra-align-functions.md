# 21: Ghidra 對齊比對：函式

Status: resolved
Blocked by: (none)

## What to build

機械比對 src/ 與 Ghidra 的函式層級對齊（[規劃票 01](../../src-ghidra-refine/issues/01-destination-and-principles.md)「Ghidra 對齊完成標準」、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4 節）。

## Acceptance criteria

- [x] 比對每個 `fd2_` 函式：沒有 `param_N`／`undefined` 參數、回傳型別與 src/ 相同、呼叫慣例正確、漏建的 register 參數已補、plate 與 src/ 標頭相同、區域變數不是自動名稱
- [x] 點名留著卻沒有理由的 CALL_RETURN flow override
- [x] 以現況跑一次，列出差異當基準
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成：正式版是 `tools/ghidra_align/`（`ghidra_align.py`、`AlignFacts.java`）。逐一比對 Ghidra 每個遊戲函式（`fd2_` 與 `main`）與 src/ 的函式定義：呼叫慣例（定義或原型上的關鍵字，沒有時依建置旗標 `-3s`；只帶 `modify` 的 `#pragma aux` 不改變它）、回傳與參數的型別（展開兩邊的 typedef；`/* enum X */` 對應 Ghidra 的指定大小 enum）、參數名稱與數量、`param_N` 與 `undefined`、plate 與 src/ 標頭（依規劃票 01「plate 可附機械產生的 caller 清單」，可另附 `Callers:` 清單，須等於 Ghidra 的呼叫者）、反編譯結果中沒有提交的自動名稱、`in_`／`unaff_` 暫存器輸入（漏建的 register 參數）與 `in_stack_` 堆疊輸入、資料庫中的預設名稱區域變數、程式中的 Error bookmark（規劃票 01 的完成標準）；Ghidra 留著的 flow override 要在 `rebuild_info/records/ghidra/flow_overrides.tsv` 有理由，確定沒有 src/ 定義的函式記在 `no_src.tsv`，兩份目前只有表頭。`test_ghidra_align.py` 84 項全過；code-review 的兩軸審查意見已修正（測試不再沿用暫存區資料、原型關鍵字、`#pragma aux (慣例)`、pragma 內註解、`struct tag`、沒有指向型別的 `pointer` 算 `undefined`、Error bookmark）。
- 修正：Ghidra 的 `__CHK` 原本宣告成 `undefined4 __stdcall __CHK(uint, uint, uint, byte *)`，與 `rebuild_info/equivalence/watcom_abi.md` 的結論（1 個堆疊參數、`RET 4`）不符，讓 550 個遊戲函式的反編譯結果多出假的 `in_stack_` 輸入。改成 `void __stdcall __CHK(uint framesize)`（清除量仍是 4，沒有 error bookmark），屬於不動遊戲函式的第 0 階段 Ghidra 修正，快照同 commit 重新匯出、diff 只有這一行。改後重跑 evidence、frame、worklist、rollcall、data_evidence、data_rollcall、universe 的測試全過。
- 基準（現況執行一次，641 個遊戲函式，633 個有 src/ 定義，641 個都有差異，紀錄錯誤 0，Error bookmark 0）：

  | kind | 筆數 | 函式數 |
  | --- | ---: | ---: |
  | `no-src` | 8 | 8 |
  | `cc` | 12 | 12 |
  | `return-type` | 76 | 76 |
  | `return-undefined` | 46 | 46 |
  | `param-count` | 10 | 10 |
  | `param-name` | 476 | 175 |
  | `param-type` | 303 | 137 |
  | `param-auto-name` | 278 | 125 |
  | `header-missing` | 27 | 27 |
  | `plate` | 606 | 606 |
  | `register-live-in` | 32 | 29 |
  | `stack-live-in` | 13 | 10 |
  | `local-auto` | 1146 | 336 |
  | `db-local-auto` | 222 | 102 |
  | `flow-override` | 26 | 25 |

  `no-src` 的 8 個是共用結尾片段（`fd2_noop_stub_*`、`fd2_set_runtime_char_evade`、`fd2_score_item_candidate_tail_15983`、`fd2_wrapper_clear_keyboard_buffer`）；`cc` 是 ANI 解碼的 10 個處理函式與另外 2 個，Ghidra 為 `__watcall`、src/ 為 `-3s`；`plate` 全部是現有 plate 尚未改成 src/ 標頭。`__CHK` 修正後有 3 個函式（`fd2_cast_spell_0a_basic`、`fd2_cast_speed_boost_spell`、`fd2_chapter_event_handler_4f__ch29_dyn_turn_event`）的回傳值顯示為 `in_EAX`：原本被 `__CHK` 錯誤的回傳值蓋住，是這些函式自己的回傳宣告問題。
- 交接寫進第 22、26、36 張。

