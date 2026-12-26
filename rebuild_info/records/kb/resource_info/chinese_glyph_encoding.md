# resource_info/chinese_glyph_encoding.md

判斷者：agent
commit：0702a0b8a

## L3-3 1:e61759f33bae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 4 筆是 1,824 個 16×16 的 1bpp 點陣，共 58,368 bytes | data FDOTHER.DAT[4]；ghidra 0x4EA96-0x4EAE1 fd2_blit_glyph_1bpp_with_outline；run 自己的腳本取出這一筆：58,368 bytes，除以 32 是 1,824 | 保留 | |
| `main` 啟動時載入一次，指標存在 0x53A75 | src src/life/main.c:101-104 main；ghidra 0x53A75 data_fd2_chinese_font_sheet；run 查 0x53A75 的參照：只有 main 讀寫（0x25CCD、0x25CE0）與 fd2_display_dialog_scene 讀取（0x16113、0x16471） | 修改 | 補上載入的函式；原文只寫由這一筆載入 |

## L7-9 2:0d01b2188c86

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 控制碼以外的 u16 就是字模編號，不是標準編碼，不做轉碼 | src src/dialog/dialog.c:281-284 fd2_display_dialog_scene；ghidra 0x1645F-0x16477 fd2_display_dialog_scene；ghidra 0x4EAA0-0x4EAA9 fd2_blit_glyph_1bpp_with_outline | 修改 | 意思不變；原寫「每個 u16 都是編號」，漏了控制碼 |
| FDTXT.DAT 的格式與控制碼見 fdtxt.md | repo resource_info/fdtxt.md | 保留 | |
| 編號範圍 0x0000–0x071F，全部出現過 | run 逐頁讀完 FDTXT.DAT 的 34 筆，跳過控制碼與運算元：最小 0、最大 0x71F，1,824 種都有 | 修改 | 補上每個編號都有用到 |
| 編號是依字模在 FDTXT.DAT 中第一次出現的先後編的 | run 依第 0 到 33 筆、頁的順序列出每個字模第一次出現的先後：恰好是 0、1、2…1823 | 修改 | 新增 |
| 繪製函式不檢查編號範圍 | ghidra 0x4EA96-0x4EAA9 fd2_blit_glyph_1bpp_with_outline | 修改 | 原文沒有寫；編號乘以 32 之前只與 10 比較 |

## L11-11 1:587b51bc9937

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 95 初版是同一組字模，編法相同，因法術改名有些編號不同 | repo resource_info/version_diff.md；run 比對兩版 FDOTHER.DAT 第 4 筆：點陣的集合相同，751 個編號的點陣不同 | 改成連結 | 751 個編號不同、依第一次出現的先後編號都寫在 version_diff.md |

## L15-22 8:64382b50d916

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 數字 0x0000–0x0009、大寫字母 0x000A–0x0023 | data FDOTHER.DAT[4]+0x0-0x47F；run 把這 36 格畫出來逐一看過，是 0–9 與 A–Z | 保留 | |
| 中文字 1,722 個，在 0x0024 之後 | data FDOTHER.DAT[4]+0x480-0xE3FF；run 逐像素比對 STDFONT.15，恰有 1,722 格與其中的中文字完全相同，都在 0x0024 之後 | 修改 | 原寫「0x24 起即為中文」並把 1,824 格都算成中文字；0x24 之後也有標點、空白與半形字 |
| 標點符號 22 個，在 0x00B4–0x0715 之間 | data FDOTHER.DAT[4]；run 把 22 格畫出來逐一看過 | 修改 | 原寫「無標點區塊」；標點確實沒有集中成一區，但有 22 個 |
| 空白是 0x00B5 | data FDOTHER.DAT[4]+0x16A0-0x16BF；run 找全為 0 的字模，只有這一格 | 修改 | 原寫「全空的字模 0 個」 |
| 一格兩個半形字元 43 個，編號如表 | data FDOTHER.DAT[4]；run 把 43 格畫出來逐一看過，每格都是左右兩個半形字元 | 修改 | 原寫「未解字模的 placeholder／雜訊字串」；它們是清楚的半形字，例如 AS、R-、07 |

## L24-26 3:046dd20e0c3a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號不是 ASCII 碼，A 是 0x000A，沒有小寫字母 | data FDOTHER.DAT[4]+0x140-0x15F；run 1,824 格的種類已逐一分清，沒有小寫字母 | 保留 | |
| `EMBED_NUMBER` 轉成十進位字串，再把每個字元減 '0' 當編號 | src src/dialog/dialog.c:161-167 fd2_display_dialog_scene；ghidra 0x160A5-0x16119 fd2_display_dialog_scene；ghidra 0x5014C | 修改 | 控制碼名稱原寫 `NUMBER`；細節精簡 |
| 半形字模用來拼出台詞中的代號與座標，第 27 章的 ASR-07 由三格組成 | data FDTXT.DAT[27]；run 列出用到這 43 格的每一頁：第 27 筆第 2、6、7 頁有連續的 AS、R-、07 | 修改 | 原文沒有說明用途 |
| 0x0112、0x0113 是道具 0x7D、0x7E 的佔位名稱 | data FDTXT.DAT[0]；src src/include/dialog.h:18；run 這兩格只出現在第 0 筆第 306、307 頁，等於 0xB5 + 0x7D、0xB5 + 0x7E | 修改 | 原文沒有寫 |
| 0x040C 是兩條橫線組成的破折號 | data FDOTHER.DAT[4]+0x8180-0x819F；data FDTXT.DAT[6]；run 畫出來看過，第 6 筆第 4 頁用在話說到一半的「我們——」 | 修改 | 原文沒有寫 |

## L28-28 1:e79c6c8ceff5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 完整對照在 glyph_table.md | repo assets/text/glyph_table.md；run 讀對照表：1,824 列，編號 0–0x71F 依序不缺 | 保留 | |

## L32-32 1:02c6a8b1bb87

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 32 bytes，16 列，每列 2 bytes，第一個 byte 在左，最高位元在最左 | ghidra 0x4EAA0, 0x4EAC0-0x4EAE1 fd2_blit_glyph_1bpp_with_outline；src src/gfx/blitspr.c:1865-1890 fd2_blit_glyph_1bpp_with_outline | 修改 | 原文只寫 16×16、32 bytes，補上排列方式 |
| 最下面一列都是空的 | data FDOTHER.DAT[4]；run 檢查 1,824 格的最後 2 bytes，全部是 0 | 修改 | 原文沒有寫 |

## L36-38 2:64cc7e838561

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先視需要填背景色，再畫筆畫與陰影，畫面每像素 1 byte | ghidra 0x4EA70-0x4EAE1 fd2_blit_glyph_1bpp_with_outline；repo program_info/dialog.md | 改成連結 | 原來重述兩個階段與陰影位置；繪製步驟的正本在 program_info/dialog.md |
| 編號 0x000A 只填背景、不畫字 | ghidra 0x4EA70-0x4EA9E fd2_blit_glyph_1bpp_with_outline；src src/gfx/blitspr.c:1865 fd2_blit_glyph_1bpp_with_outline | 修改 | 原文沒有寫這個例外 |
| 字模檔的這一格是完整的 A | data FDOTHER.DAT[4]+0x140-0x15F；run 畫出來看過 | 修改 | 原文沒有寫 |
| 只有第 0 筆第 0 頁用到，那一頁是 0–9 與 A–Z 的清單 | data FDTXT.DAT[0]；run 找出用到編號 10 的頁只有這一頁，內容是 0 到 35 依序排列 | 修改 | 原文沒有寫 |
| 跳過不畫的 A 見 C012 | repo cut_content/battle_assets.md | 改成連結 | 新增的連結 |

## L42-42 1:684c59e82a7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1,722 個中文字與 STDFONT.15 完全相同 | repo tools/glyph/ET3_fonts/STDFONT.15；data FDOTHER.DAT[4]；run 逐像素比對全部 1,824 格，1,722 格的字與對照表也全部一致 | 修改 | 原寫「pixel-level match + 人工校正」，補上實際相同的數量 |
| `<` 與 `>` 與 ASCFONT.15 完全相同 | repo tools/glyph/ET3_fonts/ASCFONT.15；run 同一次比對，差異為 0 | 修改 | 原文沒有寫 |
| 其餘 100 格沒有可直接對應的字，依圖形填寫 | run 自己的腳本以同樣的方法比對兩個字型檔，得不出對照表文字的恰好是這 100 格：36 個數字與字母、20 個標點、1 個空白、43 個一格兩字 | 修改 | 原寫「user_edited 100」，沒有說是哪些 |

## L44-52 7:40d755502b81

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每字 30 bytes，共 13,094 字 | repo tools/glyph/ET3_fonts/STDFONT.15；run 檔案 392,820 bytes，除以 30 是 13,094 | 修改 | 原文沒有寫總數 |
| 依 Big5 順序排列，不含符號區，第一個是「一」 | repo tools/glyph/et3_pixel_match.py:86-119；run 畫出位置 0–9 看過，遊戲的 1,722 個字依這個排法解出的字全部與對照表一致 | 保留 | |
| 三段的位置、字數與 Big5 碼 | repo tools/glyph/et3_pixel_match.py:86-119；run 畫出各段交界（5394–5409、13046–13093）看過：5400 是籲、5401 是乂、13052 是龘、13053 是碁 | 修改 | 原以 lead／tail 列出部分段落；改成完整的三段 |
| 倚天擴充是 7 個字與 34 個框線、方塊符號 | run 畫出位置 13053–13093 逐一看過 | 修改 | 原寫「41 個擴充字」；只有 7 個是字 |
| 不在標準 Big5 內，要用 cp950 解碼 | run Python 的 big5 解不出 0xF9D6–0xF9FE 的任何一個，cp950 全部可以 | 保留 | |
| 裏是 0xF9D8，編號 0x02FD | data FDOTHER.DAT[4]+0x5FA0-0x5FBF；run 這一格與位置 13055 的點陣相同，是遊戲唯一用到的倚天擴充字 | 保留 | |

## L56-58 3:f35e85a71e56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `render_glyph_atlas.py` 把字模畫成 PNG | repo tools/glyph/render_glyph_atlas.py；run `python tools/glyph/render_glyph_atlas.py --out-dir <暫存資料夾>`，產生 PNG，非空白字模 1,823 個 | 保留 | |
| `et3_pixel_match.py` 列出每個編號最接近的字 | repo tools/glyph/et3_pixel_match.py；run `python tools/glyph/et3_pixel_match.py --limit 40 --out-csv <暫存檔>`，正常結束 | 保留 | |
| `ET3_fonts/` 是比對用的字型檔 | repo tools/glyph/ET3_fonts/STDFONT.15；repo tools/glyph/ET3_fonts/ASCFONT.15 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1bpp 指的是輸入字模，輸出不是 2bpp | ghidra 0x4EACE-0x4EAD3 fd2_blit_glyph_1bpp_with_outline | 刪除 | 原在「字模渲染」；只是澄清一個沒有人會有的誤解，畫面每像素 1 byte 已寫在「繪製」 |
| 對照表統計：distinct characters 1,824、unfilled 0 等 | data FDOTHER.DAT[4] | 刪除 | 原在「glyph_id ↔ 中文字 lookup」的統計表；是整理過程的欄位，改以各種類的數量說明 |
| Lead 0xC6 的 0xA1–0xFE 是 HKSCS 擴充 | run Python 的 cp950 把 0xC6A1 解成「ヾ」，是假名與符號 | 刪除 | 原在「ET3 STDFONT.15 layout」；歸屬說法沒有證據，字型檔也不含這一段 |
