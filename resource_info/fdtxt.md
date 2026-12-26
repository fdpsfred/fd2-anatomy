# FDTXT.DAT — 遊戲文字

遊戲中以中文字模顯示的文字都來自這個檔：名稱表、選單與系統訊息、各章對話、序章與結局文字。
檔案大小 120,502 bytes，34 筆（編號 0–33），共 1,016 頁、51,155 個字。

95 初版與 98 合輯版的這個檔有差異，見 [`version_diff.md`](version_diff.md)。

## 檔案格式

外層是 LLLLLL archive，格式見 [`overview.md`](overview.md)。34 筆的內容從 0x92 開始依序緊接，中間沒有空隙。

每一筆的內容：

```
+0x00       u16 × N    每一頁的起點，從這一筆的開頭算起
+N×2        各頁的內容，依頁碼順序緊接；每頁是一串 u16，以 0xFFFF 結束
```

位移表後面就是第 0 頁，所以頁數 N = 第一個 u16 ÷ 2。例如第 1 筆開頭的 16 bytes：

`18 00 3C 01 CC 01 86 04 60 07 A8 07 90 0A 32 0C`

第 0 頁在 0x18，所以有 0x18 ÷ 2 = 12 頁；第 1 頁在 0x13C，第 2 頁在 0x1CC。

## 各筆的用途

| 筆 | chapter_id | 用途 | 大小（bytes） | 頁數 |
|---|---|---|---|---|
| 0  | —  | 全遊戲共用文字 | 7636 | 661 |
| 1  | 0  | 第 1 章對話  | 4360 | 12 |
| 2  | 1  | 第 2 章對話  | 3498 | 17 |
| 3  | 2  | 第 3 章對話  | 2458 | 10 |
| 4  | 3  | 第 4 章對話  | 864  | 7  |
| 5  | 4  | 第 5 章對話  | 3106 | 12 |
| 6  | 5  | 第 6 章對話  | 3208 | 8  |
| 7  | 6  | 第 7 章對話  | 2022 | 6  |
| 8  | 7  | 第 8 章對話  | 1896 | 5  |
| 9  | 8  | 第 9 章對話  | 2412 | 5  |
| 10 | 9  | 第 10 章對話 | 4494 | 6  |
| 11 | 10 | 第 11 章對話 | 2448 | 4  |
| 12 | 11 | 第 12 章對話 | 1550 | 5  |
| 13 | 12 | 第 13 章對話 | 2360 | 12 |
| 14 | 13 | 第 14 章對話 | 1866 | 4  |
| 15 | 14 | 第 15 章對話 | 4774 | 14 |
| 16 | 15 | 第 16 章對話 | 3258 | 5  |
| 17 | 16 | 第 17 章對話 | 4434 | 9  |
| 18 | 17 | 第 18 章對話 | 4094 | 11 |
| 19 | 18 | 第 19 章對話 | 1910 | 4  |
| 20 | 19 | 第 20 章對話 | 3836 | 17 |
| 21 | 20 | 第 21 章對話 | 4660 | 11 |
| 22 | 21 | 第 22 章對話 | 2742 | 7  |
| 23 | 22 | 第 23 章對話 | 7168 | 18 |
| 24 | 23 | 第 24 章對話 | 1722 | 4  |
| 25 | 24 | 第 25 章對話 | 3350 | 8  |
| 26 | 25 | 第 26 章對話 | 5004 | 12 |
| 27 | 26 | 第 27 章對話 | 5064 | 24 |
| 28 | 27 | 第 28 章對話 | 1628 | 8  |
| 29 | 28 | 第 29 章對話 | 4792 | 16 |
| 30 | 29 | 第 30 章對話 | 5762 | 11 |
| 31 | 30 | 結局文字 | 6756 | 46 |
| 32 | 31 | 序章第二幕對話 | 2204 | 11 |
| 33 | 32 | 序章第一幕對話 | 3020 | 6  |

除了第 0 筆，筆號都是 chapter_id + 1。chapter_id 30 是第 30 章之後的結局地圖；32 與 31 是第 1 章開戰前依序播放的兩張序章地圖，由 `fd2_chapter_01_init @ 0x3231B` 設定。

## 載入時機

全程式只有三處載入這個檔，都呼叫 `fd2_load_dat_resource @ 0x111BA`：

| 呼叫處 | 函式 | 時機 | 載入的筆與存放的指標 |
|---|---|---|---|
| 0x25D0C | `main` | 程式啟動，只做一次 | 第 0 筆，`data_fd2_all_game_text_ptr`（0x53A7D） |
| 0x108BC | `fd2_load_chapter_battle_data` | 載入一張戰場地圖，包括序章與結局的地圖 | 第 chapter_id + 1 筆，`data_fd2_current_chapter_text_ptr`（0x53A79） |
| 0x101EE | `fd2_load_save_and_init_engine` | 讀取戰場存檔 | 同上 |

## 頁的內容

`fd2_display_dialog_scene @ 0x15F84` 依指定的文字指標與頁碼找到一頁，逐個讀出 u16，直到 `0xFFFF`。下表的 10 個值是控制碼，其他值都當成字模編號。

| 值 | 名稱 | 運算元 | 作用 | 出現次數 |
|---|---|---|---|---|
| `0xFFFF` | `END` | 無 | 這一頁結束；有說話者對話框開著時，先等按鍵再收起 | 1,016 |
| `0xFFFE` | `LINE_ADVANCE` | 無 | 換行，不等按鍵 | 3,620 |
| `0xFFFD` | `PAGE_BREAK` | 無 | 換行，然後等按鍵 | 435 |
| `0xFFFC` | `EMBED_LAST_ACTION_TEXT` | 無 | 在這裡插入第 0 筆的一頁，頁碼取自 `data_fd2_dialog_last_action_text_id_param`（0x53AD9） | 18 |
| `0xFFFB` | `EMBED_DROP_SWAP_TEXT` | 無 | 在這裡插入第 0 筆的一頁，頁碼取自 `data_fd2_dialog_drop_swap_text_id_param`（0x53ADD） | 1 |
| `0xFFFA` | `EMBED_NUMBER` | 無 | 以十進位顯示 `data_fd2_dialog_last_action_value_param`（0x53AE1）的數值 | 17 |
| `0xFFEF` | `SPEAKER_TOP_BY_CHAR_ID` | 角色編號 | 在畫面上方開說話者對話框 | 364 |
| `0xFFEE` | `SPEAKER_BOTTOM_BY_CHAR_ID` | 角色編號 | 在畫面下方開說話者對話框 | 813 |
| `0xFFED` | `SPEAKER_TOP_BY_SLOT` | 戰場單位陣列的位置 | 在畫面上方開說話者對話框 | 231 |
| `0xFFEC` | `SPEAKER_BOTTOM_BY_SLOT` | 戰場單位陣列的位置 | 在畫面下方開說話者對話框 | 42 |

名稱取自 `src/include/dialog.h` 的 `enum dialog_opcode`，去掉字首 `DIALOG_OP_`。運算元是控制碼後面的一個 u16。

`EMBED_LAST_ACTION_TEXT`、`EMBED_DROP_SWAP_TEXT`、`EMBED_NUMBER` 只出現在第 0 筆，說話者控制碼只出現在其他筆。

### 換行

說話者對話框一次顯示 4 行。`LINE_ADVANCE` 與 `PAGE_BREAK` 在第 4 行換行時，先把文字往上捲一行，再繼續寫在第 4 行。`PAGE_BREAK` 不清除已經顯示的文字。

### 說話者

- 換人說話時，若已有說話者對話框開著，先等按鍵、收起它，再開新的。
- 上方對話框的頭像在畫面右側，下方對話框的頭像在左側而且左右翻轉。位置見 [`dato.md`](dato.md)。
- 頭像編號是說話者的 `form_id`，不是運算元本身。以角色編號指定時，由 `fd2_find_char_by_id_or_template @ 0x12C60` 先找戰場上的單位，戰場上沒有這個角色才找隊伍名單。
- 唯一的例外是 `SPEAKER_TOP_BY_CHAR_ID` 的運算元 0x27，它直接當成頭像編號（0x161A2）。只有第 13 章的第 11 頁用到。

各處的說話者是誰，記錄在 `rebuild_info/records/dialog_speakers/`。

## 字模編號

字模編號直接指向 FDOTHER.DAT 第 4 筆的字模圖，不是 Big5 或其他標準編碼。檔案中用到的編號最大是 0x71F。數字 0–9 的字模編號就是 0–9，`EMBED_NUMBER` 靠這一點把數值逐位換成字模。編碼、字模格式與中文對照見 [`chinese_glyph_encoding.md`](chinese_glyph_encoding.md)。

對話框的開關動畫、頭像、等待按鍵與字模繪製見 [`program_info/dialog.md`](../program_info/dialog.md)。

## 解碼後的全文

- 第 0 筆：[`assets/text/global_text.md`](../assets/text/global_text.md)
- 第 1–30 筆：`chapters/chapter_NN.md` 的「對話」一節
- 第 31–33 筆：[`assets/text/endgame_text.md`](../assets/text/endgame_text.md)

第 1–33 筆的全文把說話者控制碼寫成人名，其他控制碼寫成上表的名稱。

## 不會顯示的頁

第 1–33 筆中，有 8 頁沒有任何程式路徑會顯示：

| 筆 | 頁碼 | 內容見 |
|---|---|---|
| 1–6（第 1–6 章） | 依序是 10、5、8、5、10、7 | [cut_content/story.md 的 C017](../cut_content/story.md#c017-前六章不會出現的索爾台語台詞) |
| 28（第 28 章） | 1 | [cut_content/story.md 的 C081](../cut_content/story.md#c081-第-28-章開場沒有顯示的警報對話) |
| 32（序章第二幕） | 10 | [cut_content/story.md 的 C036](../cut_content/story.md#c036-序章結尾沒有播出的三句對話) |

這是逐頁比對所有顯示處的結果。這些筆的頁碼只有下列來源：

- 章節的 init、end、post action 函式，以及序章與結局的函式。
- 事件處理函式。FDFIELD.DAT 的回合事件、踩格事件、寶物格，以及單位的死亡掉落（`DROP_EVENT`）指定執行哪一個。
- 單位的死亡掉落 `DROP_DIALOG`：單位死亡時，由 `fd2_process_battle_drop_entries @ 0x1AA1D` 顯示本章的一頁，頁碼直接寫在 FDFIELD.DAT 的出場紀錄裡。第 1–6 章用到的是第 1 章第 8 頁、第 2 章第 11–16 頁、第 3 章第 5 與第 9 頁、第 4 章第 6 頁。

前兩種來源的頁碼寫在程式裡：多數是固定值，少數由隊伍成員、事件進度或角色編號算出。

## 工具

- `tools/decoders/fdtxt_parser.py`：列出各筆與各頁，把一頁拆成控制碼與字模編號
- `tools/decoders/fdtxt_dialog_decoder.py`：輸出中文全文，並檢查或更新文件中的對話全文
