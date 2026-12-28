# tests/func_io/advance_rng_state.md

判斷者：agent
commit：d00989110

## L3-3 1:455c1aa32d6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/battle/battle.c`，把 16 位元種子加 0x9014、左旋 3 位後寫回（0x4E895-0x4E8A8） | ghidra 0x4E895-0x4E8A8 fd2_advance_rng_state；src src/battle/battle.c:78-87 fd2_advance_rng_state | 保留 | |
| 先清 EAX，回傳零擴展的新值 | ghidra 0x4E893 fd2_advance_rng_state；src src/battle/battle.c:86 fd2_advance_rng_state | 保留 | |
| 沒有參數，唯一的輸入是種子 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state | 保留 | |
| 種子取自第 2 章顯示移動範圍的快照，值是 0x5885 | run 自寫腳本以 `tools/timing/timing.py` 的 `Snap` 讀第 2 章顯示移動範圍的快照：原版與重建版的 `data_fd2_shared_rng_seed` 都是 0x5885 | 修改 | 原來沒有寫種子的值；補上，之後的涵蓋情形由它算出。「CH02」改寫成「第 2 章」 |

## L5-5 1:3f777a2a5c30

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式沒有分支 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state | 修改 | 新增：規格要寫明案例涵蓋哪些路徑，原來沒有寫 |
| 一個案例連續呼叫 32 次，每次從前一次寫回的種子出發 | run 以 `func_io.parse_spec` 解析規格：1 個案例、32 個呼叫；ghidra 0x4E895, 0x4E8A8 fd2_advance_rng_state；repo tools/func_io/spec.md | 保留 | |
| 32 個狀態互不相同，17 次加法捨去進位，左旋移出的 3 個位元 8 種組合都出現 | run 自寫腳本從 0x5885 照 asm 遞推 32 步：起點加 32 個結果共 33 個值互不相同，相加超過 0xFFFF 的有 17 次，相加後最高 3 個位元 8 種都有 | 修改 | 新增：說明 32 次呼叫走到了哪些運算情形 |
| 全部 65536 個種子由第 2 層的模擬差分走過，比對的是正式建置的組語版，不是 C 版 | repo rebuild_info/records/emulation/fd2_advance_rng_state.md:14-19；repo tools/emu/emu.py:87；repo tools/fd2_build/build_fd2.py:81-84；src src/battle/battle.c:88-107 | 修改 | 原寫「種子的每一個值由第 2 層的模擬差分涵蓋」，會讓人以為這份規格驗收的 C 版也被取遍；模擬差分預設用正式建置，它不定義 `FD2_PORTABLE_C`，跑的是組語版 |

## L7-7 1:d257188d09a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值比全部 32 位元，因為多數呼叫者以整個 EAX 做有號除法 | ghidra 0x2D894-0x2D89E fd2_wait_input_with_town_menu_blink；ghidra 0x2C99C-0x2C9A1 fd2_play_final_chapter_30_ending；ghidra 0x25DA7 main；repo tools/func_io/func_io.py:624-637 | 修改 | 原寫「呼叫者」，會讀成全部都這樣；第 30 章結局只取低 5 位元，`main` 不用回傳值 |
| 寫回的種子由工具依名稱比對，另以 `global` 在案例結束後讀出 | repo tools/func_io/func_io.py:459-479；repo tools/func_io/func_io.py:516-536；repo tools/func_io/func_io.py:707-717 | 保留 | |

## L9-46 38:06c0e64831d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章的顯示移動範圍快照、比對 32 位元回傳值、讀出 2 bytes 的種子，一個案例 32 次不帶參數的呼叫 | repo tools/func_io/func_io.py:121-255；run 以 `func_io.parse_spec` 解析，各項與左列相同；ghidra 0x4E895, 0x4E8A8 fd2_advance_rng_state | 保留 | |
