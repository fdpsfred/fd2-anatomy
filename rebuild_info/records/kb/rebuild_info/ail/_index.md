# rebuild_info/ail/_index.md

判斷者：agent
commit：e69710093

## L3-3 1:d601af3dfb56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版執行檔連結了 Miles 音效程式庫 AIL | ghidra 0x37D1A AIL_lock；repo rebuild_info/ail/inventory.md:1-15；data SB16.DIG+0x0-0x7；data ADLIB.MDI+0x0-0x7 | 修改 | 原寫程式庫是「AIL3DIG + AIL3MDI」；這兩個名稱是 `.DIG` 與 `.MDI` 驅動程式檔開頭的識別字串（執行檔的 0x51250、0x51258 也有，供載入驅動程式的函式使用），不是程式庫的名稱 |
| 資料夾的用途：函式與資料、使用時的介面、重建成 `ailv3.lib` 的規約與注意事項 | repo rebuild_info/ail/inventory.md；repo rebuild_info/ail/calling_convention.md；repo rebuild_info/ail/omf_emit_rules.md；repo rebuild_info/ail/build_quirks.md | 修改 | 原寫「逆向工程資料與重建 pipeline 所需規約」，沒有提到使用程式庫時的介面與行為 |

## L5-11 7:11230754e687

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾中的文件只有這五份 | run `ls rebuild_info/ail`，除 `_index.md` 外是 `build_quirks.md`、`calling_convention.md`、`inventory.md`、`omf_emit_rules.md`、`public_api_semantics.md` | 保留 | |
| `inventory.md` 的內容 | repo rebuild_info/ail/inventory.md:1-217 | 修改 | 原來列出「分類規則」與「dead 判定」，文件中已沒有這兩節；補上公開函式的 log、對齊填充、內部函式的分工與和原版的差異 |
| `calling_convention.md` 的內容 | repo rebuild_info/ail/calling_convention.md:1-79；repo libs/ailv3/ailv3.h | 修改 | 原寫「clobber `#pragma aux` 唯一正典，playtest_bugs A 類引用」；誰引用它不是檔案的用途，改用白話寫主題 |
| `public_api_semantics.md` 的內容 | repo rebuild_info/ail/public_api_semantics.md:1-125 | 修改 | 原來把狀態值稱為「bitflag」，文件列的是四個互斥的狀態值；補上硬體設定的來源、`AIL_API_read_INI` 的緩衝區與播放次數 |
| `omf_emit_rules.md` 的內容，規約是 R-1～R-8 | repo rebuild_info/ail/omf_emit_rules.md:1-110 | 修改 | 原寫「method B mid-fn PUBDEF、CRT EXTDEF」；文件中已沒有 method B 的說法，改寫成跳到函式中間的 rel32、對 CRT 與 `src/` 的引用 |
| `build_quirks.md` 的內容 | repo rebuild_info/ail/build_quirks.md:1-43 | 修改 | 原寫「BLASTER IRQ / AIL_DEBUG long path / wlib OMF record buffer」；`BLASTER` 的 IRQ 不必與音效卡一致，`AIL_DEBUG` 也不是會出錯的路徑，文件現在寫的是模擬音效卡的設定與呼叫紀錄 |

## L15-19 5:775d84a77d95

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 抽出、重建與驗證的工具在 `tools/ail_extract/` | repo tools/ail_extract/_index.md:1-34,80-85 | 保留 | |
| 改動程式庫後的關卡在 `verification.md` | repo rebuild_info/verification.md:553 | 保留 | 新增的連結 |
| `DLLLOAD.C` 模組的函式在 `program_info/ail.md` | repo program_info/ail.md:1-14；src src/ail/dllload.c:1-15 | 保留 | 新增的連結 |
| 遊戲播放音樂與音效的程式在 `program_info/audio.md` | repo program_info/audio.md:1-15 | 保留 | 新增的連結 |
| 編譯、連結任何目的檔的陷阱在 `toolchain_quirks.md` | repo rebuild_info/build_test/toolchain_quirks.md；repo rebuild_info/ail/build_quirks.md:3-4 | 保留 | 原來寫在 `build_quirks.md` 的說明中，移到這裡 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| AIL_DEBUG | 程式庫讀取的環境變數名稱，不是函式或資料的名稱 |
