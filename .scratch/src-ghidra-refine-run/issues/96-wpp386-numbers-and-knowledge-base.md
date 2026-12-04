# 96: 改用 WPP386（十一）：重跑逐函式比較，知識庫、ADR 與 src/ 註解同步

Status: ready-for-agent
Blocked by: 95

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 6 項與第 5 項第 5 步。

1. `tools/compiler_id/survey.py` 等在改用後重跑，數字更新到 `rebuild_info/original_compiler.md`；「重建版以 WCC386 建置」、「重建版用 `-ms`」、`dllload.c`「重建版對這個檔也用 `-ms`」等段落改寫成現況；`data/nearer_wcc.tsv` 等隨 src/ 變動的紀錄依工具的點名處理。
2. 逐檔讀過再改、只寫結論：`link/wlink_settings.md`、`link/le_layout.md`、`link/omf_386.md`、`link/_index.md`、`quickstart.md`、`verification.md`、`build_test/playtest_bugs.md`、`equivalence/rules.md`、`crt/fid_match.md`、`rebuild_info/_index.md`、`GLOSSARY.md`、ADR 0001、src/ 註解中寫 wcc386 的檔、`build_fd2.py` 與 `build_replay.py` 的註解、相關工具的 `_index.md`。寫到 `CONST2` 的段落改成 WPP386 的資料排列（規劃 T11）。
3. `rg -i wcc386` 在 src/、知識庫與工具的 `_index.md` 剩下的每一處都是刻意保留的（`dllload.c`、兩個編譯器的比較、歷史證據），逐處確認。

`build_test/toolchain_quirks.md` 與第 3 階段的提示在第 97 張。

## Acceptance criteria

- [ ] `original_compiler.md` 的數字來自改用後的重跑，`tools/compiler_id/` 的測試與點名通過
- [ ] 上列每個檔已同步，沒有「重建版以 WCC386 建置」之類過時的說法
- [ ] [第 80 張](80-build-with-wpp386.md)的驗收條件逐項確認（本票與第 97 張完成後把它設為 resolved）
