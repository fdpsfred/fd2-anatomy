# tools/snd_kbd_diag/_index.md

判斷者：agent
commit：0c7e5693d

## L3-3 1:8cfe69e86355

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以小程式重現 AIL 初始化與播放，用錄音判斷有沒有聲音，不執行 `FD2.EXE` | repo tools/snd_kbd_diag/run_sfxdiag.py；repo tools/snd_kbd_diag/sfxdiag.c | 修改 | 原寫把 `FD2.EXE` 放進遊戲環境跑、對照原版，診斷鍵盤、音效與開場；現有的腳本只診斷音效，也不執行 `FD2.EXE` |

## L5-8 4:4bf5b0c1638e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `run_sfxdiag.py` 編譯、執行、錄音、分析 | repo tools/snd_kbd_diag/run_sfxdiag.py | 修改 | 原來列出編譯旗標與連結的內容，屬於內部步驟，正本是程式；又說 `BLASTER` 要配合音效卡的 IRQ 5，實測不必 |
| `sfxdiag.c` 先裝音樂、再裝音效的驅動程式，播放 8 個音效 | repo tools/snd_kbd_diag/sfxdiag.c；src src/life/main.c:62-79 main；data FDOTHER.DAT[0x1F]；run `python tools/snd_kbd_diag/run_sfxdiag.py 7`，紀錄依序列出編號 1、3、4、5、8、10、11、12 | 修改 | 原寫播一個音效並輪詢狀態；實際依序播 8 個，每個只在開始後讀一次狀態 |

## L12-15 4:43f7917f89fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不帶參數時 `BLASTER` 是 `I5`，參數可改，模擬的音效卡固定 IRQ 5 | repo tools/snd_kbd_diag/run_sfxdiag.py；run `python tools/snd_kbd_diag/run_sfxdiag.py` 的預設值 5 與參數 7 都執行過，兩次都是 PEAK=25821、`SOUND PRESENT` | 修改 | 新增；原來沒有寫指令 |

## L17-20 4:8f0dae0a05da

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要的工具與檔案；`WATCOM` 覆寫路徑 | repo tools/snd_kbd_diag/run_sfxdiag.py | 修改 | 新增；原來沒有列出 |
| 連結的是 `libs/ailv3/ailv3.lib`，重新產生的程式庫要先複製過去 | repo tools/snd_kbd_diag/run_sfxdiag.py；repo tools/fd2_build/build_fd2.py；repo tools/ail_extract/_index.md；run `python tools/snd_kbd_diag/run_sfxdiag.py 5`，PEAK=25821、`SOUND PRESENT`，exit 0 | 修改 | 原來讀 `workspace/ail_extract/out/`，要先重新產生程式庫才能執行 |
| 開視窗、最多等 150 秒、不經名額 | repo tools/snd_kbd_diag/run_sfxdiag.py；repo tools/dosbox_slots/exempt.tsv | 修改 | 新增 |
| 三種結果的字樣；只有錄到聲音時結束碼是 0 | repo tools/snd_kbd_diag/run_sfxdiag.py | 修改 | 新增；`main` 原來不依結果設定結束碼，已修正 |
| 輸出位置，每次先清空 | repo tools/snd_kbd_diag/run_sfxdiag.py | 修改 | 原寫 `workspace/snd_kbd_diag/`；補上子資料夾與三種檔案 |

## L22-22 1:89796676ffe6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 音效卡的設定 | repo rebuild_info/ail/build_quirks.md | 改成連結 | 原來在檔案表中寫 `irq=5` 與 `BLASTER ... I5` |
| 音效靜音、鍵盤失效、"File not found" 的根因 | repo rebuild_info/build_test/playtest_bugs.md | 改成連結 | 原來的「已得結論」一節逐項重述，與正本的 A、B、E 類重複 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `_BSS` 的 map 由 `build_fd2.py` 每次建置輸出 | repo tools/fd2_build/build_fd2.py；repo rebuild_info/build_test/workflow.md | 刪除 | 與這個資料夾的工具無關，建置的文件已有說明 |
| `lib_probe.py`：列出 `ailv3.lib` 的模組與符號 | commit 83bc91b2b | 刪除 | 檔案已刪：它呼叫不存在的資料夾中的 WLIB，不能執行 |
| `run_fd2_audbg.py`：讀出執行時的音效狀態 | commit 83bc91b2b | 刪除 | 檔案已刪：它需要臨時加了輸出的 `FD2.EXE`，`src/` 已沒有那段程式，而且會覆蓋遊戲資料夾的 `FD2.EXE` |
