# 89: 改用 WPP386（四）：換編譯器（建置層的關卡）

Status: ready-for-agent
Blocked by: 86, 87, 88

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步的建置部分。遊戲檔改以 WPP386 編譯並拿掉 `-ms`；`ail/dllload.c` 留在 WCC386、加 `-4s`、不給 `-m`。約 340 個函式的指令會改變，完整的執行期驗證拆在第 90～94 張；這張票只過建置層的關卡與少量冒煙測試，讓後面的票有一個固定的建置可以驗。

1. `build_fd2.py` 的編譯器表與旗標改成上述設定；`build_replay.py`、`tests/build.bat` 同步；註解中「重建版用 `-ms`」的說法改寫。
2. 把規劃 T15 的 enum 測試檔收進 `tools/compiler_id/micro/`，由 `test_compiler_id.py` 的 `Dosbox` 測試固定「哪些用法要 `(int)` 轉型」；`rebuild_info/src_conventions.md` 的 enum 一節改兩條（新增遮罩測試與當作運算式的值要轉型；「用在有號比較時要轉型」以 `src/gfx/blittile.c` 的 0x2FC07、0x2FC53 實測後決定刪或留）。
3. 更新 `baseline_hash.txt`（註明差異原因是換編譯器）與 `baseline_eq.json`，主線建置存進共用快取。

第 89～94 張之間主線處於「已換編譯器、執行期驗證進行中」的狀態：這段期間不做其他改到 code 或 data 的工作，第 35 張維持暫停。

## Acceptance criteria

- [ ] 正式建置、replay 建置、單元測試建置都以 WPP386 編譯，0 警告、0 未定義，組語逐條比對關卡通過，單元測試全過
- [ ] 冒煙測試：整局差分 `ch01_end_turn`、`ch01_macro_1`、`ch01_new_game` 每個判定的檢查點都與原版一致
- [ ] enum 的小型測試與 `src_conventions.md` 的規定已更新
- [ ] baseline 已更新，與改動在同一個 commit；`_index.md` 同步

## Comments

- 第 87 張帶過來的另一件事：`tools/compiler_id/micro.py` 與 `memmodel.py` 的基礎旗標取自 `build_fd2.CF`（兩支編譯器各編一次的實驗，現在兩組旗標相同所以沒有差別）。兩組旗標在本票變得不同時，決定這兩支實驗該以哪一組為基礎並改用 `build_fd2.CC_CF`。
- 第 87 張帶過來的一件事：`src/crt/crt.c` 的 `crt_equivalent_matherr_default_thunk` 在 `jmp` 之後留著三個走不到的 byte（`xor eax,eax; ret`，C 本體的 `return 0`），原版的 thunk 只有 5 byte 的 `JMP`。第 86 張把 `return_zero` 搬到 thunk 之前以後，這三個 byte 不再與 `return_zero` 的本體重疊，`tools/code_compare/test_code_compare.py` 的 `test_coverage_game_functions_only_fill` 目前明確接受這一段。換編譯器時 `FD2.EXE` 本來就整個改變，那時試著讓這三個 byte 消失（例如把內嵌 `jmp` 的 `#pragma aux` 標成不返回，實測 WPP386 9.5a 接不接受），做到了就把測試中的那個例外拿掉並更新 `crt.c` 的註解；做不到就把結論寫回 `crt.c` 的註解。
- 第 88 張帶過來的事（`ail/dllload.c` 拿掉 `-ms` 時一起做）：
  - `tools/compiler_id/test_compiler_id.py` 的 `test_dllload_module_is_the_original_s`：以建置自己的方式編譯時 `_TEXT` 第一個函式之前的 byte 數，期望值由 0 改成 8（`self.assertEqual(lead, 0)`）；同一個測試後段「以建置的方式編譯的目的檔 `leading_data` 是 0」的那一行也跟著改。
  - `tools/fd2_build/build_fd2.py` `FILE_CF` 上方的註解仍寫「the build keeps -ms, because three of its tools take every byte between two symbols of the code segment for the first one's code」，三個工具在第 88 張已經改好，這個理由不再成立；第 88 張沒有改這個檔（共用快取以它的內容當輸入，改註解會讓歷史建置全部重建），換旗標時一併改寫。`rebuild_info/original_compiler.md`「記憶體模型」中「重建版對這個檔也用 `-ms`」那一句同時改。
  - `tools/code_compare/test_code_compare.py` 的 `CodeData` 與 `tools/wgd/test_blockcov.py` 的 `FlatModule` 用的是「在建置給這個檔的選項之後再加 `-ms`／`-mf`」的變體建置，換旗標後不必改；正式建置本身變成 flat 之後，`blockcov.json` 的 `unreached` 會多出這兩個初值（各由 `DLL_size`、`DLL_load` 的一條指令引用），是預期的結果。
