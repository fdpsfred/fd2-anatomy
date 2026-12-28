# tools/data_emit/ -- src/ 的 global data 與 FD2.LE 逐 byte 比對

| 檔案 | 用途 |
|---|---|
| `reconcile.py` | 拿 Ghidra 的 data 符號清單對 `src/` 與 `tests/testglob.c` 的定義，標出每個符號有沒有同名定義。只比名稱，不證內容 |
| `verify_real.py` | 把 src/ 中同名定義的初始值與原版 bytes 逐 byte 比對 |
| `data/data_routing.json` | 把資料從 FD2.LE 寫進 src/ 時的歷史紀錄；名稱與說明停在當時，現況以 src/ 的 header 與 Ghidra 為準 |

## 跑法

```bash
# 1.（Ghidra 端，run_script_inline）dump 全 data_fd2_ 符號 -> workspace/data_emit/ghidra_data_symbols.tsv
#    欄位：addr segment name datatype len kind(ptr_table/byte_data/sublabel) xrefs primary
# 2. 對帳產 worklist（real_in_src = name-match，未證內容）
python tools/data_emit/reconcile.py
# 3.（Ghidra 端）read_memory dump real_in_src 真 bytes -> real_in_src_ghidra_bytes.tsv
# 4. byte-equality 驗證（內容正解的唯一憑據；每 emit 一個 data table 後就跑）
python tools/data_emit/verify_real.py
```

中間檔（`ghidra_data_symbols.tsv` / `worklist.tsv`）寫到 `workspace/data_emit/`（scratch）。

## 已知分類陷阱（reconcile 後逐項處理時注意）

- `kind=ptr_table` 混三種：真 function-pointer 表（handler tables，emit 成函式名初始化列）、
  data-pointer 表（`weapon_attack_anim_pattern_ptr_table` / `cutscene_event_script_ptr_table`，
  指向其他 object3 資料 → 連目標一起 emit + 符號引用）、單一指標狀態（`runtime_char_array_ptr` 等，
  bss 0-init）。要看實際定義（`= {...}` vs `= 0`）區分。
- 命名規則：所有 game global data 一律乾淨 `data_fd2_`（battle 核心表 `data_fd2_battle_*`），
  Ghidra+C 一致、無 Ghidra 自動 `_<addr>` 後綴。詳見 [[feedback_game_data_symbol_naming]]。
  （11 個 drift / 無符號 / plain-named 已對齊完畢，drift=0。）
- **g_ gate 陷阱**：`rename_data` / `rename_or_label` 對已定型 data（string / struct 型別）強制 `g_`
  前綴、拒 `data_fd2_`。**正解＝`run_script_inline` 跑 `symbol.setName("data_fd2_...", SourceType.USER_DEFINED)`
  （包 transaction、逐一）**，絕不可退讓去用 Ghidra 爛名。label 創建 / undefined-data rename 不受 gate 影響。
- **全 data_fd2_ 帳目（563；即時跑 `reconcile.py`，勿抄）**：Phase 1 完工後 = real_in_src 376 /
  undefined 186 / sublabel 1 / fake_in_testglob 0。186 undefined = Ghidra 有、C 無同名 file-scope 定義，
  分三類：(a) 106 `cutscene_event_script_NNN` —— 資料已在 `chtab3.c` 的單一 pool `cutscene_event_script_data`
  + offset 指標表落地，個別 label 非獨立符號（非缺口）；(b) 58 `data_fd2_string_*` —— inline 字面值 /
  `strtab.c`（非缺口）；(c) 22 個 graphics/battle/spell anim state + `stat_buff_multiplier_115` const ——
  隨 Phase 2 的 21 函式 emit 一起落地。**權威缺口以 `build_fd2.py`（src-only FD2.EXE 建置）回報的 undefined symbol 為準。**
- **scan_defs 涵蓋三種定義形式並跳過 `extern` 宣告**：DEF_RE 抓 `[const] type name (= | [ | ;)`（`;`
  即 bss tentative `type name;`）、FNPTR_RE 抓 `RET (*[const] name[N])(params)`（含 `(*const tbl[])` 派遣表）。
  三者缺一會低報 real_in_src（bss tentative 與 const 派遣表會被誤判成 undefined）。
