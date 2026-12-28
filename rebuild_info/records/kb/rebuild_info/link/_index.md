# rebuild_info/link/_index.md

判斷者：agent
commit：3eafbd6d8

## L3-3 1:ea78624f2263

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本資料夾是原版 LE 模組的結構、重建版的連結設定與目的檔格式 | repo rebuild_info/link/le_layout.md:1-8；repo rebuild_info/link/wlink_settings.md:1-6；repo rebuild_info/link/omf_386.md:1-3 | 修改 | 原寫「wlink 命令列重建」與「Watcom Easy OMF-386 格式」；`wlink_settings.md` 記的是重建版的設定，`omf_386.md` 也包含標準的 32 位元 OMF |

## L5-10 6:5000e5de2764

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾中的文件只有這四份 | run `ls rebuild_info/link`，除 `_index.md` 外是 `code_coverage.md`、`le_layout.md`、`omf_386.md`、`wlink_settings.md` | 保留 | |
| `le_layout.md` 的內容：header、三個 object、stack 重疊、page map、fixup、進入點、stub、載入位置 | repo rebuild_info/link/le_layout.md；data FD2.EXE+0x28B8-0x297B；ghidra 0x3C964 _cstart_ | 修改 | 原來把 object 3 稱為 FAR_DATA；執行檔中沒有留下區段名稱，引用它的是手寫組語函式，所以改稱「不屬於 DGROUP 的遊戲資料」。DGROUP 的區段次序與 stub 大小等細節刪掉，由正本提供 |
| 有 1995 年初版的檔案 offset 對照 | repo rebuild_info/link/le_layout.md | 修改 | 原寫「另一發行版 FD2.EXE 的跨版本 offset 對照」；對照的是 1995 年初版 |
| `code_coverage.md` 的內容與檢查工具 | repo rebuild_info/link/code_coverage.md；repo tools/coverage/coverage.py | 修改 | 原寫「遊戲函式中沒有 fixup 的誤建參考」與「夾在資料之間的 CRT 函式」；前者文件中已沒有這一節，後者的標題是沒有直接呼叫的 CRT 函式 |
| `wlink_settings.md` 的內容 | repo rebuild_info/link/wlink_settings.md；repo tools/fd2_build/build_fd2.py | 修改 | 原來列出個別的 directive 與旗標，並把 `-s` 寫成使用中的旗標；實際不加 `-s`，細節由正本提供 |
| `omf_386.md` 的內容 | repo rebuild_info/link/omf_386.md | 修改 | 原來只寫 Easy OMF-386 的特例；文件說明兩種格式怎麼分辨、欄位寬度與函式大小 |

## L14-17 4:3a3d898a9a4d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器、CRT 版本、音效程式庫與建置各由哪份文件說明 | repo rebuild_info/original_compiler.md；repo rebuild_info/crt/fid_match.md；repo rebuild_info/ail/inventory.md；repo tools/fd2_build/_index.md | 改成連結 | 原來在「結論摘要」表直接寫 Watcom 版本、CRT 程式庫與音效程式庫，與這些文件重複 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「結論摘要」表整張：LE 格式、輸出、三個 object 的大小、stack、heap、import、resource、除錯資料、連結的程式庫 | data FD2.EXE+0x28B8-0x29C3；repo rebuild_info/link/le_layout.md；repo rebuild_info/link/wlink_settings.md | 刪除 | 與兩份正本重複，而且索引只寫檔案用途；下面幾列是表中寫錯的地方 |
| 模組內部名 f2 來自 main 目的檔的主檔名 | repo rebuild_info/link/le_layout.md；repo tools/fd2_build/build_fd2.py | 刪除 | wlink 取的是輸出檔的主檔名：重建版第一個目的檔是 `lifemain.obj`，模組名稱是 `FD2` |
| object 3 是 FAR_DATA，由原始碼的區段改名推入 | repo rebuild_info/link/le_layout.md | 刪除 | 執行檔中沒有這個證據；指向 object 3 的 fixup 全部在手寫組語函式內 |
| stack 是 `option stack=4K` 設定的，dos4g 預設是 8K | repo tools/fd2_build/build_fd2.py；ext Watcom 9.5a `BINB/WLSYSTEM.LNK` 的 `system begin dos4g`；data FD2.EXE+0x28B8-0x297B | 刪除 | 4 KB 是 CRT 啟動模組自己定義的區段；`dos4g` 的設定沒有 stack 選項，重建版不下這個選項也是 4096 byte |
| 音效程式庫是 AIL3DIG 與 AIL3MDI | data SBLASTER.DIG+0x0-0x7；data ADLIB.MDI+0x0-0x7；repo rebuild_info/ail/inventory.md | 刪除 | 兩者是驅動程式檔開頭的識別字串，不是程式庫的名稱 |
