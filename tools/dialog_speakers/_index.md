# dialog_speakers — 對話說話者的紀錄

FDTXT.DAT 每個說話者標記是誰，由判斷者寫在 `rebuild_info/records/dialog_speakers/`（格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md) 的 `dialog_speakers/` 一節）。這裡的程式讀紀錄、點名、列出判斷用的證據，不判斷是誰。輸出對話全文的是 `tools/decoders/fdtxt_dialog_decoder.py`。

| 檔案 | 內容 |
| --- | --- |
| `speakers.py` | 讀紀錄與點名：每個標記都有紀錄、運算元與遊戲檔相同、欄位合格 |
| `evidence.py` | 列出一筆 FDTXT 的證據：戰場欄位的配置、戰場存檔中的單位、每頁的標記與台詞 |
| `judging.md` | 判斷者的步驟與判準 |
| `test_dialog_speakers.py` | 測試，讀真實的遊戲檔 |

## 改了紀錄之後

```
python tools/dialog_speakers/speakers.py
python tools/decoders/fdtxt_dialog_decoder.py --update --all
python tools/dialog_speakers/test_dialog_speakers.py
```

對話全文改變的文件若已有核對紀錄（`rebuild_info/records/kb/`），依 `tools/kb_rollcall/_index.md`「改了已經核對過的文件」重新核對。
