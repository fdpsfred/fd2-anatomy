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

## Comments

- 第 89 張已經改掉的部分（不必重做）：`original_compiler.md`「記憶體模型」的資料擺放表（WPP386 在 flat 下把不是陣列的 `const` 物件放進 `_TEXT`）與「沒有分辨力的項目」的第一點、`DLLLOAD.C` 一節「重建版對這個檔…」那一句；`src_conventions.md` 的 enum 轉型規定；`build_fd2.py` 的註解。「重建版用 `-ms`」那一段與 `link/wlink_settings.md` 的旗標表、`-m` 的說明也已改成現況（`wlink_settings.md` 的節標題「wcc386 編譯旗標」沒有動）。`original_compiler.md` 中描述量測方式的句子（「重建版以 WCC386 建置」、建置旗標含 `-ms`）與數字是換編譯器前量的，留給本票重量後改寫。`rebuild_info/records/data/` 有二十多份資料物件紀錄引用已刪除的規定標題「enum 常數用在有號比較時要轉型」並寫「9.5a 把沒有負值成員的 enum 常數當成無號」（那是 WCC386 的行為，WPP386 沒有，見 `src_conventions.md` 現在的條文）；逐份改寫留給本票。本票改寫時要與[第 98 張](98-wpp386-const-objects-in-code-segment.md)的結論一致。
- 第 93 張交接：`fd2_blit_animated_tile_at_pos` 已改寫成原版的 16 位元遮罩（`MOV AX`／`AND AH,3`／`MOVZX`），`tools/compiler_id/data/nearer_wcc.tsv` 中它的 `mask_literal` 那一列寫的成因已不存在；重跑逐函式比較時以 `explain.py --nearer a --rollcall` 點名，依結果更新或刪除這一列。
