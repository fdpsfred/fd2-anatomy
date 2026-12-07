# 89: 改用 WPP386（四）：換編譯器（建置層的關卡）

Status: resolved
Blocked by: 86, 87, 88

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步的建置部分。遊戲檔改以 WPP386 編譯並拿掉 `-ms`；`ail/dllload.c` 留在 WCC386、加 `-4s`、不給 `-m`。約 340 個函式的指令會改變，完整的執行期驗證拆在第 90～94 張；這張票只過建置層的關卡與少量冒煙測試，讓後面的票有一個固定的建置可以驗。

1. `build_fd2.py` 的編譯器表與旗標改成上述設定；`build_replay.py`、`tests/build.bat` 同步；註解中「重建版用 `-ms`」的說法改寫。
2. 把規劃 T15 的 enum 測試檔收進 `tools/compiler_id/micro/`，由 `test_compiler_id.py` 的 `Dosbox` 測試固定「哪些用法要 `(int)` 轉型」；`rebuild_info/src_conventions.md` 的 enum 一節改兩條（新增遮罩測試與當作運算式的值要轉型；「用在有號比較時要轉型」以 `src/gfx/blittile.c` 的 0x2FC07、0x2FC53 實測後決定刪或留）。
3. 更新 `baseline_hash.txt`（註明差異原因是換編譯器）與 `baseline_eq.json`，主線建置存進共用快取。

第 89～94 張之間主線處於「已換編譯器、執行期驗證進行中」的狀態：這段期間不做其他改到 code 或 data 的工作，第 35 張維持暫停。

## Acceptance criteria

- [x] 正式建置、replay 建置、單元測試建置都以 WPP386 編譯，0 警告、0 未定義，組語逐條比對關卡通過，單元測試全過
- [x] 冒煙測試：整局差分 `ch01_end_turn`、`ch01_macro_1`、`ch01_new_game` 每個判定的檢查點都與原版一致
- [x] enum 的小型測試與 `src_conventions.md` 的規定已更新
- [x] baseline 已更新，與改動在同一個 commit；`_index.md` 同步

## Comments

- 第 87 張帶過來的另一件事：`tools/compiler_id/micro.py` 與 `memmodel.py` 的基礎旗標取自 `build_fd2.CF`（兩支編譯器各編一次的實驗，現在兩組旗標相同所以沒有差別）。兩組旗標在本票變得不同時，決定這兩支實驗該以哪一組為基礎並改用 `build_fd2.CC_CF`。
- 第 87 張帶過來的一件事：`src/crt/crt.c` 的 `crt_equivalent_matherr_default_thunk` 在 `jmp` 之後留著三個走不到的 byte（`xor eax,eax; ret`，C 本體的 `return 0`），原版的 thunk 只有 5 byte 的 `JMP`。第 86 張把 `return_zero` 搬到 thunk 之前以後，這三個 byte 不再與 `return_zero` 的本體重疊，`tools/code_compare/test_code_compare.py` 的 `test_coverage_game_functions_only_fill` 目前明確接受這一段。換編譯器時 `FD2.EXE` 本來就整個改變，那時試著讓這三個 byte 消失（例如把內嵌 `jmp` 的 `#pragma aux` 標成不返回，實測 WPP386 9.5a 接不接受），做到了就把測試中的那個例外拿掉並更新 `crt.c` 的註解；做不到就把結論寫回 `crt.c` 的註解。
- 第 88 張帶過來的事（`ail/dllload.c` 拿掉 `-ms` 時一起做）：
  - `tools/compiler_id/test_compiler_id.py` 的 `test_dllload_module_is_the_original_s`：以建置自己的方式編譯時 `_TEXT` 第一個函式之前的 byte 數，期望值由 0 改成 8（`self.assertEqual(lead, 0)`）；同一個測試後段「以建置的方式編譯的目的檔 `leading_data` 是 0」的那一行也跟著改。
  - `tools/fd2_build/build_fd2.py` `FILE_CF` 上方的註解仍寫「the build keeps -ms, because three of its tools take every byte between two symbols of the code segment for the first one's code」，三個工具在第 88 張已經改好，這個理由不再成立；第 88 張沒有改這個檔（共用快取以它的內容當輸入，改註解會讓歷史建置全部重建），換旗標時一併改寫。`rebuild_info/original_compiler.md`「記憶體模型」中「重建版對這個檔也用 `-ms`」那一句同時改。
  - `tools/code_compare/test_code_compare.py` 的 `CodeData` 與 `tools/wgd/test_blockcov.py` 的 `FlatModule` 用的是「在建置給這個檔的選項之後再加 `-ms`／`-mf`」的變體建置，換旗標後不必改；正式建置本身變成 flat 之後，`blockcov.json` 的 `unreached` 會多出這兩個初值（各由 `DLL_size`、`DLL_load` 的一條指令引用），是預期的結果。
- 完成。實作與票面不同或另外決定的事：
  - **旗標**：兩支編譯器的旗標仍然相同（都只是拿掉 `-ms`），`ail/dllload.c` 的 `-4s` 在 `FILE_CF`。`tools/compiler_id/micro.py` 的基礎旗標改取 `build_fd2.CC_CF` 中預設編譯器（遊戲檔）的那一組，兩個編譯器都用它，因為這些實驗比的是編譯器；`memmodel.py` 取同一組再去掉 `-m`，`matrix` 自己加 `-ms`（它問的是「`-ms` 之下哪些選項會拿掉 `ES` 的載入」）。
  - **`crt_equivalent_matherr_default_thunk`**：三個走不到的 byte 已消失。做法是 thunk 與它的內嵌 `jmp` 都標 `#pragma aux … aborts`、本體不寫 `return`（WPP386 9.5a 接受、沒有警告）；只標內嵌 `jmp` 時仍留一個 `RET`，本體以 `return 0` 結尾時留 `XOR EAX,EAX`／`RET`。`test_coverage_game_functions_only_fill` 的例外已拿掉。同一段註解原本寫 `crt_equivalent_matherr_default_return_zero` 編出原版的 7 byte，實際是 3 byte（換編譯器前後都是），已改正。
  - **enum 規定**：`src/gfx/blittile.c` 0x2FC07、0x2FC53 四處比較拿掉常數的 `(int)` 後，WPP386 編出的 `blittile.c` 12 個函式逐 byte 相同（實驗在 session 的暫存資料夾，src/ 沒有改；同一件事由 `micro/enums.c` 的 `scmp_*` 固定），所以「用在有號比較時要轉型」刪除；src/ 已有的轉型留著。小型測試 `micro/enums.c` 比規劃 T15 多測了兩個位元組的 enum 與有號除法、取餘數，多發現一件事：兩個位元組的 enum 的常數當值時也與字面常數不同（多一條 `CWDE`），所以新規定寫的是「佔不到四個位元組的 enum」。資料物件紀錄中引用舊規定標題的地方沒有逐筆改寫，新規定的條文說明了那些既有轉型的由來。
- 驗收的實跑結果：
  - 正式建置與 replay 建置：0 警告、0 未定義、沒有 C++ 名稱的公開符號，組語逐條比對關卡 7 個函式通過。`FD2.EXE` 340445 byte，sha256 `25c14e07…`。單元測試建置 30 個全過。
  - 冒煙測試（正式建置，原版取共用快取）：`ch01_end_turn` 7/7、`ch01_macro_1` 41 個檢查點中判定的 39 個、`ch01_new_game` 3/3 都與原版一致；`ch01_macro_1` 另外 2 個兩邊都還沒穩定。
  - `tools/compiler_id/test_compiler_id.py` 整份 54 個、`tools/fd2_build/test_build_fd2.py`、`test_wlink_map.py` 通過（獨立的 process）。commit（7754e710）之後主線建置已存進共用快取（sha256 與 baseline 相同），並以它跑 `tools/code_compare/test_code_compare.py -k Head`：7 個中 6 個通過，`test_coverage_game_functions_only_fill` 失敗。失敗的不是拿掉的 thunk 例外（thunk 之後已經沒有走不到的 byte），而是第 98 張的事：涵蓋檢查把程式碼段中的 `data_fd2_graphics_forced_tile_anim_frame` 當成函式解碼，剩下的 byte 不屬於任何程式庫模組。這個測試在第 98 張完成前維持失敗，修法寫在那張票。`tools/wgd/blockcov.py build` 通過（624 個遊戲函式、未走到的範圍內目標 3 個，與第 88 張試做的 flat 建置相同）。
  - 與換編譯器前的建置比（`code_compare compare base`）：353 個函式的機器碼不同（其中 346 個是遊戲函式）、67 個資料區段不同、LE 標頭欄位沒有不同；另有 22 個只有新建置有的「函式」，就是下一點的 22 個 `const` 全域。
- 規劃沒料到、另開[第 98 張](98-wpp386-const-objects-in-code-segment.md)的事：WPP386 在 flat 模型下把不是陣列的 `const` 物件放進程式碼段，src/ 有 22 個這樣的全域，現在位於程式碼物件（原版都在資料物件）。行為不變，冒煙測試與區塊涵蓋率建置都不受影響；`code_compare` 把它們算成函式。逐筆怎麼寫回資料物件是語意判斷，其中一部分牽涉「唯讀資料一律 `const`」的規定，要使用者決定，所以第 90 張改成等第 98 張；這等於在「第 89～94 張之間不做其他改到 code 或 data 的工作」的期間插入一次改動，要不要這樣排由使用者決定。規劃 T11「程式碼段沒有資料」不成立，正確的擺放規則已寫進 `rebuild_info/original_compiler.md`「記憶體模型」並由小型測試固定。
