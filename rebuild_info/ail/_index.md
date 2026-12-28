# rebuild_info/ail/

原版執行檔靜態連結的 Miles 音效程式庫 AIL：它的函式與資料、使用它的程式要遵守的介面，以及把它重建成 `ailv3.lib` 的規約與注意事項。

| 檔案 | 內容 |
|---|---|
| [`inventory.md`](inventory.md) | 程式庫有哪些函式與資料：命名、公開函式的 log、函式之間的對齊填充、原版的六個模組、鎖定的記憶體、內部函式的分工與 mixer 的兩張表、程式庫的邊界（`DLLLOAD.C` 模組不在其中），以及 `ailv3.lib` 的內容、與原版的差異、外部符號由誰解析 |
| [`calling_convention.md`](calling_convention.md) | 呼叫程式庫的二進位介面與標頭 `ailv3.h` 的寫法：以堆疊傳遞引數、`#pragma aux` 為什麼要列出會被改動的暫存器、handle 與緩衝區參數的型別，以及程式庫引用而由 `src/` 定義的符號 |
| [`public_api_semantics.md`](public_api_semantics.md) | 公開函式的執行行為：安裝驅動程式的流程與硬體設定的來源、`AIL_API_read_INI` 的緩衝區、`AIL_delay` 的單位、播放狀態與播放次數、音效取樣的設定，以及遊戲使用的公開函式 |
| [`omf_emit_rules.md`](omf_emit_rules.md) | 產生程式庫目的檔（OMF）的規約 R-1～R-8：區段、fixup、符號標籤、怎麼依原版的模組切成目的檔，以及跳到函式中間的 rel32、對 CRT 與對 `src/` 的引用 |
| [`build_quirks.md`](build_quirks.md) | 建置與執行使用 AIL 的程式時的陷阱：模擬音效卡的設定、`AIL_DEBUG` 的呼叫紀錄、WLIB 的紀錄長度上限 |

## 相關文件

- 抽出、重建與驗證程式庫的工具：[`tools/ail_extract/_index.md`](../../tools/ail_extract/_index.md)
- 改動程式庫後要過的關卡：[`verification.md`](../verification.md#改到-ail-程式庫或連結的排列)
- `DLLLOAD.C` 模組的函式：[`program_info/ail.md`](../../program_info/ail.md)
- 遊戲播放音樂與音效的程式：[`program_info/audio.md`](../../program_info/audio.md)
- 編譯、連結任何目的檔都可能踩到的陷阱：[`toolchain_quirks.md`](../build_test/toolchain_quirks.md)
