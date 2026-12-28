# rebuild_info/link/

原版執行檔的 LE 模組結構，以及重建版的連結設定與目的檔格式。

| 檔案 | 內容 |
|---|---|
| [`le_layout.md`](le_layout.md) | FD2.LE 靜態結構的正本：LE header、三個 object 的位址範圍與內部排列（程式碼、DGROUP、不屬於 DGROUP 的遊戲資料）、stack 與命令列字串的重疊、page map、fixup 統計與判定立即數是不是位址的方法、進入點 `_cstart_`、`FD2.EXE` 的 DOS stub、DOS/4GW 執行時把 object 載入到哪裡，以及 1995 年初版的檔案 offset 對照 |
| [`code_coverage.md`](code_coverage.md) | 程式碼 object 的函式涵蓋：遊戲程式碼與指令是否都在函式內、不屬於任何函式的每一段 byte 是什麼、函式本體內的非指令 byte，以及沒有直接呼叫的 CRT 函式。檢查工具是 [`tools/coverage/`](../../tools/coverage/_index.md) |
| [`wlink_settings.md`](wlink_settings.md) | 重建版連結設定與編譯旗標的正本：`fd2.lnk` 每一行的作用與理由、只影響 map 的選項、每個編譯旗標加或不加的理由，以及原版連結設定在執行檔中的證據 |
| [`omf_386.md`](omf_386.md) | Watcom 9.5a 目的檔（`.obj` 與程式庫模組）的格式：標準 32 位元 OMF 與 Easy OMF-386 的分辨、欄位寬度、FIXUPP，以及求函式大小與比對 FD2.LE 時要注意的地方。寫讀取目的檔的程式之前先看 |

## 相關文件

- 原版的編譯器與編譯選項：[`original_compiler.md`](../original_compiler.md)
- 原版 CRT 的版本與來源程式庫：[`fid_match.md`](../crt/fid_match.md)
- 連入的 Miles AIL 音效程式庫：[`inventory.md`](../ail/inventory.md)
- 執行建置：[`tools/fd2_build/_index.md`](../../tools/fd2_build/_index.md)
