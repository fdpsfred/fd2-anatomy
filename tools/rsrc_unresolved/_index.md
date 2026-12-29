# tools/rsrc_unresolved/

從 `src/` 查 FDOTHER.DAT 的哪些條目有地方載入，以及統計資源檔的內容。格式與各條目的用途以 [`resource_info/fdother.md`](../../resource_info/fdother.md) 為準。

| 檔案 | 用途 |
| --- | --- |
| `verify_dead.py` | 列出 `src/` 載入 FDOTHER.DAT 的每一處與它的編號，檢查[列為沒有使用的](../../resource_info/fdother.md#沒有使用的內容) 0x60、0x61、0x62 有沒有載入處 |
| `analyze.py` | 直接讀遊戲檔，統計 FDOTHER.DAT 的巢狀內容、ANI.DAT 的檔頭、FDSHAP.DAT 的圖磚屬性與 TAI.DAT 的圖，寫到 `workspace/rsrc_unresolved/`。它判定「是不是圖」的條件寬鬆，認不出有問題的資料，不能單獨當證據；結論以 `resource_info/` 為準 |
| `test_verify_dead.py` | `verify_dead.py` 的測試 |

```bash
python tools/rsrc_unresolved/verify_dead.py        # 沒有選項；三筆中有任何一筆被載入時 exit 1
python tools/rsrc_unresolved/test_verify_dead.py
```

`verify_dead.py` 與它的測試只讀 `src/`。寫成數字或 enum 常數的編號，以及程式中 `TABLES` 列出的編號表，會拿來比對；寫成變數或算式的編號只列出來。
最後列印的變數值是逐一看過呼叫者得到的固定文字，`src/` 改了這些呼叫時要重新確認。
