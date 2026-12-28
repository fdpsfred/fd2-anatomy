# tests/timing/snap — 補拍狀態快照的規格

這裡的規格供 `tools/state_snap/` 補拍狀態快照，給[計時快照](../../../tools/timing/snapshots.md)呼叫不到的函式使用。同一個情境的函式共用一份；`tests/timing/`、`tests/func_io/` 的規格以 `snapshot tests/timing/snap/<規格>.md` 引用。規格的格式、狀態檢查，以及哪些等待能穩定，見 [`tools/state_snap/spec.md`](../../../tools/state_snap/spec.md)。

新增規格或新的引用時，也要更新下表；規格沒有列進表中時，`tools/state_snap/test_state_snap.py` 會失敗。

| 規格 | 情境 | 檢查點 | 引用它的規格 |
| --- | --- | --- | --- |
| `battle_field_menu.md` | CH02 戰場，在沒有單位的格子按 `Enter` 開出的指令選單 | 穩定 | `tests/timing/` 的 `close_cross_menu_with_slide.md`、`open_cross_menu_with_slide.md`、`restore_cross_menu_area_from_buffer.md` |
| `battle_march_prompt.md` | CH02 戰場，指令選單「行軍」的是／否確認框 | 不穩定（確認框等待時抽亂數） | `tests/timing/` 的 `animate_dialog_page_advance_collapse.md`、`dialog_pixel_blits.md`、`dialog_yes_no_prompt_loop.md`；`tests/func_io/` 的 `dialog_pixel_blits.md` |
| `town_shop_menu.md` | CH02 城鎮，武器店的買、賣、裝備、贈送選單 | 不穩定（商店選單等待時抽亂數） | `tests/timing/` 的 `animate_town_menu_options_spread.md`、`animate_money_decrement.md`、`animate_money_increment.md`、`blit_money_digit_sprite.md` |
| `town_shop_menu_ch10.md` | CH10 城鎮（隊伍 11 人），武器店的買、賣、裝備、贈送選單 | 不穩定（商店選單等待時抽亂數） | `tests/timing/` 的 `chapter_intro_dialog_panels.md`、`party_roster_grid.md` |

拍攝與檢查的例子（選項、輸出位置與何時要重拍見 [`tools/state_snap/_index.md`](../../../tools/state_snap/_index.md)）：

```
python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md
python tools/state_snap/state_snap.py check tests/timing/snap/battle_field_menu.md
```
