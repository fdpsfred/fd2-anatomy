# docs/adr/0002-enum-names-fixed-width-storage.md

判斷者：agent
commit：0ebf56284

## L3-3 1:2de5c5ae6bf5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 值的集合與旗標是具名 enum 的常數，儲存型別是固定寬度整數並註明 enum | src src/include/common.h:602-640 spell_id；src src/include/common.h:663-700；run `python tools/ghidra_align/ghidra_align.py --src-only`，差異 0；repo rebuild_info/src_conventions.md | 保留 | 決定仍成立 |
| 旗標用遮罩，不使用 bitfield | run 以 `:[ ]*[0-9]+;` 搜尋 src/include/，沒有 bitfield；repo rebuild_info/src_conventions.md | 保留 |  |
| Ghidra 端直接宣告成指定大小的 enum，對齊時以大小與註解對應 | ghidra /fd2/ail/dpmi_function；repo tools/ghidra_align/kinds.md；repo ghidra_snapshot/data_types.txt | 保留 |  |

## L7-10 4:2134b41bb96b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| enum 的大小與號性取決於值域 | repo rebuild_info/equivalence/watcom_abi.md；repo tools/compiler_id/micro/layout.c；repo tools/compiler_id/test_compiler_id.py | 保留 |  |
| `-ei` 把全部 enum 變成 4 byte | repo rebuild_info/equivalence/watcom_abi.md；repo tools/compiler_id/micro/layout.c | 保留 | 只有 WCC386 成立，在加註限定；歷史不改內文 |
| `#define` 的 codegen 與 enum 常數相同 | repo tools/compiler_id/micro/enums.c；repo tools/compiler_id/test_compiler_id.py:1250-1309 | 保留 | WPP386 有三種用法不同，在加註限定 |
| `const` 全域不摺成立即數 | repo tools/compiler_id/micro/model.c:88；repo tools/compiler_id/test_compiler_id.py:1399-1401 | 保留 | 只有 WCC386 成立，在加註限定 |
| bitfield 與遮罩在單一 bit 相同，讀成值與寫入變數值時不同 | repo rebuild_info/equivalence/watcom_abi.md；repo tools/compiler_id/micro/layout.c | 保留 |  |

## L14-17 4:7b1a1e0c77ec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| bitfield 的例外條件 | repo rebuild_info/src_conventions.md；run 搜尋 src/，目前沒有用到例外 | 保留 |  |
| 寬度依資料版面，號性依 asm | repo rebuild_info/src_conventions.md；src src/include/common.h:686-687 | 保留 |  |
| `#define` 只用於帶參數的巨集與非整數常數 | run 列出 src/ 全部不帶參數的 `#define`：浮點常數、代表記憶體位置或全域別名的巨集、`FD2_EXTERN_C_BEGIN`／`FD2_EXTERN_C_END` 與 include guard，沒有整數常數；src src/include/battle.h:294 | 保留 |  |
| 一個 enum 只註明在一種寬度，沒有分身 | repo rebuild_info/src_conventions.md；repo tools/ghidra_align/kinds.md | 保留 |  |

## L21-24 4:3bb4d5d4c798

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲檔的編譯器是 WPP386，決定不變 | repo tools/fd2_build/build_fd2.py；repo rebuild_info/original_compiler.md | 修改 | 新增加註 |
| `-ei` 只有 WCC386 支援，WPP386 印 W366 | repo tools/compiler_id/test_compiler_id.py:1576-1582；repo rebuild_info/equivalence/watcom_abi.md | 修改 | 新增加註 |
| 三種用法要寫成 `(int)常數` | repo tools/compiler_id/test_compiler_id.py:1250-1309；repo rebuild_info/src_conventions.md | 修改 | 新增加註 |
| WPP386 摺 `const` 純量並放進程式碼段 | repo tools/compiler_id/test_compiler_id.py:1352-1401；repo rebuild_info/src_conventions.md | 修改 | 新增加註 |
