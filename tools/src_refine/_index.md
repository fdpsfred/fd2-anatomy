# tools/src_refine/ -- src/ per-symbol refine pipeline

對 `src/` 內每個 symbol（function + global）逐一解析用途/邏輯，refine 名稱判定與註解，並把結論
同步回 Ghidra（src/ 為準、一致即可）。**只改名稱與註解，遊戲邏輯不動**；硬性驗收＝重建的
production FD2.EXE 與 baseline 功能等價（Stage 1 只改註解＝byte-identical；Stage 2 rename 會擾動
LE fixup 順序/COMDEF 位置、破 byte-identical 但經 `eqcheck.py` 證功能等價）。

## 元件

| 檔案 | 用途 |
|---|---|
| `build_worklist.py` | 從 routing.json(function done&!skip&target=.c) + worklist.tsv(global real_in_src) + call_graph.json，與 live Ghidra dump 對齊，產 worklist.json + coverage_reconcile_start.md（可重生暫存；live name 為準、coverage gap 只報不自動加）。 |
| `partition.py` | 把 worklist 以 .c 檔為單位、weight-balanced 切 N(預設4) 個 file-disjoint partition manifest（可重生暫存；確定性 LPT）。 |
| `scout.py` | 某 partition 的「下一批未 refine」work-list → args（餵給 workflow）。done 判定＝該 symbol 的 shard 檔已存在；可重跑續做。 |
| `src_refine.wf.js` | **Stage 1 workflow**（一 worktree 一實例）。serial 逐檔逐 symbol，每 symbol 一個 refiner agent：分析→refine src 註解+同步 Ghidra plate（**更新/建立 plate 後立即 save_program() 落地**，避免 Ghidra wedge/被 kill 時遺失）→**只記錄** 符號名與**每個參數名**改名判定（不 rename）→記 logic issue→寫 per-symbol shard→per-symbol commit（含 clobber 防線）。參數名改名同原型/簽章（跨檔）故與符號名一樣延 Stage 2 套用。已完成的階段，不再執行：提示提到的 `types.h`／`globals.h`／`protos.h` 不存在，型別、全域與原型在子系統 header（`rebuild_info/src_conventions.md`「header 組織」）。 |
| `hash_check.py` | **Stage 1 build gate**：sha256(build 出的 FD2.EXE) 必 == `data/baseline_hash.txt`。byte-identical＝沒改到 code（只改註解時適用）。 |
| `eqcheck.py` | **Stage 2 build gate**：rename 擾動 LE fixup 順序/COMDEF 位置（破 byte-identical），故用功能等價 gate。STRICT（Fixup Record Table 外 byte-identical + 該表同 byte multiset）或 RELOC（blank 每個 fixup site + 整張 fixup table 後 residual 相同）任一過即 PASS。baseline `data/baseline_eq.json`。 |

**RELOC 層的盲點（必知）**：RELOC 在比對前會把每個 fixup site 與整張 Fixup Record Table 塗白，
所以「**換掉某個 fixup 指向的符號**」對它完全隱形 —— 這種改動只動到 site 的 disp32 與該筆 record
的 target 欄位，會被判成 PASS[RELOC]，但語意已經改變。跨符號讀取修正（見
`../../rebuild_info/equivalence/rules.md`「跨符號讀取不變式」）不能拿 eqcheck 當驗證，要用
WDISASM 反組譯 `.obj`、直接讀出 fixup 的符號名確認。反過來說，這也表示 eqcheck PASS 只保證
「沒有新增的 code/data 位元組差異」，不保證「fixup 全指向原本的符號」。
| `merge_shards.py` | 所有 shard → `data/src_info.json`(address 主鍵) + `data/src_info_by_name.json`(name→addr，current+final) + `data/src_issues.json`(ISS-####) + global 的 reader/writer_fns 反向關聯。 |

## 狀態 source of truth / 續跑

- Stage 1／Stage 2 refine pipeline 已完成。durable deliverable（tracked `data/`）：merge 後的 `src_info.json` / `src_info_by_name.json`、build gate baseline `baseline_hash.txt` / `baseline_eq.json`、closeout 產的 `rename_old2new.json`（live-Ghidra 校準的 old→new 映射，供 tests/ 等次級引用同步；`symbols`=全名、`prefixless_functions`/`kb_prose_shorthands`=簡寫）+ `rename_explain.md`（給接手 tests 同步的 agent 的操作指南）。
- pipeline 執行期的 per-symbol shard（`shards/rpN/<addr8>.json`，斷點續跑用）與 Stage 2 的 `stage2_progress.json` ledger 已於完工後移除；其內容早已 merge 進 `src_info.json`。如需再跑 pipeline，須先重新 dump Ghidra 重建 shard（`scout.py` 以 shard 是否存在判定 done、`merge_shards.py` 從 shard 重生 `src_info.json`）。
- `src_info.json`、`src_info_by_name.json` 與 `rename_old2new.json` 是 pipeline 完工時的歷史紀錄：名稱、欄位與說明停在當時，之後的改名（例如第 2 階段資料物件設計改的全域與欄位名）不回寫，說明的內容也可能已被後來依 asm 的判斷推翻。現行的名稱與語意以 src/ 與 `rebuild_info/records/` 為準；沒有工具讀這兩個檔。
- 議題清單 `src_issues.json` 的 23 筆都已逐筆 closeout，不保留；`src_info.json` 各 record 的 `issue_ids`（ISS-####）沒有對應的檔案。
- 可重生暫存（不追蹤）：Ghidra dump、worklist.json、coverage 報告、partition manifest、每批 args；分別由 `run_script_inline` / `build_worklist.py` / `partition.py` / `scout.py` 重產。

## 流程

1. **dump live Ghidra**（`run_script_inline` enumerate functions + named primary symbols 寫成 TSV）。
2. `python tools/src_refine/build_worklist.py` → worklist.json + reconcile 報告（檢視 drift / coverage gap）。
3. `python tools/src_refine/partition.py` → partition manifests rp1..rpN。
4. **commit tooling 到 main**，再建 `fd2-wt/rpN`（branch `refine-pN`）worktree（自 main，繼承 tooling/baseline/partitions）。
5. 每個 partition、每批：`scout.py --partition rpN --root <worktree> --shards-dir <worktree>/tools/src_refine/data/shards/rpN --limit 50` → `Workflow({scriptPath:"tools/src_refine/src_refine.wf.js", args:<scout 輸出>})` → 前景 `build_fd2.py` + `hash_check.py` gate（須 ==baseline）→ 下一批。每 50 symbol hard-stop。
6. partition 全完成且 build gate 過 → merge `refine-pN` 回 main。
7. 四 partition 都 merge 後：`merge_shards.py` 彙整 → src_info / src_issues。
8. **Stage 2（序列，在 main，手動 per-item）**：套用所有 rename（兩類）。rename 擾動 LE fixup 順序/COMDEF 位置、破 byte-identical 但功能等價，故 build gate 改用 `eqcheck.py`（非 `hash_check.py`）：
   - **符號名** `name_verdict==rename`：個別 `get_xrefs_to` 確認 call site → 改 def+header 宣告+所有 call site → Ghidra `rename_function`/`rename_global_variable` → 同步 routing.json/worklist lookup。
   - **參數名** `params[].verdict==rename`：改該 function 的 def 簽章 + body 內該參數所有使用處 + header 中該 prototype 的參數名 → Ghidra `set_function_prototype`（參數名同步）。
   per-rename commit → 每 50 build + `eqcheck.py`（須功能等價 PASS；baseline `data/baseline_eq.json`）。src_info 的 `name_final` / `params[].proposed` 是清單來源。
9. 最終：`build_fd2.py`+`eqcheck.py` 必功能等價 PASS；收尾 live Ghidra reconcile 驗 name.final==live；逐筆處理 `src_issues.json`。

## 硬性注意

- workflow 的 refiner **嚴禁 Write 整檔**（用 Edit 改自己 symbol 的註解區塊）；**嚴禁在 Stage 1 rename**（只記 proposed）。
- 名稱位址殘留 vs 領域 ID 靠**語意人工判定**（領域 ID 範圍見遊戲 KB / fd2-knowledge skill），**嚴禁 regex 機械剝除**。
- emitter/build 一律前景跑（嚴禁背景），否則 subagent 不閉環。
- 並發呼叫同一 Ghidra instance OK；Ghidra 斷線靠 refiner 設 `ghidra_unreachable` → workflow fast-stop。
- **撞 usage limit 自動續跑**：agent() 撞 limit 回傳 null（workflow JS 拿不到 "resets HH:MM" 訊息、也無 sleep/Date.now），故 workflow 連續 3 個 null 就 **fast-stop** 回報 `stopped=usage_limit_suspected`（不空轉幾百個 null）；**sleep+resume 在 orchestrator 層**：從完成通知的 `<failures>` 讀 "resets H:MMam" → `python tools/src_refine/limit_wait.py "<msg>"` 得等待秒數 → 背景 `sleep <秒>`（完成會通知）→ 醒來重啟尚未完成的 partition（scout 跳過已 commit shard）。循環直到 4 partition 全 complete。
