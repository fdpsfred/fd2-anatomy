# 87: 改用 WPP386（二）：建置工具支援個別檔案的編譯器，map 讀法接受 static 符號的 C++ 寫法

Status: ready-for-agent
Blocked by: 86

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 3 項與第 5 項第 2 步的前兩點。這張票做完時表的內容仍然全部是 WCC386，`FD2.EXE` 不變。

1. `tools/fd2_build/build_fd2.py`：新增「個別檔案用哪一支編譯器」的表與 `file_cc()`，與 `FILE_CF`／`file_cf()` 並列；兩支編譯器的旗標分別經 `WCC386`、`WPP386` 兩個環境變數傳入，兩組旗標可以不同（之後遊戲檔不帶 `-ms`）。
2. 跟著用它的工具：`tools/fd2_play/build_replay.py`、`tests/genbuild.py`（重產 `tests/build.bat`、`tests/dosbox.conf`）、`tools/code_emit/build_test.py` 的檢查、`tools/compiler_id/compile.py`。`rg -i wcc386 tools tests` 列出的其餘工具逐一判定是否仍在使用、要不要跟著改，結果寫在本票 Comments。
3. 讀 wlink map 的讀法（`asm_align`、`code_compare`、`wgd`、`emu`、`timing`、`func_io`、`shared_cache` 等，先盤點是否共用同一份讀法）接受 static 符號的 C++ 寫法（例如 `0002:0000769cs char unsigned near * near g_ani_cursor`、`…s char unsigned const near cutscene_event_script_data[]`），取出識別字。
4. 新增建置後檢查：map 中 C++ 寫法的符號只能是 static 符號；公開符號出現 C++ 寫法就是建置失敗（漏了 header 宣告）。

## Acceptance criteria

- [ ] `hash_check.py` 通過（`FD2.EXE` 不變），`tests/build.bat` 重產後單元測試建置通過
- [ ] 把表暫時改成「遊戲檔 WPP386、不帶 `-ms`」在暫存區建置：正式建置、replay 建置、單元測試建置都以 0 警告完成，組語逐條比對關卡通過（不 commit 這個設定）
- [ ] map 讀法與新檢查各有測試（含真實的 WPP386 map 行）；各工具自己的測試通過
- [ ] `_index.md` 與知識庫同步
