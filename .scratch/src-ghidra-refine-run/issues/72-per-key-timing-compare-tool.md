# 72: 整局計時的逐鍵比對工具

Status: resolved
Blocked by: (none)

## What to build

[第 38 張](38-phase3-timing-attribution.md)要以 7800 cycles 跑邏輯按鍵流的整局計時，把每個處理時間不同的鍵歸因到函式。現在只有試做腳本 `tools/src_ghidra_refine/proto_speed_timeline.py`，正式工具（`tools/wgd/`、`tools/timing/`）與 `rebuild_info/verification.md` 都沒有這個功能。這張票把它正式化，並先量出現況的規模，讓第 38 張的範圍有依據（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節、[規劃票 18](../../src-ghidra-refine/issues/18-rebuild-speed-difference.md)）。

- **工具**：同一個存檔與按鍵排程，原版與重建版各以 7800 cycles 執行，記下每個鍵從送出到被讀走的時間，逐鍵比對並列出不同的鍵。放在 `tools/key_timing/`，同時數經過實作票 58 的名額機制（該票完成後接上）。
- **決定性**：原版自己跑兩次，逐鍵時間是否相同；不相同時要找出造成不同的原因並從量測方法上消除它（例如固定啟動時點）；不能把這些鍵濾掉了事。消除不了時停下，把證據寫進 Comments 交使用者。
- **先量現況**：以現行重建版在三個案例上各跑一次（一個戰場只按結束回合、一個戰場隨機選單巨集、一個城鎮選單巨集），記下總鍵數、時間不同的鍵數，以及這些鍵依「當時正在執行的遊戲流程」分成幾類。重建版現在整體慢約 7.4%（`rebuild_info/equivalence/rules.md`），所以現況的數字是上限。

## Acceptance criteria

- [x] 工具的測試：同一邊跑兩次的結果相同；在暫存複本上故意讓一個函式變慢（例如多跑一個空迴圈），工具列出的鍵正好是會經過該函式的鍵
- [x] 原版對原版的決定性量測與結論寫進 Comments
- [x] 三個案例的現況數字（總鍵數、不同的鍵數、分類）寫進 Comments，並據此在本票 Comments 寫出建議第 38 張使用的案例範圍
- [x] `_index.md` 寫明做法、輸出格式與決定性的條件；`rebuild_info/verification.md` 的時序驗收一段連到它

依據：[spec](../spec.md)。

## Comments

工具是 `tools/key_timing/`，做法、輸出與判讀時要注意的事見它的 `_index.md`。

### 原版對原版的決定性

- 以 `tools/wgd/` 的執行方式（每秒一張 autosave）量，原版跑兩次的 `ch01_macro_1` 有 11 個鍵差 1 tick，和重建版對原版的鍵數相同，分不出差異與雜訊。
- 原因是執行中拍 save-state：對照實驗中執行期間不拍的 3 次完整巨集，能比對的 1801 個鍵全部相同；`core=normal` 下每秒拍一張與只在結束後拍一張，讀鍵的 tick 也不同。DOSBox-X 內部為何偏移沒有追查。
- 消除方法：執行中不拍 save-state，讀鍵的 tick 由 `readlog.S` 寫到 E9h 埠，由 DOSBox-X 記進 log。改用後，下表前三個案例的原版各跑兩次，不同的鍵都是 0 個。

### 現況（7800 cycles，原版對重建版）

| 案例 | 總鍵數 | 不同的鍵 | 重建版較慢／較快 | 長度（tick，原版／重建版） |
| --- | --- | --- | --- | --- |
| `ch01_end_turn` | 559 | 0 | 0／0 | 6833／6833 |
| `ch01_macro_1` | 2015 | 14 | 8／6 | 25948／25950 |
| `ch06_town_menu` | 805 | 3 | 0／3 | 12586／12583 |
| `ch30_town` | 61 | 0 | 0／0 | 1800／1800 |
| `ch12_end_turn` | 989 | 0 | 0／0 | 12338／12338 |
| `ch21_end_turn` | 724 | 2 | 0／2 | 21515／21513 |
| `ch30_macro_2` | 2047 | 22 | 12／10 | 23742／23744 |

- 前三個是票要求的案例，後四個是為了估計範圍加量的。票上的 7.4% 是手寫組語函式還是可攜 C 時量的，現在已不成立：每個案例的總長度最多差 3 tick。
- 前三個案例的 17 個不同的鍵都只差 1 tick。以截短的排程看每個鍵處理前後的畫面，分成 5 類：

| 當時的遊戲流程 | 鍵 |
| --- | --- |
| 選定移動格，展開四角行動選單 | `ch01_macro_1` 117、372、532、1550、1916 |
| 從行動選單進入第二層四角選單 | `ch01_macro_1` 218、951 |
| 資訊畫面滑入（戰況 278，角色狀態其餘） | `ch01_macro_1` 278、954、1003、1101、1554 |
| 戰場待命按 `Esc`，游標跳到下一個未行動單位 | `ch01_macro_1` 1499、1861 |
| 城鎮武器店的是／否確認後完成買賣、重畫清單 | `ch06_town_menu` 388、404、746 |

- 這三個案例以 7800 cycles 另跑整局差分，兩邊都判定的檢查點狀態全部一致。

### 建議第 38 張的案例範圍

22 個案例，由涵蓋名單依「新增函式數／長度」挑出，去掉只多 1、2 個函式的案例，合計 29191 鍵，進入 482 個曾被案例進入的函式中的 432 個；沒進入的 50 個大多是各章的 `_init`、章節事件與少數魔法。以這次的執行時間推估，兩邊全跑約 10 分鐘。

```
python tools/key_timing/key_timing.py diff ch01_macro_1 ch06_town_menu ch01_end_turn ch30_town ch12_end_turn ch28_town ch21_end_turn ch30_macro_2 ch26_end_turn ch16_end_turn ch18_end_turn ch13_end_turn ch25_end_turn ch06_end_turn ch26_macro_1 ch05_end_turn ch22_end_turn ch10_end_turn ch07_town_menu ch15_end_turn ch19_end_turn ch02_macro_2
```

已量的 3 個巨集類案例（戰場與城鎮）約每 100～270 鍵有 1 個不同，結束回合類幾乎沒有，所以預計總數約一百多個鍵，且集中在上面這幾類流程，歸因項目應在 40 項以內。這是推估，實際數字以第 38 張跑出來的為準。
