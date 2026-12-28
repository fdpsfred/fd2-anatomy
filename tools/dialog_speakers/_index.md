# dialog_speakers — 對話說話者的紀錄

FDTXT.DAT 每個說話者標記是誰，由判斷者寫在 `rebuild_info/records/dialog_speakers/`（格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md) 的 `dialog_speakers/` 一節）。這裡的程式讀紀錄、點名、列出判斷用的證據，不判斷是誰。輸出對話全文、改寫文件中對話全文的是 [`tools/decoders/`](../decoders/_index.md) 的 `fdtxt_dialog_decoder.py`，它的人名取自這份紀錄。

| 檔案 | 內容 |
| --- | --- |
| `speakers.py` | 讀紀錄與點名：每個標記都有紀錄、每一筆都登記為讀完、運算元與標記數量和遊戲檔相同、欄位合格；有問題時 exit 1 |
| `evidence.py` | 列出一筆 FDTXT 的證據：戰場欄位的配置、戰場存檔中的單位、每頁的標記與台詞 |
| [`judging.md`](judging.md) | 判斷者的步驟與判準，包括上面兩支程式的用法 |
| `test_dialog_speakers.py` | 測試，讀真實的遊戲檔 |

## 改了紀錄之後

依序執行，每一個都要以 exit 0 結束。紀錄有問題時第二個指令會拒絕執行；它會直接改寫 `chapters/` 各章與 `assets/text/endgame_text.md` 的對話全文區塊，並印出改了哪幾份。

```
python tools/dialog_speakers/speakers.py
python tools/decoders/fdtxt_dialog_decoder.py --update --all
python tools/dialog_speakers/test_dialog_speakers.py
```

被改寫的文件要依 [`tools/kb_rollcall/_index.md`](../kb_rollcall/_index.md#改了已經核對過的文件)「改了已經核對過的文件」更新它的核對紀錄。
