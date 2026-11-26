# param_fd2_display_dialog_scene_3
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的種子是 `fd2_display_dialog_scene` 的第 4 個參數 `render_pitch`（輸出區的列距，見 `src/include/dialog.h` 的宣告）。單位清單說明中的 325 筆必要候選，在本次規劃（`plan.py`）時都已被已 commit 的基礎詞彙單位認領，不再是本單位的候選：

- 324 筆傳 0x140（VGA 畫面與 320 寬緩衝區的列距）的紀錄由 `base_screen_dimensions` 認領，寫成 `SCREEN_PITCH`（`src/include/gfx.h`），例如 I:00022f0d:0（0x22F0D，`fd2_chapter_01_end`）。
- 1 筆傳 0x1C8（工作區列距）的紀錄 I:0002cfd7:0（0x2CFD7，`fd2_render_chapter_intro_overlay`）由 `base_work_area_geometry` 認領，寫成 `WORK_AREA_PITCH`。

列距是畫面幾何的量，屬於上述兩個單位定義的常數，本單位不另立列舉或常數，也沒有要設計的 struct、陣列或全域。本單位的候選紀錄、Ghidra 項目與後續事項都是 0 筆。

## 型別、長度、邊界與依據

不新增任何型別。參數 `render_pitch` 在 `src/include/dialog.h` 維持 `uint32`；它傳入的值由 `SCREEN_PITCH`（0x140）與 `WORK_AREA_PITCH`（0x1C8）表示，依據見 `base_screen_dimensions.md` 與 `base_work_area_geometry.md` 的紀錄（callee 端用法：0x1634A 換行時乘行高、0x1646B 推給字形繪製當目的區列距）。

## 後續事項

無。followups.tsv 沒有分派給本單位的後續事項；已 commit 的設計紀錄的「## 交出的事項」中也沒有交給本單位的項目。

## 重大翻案

無

## 交出的事項

無

## 套用

無。本單位不改 src/。

### 手動

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
